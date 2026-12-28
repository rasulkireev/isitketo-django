import pytest
from django.template.loader import render_to_string
from django.test import RequestFactory
from django.urls import reverse

from core import views
from core.categories import public_category
from core.models import BlogPost, Product
from isitketo.sitemaps import ProductCategoriesSitemap


def add_foods(category, count, prefix):
    for number in range(count):
        Product.objects.create(
            name=f"{prefix} {number}", slug=f"{prefix}-{number}", category=category, short_description="Text."
        )


@pytest.fixture
def foods(db):
    add_foods("fruits", 6, "old")
    add_foods("Fruits", 5, "new")
    add_foods("Canned Foods", 2, "can")


def context(view, path, **kwargs):
    return view.as_view()(RequestFactory().get(path), **kwargs).context_data


def test_category_page_lists_both_spellings(foods):
    first = context(views.ProductCategoryListView, "/category/fruits/", category="fruits")
    second = context(views.ProductCategoryListView, "/category/fruits/?page=2", category="fruits")
    slugs = [food.slug for food in [*first["products"], *second["products"]]]
    assert first["paginator"].count == 11
    assert len(set(slugs)) == 11
    assert first["category"] == "fruits"


@pytest.mark.parametrize(
    "path, target",
    [
        ("/category/Fruits/", "/category/fruits/"),
        ("/category/Fruits/?page=2", "/category/fruits/?page=2"),
        ("/category/canned%20foods/", "/category/Canned%20Foods/"),
    ],
)
def test_other_spellings_redirect_to_one_address(client, foods, path, target):
    response = client.get(path)
    assert (response.status_code, response["Location"]) == (301, target)


@pytest.mark.parametrize(
    "spellings, address",
    [
        (("fruits", "Fruits", "FRUITS"), "fruits"),
        (("Canned Foods", "canned foods"), "Canned Foods"),
        (("sweeteners", "Sweeteners"), "sweeteners"),
    ],
)
def test_every_spelling_has_the_same_address(spellings, address):
    assert {public_category(spelling) for spelling in spellings} == {address}


def test_unknown_category_is_not_found(client, foods):
    assert client.get("/category/rocks/").status_code == 404


def test_categories_page_groups_spellings_in_one_query(foods, django_assert_num_queries):
    with django_assert_num_queries(1):
        groups = context(views.ProductCategories, "/categories/")["categories"]
        result = [(group["category"], [food.name for food in group["products"]]) for group in groups]
        for group in groups:  # The card reads these fields. None of them may start another query.
            for food in group["products"]:
                render_to_string("components/product_card.html", {"product": food})
    assert result == [("Canned Foods", ["can 0", "can 1"]), ("fruits", ["old 0", "old 1", "old 2", "old 3"])]


def test_sitemap_lists_each_category_once(foods):
    assert ProductCategoriesSitemap().items() == ["Canned Foods", "fruits"]


def test_breadcrumb_links_to_the_public_address(foods):
    html = render_to_string("components/breadcrumbs.html", {"object": Product.objects.get(slug="new-0")})
    assert 'href="/category/fruits/"' in html


@pytest.mark.parametrize(
    "path, target",
    [
        ("/categories", "/categories/"),
        ("/blog", "/blog/"),
        ("/products?page=2", "/products/?page=2"),
        ("/uses", "/uses/"),
        ("/old-1/", "/old-1"),
        ("/old-1/?ref=a", "/old-1?ref=a"),
        ("/blog/post/", "/blog/post"),
    ],
)
def test_a_wrong_final_slash_redirects(client, foods, path, target):
    BlogPost.objects.create(title="Post", slug="post", tags="", content="Text")
    response = client.get(path)
    assert (response.status_code, response["Location"]) == (301, target)


@pytest.mark.parametrize("path", ["/no-such-food", "/no-such-food/", "/blog/no-such-post/"])
def test_unknown_addresses_stay_not_found(client, foods, path):
    assert client.get(path).status_code == 404


def test_the_slash_route_does_not_hide_other_pages(client, db):
    assert client.get("/admin/").status_code == 302
    assert client.post("/newsletter-signup/", {"email": ""}).json()["success"] is False
    assert reverse("privacy") == "/privacy-policy/"
