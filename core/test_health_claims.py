import re
from importlib import import_module

import pytest
from django.apps import apps

from core.models import Product
from core.templatetags.markdown_extras import markdown

migration = import_module("core.migrations.0013_remove_unsupported_health_claims")
PAGES = migration.page_edits()
CLAIM = re.compile(
    r"(some studies|moderate|red wine).{0,80}(benefit|heart health|longevity)|resveratrol|prebiotic|anti-cancer|"
    r"cancer-fighting|against some cancers|certain cancers\]|stress reduction|hangovers|prevent cardiovascular|supports cardiovascular|promotes cardiovascular|dementia\]",
    re.I,
)


def old_body(slug):
    """Build a page that has every text the migration replaces."""
    return "\n\n".join(["Intro.", *(old for old, _ in PAGES[slug][0]), "Last line.", "(Word count: 249)"])


def make_product(slug, body):
    return Product.objects.create(
        slug=slug, name=slug, short_description="Short.", full_description=body, rating=3, data={"food_id": "1"}
    )


def state(product):
    product.refresh_from_db()
    return product.short_description, product.full_description, product.rating, product.data


def test_every_page_is_listed_once():
    groups = (migration.DRINKS, migration.VITAMINS, migration.OTHER_PAGES)
    assert len(PAGES) == sum(len(group) for group in groups)
    assert migration.DRINK_EDITS.keys() <= migration.DRINKS.keys()


@pytest.mark.django_db
@pytest.mark.parametrize("slug", PAGES)
def test_claims_are_removed_and_can_be_restored(slug):
    product = make_product(slug, old_body(slug))
    before = state(product)

    migration.correct_claims(apps, None)
    short, body, rating, _ = state(product)
    text, note = body.split("*Correction, December 27, 2026: ")
    assert not CLAIM.search(text)
    assert "Word count" not in text
    assert note.endswith(".*\n")
    assert text.count("Do not drink alcohol for your health.") == (PAGES[slug][1] == migration.ALCOHOL_NOTE)
    assert (short, rating) == ("Short.", 3)
    assert "*Correction" not in markdown(body)

    migration.restore_claims(apps, None)
    assert state(product) == before
    migration.correct_claims(apps, None)  # It can be applied again after a rollback.
    assert state(product)[1] == body


@pytest.mark.django_db
def test_other_edits_on_a_page_are_kept():
    edited = make_product("gin", old_body("gin") + "\n\nAdded by a person.")
    rewritten = make_product("vodka", "Rewritten by a person.")
    before = state(rewritten)
    migration.correct_claims(apps, None)
    assert "Added by a person." in state(edited)[1]
    assert state(rewritten) == before
