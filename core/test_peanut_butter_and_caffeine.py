import re
from importlib import import_module

import pytest
from django.apps import apps
from django.urls import reverse

from core.models import Product
from core.templatetags.markdown_extras import markdown

migration = import_module("core.migrations.0022_peanut_butter_potatoes_crown_royal_and_caffeine")
CORRECTIONS = migration.CORRECTIONS
BODIES = {slug: new["full_description"] for slug, new in CORRECTIONS.items()}

# USDA: total carbs and fiber per 100 g.
USDA = {
    168393: (3.7, 2.8),
    168394: (4.32, 2.0),
    168392: (6.68, 1.9),
    168555: (16.81, 1.5),
    169264: (25.55, 2.0),
    170026: (17.49, 2.1),
    170093: (21.15, 2.2),
    170390: (2.18, 1.0),
    170391: (1.78, 1.0),
    170440: (20.01, 1.8),
    171697: (11.12, 2.0),
    171699: (21.47, 1.6),
    173937: (12.34, 1.6),
    173941: (62.64, 7.3),
    173944: (22.84, 2.6),
}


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


@pytest.mark.parametrize("slug", CORRECTIONS)
def test_pages_render(slug):
    assert len(CORRECTIONS[slug]["short_description"]) <= 160  # Longer answers are cut off in the meta description.
    html = markdown(BODIES[slug])
    assert html.count("<table>") == len(re.findall(r"^\|[-|]+\|$", BODIES[slug], re.M))
    assert "{" not in html
    assert not re.search(r"\*(Correction|Update)", html)


def test_weighed_portions_match_usda():
    record, checked = None, 0
    for slug in ("potatoes", "apricots", "bananas", "bitter-melon", "bok-choy"):
        for line in BODIES[slug].splitlines():
            cells = [cell.strip() for cell in line.strip("|").split("|")]
            amount = re.search(r"([\d.]+) g$", cells[1]) if line.startswith("|") and len(cells) == 3 else None
            if not amount or not cells[2].endswith(" g"):
                continue
            link = re.search(r"food-details/(\d+)", cells[0])
            record = int(link[1]) if link else record
            carbs, fiber = USDA[record]
            expected = (carbs - fiber) * float(amount[1]) / 100
            assert float(cells[2][:-2]) == pytest.approx(expected, abs=0.051), line
            checked += 1
    assert checked == 26


def test_label_net_carbs_are_carbs_minus_fiber():
    text = BODIES["peanut-butter"] + BODIES["peanut-butter-americano-peanut-butter"]
    rows = re.findall(r"^\| \[[^|]+\| (\d+) g \| (\d+) g \| (\d+) g \|", text, re.M)
    assert len(rows) == 9
    assert all(int(net) == int(carbs) - int(fiber) for net, carbs, fiber in rows)


@pytest.mark.django_db
@pytest.mark.parametrize(
    "query, slug", [("bitter gourd", "bitter-melon"), ("karela", "bitter-melon"), ("pak choi", "bok-choy")]
)
def test_other_names(client, query, slug):
    for name, page in [("Bitter melon", "bitter-melon"), ("Bok choy", "bok-choy")]:
        Product.objects.create(name=name, slug=page, short_description="Answer.")
    food = client.get(reverse("search_products"), {"query": query}).json()[0]
    assert (food["slug"], food["match"]) == (slug, "exact")
