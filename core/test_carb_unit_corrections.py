from importlib import import_module

import pytest
from django.apps import apps
from django.core.management import call_command

from core.models import Product
from core.templatetags.markdown_extras import markdown

migration = import_module("core.migrations.0009_correct_prosecco_and_dry_weight_carbs")
SPARKLING_WINES = ["prosecco", "prosecco-by-lunetta", "champagne", "nv-brut-champagne-by-veuve-clicquot"]


def make_product(slug, **overrides):
    values = {"name": slug, "full_description": "Old text", **migration.CORRECTIONS[slug]["expect"], **overrides}
    updated_at = values.pop("updated_at")
    product = Product.objects.create(slug=slug, data={"food_id": "1"}, **values)
    Product.objects.filter(pk=product.pk).update(updated_at=updated_at)  # save() would set the current time.
    product.refresh_from_db()
    return product


@pytest.mark.django_db
@pytest.mark.parametrize("slug", migration.CORRECTIONS)
def test_correction_applies_and_reverses(slug):
    new = migration.CORRECTIONS[slug]
    product = make_product(slug)
    old_update = product.updated_at

    migration.correct_answers(apps, None)
    product.refresh_from_db()
    assert all(getattr(product, field) == value for field, value in new.items() if field != "expect")
    assert product.updated_at > old_update
    assert len(product.short_description) <= 160  # Longer answers are cut off in the meta description.

    migration.restore_answers(apps, None)
    product.refresh_from_db()
    assert product.rating == new["expect"]["rating"]
    assert product.short_description == new["expect"]["short_description"]
    assert product.full_description == "Old text"
    assert product.data == {"food_id": "1"}


@pytest.mark.django_db
def test_correction_never_overwrites_a_later_edit():
    product = make_product("prosecco")
    product.full_description = "Edited by a person."
    product.save()
    migration.correct_answers(apps, None)
    product.refresh_from_db()
    assert product.full_description == "Edited by a person."
    assert product.rating == 2


@pytest.mark.django_db
def test_importing_old_files_keeps_a_corrected_page(tmp_path, settings):
    foods = tmp_path / "core" / "old_content" / "foods"
    foods.mkdir(parents=True)
    for name in ("Corn", "Rice"):
        (foods / f"{name.lower()}.md").write_text(f"---\nname: {name}\nshort_answer: From the file.\n---\nOld text")
    settings.BASE_DIR = tmp_path
    make_product("corn", name="Corn")
    migration.correct_answers(apps, None)

    call_command("import_foods")
    corn = Product.objects.get(slug="corn")
    assert corn.full_description == migration.CORN
    assert migration.BACKUP_KEY in corn.data
    assert Product.objects.get(slug="rice").short_description == "From the file."


def test_glass_and_bottle_sugar_match_the_limits_per_liter():
    """The old page gave the limit per liter as the amount in a glass."""
    limits = {"Brut Nature": [3], "Extra Brut": [6], "Brut": [12], "Extra Dry": [12, 17], "Dry": [17, 32]}
    limits["Demi-Sec"] = [32, 50]
    rows = [[cell.strip() for cell in row.strip("|").split("|")] for row in migration.SUGAR_TABLE.splitlines()[2:]]
    assert [row[0] for row in rows] == list(limits)
    for name, *cells in rows:
        for cell, liters in zip(cells, (1, 0.14787, 0.75)):  # A US fluid ounce is 29.574 ml.
            numbers = [float(word) for word in cell.split() if word.replace(".", "").isdigit()]
            assert numbers == pytest.approx(
                [limit * liters for limit in limits[name]], abs=0.0501 + 0.01 * (liters < 1)
            )


@pytest.mark.parametrize("slug", migration.CORRECTIONS)
def test_body_renders_its_tables_and_links(slug):
    html = markdown(migration.CORRECTIONS[slug]["full_description"])
    assert "](" not in html
    assert "|" not in html
    assert ("<table>" in html) == (slug not in {"prosecco-by-lunetta", "nv-brut-champagne-by-veuve-clicquot"})
    assert ("low blood glucose" in html) == (slug in SPARKLING_WINES)
