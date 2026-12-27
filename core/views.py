import random

import requests
from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import user_passes_test
from django.db.models import Count, F, Window
from django.db.models.functions import Lower, RowNumber
from django.http import Http404, HttpResponsePermanentRedirect, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import Resolver404, resolve, reverse
from django.views.decorators.http import require_http_methods, require_POST, require_safe
from django.views.generic import DetailView, ListView, TemplateView
from django_q.tasks import async_task

from core.categories import public_category
from core.models import BlogPost, Product
from core.search import search_foods
from core.tasks import schedule_products_creation
from isitketo.utils import get_isitketo_logger

logger = get_isitketo_logger(__name__)


class HomeView(TemplateView):
    template_name = "pages/home.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        count = Product.objects.filter(rating=5).aggregate(count=Count("id"))["count"]
        random_indices = random.sample(range(count), min(4, count))
        perfect_keto_foods = [Product.objects.filter(rating=5)[index] for index in random_indices]

        context["other_keto_foods"] = []
        for product in perfect_keto_foods:
            image_url = None
            if product.compressed_ai_generated_image:
                image_url = product.compressed_ai_generated_image.url
            elif product.compressed_image:
                image_url = product.compressed_image.url

            if image_url:
                context["other_keto_foods"].append(
                    {
                        "image_url": image_url,
                        "keto_meter_image": f"vendors/images/keto-meter-{product.rating}.png",
                        "name": product.name,
                        "slug": product.slug,
                    }
                )

        return context


class ProductsView(ListView):
    model = Product
    template_name = "pages/products.html"
    context_object_name = "products"
    paginate_by = 8
    ordering = "-created_at"


def permanent_redirect(request, url):
    """Redirect for good and keep the query string."""
    query = request.META.get("QUERY_STRING")
    return HttpResponsePermanentRedirect(f"{url}?{query}" if query else url)


class ProductCategoryListView(ListView):
    model = Product
    template_name = "pages/product_category_list.html"
    context_object_name = "products"
    paginate_by = 8
    ordering = ("-created_at", "-pk")

    def get(self, request, *args, **kwargs):
        requested = kwargs["category"]
        stored = Product.objects.filter(category__iexact=requested).values_list("category", flat=True).first()
        if stored is None:
            raise Http404("No foods in this category")
        self.category = public_category(stored)
        if requested != self.category:
            return permanent_redirect(request, reverse("product_category_list", args=[self.category]))
        return super().get(request, *args, **kwargs)

    def get_queryset(self):
        return super().get_queryset().filter(category__iexact=self.category)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["category"] = self.category
        return context


class ProductCategories(ListView):
    template_name = "pages/product_categories.html"
    context_object_name = "categories"
    foods_per_category = 4

    def get_queryset(self):
        foods = (
            Product.objects.annotate(category_lower=Lower("category"))
            .annotate(place=Window(RowNumber(), partition_by=F("category_lower"), order_by=F("pk").asc()))
            .filter(place__lte=self.foods_per_category)
            .order_by("category_lower", "pk")
            .defer("full_description", "data")
        )
        groups = {}
        for food in foods:
            groups.setdefault(food.category_lower, []).append(food)
        return [{"category": public_category(foods[0].category), "products": foods} for foods in groups.values()]


class ProductView(DetailView):
    model = Product
    template_name = "products/product_details.html"

    def get(self, request, *args, **kwargs):
        try:
            return super().get(request, *args, **kwargs)
        except Http404:
            # This route also catches /blog and /categories, so Django never adds the slash they need.
            page = f"{request.path}/"
            try:
                match = resolve(page)
            except Resolver404:
                match = None
            if match is None or match.url_name in SLASH_REDIRECTS:
                raise
            return permanent_redirect(request, page)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context["keto_meter_image_path"] = f"vendors/images/keto-meter-{self.object.rating}.png"

        count = Product.objects.filter(rating=5).exclude(id=self.object.id).aggregate(count=Count("id"))["count"]
        random_indices = random.sample(range(count), min(4, count))
        perfect_keto_foods = [Product.objects.filter(rating=5)[index] for index in random_indices]

        context["other_keto_foods"] = []
        for product in perfect_keto_foods:
            image_url = None
            if product.compressed_ai_generated_image:
                image_url = product.compressed_ai_generated_image.url
            elif product.compressed_image:
                image_url = product.compressed_image.url

            if image_url:
                context["other_keto_foods"].append(
                    {
                        "image_url": image_url,
                        "keto_meter_image": f"vendors/images/keto-meter-{product.rating}.png",
                        "name": product.name,
                        "slug": product.slug,
                    }
                )

        return context


SLASH_REDIRECTS = {"product_with_slash", "blog_post_with_slash"}


@require_safe
def product_with_slash(request, slug):
    return permanent_redirect(request, get_object_or_404(Product.objects.only("slug"), slug=slug).get_absolute_url())


@require_safe
def blog_post_with_slash(request, slug):
    if not BlogPost.objects.filter(slug=slug).exists():
        raise Http404("No blog post at this address")
    return permanent_redirect(request, reverse("blog_post", args=[slug]))


def search_products(request):
    query = request.GET.get("query", "").strip()[:100]
    foods = search_foods(Product.objects.all(), query)
    if query:
        match = foods[0]["match"] if foods else None
        logger.info("User Search Initiated", query=query, results=len(foods), match=match)
    return JsonResponse(foods, safe=False)


@user_passes_test(lambda u: u.is_superuser)
@require_http_methods(["GET", "POST"])
def bulk_create_products(request):
    if request.method == "POST":
        product_list = request.POST.get("product_list", "").split("\n")
        product_list = [product.strip() for product in product_list if product.strip()]

        if product_list:
            for product in product_list:
                async_task(schedule_products_creation, product)
            messages.success(request, "Product creation task has been queued.")
        else:
            messages.error(request, "No valid products were provided.")

        return redirect("bulk_create_products")

    return render(request, "pages/bulk_create_products.html")


# Shown for new, existing and unsubscribed addresses alike, so the form never reveals who is on the list.
SIGNUP_ACCEPTED = (
    "Thanks! Look for an email to confirm your address. "
    "If none arrives, the address may already be on the list or may have unsubscribed before."
)
SIGNUP_REJECTED = "We could not add this address. Check it for typos and try again."
SIGNUP_FAILED = "An error occurred. Please try again later."


@require_POST
def newsletter_signup(request):
    email = request.POST.get("email", "").strip()
    if not email:
        return JsonResponse({"success": False, "message": "Email is required."})

    try:
        response = requests.post(
            "https://api.buttondown.com/v1/subscribers",
            headers={
                "Authorization": f"Token {settings.BUTTONDOWN_API_TOKEN}",
                # Field names depend on the version. Buttondown rejects unknown fields with a 422.
                "X-API-Version": "2026-11-10",
            },
            json={
                "email_address": email,
                "referrer_url": request.META.get("HTTP_REFERER", "https://isitketo.org"),
                "type": "unactivated",
            },
            timeout=10,
        )
    except requests.RequestException as e:
        logger.error("Could not reach Buttondown", error_type=type(e).__name__)
        return JsonResponse({"success": False, "message": SIGNUP_FAILED})

    if response.ok:
        return JsonResponse({"success": True, "message": SIGNUP_ACCEPTED})

    code, fields = _buttondown_error(response)
    if code in ("email_already_exists", "subscriber_already_exists"):
        return JsonResponse({"success": True, "message": SIGNUP_ACCEPTED})
    if code == "email_invalid" or fields == ["email_address"]:
        return JsonResponse({"success": False, "message": SIGNUP_REJECTED})

    # Log which fields failed, never the address itself.
    logger.error("Buttondown rejected a signup", status_code=response.status_code, code=code, fields=fields)
    return JsonResponse({"success": False, "message": SIGNUP_FAILED})


def _buttondown_error(response):
    """Return the error code and the names of the rejected fields."""
    try:
        body = response.json()
    except ValueError:
        return "", []
    if not isinstance(body, dict):
        return "", []
    detail = body.get("detail")
    errors = [error for error in detail if isinstance(error, dict)] if isinstance(detail, list) else []
    return body.get("code") or "", [str(error["loc"][-1]) for error in errors if error.get("loc")]


class BlogView(ListView):
    model = BlogPost
    queryset = BlogPost.objects.one_per_slug()
    template_name = "blog/blog_posts.html"
    context_object_name = "blog_posts"
    ordering = "-created_at"


class BlogPostView(DetailView):
    model = BlogPost
    queryset = BlogPost.objects.one_per_slug()
    template_name = "blog/blog_post.html"
    context_object_name = "blog_post"
