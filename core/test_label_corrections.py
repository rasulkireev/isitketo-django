import json
import re
from importlib import import_module

import pytest
from django.apps import apps
from django.template import Context
from django.template.loader import get_template
from django.template.loader_tags import BlockNode

from core.models import BlogPost, Product

migration = import_module("core.migrations.0007_correct_propel_and_snickers_protein")


def make_product(slug, **overrides):
    values = {"name": slug, "full_description": "Old text", **migration.CORRECTIONS[slug]["expect"], **overrides}
    updated_at = values.pop("updated_at")
    product = Product.objects.create(slug=slug, data={"food_id": "1"}, **values)
    Product.objects.filter(pk=product.pk).update(updated_at=updated_at)  # save() would set the current time.
    product.refresh_from_db()
    return product


def structured_data(rf, template_name, **context):
    """Render only the schema block, because CI does not build the assets the full page needs."""
    template = get_template(template_name).template
    block = next(node for node in template.nodelist.get_nodes_by_type(BlockNode) if node.name == "schema")
    context = Context({"request": rf.get("/"), **context})
    with context.bind_template(template):
        html = block.render(context)
    return json.loads(re.search(r"<script[^>]*>(.*)</script>", html, re.DOTALL).group(1))


@pytest.mark.django_db
@pytest.mark.parametrize("slug", migration.CORRECTIONS)
def test_correction_applies_and_reverses(slug):
    new = migration.CORRECTIONS[slug]
    product = make_product(slug)
    old_name, old_update = product.name, product.updated_at

    migration.correct_answers(apps, None)
    product.refresh_from_db()
    assert all(getattr(product, field) == value for field, value in new.items() if field != "expect")
    assert product.rating == new["expect"]["rating"]
    assert product.data["food_id"] == "1"
    assert product.updated_at > old_update
    assert len(product.short_description) <= 160  # Longer answers are cut off in the meta description.

    migration.restore_answers(apps, None)
    product.refresh_from_db()
    assert product.name == old_name
    assert product.short_description == new["expect"]["short_description"]
    assert product.full_description == "Old text"
    assert product.data == {"food_id": "1"}


@pytest.mark.django_db
def test_correction_never_overwrites_a_later_edit():
    product = make_product("propel")
    product.full_description = "Edited by a person."
    product.save()
    migration.correct_answers(apps, None)
    product.refresh_from_db()
    assert product.full_description == "Edited by a person."
    assert product.short_description == migration.CORRECTIONS["propel"]["expect"]["short_description"]


@pytest.mark.django_db
def test_reversing_never_overwrites_a_later_edit():
    product = make_product("propel")
    migration.correct_answers(apps, None)
    Product.objects.filter(pk=product.pk).update(full_description="Edited by a person.")
    migration.restore_answers(apps, None)
    product.refresh_from_db()
    assert product.full_description == "Edited by a person."


@pytest.mark.django_db
def test_food_page_structured_data_is_valid(rf):
    product = make_product("propel", name='The "Best" Water', short_description="It's fine.\nReally.")
    data = structured_data(rf, "products/product_details.html", object=product)
    assert data["headline"] == 'Is The "Best" Water Keto Friendly?'
    assert data["description"] == "Answer: It's fine.\nReally."
    assert data["dateModified"] == product.updated_at.isoformat()


@pytest.mark.django_db
def test_blog_structured_data_is_valid(rf):
    post = BlogPost.objects.create(
        title='Is "Zero" & Keto the same?',
        description="It's not.",
        slug="zero",
        tags="",
        content='Line "one"\n\nLine two',
    )
    data = structured_data(rf, "blog/blog_post.html", blog_post=post)
    assert data["headline"] == post.title
    assert data["articleBody"] == post.content
    assert "&subtitle=It%27s%20not." in data["image"]
