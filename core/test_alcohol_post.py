import re
from importlib import import_module

import pytest
from django.apps import apps
from django.urls import reverse

from core.models import BlogPost, Product
from core.templatetags.markdown_extras import markdown
from core.test_fruit_post import render_block

migration = import_module("core.migrations.0023_add_alcohol_post")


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
def test_vodka_correction_applies_and_reverses():
    new = migration.CORRECTIONS["vodka"]
    food = Product.objects.create(
        slug="vodka", name="Vodka", rating=3, short_description="Old", full_description="Old text"
    )
    Product.objects.filter(pk=food.pk).update(updated_at=new["expect"]["updated_at"])

    migration.publish(apps, None)
    food.refresh_from_db()
    assert (food.rating, food.full_description) == (4, new["full_description"])
    assert len(food.short_description) <= 160

    migration.unpublish(apps, None)
    food.refresh_from_db()
    assert (food.rating, food.short_description, food.full_description, food.data) == (3, "Old", "Old text", {})


@pytest.mark.django_db
@pytest.mark.parametrize("slug", migration.UPDATED_AT)
def test_text_edit_keeps_the_other_text_runs_once_and_reverses(slug):
    pairs = migration.SENTENCES.get(slug, [])
    body = "Before. " + " ".join(old for old, _ in pairs) + " After.\n"
    edited = "Before. " + " ".join(new for _, new in pairs) + " After."
    food = Product.objects.create(
        slug=slug, name=slug, rating=2, short_description="Old", full_description=body, data={}
    )
    Product.objects.filter(pk=food.pk).update(updated_at=migration.UPDATED_AT[slug])

    migration.publish(apps, None)
    migration.publish(apps, None)
    food.refresh_from_db()
    assert food.full_description.startswith(edited)
    assert food.full_description.count(migration.POST_LINK) == 1
    assert food.short_description == migration.SHORT_ANSWERS.get(slug, "Old")
    assert len(food.short_description) <= 160

    migration.unpublish(apps, None)
    food.refresh_from_db()
    assert (food.short_description, food.full_description, food.data) == ("Old", body, {})


@pytest.mark.django_db
def test_page_without_the_old_sentence_is_left_alone():
    food = Product.objects.create(slug="white-table-wine", name="Wine", rating=2, full_description="New text", data={})
    migration.publish(apps, None)
    food.refresh_from_db()
    assert (food.full_description, food.data) == ("New text", {})


def test_every_edited_page_has_its_live_date():
    assert set(migration.UPDATED_AT) == {*migration.SHORT_ANSWERS, *migration.SENTENCES}


@pytest.mark.django_db
def test_page_that_changed_later_is_left_alone():
    food = Product.objects.create(
        slug="light-beer", name="Light Beer", rating=2, full_description="Newer text", data={}
    )
    migration.publish(apps, None)
    food.refresh_from_db()
    assert (food.short_description, food.full_description) == ("", "Newer text")


def test_drinks_are_sorted_and_figures_in_the_text_match_the_table():
    carbs = [migration.grams(weight, per_100_g) for _, _, weight, per_100_g, _, _ in migration.DRINKS]
    assert carbs == sorted(carbs)
    by_id = {drink[5]: drink for drink in migration.DRINKS}
    _, _, weight, per_100_g, alcohol, _ = by_id[173190]
    per_fl_oz = weight / 5
    assert round(migration.grams(per_fl_oz * 8, per_100_g), 1) == 6.1
    assert round(migration.grams(per_fl_oz * 8, alcohol) / migration.GRAMS_PER_US_DRINK, 1) == 1.8
    assert round(migration.grams(per_fl_oz * 750 / 29.5735, per_100_g)) == 19
    assert 5 < migration.grams(per_fl_oz * 750 / 29.5735, alcohol) / migration.GRAMS_PER_US_DRINK < 6
    light, regular = (migration.grams(by_id[i][2], by_id[i][4]) for i in (168749, 168746))
    assert 0.77 < light / regular < 0.83


def test_post_renders_its_tables():
    assert len(migration.POST["description"]) <= 160
    html = markdown(migration.CONTENT)
    assert html.count("<table>") == 2
    assert html.count("<tr>") == len(migration.DRINKS) + len(migration.MIXERS) + 2
    assert "{" not in html
    vodka = migration.CORRECTIONS["vodka"]["full_description"]
    assert markdown(vodka).count("<table>") == len(re.findall(r"^\|[-|]+\|$", vodka, re.M))


@pytest.mark.parametrize("category, linked", [("Alcoholic Beverages", True), ("beverages", False), ("Snacks", False)])
def test_only_alcohol_pages_link_to_the_post(rf, category, linked):
    product = Product(name="Food", slug="food", category=category, rating=3)
    html = render_block(rf, "products/product_details.html", "content", object=product)
    assert (reverse("blog_post", args=[migration.SLUG]) in html) is linked
