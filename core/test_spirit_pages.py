import re
from importlib import import_module

import pytest
from django.apps import apps

from core.models import Product
from core.templatetags.markdown_extras import markdown

migration = import_module("core.migrations.0024_correct_spirit_pages")
SPIRITS = {spirit.slug: spirit for spirit in migration.SPIRITS}
CALORIES_PER_FL_OZ = {80: 27.8 * 2.31, 86: 27.8 * 2.50}


@pytest.mark.django_db
def test_pages_apply_once_and_reverse():
    for slug, new in migration.CORRECTIONS.items():
        food = Product.objects.create(
            slug=slug, name=slug, rating=new["expect"]["rating"], short_description="Old", full_description="Old text"
        )
        Product.objects.filter(pk=food.pk).update(updated_at=new["expect"]["updated_at"])
    for _ in range(2):
        migration.correct_pages(apps, None)
    for food in Product.objects.all():
        assert food.full_description == migration.CORRECTIONS[food.slug]["full_description"]
        assert food.data[migration.BACKUP_KEY]["full_description"] == "Old text"

    migration.restore_pages(apps, None)
    assert set(Product.objects.values_list("short_description", "full_description")) == {("Old", "Old text")}


@pytest.mark.django_db
def test_page_that_changed_later_is_left_alone():
    food = Product.objects.create(slug="brandy", name="Brandy", rating=3, full_description="Newer text")
    migration.correct_pages(apps, None)
    food.refresh_from_db()
    assert food.full_description == "Newer text"


@pytest.mark.parametrize("slug", SPIRITS)
def test_pages_render_and_do_not_repeat_the_old_claims(slug):
    spirit = SPIRITS[slug]
    assert len(spirit.short_description) <= 160
    text = spirit.full_description
    html = markdown(text)
    assert html.count("<table>") == len(re.findall(r"^\|[-|]+\|$", text, re.M))
    assert not re.search(r"[{}]|USDA:|\*Correction", html)
    page, _, _ = text.partition("*Correction")
    assert not re.search(
        r"(?:won't|not|without) [^.]*(?:ketosis|blood sugar)", page.replace("has not been well tested", "")
    )
    assert migration.CDC in page
    assert "Do not drink if you are or might be pregnant" in page
    assert migration.DIABETES in page


def test_table_figures():
    rows = list(SPIRITS["whiskey-86-proof"].rows())
    assert [row.split(" | ", 1)[1] for row in rows] == [
        "0 g | 64 | 0.7 |",
        "0 g | 97 | 1.0 |",
        "less than 0.1 g | 70 | 0.7 |",
        "less than 0.1 g | 105 | 1.1 |",
    ]


@pytest.mark.parametrize(
    "slug, proof",
    [
        ("macallan-12-single-malt-scotch-by-seasons-52", 86),
        ("rum-80-proof-by-taco-bell", 80),
        ("rum-80-proof-single-by-taco-bell", 80),
        ("rum-80-proof-double-by-taco-bell", 80),
        ("tequila-80-proof-by-taco-bell", 80),
        ("tequila-80-proof-single-by-taco-bell", 80),
        ("well-gin-by-cheesecake-factory", 80),
        ("patron-tequila-by-hooters", 80),
    ],
)
def test_pour_sizes_match_the_calories_in_our_record(slug, proof):
    extra = SPIRITS[slug].extra
    calories = float(re.search(r"lists (\d+) calories", extra)[1])
    fl_oz = float(re.search(r"about ([\d.]+) fl oz", extra)[1])
    assert calories / CALORIES_PER_FL_OZ[proof] == pytest.approx(fl_oz, abs=0.051)
    us_drinks = re.search(r"([\d.]+) US drinks", extra)
    if us_drinks:
        _, _, per_100_g, alcohol = migration.STRENGTHS[proof]
        drinks = calories / per_100_g * alcohol / migration.GRAMS_PER_US_DRINK
        assert drinks == pytest.approx(float(us_drinks[1]), abs=0.051)
