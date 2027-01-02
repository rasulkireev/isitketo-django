import re
from importlib import import_module

import pytest
from django.apps import apps
from django.urls import reverse

from core.models import Product
from core.templatetags.markdown_extras import markdown

migration = import_module("core.migrations.0025_add_marinara_tapioca_and_vinegar")
CORRECTIONS = migration.CORRECTIONS
ALL = {**migration.PAGES, **CORRECTIONS}

# USDA: total carbs and fiber per 100 g.
USDA = {
    167767: (15.56, 1.3),
    168187: (12.87, 0.2),
    168429: (2.23, 1.1),
    168431: (2.26, 0.9),
    169124: (13.12, 1.4),
    169127: (13.45, 0.8),
    169247: (3.29, 2.1),
    169248: (2.97, 1.2),
    169249: (2.87, 1.3),
    169298: (6.91, 1.5),
    169299: (6.46, 1.4),
    169698: (91.27, 0.9),
    169717: (88.69, 0.9),
    169737: (30.86, 1.8),
    169944: (20.2, 0.8),
    170000: (9.34, 1.7),
    170010: (7.55, 2.6),
    170011: (7.05, 2.8),
    170082: (80.7, 15.7),
    170418: (9.02, 3.1),
    170499: (16.8, 3.2),
    170684: (88.15, 3.4),
    172241: (17.03, 0),
    173469: (0.93, 0),
}


@pytest.mark.django_db
def test_pages_are_added_once_and_removed():
    Product.objects.all().delete()
    migration.add_pages(apps, None)
    migration.add_pages(apps, None)
    assert set(Product.objects.values_list("slug", flat=True)) == set(migration.PAGES)
    Product.objects.filter(slug="vinegar").update(full_description="Edited since.")
    migration.remove_pages(apps, None)
    assert list(Product.objects.values_list("slug", flat=True)) == ["vinegar"]


@pytest.mark.django_db
@pytest.mark.parametrize("slug", CORRECTIONS)
def test_corrections_apply_and_reverse(slug):
    new = CORRECTIONS[slug]
    rating = new["expect"]["rating"]
    food = Product.objects.create(slug=slug, rating=rating, short_description="Old", full_description="Old text")
    Product.objects.filter(pk=food.pk).update(updated_at=new["expect"]["updated_at"])
    migration.add_pages(apps, None)
    food.refresh_from_db()
    assert (food.rating, food.full_description) == (new.get("rating", rating), new["full_description"])
    migration.remove_pages(apps, None)
    food.refresh_from_db()
    assert (food.rating, food.short_description, food.full_description) == (rating, "Old", "Old text")


@pytest.mark.parametrize("slug", ALL)
def test_pages_render(slug):
    assert len(ALL[slug]["short_description"]) <= 160
    text = ALL[slug]["full_description"]
    html = markdown(text)
    assert html.count("<table>") == len(re.findall(r"^\|[-|]+\|$", text, re.M))
    assert "{" not in html
    assert not re.search(r"\*(Correction|Update)", html)


def test_weighed_portions_match_usda():
    checked = 0
    for slug, fields in ALL.items():
        record = None
        for line in fields["full_description"].splitlines():
            cells = [cell.strip() for cell in line.strip("|").split("|")]
            amount = re.search(r"([\d.]+) g$", cells[1]) if line.startswith("|") and len(cells) == 3 else None
            link = re.search(r"food-details/(\d+)", cells[0])
            record = int(link[1]) if link else record
            figure = re.fullmatch(r"([\d.]+) g", cells[-1])
            if not amount or not figure or record not in USDA or "https://www.bobsredmill" in cells[0]:
                continue
            carbs, fiber = USDA[record]
            assert float(figure[1]) == pytest.approx((carbs - fiber) * float(amount[1]) / 100, abs=0.051), line
            checked += 1
    assert checked == 30


def test_portions_in_two_column_tables_match_usda():
    nectarines = re.findall(r"^\| [^|]*?([\d.]+) g \| ([\d.]+) g \|$", migration.NECTARINES, re.M)
    java_plums = re.findall(r"^\| [^|]*?([\d.]+) g \| ([\d.]+) g \|$", migration.JAVA_PLUMS, re.M)
    assert (len(nectarines), len(java_plums)) == (4, 3)
    for rows, per_100_g in ((nectarines, 10.55 - 1.7), (java_plums, 15.56)):
        for weight, carbs in rows:
            assert float(carbs) == pytest.approx(per_100_g * float(weight) / 100, abs=0.051)


@pytest.mark.django_db
@pytest.mark.parametrize(
    "query, slug",
    [
        ("Marinara", "marinara-sauce"),
        ("marinara sau", "marinara-sauce"),
        ("Marinera sauce", "marinara-sauce"),
        ("Pasta sauce", "marinara-sauce"),
        ("tomato sauce", "marinara-sauce"),
        ("Tapioca", "tapioca-flour"),
        ("tapioca starch", "tapioca-flour"),
        ("White Vinegar", "vinegar"),
        ("vinegar", "vinegar"),
        ("balsamic vinegar", "vinegar"),
        ("sugar snap peas", "snow-peas"),
        ("jamun", "java-plums"),
        ("romaine lettuce", "lettuce"),
        ("apple cider vinegar", "apple-cider-vinegar"),
    ],
)
def test_food_search_finds_the_page(client, query, slug):
    migration.add_pages(apps, None)
    for name, page in [
        ("Apple Cider Vinegar", "apple-cider-vinegar"),
        ("Beans and Tomato Sauce by Clark", "beans-and-tomato-sauce-by-clark"),
        ("Java plums", "java-plums"),
        ("Lettuce", "lettuce"),
        ("Peas", "peas"),
        ("Snow peas", "snow-peas"),
        ("Sugar", "sugar"),
    ]:
        Product.objects.create(name=name, slug=page, short_description="Answer.")
    assert client.get(reverse("search_products"), {"query": query}).json()[0]["slug"] == slug
