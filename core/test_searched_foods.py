import json
import re
from importlib import import_module

import pytest
from django.apps import apps
from django.urls import reverse

from core.models import Product
from core.search import OTHER_NAMES
from core.templatetags.markdown_extras import markdown
from core.test_fruit_post import render_block
from core.views import illustrated_keto_foods

migration = import_module("core.migrations.0016_add_foods_readers_searched_for")
PAGES = migration.PAGES
EGGPLANT = migration.CORRECTIONS["eggplant"]

# USDA: total carbs and fiber per 100 g.
USDA = {168411: (8.91, 5.2), 169228: (5.88, 3.0), 169229: (8.73, 2.5)}


def net(record, grams):
    carbs, fiber = USDA[record]
    return (carbs - fiber) * grams / 100


@pytest.fixture
def pages(db):
    migration.add_pages(apps, None)


def test_pages_are_added_once_and_removed(pages):
    assert set(Product.objects.values_list("slug", flat=True)) == set(PAGES)
    Product.objects.filter(slug="aperol").update(full_description="Edited since.")
    migration.add_pages(apps, None)
    assert Product.objects.count() == len(PAGES)

    migration.remove_pages(apps, None)
    assert list(Product.objects.values_list("slug", flat=True)) == ["aperol"]


def test_eggplant_is_corrected_and_restored(db):
    old = {"rating": 4, "short_description": EGGPLANT["expect"]["short_description"], "full_description": "Old text"}
    product = Product.objects.create(slug="eggplant", name="Eggplant", **old)
    Product.objects.filter(pk=product.pk).update(updated_at=EGGPLANT["expect"]["updated_at"])
    migration.add_pages(apps, None)
    product.refresh_from_db()
    assert product.short_description == EGGPLANT["short_description"]
    assert product.full_description == migration.EGGPLANT
    migration.remove_pages(apps, None)
    product.refresh_from_db()
    assert {field: getattr(product, field) for field in old} == old


@pytest.mark.parametrize("fields", [*PAGES.values(), EGGPLANT])
def test_text_renders_and_fits_the_search_snippet(fields):
    assert len(fields["short_description"]) <= 160
    html = markdown(fields["full_description"])
    assert html.count("<table>") == len(re.findall(r"^\|[-|]+\|$", fields["full_description"], re.M))
    assert "{" not in html
    assert not re.search(r"\*(Correction|Update)", html)


@pytest.mark.parametrize("text, rows", [(migration.EDAMAME, 2), (migration.EGGPLANT, 3)])
def test_tables_match_usda(text, rows):
    record, checked = None, 0
    for food, amount, carbs in re.findall(r"^\| (.+?) \| (.+?) \| ([\d.]+) g \|$", text, re.M):
        link = re.search(r"food-details/(\d+)", food)
        record = int(link[1]) if link else record
        grams = float(re.search(r"([\d.]+) g$", amount)[1])
        assert float(carbs) == pytest.approx(net(record, grams), abs=0.051), food
        checked += 1
    assert checked == rows


def test_figures_worked_out_from_labels():
    # (carbs - fiber) per 100 g, for the portions on the pages.
    labels = {
        "| 1 g |": (30.0, 26.7, 30),
        "| 3 g |": (36.7, 26.7, 30),
        "| 6 g |": (23.3, 3.3, 30),
        "has 7 g of net": (35.7, 23.2, 56),
        "has 9 g.": (37.5, 21.4, 56),
    }
    for text, (carbs, fiber, grams) in labels.items():
        assert text in migration.EDAMAME
        assert int(re.search(r"\d", text)[0]) == round((carbs - fiber) * grams / 100)
    assert round((49.42 - 2.7) * 0.25, 1) == 11.7 and "11.7 g" in migration.TOAST
    assert 30 * 0.08 == pytest.approx(2.4) and round(11.1 * 0.05, 1) == 0.6
    assert 250 * 0.03 == 7.5 and 250 * 0.06 == 15
    assert round(15 + 3.5 * 90 / 148) == 17
    assert round(23 / 4, 1) == 5.8 and 17 / 2 == 8.5


def render_page(rf, product):
    return "".join(
        render_block(rf, "products/product_details.html", block, object=product)
        for block in ("meta", "content", "schema")
    )


def schema(html):
    return json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)[1])


def test_page_without_an_image(rf, pages):
    html = render_page(rf, Product.objects.get(slug="marmite"))
    assert "No image available" not in html
    assert 'property="og:image"' not in html and 'name="twitter:image"' not in html
    assert 'name="twitter:card" content="summary"' in html
    assert "image" not in schema(html)
    assert schema(html)["headline"] == "Is Marmite Keto Friendly?"
    assert "Are Biscoff Cookies Keto Friendly?" in render_page(rf, Product.objects.get(slug="biscoff-cookies"))


@pytest.mark.parametrize("field", ["image", "ai_generated_image"])
def test_an_image_is_shared(rf, db, field):
    product = Product.objects.create(
        slug="beer", name="Beer", rating=1, short_description="No.", **{field: "a/beer.webp"}
    )
    html = render_page(rf, product)
    assert re.search(r'property="og:image" content="[^"]*a/beer\.webp"', html)
    assert re.search(r'name="twitter:image" content="[^"]*a/beer\.webp"', html)
    assert schema(html)["image"].endswith("a/beer.webp")


def test_only_foods_with_a_picture_are_recommended(pages):
    for number in range(5):
        field = "compressed_image" if number % 2 else "compressed_ai_generated_image"
        Product.objects.create(slug=f"food-{number}", name="Food", rating=5, **{field: f"{number}.jpg"})
    foods = illustrated_keto_foods(Product.objects.exclude(slug="food-4"))
    assert {food["slug"] for food in foods} == {"food-0", "food-1", "food-2", "food-3"}
    assert all(food["image_url"].endswith(".jpg") for food in foods)


def search(client, query):
    return client.get(reverse("search_products"), {"query": query}).json()


@pytest.mark.parametrize(
    "query, slug, match",
    [
        ("brinjal", "eggplant", "exact"),
        ("Brinja", "eggplant", "name"),
        ("is aubergine keto?", "eggplant", "exact"),
        ("aubergines", "eggplant", "exact"),
        ("speculoos", "biscoff-cookies", "exact"),
        ("biscoff", "biscoff-cookies", "name"),
        ("edam", "edamame", "name"),
        ("edamame", "edamame", "exact"),
        ("aperol", "aperol", "exact"),
        ("marmite", "marmite", "exact"),
        ("vegemi", "vegemite", "name"),
        ("edamame beans", "edamame", "exact"),
        ("lotus biscoff cookies", "biscoff-cookies", "exact"),
        ("yeast extract", "marmite", "exact"),
        ("aubergnie", "eggplant", "spelling"),
    ],
)
def test_searches_that_found_nothing(client, pages, query, slug, match):
    Product.objects.create(slug="eggplant", name="Eggplant", rating=4, short_description="Text.")
    food = search(client, query)[0]
    assert (food["slug"], food["match"]) == (slug, match)


def test_a_food_is_listed_once(client, db):
    Product.objects.create(slug="fava-beans", name="Fava beans", rating=1, short_description="Text.")
    assert search(client, "beans") == [{"slug": "fava-beans", "name": "Fava beans", "match": "name"}]


def test_half_typed_other_names_do_not_hide_foods(client, db):
    for slug, name in [("dragon-fruit", "Dragon Fruit"), ("star-fruit", "Star fruit"), ("carrots", "Carrots")]:
        Product.objects.create(slug=slug, name=name, rating=2, short_description="Text.")
    Product.objects.create(slug="bread", name="Bread", rating=1, short_description="Not keto, and neither is pita.")
    assert [food["slug"] for food in search(client, "pita")] == ["bread"]
    assert [food["slug"] for food in search(client, "car")] == ["carrots"]
    assert [food["slug"] for food in search(client, "pitay")] == ["dragon-fruit"]


def test_other_names_need_a_page(client, db):
    assert search(client, "brinjal") == []


def test_other_names_are_lowercase():
    assert all(name == name.lower() for name in OTHER_NAMES)
