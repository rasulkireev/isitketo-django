import re
from importlib import import_module
from pathlib import Path

import pytest
import yaml
from django.apps import apps
from django.conf import settings

from core.models import Product
from core.templatetags.markdown_extras import markdown

migration = import_module("core.migrations.0010_correct_wasabi_serving_and_cancer_claims")
FOODS = Path(settings.BASE_DIR) / "core" / "old_content" / "foods"

# USDA SR Legacy: total carbs and fiber per 100 g.
USDA = {
    171831: (46.13, 6.1),
    168583: (23.54, 7.8),
    173157: (62.2, 3.8),
    173472: (11.29, 3.3),
    171833: (10.05, 1.0),
    173044: (14.32, 5.4),
    167784: (16.25, 1.0),
    173946: (9.61, 5.3),
    167755: (11.94, 6.5),
    167762: (7.68, 2.0),
}


def old_page(slug):
    _, frontmatter, body = (FOODS / f"{slug}.md").read_text().split("---\n", 2)
    data = yaml.safe_load(frontmatter)
    return {"name": data["name"], "short_description": data["short_answer"], "rating": data["rating"], "body": body}


def make_product(slug, **overrides):
    page = old_page(slug)
    values = {
        "name": page["name"],
        "rating": page["rating"],
        "short_description": page["short_description"],
        "full_description": page["body"],
        "data": {"food_id": "1"},
        **overrides,
    }
    product = Product.objects.create(slug=slug, **values)
    if slug in migration.CORRECTIONS:
        updated_at = migration.CORRECTIONS[slug]["expect"]["updated_at"]
        Product.objects.filter(pk=product.pk).update(updated_at=updated_at)  # save() would set the current time.
    product.refresh_from_db()
    return product


@pytest.mark.django_db
@pytest.mark.parametrize("slug", [*migration.CORRECTIONS, *migration.CANCER_CLAIM_PAGES])
def test_correction_applies_to_the_old_page_and_reverses(slug):
    product = make_product(slug)
    before = (product.short_description, product.full_description, product.rating)

    migration.correct_answers(apps, None)
    product.refresh_from_db()
    assert product.full_description != before[1]
    assert "prevent cancer" not in product.full_description.split("*Correction")[0]
    assert product.rating == before[2]
    if slug in migration.CORRECTIONS:
        assert len(product.short_description) <= 160

    migration.restore_answers(apps, None)
    product.refresh_from_db()
    assert (product.short_description, product.full_description, product.rating) == before
    assert product.data == {"food_id": "1"}


@pytest.mark.django_db
def test_pages_that_changed_since_are_left_alone():
    wasabi = make_product("wasabi", short_description="Edited by a person.")
    kohlrabi = make_product("kohlrabi", full_description="Edited by a person.")
    migration.correct_answers(apps, None)
    for product in (wasabi, kohlrabi):
        product.refresh_from_db()
        assert product.data == {"food_id": "1"}
    assert kohlrabi.full_description == "Edited by a person."


@pytest.mark.parametrize("body", ["WASABI", "HORSERADISH", "GUAVA"])
def test_net_carbs_in_tables_match_usda(body):
    """The old wasabi page gave the carbs in 5 g as the carbs in a tablespoon."""
    record, checked = None, 0
    for row in getattr(migration, body).splitlines():
        cells = [cell.strip() for cell in row.strip("|").split("|")]
        if len(cells) != 3 or not cells[2].endswith(" g"):
            continue
        link = re.search(r"food-details/(\d+)", cells[0])
        record = int(link[1]) if link else record
        grams = float(re.search(r"([\d.]+) g", cells[1])[1])
        carbs, fiber = USDA[record]
        assert float(cells[2][:-2]) == pytest.approx((carbs - fiber) * grams / 100, abs=0.06), row
        checked += 1
    assert checked >= 3


def test_net_carbs_in_sentences_match_usda():
    def net(record, grams):
        carbs, fiber = USDA[record]
        return round((carbs - fiber) * grams / 100, 1)

    assert f"{net(173157, 28)} g of net carbs per 28 g" in migration.WASABI
    assert f"count {net(173044, 100)} g of net carbs per 100 g" in migration.GUAVA
    for record in (173946, 167755, 167762):
        assert re.search(rf"{record}/nutrients\) have {net(record, 100)} g", migration.GUAVA)


@pytest.mark.parametrize("slug", migration.CORRECTIONS)
def test_body_renders_its_tables_and_links(slug):
    html = markdown(migration.CORRECTIONS[slug]["full_description"])
    assert "<table>" in html
    assert "](" not in html
    assert "|" not in html
