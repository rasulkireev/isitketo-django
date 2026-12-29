import re
from importlib import import_module

import pytest
from django.apps import apps

from core.models import Product
from core.templatetags.markdown_extras import markdown

migration = import_module("core.migrations.0017_portions_and_dead_recipe_links")
CORRECTIONS = migration.CORRECTIONS
BODIES = {slug: new["full_description"] for slug, new in CORRECTIONS.items()}

# USDA: total carbs and fiber per 100 g.
USDA = {
    167755: (11.94, 6.5),
    167757: (26.16, 4.4),
    167762: (7.68, 2.0),
    168192: (27.09, 3.8),
    168209: (12.55, 4.3),
    169404: (4.67, 2.6),
    169913: (9.8, 1.7),
    170379: (6.64, 2.6),
    170381: (2.85, 2.7),
    170595: (40.1, 6.0),
    171714: (27.12, 4.9),
    172448: (2.85, 0.9),
    172449: (1.18, 0.2),
    172451: (8.86, 3.9),
    172462: (2.0, 0.1),
    173946: (9.61, 5.3),
    174290: (1.18, 1.0),
    174292: (2.9, 0.1),
    2398184: (67.5, 12.5),
    2424770: (5.88, 4.7),
}


def net(record, grams):
    carbs, fiber = USDA[record]
    return (carbs - fiber) * grams / 100


@pytest.mark.django_db
@pytest.mark.parametrize("slug", CORRECTIONS)
def test_pages_apply_and_reverse(slug):
    new = CORRECTIONS[slug]
    expect = {"short_description": "Old answer.", **new["expect"]}
    updated_at = expect.pop("updated_at")
    product = Product.objects.create(slug=slug, full_description="Old text", data={"food_id": "1"}, **expect)
    Product.objects.filter(pk=product.pk).update(updated_at=updated_at)  # save() would set the current time.

    migration.correct_pages(apps, None)
    product.refresh_from_db()
    assert product.short_description == new["short_description"]
    assert product.full_description == new["full_description"]
    assert product.rating == new.get("rating", expect["rating"])
    assert len(product.short_description) <= 160  # Longer answers are cut off in the meta description.

    migration.restore_pages(apps, None)
    product.refresh_from_db()
    assert product.full_description == "Old text"
    assert {field: getattr(product, field) for field in expect} == expect
    assert product.data == {"food_id": "1"}


@pytest.mark.django_db
def test_dead_links_are_removed_and_restored():
    old = (
        'Try ["mac" and cheese](https://recipe-search.isitketo.org/?q=%22mac%22%20cauliflower), '
        "[pizza](http://recipe-search.isitketo.org?q=pizza) or [eggs](/eggs)."
    )
    page = Product.objects.create(slug="cauliflower", short_description="Yes.", full_description=old)
    other = Product.objects.create(slug="kale", short_description="Yes.", full_description="[Eggs](/eggs)")

    migration.correct_pages(apps, None)
    page.refresh_from_db()
    assert page.full_description == 'Try "mac" and cheese, pizza or [eggs](/eggs).'
    other.refresh_from_db()
    assert other.data == {}

    migration.restore_pages(apps, None)
    page.refresh_from_db()
    assert (page.full_description, page.data) == (old, {})


@pytest.mark.django_db
def test_sentences_about_the_recipe_site_are_replaced():
    link = "[Over one-third of recipes](https://recipe-search.isitketo.org/?q=garlic)"
    garlic = f"Popular. {link} on KetoHub contain garlic! So if you're considering garlic, worry not."
    Product.objects.create(slug="garlic", short_description="Yes.", full_description=garlic)
    migration.correct_pages(apps, None)
    assert Product.objects.get().full_description == "Popular. If you're considering garlic, worry not."


@pytest.mark.parametrize(
    "slug, rows",
    [("raspberries", 8), ("broccolini", 4), ("durians", 6), ("breadfruit", 4), ("mulberries", 7), ("tofu", 6)],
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
        grams = float(weight[1]) if weight else 85 if slug == "broccolini" else 100
        assert float(cells[-1].split()[0]) == pytest.approx(net(record, grams), abs=0.051), row
        checked += 1
    assert checked == rows


def test_figures_in_the_text():
    assert f"count {net(168192, 100):.1f} g per 100 g of flesh" in BODIES["durians"]
    assert f"Mulberries have {net(169913, 100):.1f} g per 100 g" in BODIES["mulberries"]
    assert round(net(167757, 250) / net(167755, 123)) == 8


@pytest.mark.parametrize("slug", BODIES)
def test_pages_render(slug):
    html = markdown(BODIES[slug])
    assert html.count("<table>") == len(re.findall(r"^\|[-|]+\|$", BODIES[slug], re.M))
    assert "{" not in html
    assert not re.search(r"\*(Correction|Update)", html)
    assert migration.RECIPE_SITE not in html


@pytest.mark.parametrize("slug", ["coke-zero", "diet-coke"])
def test_cola_pages_name_aspartame_and_warn_about_pku(slug):
    assert "[aspartame](/aspartame)" in BODIES[slug]
    assert "phenylketonuria (PKU)" in BODIES[slug]
