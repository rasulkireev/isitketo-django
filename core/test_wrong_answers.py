from importlib import import_module
from types import SimpleNamespace

import pytest
from django.apps import apps

from core.api.schemas import BlogPostIn
from core.api.views import submit_blog_post
from core.models import BlogPost, Product
from core.views import BlogPostView, BlogView

migration = import_module("core.migrations.0006_correct_wrong_keto_answers")


def make_product(slug, **overrides):
    values = {**migration.CORRECTIONS[slug]["expect"], "full_description": "Old text", **overrides}
    return Product.objects.create(name=slug, slug=slug, data={"food_id": "1"}, **values)


@pytest.mark.django_db
@pytest.mark.parametrize("slug", migration.CORRECTIONS)
def test_correction_applies_and_reverses(slug):
    product = make_product(slug)
    before = product.updated_at

    migration.correct_answers(apps, None)
    product.refresh_from_db()
    new = migration.CORRECTIONS[slug]
    assert product.short_description == new["short_description"]
    assert product.full_description == new["full_description"]
    assert product.rating == new["rating"]
    assert product.data["food_id"] == "1"
    assert product.updated_at > before
    assert len(product.short_description) <= 160  # Longer answers are cut off in the meta description.

    migration.restore_answers(apps, None)
    product.refresh_from_db()
    assert product.short_description == new["expect"]["short_description"]
    assert product.full_description == "Old text"
    assert product.data == {"food_id": "1"}


@pytest.mark.django_db
def test_correction_never_overwrites_a_later_edit():
    product = make_product("tamarind", short_description="Edited by a person.")
    migration.correct_answers(apps, None)
    product.refresh_from_db()
    assert product.short_description == "Edited by a person."
    assert product.full_description == "Old text"


@pytest.mark.django_db
def test_reversing_never_overwrites_a_later_edit():
    product = make_product("tamarind")
    migration.correct_answers(apps, None)
    product.refresh_from_db()
    product.full_description = "Edited by a person."
    product.save()
    migration.restore_answers(apps, None)
    product.refresh_from_db()
    assert product.full_description == "Edited by a person."
    assert product.rating == 2


@pytest.mark.parametrize(
    "slug, carbs, fiber, rows",
    [
        ("tamarind", 62.5, 5.1, {2: "1.1 g", 10: "5.7 g", 100: "57.4 g"}),
        ("dragon-fruit", 16.24, 1.8, {25: "3.6 g", 100: "14.4 g", 200: "28.9 g"}),
        ("dragon-fruit", 82.1, 1.8, {28: "22.5 g"}),
    ],
)
def test_net_carb_tables_match_the_source(slug, carbs, fiber, rows):
    lines = migration.CORRECTIONS[slug]["full_description"].splitlines()
    for grams, shown in rows.items():
        assert f"{(carbs - fiber) * grams / 100:.1f} g" == shown
        assert any(f"{grams} g" in line and line.endswith(f"| {shown} |") for line in lines)


@pytest.mark.django_db
def test_duplicate_blog_slug_shows_the_newest_post_once(client, rf):
    BlogPost.objects.all().delete()  # Migrations publish posts too.
    BlogPost.objects.create(title="Older post", slug="same", tags="", content="Old body")
    BlogPost.objects.create(title="Newer post", slug="same", tags="", content="New body")
    BlogPost.objects.create(title="Other post", slug="other", tags="", content="Other body")

    # Views are called directly because CI does not build the frontend assets the templates need.
    post = BlogPostView.as_view()(rf.get("/blog/same"), slug="same")
    assert post.status_code == 200
    assert post.context_data["blog_post"].title == "Newer post"

    listing = BlogView.as_view()(rf.get("/blog/"))
    assert [item.title for item in listing.context_data["blog_posts"]] == ["Other post", "Newer post"]
    assert client.get("/sitemap.xml").content.decode().count("/blog/same<") == 1


@pytest.mark.django_db
def test_blog_api_rejects_a_slug_already_in_use(rf):
    BlogPost.objects.create(title="First", slug="same", tags="", content="Body")
    request = rf.post("/api/blog-posts/submit")
    request.auth = SimpleNamespace(is_superuser=True, username="admin")
    data = BlogPostIn(title="Second", description="", slug="same", tags="", content="Body")
    assert submit_blog_post(request, data).status == "error"
    assert BlogPost.objects.filter(slug="same").count() == 1
