from importlib import import_module

import pytest
from django.apps import apps
from django.template import Context
from django.template.loader import get_template
from django.template.loader_tags import BlockNode
from django.urls import reverse

from core.models import BlogPost, Product
from core.templatetags.markdown_extras import markdown

migration = import_module("core.migrations.0008_add_fruit_portions_post")


def render_block(rf, template_name, block_name, **context):
    """Render one block, because CI does not build the assets the full page needs."""
    template = get_template(template_name).template
    block = next(node for node in template.nodelist.get_nodes_by_type(BlockNode) if node.name == block_name)
    context = Context({"request": rf.get("/"), **context})
    with context.bind_template(template):
        return block.render(context)


# The test database runs every migration, so the post is already there. The food pages are not.
@pytest.mark.django_db
def test_post_is_published_once_and_can_be_removed():
    assert BlogPost.objects.filter(slug=migration.SLUG).count() == 1
    migration.publish(apps, None)
    assert BlogPost.objects.filter(slug=migration.SLUG).count() == 1
    migration.unpublish(apps, None)
    assert not BlogPost.objects.filter(slug=migration.SLUG).exists()


@pytest.mark.django_db
def test_removal_keeps_a_post_that_was_edited():
    BlogPost.objects.filter(slug=migration.SLUG).update(content="Edited by a person.")
    migration.unpublish(apps, None)
    assert BlogPost.objects.get(slug=migration.SLUG).content == "Edited by a person."


@pytest.mark.django_db
@pytest.mark.parametrize("slug", migration.CORRECTIONS)
def test_correction_applies_and_reverses(slug):
    new = migration.CORRECTIONS[slug]
    values = {k: v for k, v in new["expect"].items() if k != "updated_at"}
    food = Product.objects.create(slug=slug, name=slug, full_description="Old text", data={}, **values)
    Product.objects.filter(pk=food.pk).update(updated_at=new["expect"]["updated_at"])

    migration.publish(apps, None)
    food.refresh_from_db()
    assert food.full_description == new["full_description"]
    assert len(food.short_description) <= 160  # Longer answers are cut off in the meta description.

    migration.unpublish(apps, None)
    food.refresh_from_db()
    assert food.full_description == "Old text"
    assert food.short_description == values["short_description"]
    assert food.data == {}


def test_portions_match_the_net_carb_figures():
    for name, _, grams, _, net, _ in migration.FRUITS:
        assert 4.6 <= grams * float(net) / 100 <= 5.4, name
    assert [float(row[4]) for row in migration.FRUITS] == sorted(float(row[4]) for row in migration.FRUITS)


def test_post_renders_the_whole_table():
    assert len(migration.POST["description"]) <= 160
    assert f"of {len(migration.FRUITS)} fruits" in migration.POST["description"]
    html = markdown(migration.CONTENT)
    assert html.count("<tr>") == len(migration.FRUITS) + 1
    assert html.count("<li>") == 3


@pytest.mark.django_db
def test_post_shows_its_date(rf):
    post = BlogPost.objects.get(slug=migration.SLUG)
    html = render_block(rf, "blog/blog_post.html", "content", blog_post=post)
    assert f'<time datetime="{post.created_at.isoformat()}">' in html


@pytest.mark.parametrize("category, linked", [("fruits", True), ("Fruits", True), ("Vegetables", False)])
def test_only_fruit_pages_link_to_the_post(rf, category, linked):
    product = Product(name="Food", slug="food", category=category, rating=3)
    html = render_block(rf, "products/product_details.html", "content", object=product)
    assert (reverse("blog_post", args=[migration.SLUG]) in html) is linked
