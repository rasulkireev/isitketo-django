import re
from importlib import import_module

import pytest
from django.apps import apps
from django.urls import reverse

from core.models import Product
from core.templatetags.markdown_extras import markdown

migration = import_module("core.migrations.0018_correct_diet_drink_sweeteners")
CORRECTIONS = migration.CORRECTIONS
BODIES = {slug: new["full_description"] for slug, new in CORRECTIONS.items()}
RED_BULL = ["red-bull-sugar-free", "red-bull-total-zero"]
SODAS = [slug for slug in CORRECTIONS if slug not in RED_BULL]


@pytest.mark.django_db
@pytest.mark.parametrize("slug", CORRECTIONS)
def test_pages_apply_and_reverse(slug):
    new = CORRECTIONS[slug]
    expect = dict(new["expect"])
    updated_at = expect.pop("updated_at")
    product = Product.objects.create(slug=slug, full_description="Old text", data={"food_id": "1"}, **expect)
    Product.objects.filter(pk=product.pk).update(updated_at=updated_at)  # save() would set the current time.

    migration.correct_pages(apps, None)
    product.refresh_from_db()
    assert product.full_description == new["full_description"]
    assert product.short_description == new["short_description"]
    assert product.rating == new.get("rating", expect["rating"])
    assert len(product.short_description) <= 160  # Longer answers are cut off in the meta description.

    migration.restore_pages(apps, None)
    product.refresh_from_db()
    assert product.full_description == "Old text"
    assert {field: getattr(product, field) for field in expect} == expect
    assert product.data == {"food_id": "1"}


@pytest.mark.django_db
@pytest.mark.parametrize("slug", migration.SENTENCES)
def test_sentences_apply_and_reverse(slug):
    old = "Start. " + " Middle. ".join(before for before, _ in migration.SENTENCES[slug]) + " End."
    product = Product.objects.create(slug=slug, short_description="Yes.", full_description=old)
    migration.correct_pages(apps, None)
    product.refresh_from_db()
    assert product.full_description.startswith("Start. ") and product.full_description.endswith(" End.")
    assert all(before not in product.full_description for before, _ in migration.SENTENCES[slug])
    migration.restore_pages(apps, None)
    product.refresh_from_db()
    assert (product.full_description, product.data) == (old, {})


@pytest.mark.django_db
def test_the_red_bull_short_answer_applies_and_reverses():
    [(sentence, _)], (old, new) = migration.SENTENCES["red-bull"], migration.SHORT_ANSWERS["red-bull"]
    product = Product.objects.create(slug="red-bull", short_description=old, full_description=sentence)
    migration.correct_pages(apps, None)
    product.refresh_from_db()
    assert product.short_description == new and len(new) <= 160
    migration.restore_pages(apps, None)
    product.refresh_from_db()
    assert (product.short_description, product.full_description, product.data) == (old, sentence, {})


@pytest.mark.django_db
def test_a_page_that_changed_is_left_alone():
    product = Product.objects.create(slug="red-bull", short_description="No.", full_description="Edited text")
    migration.correct_pages(apps, None)
    product.refresh_from_db()
    assert (product.full_description, product.data) == ("Edited text", {})


@pytest.mark.parametrize("slug", SODAS)
def test_sodas_with_aspartame_warn_about_pku(slug):
    assert "phenylketonuria (PKU)" in BODIES[slug]
    assert "[aspartame](/aspartame)" in BODIES[slug] or "[Aspartame](/aspartame)" in BODIES[slug]
    assert "aspartame" in CORRECTIONS[slug]["short_description"]


@pytest.mark.parametrize("slug", RED_BULL)
def test_red_bull_pages_do_not_say_that_aspartame_is_an_ingredient(slug):
    current = BODIES[slug].split("*Correction")[0]
    assert "sweetened with [aspartame]" not in current
    assert "[sucralose](/sucralose)" in current
    assert "taurine" not in current


@pytest.mark.django_db
@pytest.mark.parametrize("query", ["red bull zero", "Red Bull Total Zero", "is red bull total zero keto friendly?"])
def test_red_bull_zero_is_found_by_both_names(client, query):
    Product.objects.create(name="Red Bull Zero", slug="red-bull-total-zero", short_description="Yes.")
    Product.objects.create(name="Red Bull", slug="red-bull", short_description="No.")
    foods = client.get(reverse("search_products"), {"query": query}).json()
    assert (foods[0]["slug"], foods[0]["match"]) == ("red-bull-total-zero", "exact")


@pytest.mark.django_db
def test_the_old_red_bull_photo_is_hidden_and_restored():
    expect = dict(CORRECTIONS["red-bull-total-zero"]["expect"])
    updated_at = expect.pop("updated_at")
    photo = {"image": "a/red-bull-total-zero.jpg", "compressed_image": "b/compressed_red-bull-total-zero.jpg"}
    product = Product.objects.create(slug="red-bull-total-zero", full_description="Old text", **photo, **expect)
    Product.objects.filter(pk=product.pk).update(updated_at=updated_at)
    migration.correct_pages(apps, None)
    product.refresh_from_db()
    assert not product.image and not product.compressed_image
    migration.restore_pages(apps, None)
    product.refresh_from_db()
    assert (product.image.name, product.compressed_image.name) == tuple(photo.values())
    assert product.data == {}


def test_red_bull_zero_net_carbs():
    carbs, erythritol, net = map(int, re.search(r"\| (\d+) g \| (\d+) g \| (\d+) g \|", migration.ZERO).groups())
    assert carbs - erythritol == net == 2
    assert "about 2 g of net carbs" in CORRECTIONS["red-bull-total-zero"]["short_description"]


@pytest.mark.parametrize("slug", BODIES)
def test_pages_render(slug):
    html = markdown(BODIES[slug])
    assert html.count("<table>") == len(re.findall(r"^\|[-|]+\|$", BODIES[slug], re.M))
    assert "{" not in html and "amzn.to" not in html
    assert not re.search(r"\*(Correction|Update)", html)
