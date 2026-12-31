import re
from importlib import import_module

import pytest
from django.apps import apps
from django.urls import reverse

from core.models import Product
from core.templatetags.markdown_extras import markdown

migration = import_module("core.migrations.0020_ryl_tea_bang_metamucil_and_gum")
CORRECTIONS = migration.CORRECTIONS
BODIES = {slug: new["full_description"] for slug, new in {**CORRECTIONS, **migration.PAGES}.items()}

# USDA: total carbs, fiber, fat and sodium (mg) per 100 g.
USDA = {
    168451: (4.1, 1.6, 0.1, 21),
    168452: (3.43, 1.6, 0.24, 13),
    168453: (63.37, 23.9, 0.72, 278),
    169094: (6.04, 1.6, 10.9, 735),
    169095: (5.61, 2.5, 6.87, 735),
    169096: (3.84, 3.3, 15.32, 1556),
}


def net(record, grams):
    return (USDA[record][0] - USDA[record][1]) * grams / 100


@pytest.mark.django_db
@pytest.mark.parametrize("slug", CORRECTIONS)
def test_pages_apply_and_reverse(slug):
    new = CORRECTIONS[slug]
    expect = {"short_description": "Old answer", **new["expect"]}
    updated_at = expect.pop("updated_at")
    product = Product.objects.create(slug=slug, full_description="Old text", data={"food_id": "1"}, **expect)
    Product.objects.filter(pk=product.pk).update(updated_at=updated_at)  # save() would set the current time.

    migration.correct_pages(apps, None)
    product.refresh_from_db()
    assert product.full_description == new["full_description"]
    assert product.short_description == new["short_description"]
    assert product.rating == new.get("rating", expect["rating"])

    migration.restore_pages(apps, None)
    product.refresh_from_db()
    assert (product.full_description, product.rating) == ("Old text", expect["rating"])
    assert product.data == {"food_id": "1"}
    assert not Product.objects.filter(slug="ryl-iced-tea").exists()


@pytest.mark.django_db
@pytest.mark.parametrize("slug", migration.SENTENCES)
def test_sentences_apply_and_reverse(slug):
    before = " ".join(old for old, _ in migration.SENTENCES[slug])
    after = " ".join(new for _, new in migration.SENTENCES[slug])
    product = Product.objects.create(slug=slug, short_description="Yes.", full_description=before)
    migration.correct_pages(apps, None)
    product.refresh_from_db()
    assert product.full_description == after
    migration.restore_pages(apps, None)
    product.refresh_from_db()
    assert (product.full_description, product.data) == (before, {})


@pytest.mark.django_db
def test_an_existing_ryl_page_is_kept():
    Product.objects.create(slug="ryl-iced-tea", name="Ryl", short_description="Mine.")
    migration.correct_pages(apps, None)
    migration.restore_pages(apps, None)
    assert Product.objects.get(slug="ryl-iced-tea").short_description == "Mine."


@pytest.mark.parametrize("slug", BODIES)
def test_pages_render(slug):
    short = {**CORRECTIONS, **migration.PAGES}[slug]["short_description"]
    assert len(short) <= 160  # Longer answers are cut off in the meta description.
    html = markdown(BODIES[slug])
    assert html.count("<table>") == len(re.findall(r"^\|[-|]+\|$", BODIES[slug], re.M))
    assert "{" not in html
    assert not re.search(r"\*(Correction|Update)", html)


def test_every_page_with_aspartame_warns_people_with_pku():
    texts = {**BODIES, "gum": migration.SENTENCES["gum"][0][1]}
    with_aspartame = {slug for slug, text in texts.items() if "[aspartame]" in text.lower()}
    with_aspartame.add("metamucil")
    assert len(with_aspartame) == 5
    assert all(migration.PKU in texts[slug] for slug in with_aspartame)


def test_metamucil_net_carbs_are_carbs_minus_fiber():
    rows = re.findall(r"\| (\d+) g \| (\d+) g \| (\d+) g \|$", BODIES["metamucil"], re.M)
    assert len(rows) == 9
    assert all(int(carbs) - int(fiber) == int(result) for carbs, fiber, result in rows)


def test_daikon_and_olive_tables_match_usda():
    record, checked = None, 0
    for line in (BODIES["daikon-radishes"] + BODIES["olives"]).splitlines():
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        amount = re.search(r"([\d.]+) g$", cells[1]) if line.startswith("|") and len(cells) > 2 else None
        if not amount:
            continue
        link = re.search(r"food-details/(\d+)", cells[0])
        record = int(link[1]) if link else record
        grams = float(amount[1])
        assert float(cells[2][:-2]) == pytest.approx(net(record, grams), abs=0.051), line
        if len(cells) > 3:
            assert float(cells[3][:-2]) == pytest.approx(USDA[record][2] * grams / 100, abs=0.051), line
            assert float(cells[4][:-3]) == pytest.approx(USDA[record][3] * grams / 100, abs=0.51), line
        checked += 1
    assert checked == 7


@pytest.mark.django_db
@pytest.mark.parametrize("query", ["ryl", "ryl tea", "The ryl", "The ryl co.", "The ryl comp", "the ryl company", "is ryl tea keto"])
def test_search_finds_ryl(client, query):
    for name, slug in [("Ryl Iced Tea", "ryl-iced-tea"), ("Green Tea", "green-tea"), ("Rye Bread", "rye-bread")]:
        Product.objects.create(name=name, slug=slug, short_description="Answer.", full_description="The rye.")
    foods = client.get(reverse("search_products"), {"query": query}).json()
    assert foods[0]["slug"] == "ryl-iced-tea"
    if query in ("The ryl co.", "the ryl company"):
        assert foods[0]["match"] == "exact"  # Enter opens the page.


@pytest.mark.django_db
@pytest.mark.parametrize("query", ["company", "the company", "the co"])
def test_general_words_do_not_find_ryl(client, query):
    Product.objects.create(name="Ryl Iced Tea", slug="ryl-iced-tea", short_description="Answer.")
    assert client.get(reverse("search_products"), {"query": query}).json() == []


@pytest.mark.django_db
def test_metamucil_table_shows_net_carbs_first():
    reorder = import_module("core.migrations.0021_net_carbs_first_in_metamucil_table")
    before = BODIES["metamucil"]
    product = Product.objects.create(slug="metamucil", short_description="Yes.", full_description=before)
    reorder.net_carbs_first(apps, None)
    product.refresh_from_db()
    rows = re.findall(r"\| (\d+) g \| (\d+) g \| (\d+) g \|$", product.full_description, re.M)
    assert len(rows) == 9 and all(int(net_) == int(carbs) - int(fiber) for net_, carbs, fiber in rows)
    reorder.net_carbs_last(apps, None)
    product.refresh_from_db()
    assert product.full_description == before
