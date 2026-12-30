import re
from importlib import import_module

import pytest
from django.apps import apps
from django.urls import reverse

from core.models import Product
from core.templatetags.markdown_extras import markdown

migration = import_module("core.migrations.0019_mushroom_table_portions_and_jam")
CORRECTIONS = migration.CORRECTIONS
BODIES = {slug: new["full_description"] for slug, new in {**CORRECTIONS, **migration.PAGES}.items()}
MUSHROOMS = [slug for slug in CORRECTIONS if slug.endswith("-mushrooms")]

# USDA: total carbs, fiber, protein and fat per 100 g.
USDA = {
    167706: (37.6, 1.5, 0, 0.1),
    168422: (6.86, 3.8, 1.49, 0.53),
    168423: (5.1, 2.8, 3.12, 0.57),
    168435: (7.68, 3.6, 3.45, 0.35),
    168436: (75.37, 11.5, 9.58, 0.99),
    168437: (14.39, 2.1, 1.56, 0.22),
    168460: (6.53, 0.8, 8.47, 4.45),
    168580: (6.09, 2.3, 3.31, 0.41),
    169096: (3.84, 3.3, 1.03, 15.32),
    169135: (23.64, 5.4, 6.81, 0.32),
    169137: (4.19, 0.8, 2.03, 0.09),
    169138: (10.59, 1.9, 4.3, 0.21),
    169242: (6.79, 2.5, 2.24, 0.49),
    169243: (4.44, 2.2, 3.28, 0.58),
    169251: (3.26, 1.0, 3.09, 0.34),
    169252: (5.29, 2.2, 2.17, 0.47),
    169253: (4.04, 1.8, 3.58, 0.33),
    169254: (5.09, 2.4, 1.87, 0.29),
    169255: (3.87, 1.3, 2.11, 0.35),
    169382: (7.81, 2.7, 2.66, 0.29),
    169403: (6.97, 2.7, 1.94, 0.19),
    169641: (68.86, 1.1, 0.37, 0.07),
    169642: (69.95, 1.0, 0.15, 0.02),
    169954: (19.32, 5.3, 6.07, 0.34),
    169956: (19.45, 4.8, 6.65, 0.3),
    169957: (5.94, 1.8, 3.04, 0.18),
    170280: (52.93, 0.9, 0, 0),
    171869: (8.8, 0, 0, 0),
    172422: (23.31, 7.7, 8.04, 0.38),
    173021: (19.18, 2.9, 0.75, 0.3),
    174253: (20.88, 7.0, 7.8, 0.38),
    174254: (14.91, 4.8, 4.93, 0.17),
    174257: (19.15, 7.6, 7.02, 0.38),
    174665: (63.87, 9.8, 3.3, 0.93),
    2771879: (29.4, 0, 0, 0),
}


def net(record, grams):
    carbs, fiber, _, _ = USDA[record]
    return (carbs - fiber) * grams / 100


@pytest.mark.django_db
@pytest.mark.parametrize("slug", CORRECTIONS)
def test_pages_apply_and_reverse(slug):
    new = CORRECTIONS[slug]
    expect = dict(new["expect"])
    updated_at = expect.pop("updated_at")
    product = Product.objects.create(slug=slug, full_description="Old text", data={"food_id": "1"}, **expect)
    Product.objects.filter(pk=product.pk).update(updated_at=updated_at)  # save() would set the current time.

    migration.correct_pages(apps, None)
    product.refresh_from_db()
    assert product.full_description == new["full_description"]
    assert product.short_description == new["short_description"]
    assert product.rating == expect["rating"]
    assert len(product.short_description) <= 160  # Longer answers are cut off in the meta description.
    assert Product.objects.filter(slug="jam").exists()

    migration.restore_pages(apps, None)
    product.refresh_from_db()
    assert product.full_description == "Old text"
    assert product.data == {"food_id": "1"}
    assert not Product.objects.filter(slug="jam").exists()


@pytest.mark.django_db
def test_an_existing_jam_page_is_kept():
    Product.objects.create(slug="jam", name="Jam", short_description="Mine.")
    migration.correct_pages(apps, None)
    migration.restore_pages(apps, None)
    assert Product.objects.get(slug="jam").short_description == "Mine."


@pytest.mark.django_db
def test_sentence_applies_and_reverses():
    slug, [(before, after)] = next(iter(migration.SENTENCES.items()))
    product = Product.objects.create(slug=slug, short_description="Yes.", full_description=f"A. {before} B.")
    migration.correct_pages(apps, None)
    product.refresh_from_db()
    assert product.full_description == f"A. {after} B."
    migration.restore_pages(apps, None)
    product.refresh_from_db()
    assert (product.full_description, product.data) == (f"A. {before} B.", {})


def test_mushroom_table_matches_usda():
    rows = re.findall(
        r"^\| \[.*food-details/(\d+).*\| [^|]*?([\d.]+) g \| ([\d.]+) g \| ([\d.]+) g \| ([\d.]+) g \|$",
        migration.MUSHROOMS,
        re.M,
    )
    assert len(rows) == 8
    for record, grams, carbs, protein, fat in rows:
        grams = float(grams)
        assert float(carbs) == pytest.approx(net(int(record), grams), abs=0.051), record
        assert float(protein) == pytest.approx(USDA[int(record)][2] * grams / 100, abs=0.051), record
        assert float(fat) == pytest.approx(USDA[int(record)][3] * grams / 100, abs=0.051), record
    assert len(MUSHROOMS) == 8 and all(migration.MUSHROOMS in BODIES[slug] for slug in MUSHROOMS)


@pytest.mark.parametrize(
    "slug, rows",
    [
        ("white-mushrooms", 3),
        ("shiitake-mushrooms", 4),
        ("mung-bean-sprouts", 3),
        ("lima-beans", 6),
        ("figs", 5),
        ("jam", 5),
    ],
)
def test_tables_match_usda(slug, rows):
    record, checked = None, 0
    for food, amount, carbs in re.findall(r"^\| ([^|]+) \| ([^|]+) \| ([\d.]+) g \|$", BODIES[slug], re.M):
        link = re.search(r"food-details/(\d+)", food)
        if food.startswith("[") and not link:
            continue  # A figure from a label.
        record = int(link[1]) if link else record
        grams = float(re.search(r"([\d.]+) g$", amount)[1])
        assert float(carbs) == pytest.approx(net(record, grams), abs=0.051), food
        checked += 1
    assert checked == rows


def test_figures_in_the_text():
    assert "| 100 g | 5.1 g |" in BODIES["enoki-mushrooms"] and round(net(169382, 100), 1) == 5.1
    assert round(net(169251, 100), 1) == 2.3 and round(net(169243, 121), 1) == 2.7
    assert round(net(168460, 94), 1) == 5.4 and round(8.47 * 0.94) == 8 and round(2.03 * 1.24, 1) == 2.5
    assert round(net(174257, 202), 1) == 23.3
    assert round(net(173021, 100), 1) == 16.3 and round(net(174665, 100)) == 54
    assert round((11.94 - 6.5) * 0.31, 1) == 1.7
    # Jameson: carbs per 100 ml on the labels, for a 44 ml shot and a 355 ml can.
    assert round(4 * 0.44, 1) == 1.8 and round(7 * 3.55) == 25 and round(8 * 3.55) == 28 and round(66 / 30 * 44) == 97
    # Bombay: 94 proof has 275 calories per 100 g. Citron Pressé has 63 g of sugar per liter.
    assert round(275 * 0.42) == 116 and round(net(171869, 366)) == 32 and round(63 * 0.044, 1) == 2.8
    # Dirty martini: 22.1 g of sugar per liter of vermouth, 231 calories per 100 g of vodka.
    assert round(22.1 * 0.015, 1) == 0.3 and net(169096, 8.1) < 0.1
    assert round(231 * 0.556) == 128 and round(231 * 0.278) == 64


@pytest.mark.parametrize("slug", BODIES)
def test_pages_render(slug):
    html = markdown(BODIES[slug])
    assert html.count("<table>") == len(re.findall(r"^\|[-|]+\|$", BODIES[slug], re.M))
    assert "{" not in html
    assert not re.search(r"\*(Correction|Update)", html)


@pytest.mark.django_db
@pytest.mark.parametrize(
    "query, slug",
    [
        ("four fruits", "jam"),
        ("Four fruits preserves", "jam"),
        ("jelly", "jam"),
        ("jam", "jam"),
        ("butter beans", "lima-beans"),
        ("red bull total zero", "red-bull-total-zero"),
        ("red bull zero", "red-bull-total-zero"),
    ],
)
def test_search_finds_the_pages_first(client, query, slug):
    for name, page in [
        ("Jam", "jam"),
        ("Lima Beans", "lima-beans"),
        ("Red Bull Zero", "red-bull-total-zero"),
        ("Red Bull", "red-bull"),
        ("Low Sugar Concord Grape Jelly by Smucker's", "grape-jelly"),
    ]:
        Product.objects.create(name=name, slug=page, short_description="Answer.")
    foods = client.get(reverse("search_products"), {"query": query}).json()
    assert foods[0]["slug"] == slug
