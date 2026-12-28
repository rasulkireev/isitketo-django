import re
from importlib import import_module

import pytest
from django.apps import apps

from core.models import Product
from core.templatetags.markdown_extras import markdown

migration = import_module("core.migrations.0015_add_portions_to_fruit_popcorn_and_beer")
BODIES = {slug: new["full_description"] for slug, new in migration.CORRECTIONS.items() if "full_description" in new}

# USDA SR Legacy: total carbs and fiber per 100 g.
USDA = {
    167552: (79.1, 5.2),
    167755: (11.94, 6.5),
    167762: (7.68, 2.0),
    167959: (77.78, 14.5),
    167960: (51.6, 9.9),
    167961: (0.0, 0.0),
    168117: (12.2, 0.1),
    168153: (14.66, 3.0),
    168184: (9.41, 1.2),
    168195: (12.02, 1.7),
    168211: (15.79, 1.4),
    168746: (3.55, 0.0),
    168749: (1.64, 0.0),
    169105: (13.34, 1.8),
    169924: (16.19, 0.7),
    169941: (18.59, 3.6),
    169942: (73.43, 14.5),
    170182: (13.86, 9.6),
    170247: (57.2, 10.0),
    171722: (11.97, 3.6),
    171723: (82.8, 5.3),
    173141: (57.26, 10.0),
    173946: (9.61, 5.3),
    173961: (40.4, 1.1),
}


def net(record, grams):
    carbs, fiber = USDA[record]
    return (carbs - fiber) * grams / 100


@pytest.mark.django_db
@pytest.mark.parametrize("slug", migration.CORRECTIONS)
def test_pages_apply_and_reverse(slug):
    new = migration.CORRECTIONS[slug]
    expect = {"short_description": "Old answer.", **new["expect"]}
    updated_at = expect.pop("updated_at")
    product = Product.objects.create(slug=slug, full_description="Old text", data={"food_id": "1"}, **expect)
    Product.objects.filter(pk=product.pk).update(updated_at=updated_at)  # save() would set the current time.

    migration.correct_answers(apps, None)
    product.refresh_from_db()
    assert product.short_description == new["short_description"]
    assert product.full_description == new.get("full_description", "Old text")
    assert product.rating == expect["rating"]
    assert len(product.short_description) <= 160  # Longer answers are cut off in the meta description.

    migration.restore_answers(apps, None)
    product.refresh_from_db()
    assert product.full_description == "Old text"
    assert {field: getattr(product, field) for field in expect} == expect
    assert product.data == {"food_id": "1"}


@pytest.mark.django_db
@pytest.mark.parametrize("slug", migration.SHORT_ANSWERS)
def test_short_answers_apply_and_reverse(slug):
    updated_at, short = migration.SHORT_ANSWERS[slug]
    product = Product.objects.create(slug=slug, short_description="Old.", full_description="Old text\n", rating=2)
    Product.objects.filter(pk=product.pk).update(updated_at=migration.at(updated_at))

    migration.correct_answers(apps, None)
    product.refresh_from_db()
    assert (product.short_description, product.full_description) == (short, "Old text" + migration.SHORT_ANSWER_NOTE)
    assert len(short) <= 160

    migration.restore_answers(apps, None)
    product.refresh_from_db()
    assert (product.short_description, product.full_description, product.data) == ("Old.", "Old text\n", {})


@pytest.mark.django_db
def test_a_page_edited_since_is_left_alone():
    Product.objects.create(slug="american-cheese", short_description="Newer.", full_description="Newer text", rating=4)
    migration.correct_answers(apps, None)
    assert Product.objects.get().short_description == "Newer."


@pytest.mark.parametrize(
    "slug, rows", [("persimmons", 7), ("kiwis", 7), ("mandarins", 8), ("cranberries", 5), ("popcorn", 7)]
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


def test_figures_in_the_text():
    assert round(net(169941, 100)) == 15
    assert 0.25 * 33.5 == pytest.approx(8.4, abs=0.05)  # American persimmon, total carbs.
    assert f"count {net(168153, 100):.1f} g per 100 g of green kiwi and {net(168211, 100):.1f} g" in BODIES["kiwis"]
    assert round(0.69 * 92.7) == 64 and round(0.69 * 92.7 / 90 * 100) == 71  # Vitamin C, daily value 90 mg.
    assert f"has {net(168195, 74):.1f} g of net carbs" in BODIES["mandarins"]
    bag = net(171722, 340)
    assert f"{bag:.1f} g of net carbs" in BODIES["cranberries"] and f"{bag / 8:.1f} g from the" in BODIES["cranberries"]
    assert f"[{net(170182, 28.35):.1f} g]" in BODIES["popcorn"]
    assert f"| {USDA[168749][0] * 3.54:.1f} g |" in migration.BEERS
    assert f"| {USDA[168746][0] * 3.56:.1f} g |" in migration.BEERS
    assert net(168211, 81) - net(168153, 69) == pytest.approx(3.6, abs=0.05)
    assert 10.7 / 11.2 * 12 == pytest.approx(11.5, abs=0.05)
    assert 9.4 / 12 * 16 == pytest.approx(12.5, abs=0.05)
    assert 3.8 * 3.549 == pytest.approx(13.5, abs=0.05)


@pytest.mark.parametrize("slug", BODIES)
def test_pages_render(slug):
    html = markdown(BODIES[slug])
    assert html.count("<table>") == len(re.findall(r"^\|[-|]+\|$", BODIES[slug], re.M))
    assert "{" not in html
    assert not re.search(r"\*(Correction|Update)", html)
