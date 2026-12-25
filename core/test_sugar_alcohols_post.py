import re
from importlib import import_module

import pytest
from django.apps import apps
from django.urls import reverse

from core.models import BlogPost, Product
from core.templatetags.markdown_extras import markdown
from core.test_fruit_post import render_block

migration = import_module("core.migrations.0011_add_sugar_alcohols_post")


# The test database runs every migration, so the post is already there. The food pages are not.
@pytest.mark.django_db
def test_post_is_published_once_and_can_be_removed():
    assert BlogPost.objects.filter(slug=migration.SLUG).count() == 1
    migration.publish(apps, None)
    assert BlogPost.objects.filter(slug=migration.SLUG).count() == 1
    migration.unpublish(apps, None)
    assert not BlogPost.objects.filter(slug=migration.SLUG).exists()


@pytest.mark.django_db
def test_removal_keeps_a_post_that_was_edited():
    BlogPost.objects.filter(slug=migration.SLUG).update(content="Edited by a person.")
    migration.unpublish(apps, None)
    assert BlogPost.objects.get(slug=migration.SLUG).content == "Edited by a person."


@pytest.mark.django_db
@pytest.mark.parametrize("slug", migration.CORRECTIONS)
def test_correction_applies_and_reverses(slug):
    new = migration.CORRECTIONS[slug]
    old = {k: v for k, v in new["expect"].items() if k != "updated_at"}
    food = Product.objects.create(slug=slug, name=slug, full_description="Old text", data={}, **old)
    Product.objects.filter(pk=food.pk).update(updated_at=new["expect"]["updated_at"])

    migration.publish(apps, None)
    food.refresh_from_db()
    assert food.full_description == new["full_description"]
    assert food.rating == new.get("rating", old["rating"])
    assert len(food.short_description) <= 160  # Longer answers are cut off in the meta description.
    assert migration.POST_LINK in food.full_description

    migration.unpublish(apps, None)
    food.refresh_from_db()
    assert food.full_description == "Old text"
    assert food.rating == old["rating"]
    assert food.short_description == old["short_description"]
    assert food.data == {}


@pytest.mark.django_db
@pytest.mark.parametrize("slug", migration.SENTENCES)
def test_sentence_edit_keeps_the_other_text_and_reverses(slug):
    old, new = migration.SENTENCES[slug]
    food = Product.objects.create(slug=slug, name=slug, rating=4, full_description=f"Before. {old} After.", data={})

    migration.publish(apps, None)
    food.refresh_from_db()
    assert food.full_description == f"Before. {new} After."

    migration.unpublish(apps, None)
    food.refresh_from_db()
    assert (food.full_description, food.data) == (f"Before. {old} After.", {})


def test_counts_follow_the_stated_rule():
    counts = {}
    for name, _, _, sugar_alcohol, carbs, fiber, grams, _ in migration.LABELS:
        assert fiber + grams <= carbs, name
        everything = migration.subtract_all(carbs, fiber, grams)
        counts[name] = migration.our_count(sugar_alcohol, carbs, fiber, grams)
        assert (counts[name] == everything) is (sugar_alcohol == "erythritol"), name
    assert counts["Jolly Rancher Zero Sugar"] == 7.5
    assert counts["Russell Stover Sugar Free Pecan Delight"] == 10.5


def test_post_renders_its_tables_and_steps():
    assert len(migration.POST["description"]) <= 160
    html = markdown(migration.CONTENT)
    assert html.count("<table>") == 2
    assert html.count("<tr>") == len(migration.SUGAR_ALCOHOLS) + 2 + len(migration.LABELS) + 1
    assert html.count("<ol>") == 1
    assert "{" not in html


@pytest.mark.parametrize("slug", migration.CORRECTIONS)
def test_corrected_pages_render_every_table(slug):
    text = migration.CORRECTIONS[slug]["full_description"]
    assert markdown(text).count("<table>") == len(re.findall(r"^\|[-|]+\|$", text, re.M))


@pytest.mark.parametrize("category, linked", [("sweeteners", True), ("Sweeteners", True), ("Snacks", False)])
def test_only_sweetener_pages_link_to_the_post(rf, category, linked):
    product = Product(name="Food", slug="food", category=category, rating=3)
    html = render_block(rf, "products/product_details.html", "content", object=product)
    assert (reverse("blog_post", args=[migration.SLUG]) in html) is linked
