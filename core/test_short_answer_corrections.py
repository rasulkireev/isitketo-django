import re
from importlib import import_module

import pytest
from django.apps import apps

from core.models import Product
from core.templatetags.markdown_extras import markdown

migration = import_module("core.migrations.0012_match_short_answers_to_figures")

# USDA SR Legacy: total carbs and fiber per 100 g.
USDA = {
    168486: (34.6, 5.1),
    169308: (26.46, 4.1),
    168865: (68.1, 7.2),
    168488: (4.02, 2.0),
    170058: (5.06, 2.0),
    169276: (3.4, 1.6),
    172421: (20.13, 7.9),
    172420: (63.35, 10.7),
}
# Total carbs and fiber per serving, as shown in the text of each live page on 2026-12-26.
PAGE_FIGURES = {
    "garbanzo-beans-by-great-value": (20, 4),
    "pinto-beans-by-hannaford": (20, 5),
    "kidney-beans-by-great-value": (16, 5),
    "cannellini-beans-by-bushs-best": (20, 8),
    "steamed-lentils-by-trader-joes": (21, 6),
    "lentils-by-simple-truth": (19, 3),
    "small-whole-green-lentils-by-trader-joes": (30, 15),
    "dry-lentils-by-goya": (29, 5),
    "lentils-by-browns-best": (19, 9),
    "lentils-by-essential-everyday": (23, 7),
    "lentils-by-kroger": (22, 4),
    "green-lentils-by-simple-truth-organic": (22, 4),
    "lentils-by-great-value": (22, 4),
    "jodhpur-lentils-by-tasty-bite": (16, 4),
    "madras-lentils-by-tasty-bite": (17, 6),
    "cooked-lentils": (18.73, 7.4),
    "cooked-lentils-fat-not-added-in-cooking": (38.22, 15.1),
    "cooked-lentils-fat-added-in-cooking": (36.71, 14.5),
    "lentils-mature-seeds-with-salt-cooked-boiled": (39.86, 15.6),
    "cooked-dry-beans": (37.82, 11.2),
    "cooked-pinto-calico-or-red-beans-fat-not-added-in-cooking": (35.79, 8.8),
}


def net(record, grams):
    carbs, fiber = USDA[record]
    return (carbs - fiber) * grams / 100


def make_product(slug, updated_at, **values):
    product = Product.objects.create(slug=slug, name=slug, data={"food_id": "1"}, **values)
    Product.objects.filter(pk=product.pk).update(updated_at=updated_at)  # save() would set the current time.
    product.refresh_from_db()
    return product


def state(product):
    product.refresh_from_db()
    return product.short_description, product.full_description, product.rating, product.data


@pytest.mark.django_db
@pytest.mark.parametrize("slug", migration.CORRECTIONS)
def test_rewritten_pages_apply_and_reverse(slug):
    new = migration.CORRECTIONS[slug]
    expect = dict(new["expect"])
    product = make_product(slug, expect.pop("updated_at"), full_description="Old text", **expect)
    before = state(product)

    migration.correct_answers(apps, None)
    short, full, rating, _ = state(product)
    assert (short, full) == (new["short_description"], new["full_description"])
    assert rating == new.get("rating", expect["rating"])
    assert len(short) <= 160  # Longer answers are cut off in the meta description.

    migration.restore_answers(apps, None)
    assert state(product) == before


@pytest.mark.django_db
@pytest.mark.parametrize("slug", migration.short_answers())
def test_short_answers_apply_and_reverse(slug):
    updated_at, expected, rating = migration.short_answers()[slug]
    edits = migration.BODY_EDITS.get(slug, [])
    body = " ".join(["Figures.", *(old for old, _ in edits)])
    product = make_product(slug, updated_at, short_description="Wrong", full_description=body, rating=2)
    before = state(product)

    migration.correct_answers(apps, None)
    short, full, new_rating, _ = state(product)
    assert short == expected
    assert len(short) <= 160
    assert full == " ".join(["Figures.", *(new for _, new in edits)]).strip() + migration.NOTE
    assert new_rating == (rating or 2)

    migration.restore_answers(apps, None)
    assert state(product) == before


@pytest.mark.django_db
def test_pages_edited_since_are_left_alone():
    updated_at, _, _ = migration.short_answers()["cooked-lentils"]
    product = make_product("cooked-lentils", updated_at, short_description="Mine", full_description="Mine", rating=1)
    product.save()  # Any later edit moves updated_at.
    before = state(product)
    migration.correct_answers(apps, None)
    assert state(product) == before


def test_short_answers_match_the_figures_on_each_page():
    assert PAGE_FIGURES.keys() == migration.SERVINGS.keys()
    for slug, (carbs, fiber) in PAGE_FIGURES.items():
        assert migration.SERVINGS[slug][3] == round(carbs - fiber), slug


@pytest.mark.parametrize(
    "grams, share", [(24, "more than a"), (18, "most of"), (15, "most of"), (11, "more than half"), (10, "half of")]
)
def test_share_of_limit(grams, share):
    assert migration.share_of_limit(grams).startswith(share)


@pytest.mark.parametrize("body", ["TARO", "LENTILS"])
def test_net_carbs_in_tables_match_usda(body):
    record, checked = None, 0
    for row in re.findall(r"^\| .*\d g \|$", getattr(migration, body), re.M):
        cells = [cell.strip() for cell in row.strip("|").split("|")]
        link = re.search(r"food-details/(\d+)", cells[0])
        record = int(link[1]) if link else record
        grams = float(re.search(r"([\d.]+) g", cells[1])[1])
        assert float(cells[-1].split()[0]) == pytest.approx(net(record, grams), abs=0.06), row
        checked += 1
    assert checked >= 3


def test_figures_in_the_text_match_usda():
    assert f"{net(169308, 100):.1f} g of net carbs per 100 g" in migration.TARO
    assert f"[{net(170058, 100):.1f} g]" in migration.TARO
    assert f"[{net(169276, 100):.1f} g]" in migration.TARO
    assert f"has {net(168486, 100):.1f} g of net carbs" in migration.TARO
    assert net(172420, 100) == pytest.approx(52.65)


@pytest.mark.parametrize("slug", migration.CORRECTIONS)
def test_rewritten_pages_render(slug):
    text = migration.CORRECTIONS[slug]["full_description"]
    html = markdown(text)
    assert html.count("<table>") == len(re.findall(r"^\|[-|]+\|$", text, re.M))
    assert "{" not in html
    assert "*Correction" not in html
