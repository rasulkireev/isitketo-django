import re
from importlib import import_module
from unittest.mock import patch

import pytest
from django.apps import apps
from django.core.management import call_command

from core.models import Product
from core.templatetags.markdown_extras import markdown

migration = import_module("core.migrations.0014_add_portions_to_six_pages")
BODIES = {slug: new["full_description"] for slug, new in migration.CORRECTIONS.items()}

# USDA SR Legacy: total carbs and fiber per 100 g.
USDA = {
    167754: (9.62, 1.0),
    167755: (11.94, 6.5),
    167762: (7.68, 2.0),
    168409: (3.63, 0.5),
    168568: (8.24, 2.9),
    169097: (11.75, 2.4),
    169141: (7.88, 3.2),
    169276: (3.4, 1.6),
    169988: (2.97, 1.6),
    170378: (10.1, 3.6),
    170393: (9.58, 2.8),
    170394: (8.22, 3.0),
    170440: (20.01, 1.8),
    170491: (9.28, 0.8),
    172421: (20.13, 7.9),
    173033: (8.08, 1.1),
    173735: (23.71, 8.7),
    173746: (26.05, 10.5),
    173753: (19.65, 5.4),
    173754: (12.41, 3.7),
    173757: (27.42, 7.6),
    173759: (20.76, 6.5),
    174253: (20.88, 7.0),
    174271: (8.36, 6.0),
    175191: (21.09, 7.0),
    175194: (22.8, 7.4),
    175200: (26.22, 9.0),
    175205: (58.29, 25.0),
}


def net(record, grams):
    carbs, fiber = USDA[record]
    return (carbs - fiber) * grams / 100


@pytest.mark.django_db
@pytest.mark.parametrize("slug", migration.CORRECTIONS)
def test_pages_apply_and_reverse(slug):
    new = migration.CORRECTIONS[slug]
    expect = {"short_description": "Old answer.", "name": "Old name", **new["expect"]}
    updated_at = expect.pop("updated_at")
    product = Product.objects.create(slug=slug, full_description="Old text", data={"food_id": "1"}, **expect)
    Product.objects.filter(pk=product.pk).update(updated_at=updated_at)  # save() would set the current time.

    migration.correct_answers(apps, None)
    product.refresh_from_db()
    assert (product.short_description, product.full_description) == (new["short_description"], new["full_description"])
    assert product.rating == new.get("rating", expect["rating"])
    assert len(product.short_description) <= 160  # Longer answers are cut off in the meta description.

    migration.restore_answers(apps, None)
    product.refresh_from_db()
    assert product.full_description == "Old text"
    assert {field: getattr(product, field) for field in expect} == expect
    assert product.data == {"food_id": "1"}


@pytest.mark.django_db
@pytest.mark.parametrize("slug", migration.ADDITIONS)
def test_additions_apply_and_reverse(slug):
    old, new, added = migration.ADDITIONS[slug]
    product = Product.objects.create(
        slug=slug, name=slug, short_description=old, full_description="Old text\n", rating=3, data={"food_id": "1"}
    )
    migration.correct_answers(apps, None)
    product.refresh_from_db()
    assert (product.short_description, product.full_description) == (new or old, "Old text" + added)
    assert len(product.short_description) <= 160
    assert "{" not in added

    migration.restore_answers(apps, None)
    product.refresh_from_db()
    assert (product.short_description, product.full_description, product.data) == (old, "Old text\n", {"food_id": "1"})


@pytest.mark.django_db
def test_import_skips_a_corrected_page_with_a_new_name():
    Product.objects.create(
        slug="hellmans-mayonnaise",
        name="Hellmann's Mayonnaise",
        full_description="New text",
        data={migration.BACKUP_KEY: {}},
    )
    with patch("os.listdir", return_value=["hellmans-mayonnaise.md"]):
        call_command("import_foods")
    assert Product.objects.get().full_description == "New text"


@pytest.mark.parametrize(
    "slug, rows", [("pomelos", 9), ("fava-beans", 4), ("beans", 12), ("carrots", 5), ("baby-carrots", 7)]
)
def test_tables_match_usda(slug, rows):
    record, checked = None, 0
    for row in re.findall(r"^\| .*\d g \|$", BODIES[slug], re.M):
        cells = [cell.strip() for cell in row.strip("|").split("|")]
        if cells[-1].startswith("Net carbs"):
            continue  # A header.
        link = re.search(r"food-details/(\d+)", cells[0])
        record = int(link[1]) if link else record
        weight = re.search(r"([\d.]+) g$", cells[1]) if len(cells) == 3 else None
        grams = float(weight[1]) if weight else 100
        assert float(cells[-1].split()[0]) == pytest.approx(net(record, grams), abs=0.051), row
        checked += 1
    assert checked == rows


def test_figures_in_the_text_match_usda():
    assert f"count {net(167754, 100):.1f} g of net carbs per 100 g" in BODIES["pomelos"]
    assert round(net(175205, 28)) == 9
    assert round(net(174271, 86)) == 2
    assert f"have {net(170394, 100):.1f} g of net carbs per 100 g, and raw carrots have {net(170393, 100):.1f} g" in (
        BODIES["carrots"]
    )
    assert f"have {net(170440, 100):.1f} g of net carbs per 100 g" in BODIES["carrots"]
    assert net(170440, 100) > 3 * net(170394, 100)
    assert f"have {net(168568, 100):.1f} g of net carbs per 100 g" in BODIES["baby-carrots"]
    half_cups = [float(value) for value in re.findall(r"(\d+\.\d) g \|$", BODIES["beans"], re.M)]
    assert (round(min(half_cups[2:])), round(max(half_cups))) == (12, 16)


@pytest.mark.parametrize("slug", BODIES)
def test_pages_render(slug):
    html = markdown(BODIES[slug])
    assert html.count("<table>") == len(re.findall(r"^\|[-|]+\|$", BODIES[slug], re.M))
    assert "{" not in html
    assert not re.search(r"\*(Correction|Update)", html)
