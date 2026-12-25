import re

import pytest
from django.urls import reverse
from structlog.testing import capture_logs

from core.models import Product
from core.search import clean_query, words
from core.test_fruit_post import render_block

FOODS = [
    "Easy Keto Scotch Eggs by Real Appeal",
    "Eggs",
    "Egg",
    "Eggplant",
    "Fix & Fogg Peanut Butter",
    "Peanut Butter",
    "Peanut Butter Cups with White Chocolate by Reese's",
    "Carrot Cake by Cheesecake Factory",
    "2% Extra Sharp Cheddar Cheese by Cracker Barrel",
    "Cheddar Cheese",
    "Cucumbers",
    "Pomelos",
    "Strawberries",
    "Tomatoes",
    "Jalapeño peppers",
    "Tamarind",
]


@pytest.fixture
def search(client, db):
    for number, name in enumerate(FOODS):
        Product.objects.create(name=name, slug=f"food-{number}", rating=3, short_description="Text.")
    Product.objects.create(name="Tempeh", slug="tempeh", short_description="Text.", full_description="Like miso soup.")

    def run(query):
        return client.get(reverse("search_products"), {"query": query}).json()

    return run


@pytest.mark.parametrize(
    "query, first",
    [
        ("eggs", "Eggs"),
        ("egg", "Egg"),
        ("EGGS ", "Eggs"),
        ("peanut butter", "Peanut Butter"),
        ("pomelo", "Pomelos"),
        ("strawberry", "Strawberries"),
        ("tomato", "Tomatoes"),
        ("cucumbers", "Cucumbers"),
        ("jalapeno peppers", "Jalapeño peppers"),
        ("is tamarind keto?", "Tamarind"),
        ("are eggs keto friendly", "Eggs"),
    ],
)
def test_the_food_that_was_typed_comes_first(search, query, first):
    food = search(query)[0]
    assert (food["name"], food["match"]) == (first, "exact")


def test_short_names_come_before_brands_and_other_foods(search):
    assert [food["name"] for food in search("cheese")] == [
        "Cheddar Cheese",
        "2% Extra Sharp Cheddar Cheese by Cracker Barrel",
        "Carrot Cake by Cheesecake Factory",
    ]
    assert {food["match"] for food in search("cheese")} == {"name"}


@pytest.mark.parametrize("query, first", [("cucum", "Cucumbers"), ("cucumeber", "Cucumbers"), ("strawbery", "Strawberries")])
def test_half_typed_and_misspelled_words_are_not_exact(search, query, first):
    food = search(query)[0]
    assert (food["name"], food["match"]) == (first, "name")


def test_page_text_is_used_only_when_no_name_matches(search):
    assert search("miso soup") == [{"name": "Tempeh", "slug": "tempeh", "match": "text"}]


@pytest.mark.parametrize("query", ["", "  ", "eg", "???", "is it keto", "oat milk"])
def test_no_results(search, query):
    assert search(query) == []


def test_searches_are_logged_with_the_number_of_results(search):
    with capture_logs() as logs:
        search("oat milk")
    assert [(log["query"], log["results"]) for log in logs if log["event"] == "User Search Initiated"] == [("oat milk", 0)]


@pytest.mark.parametrize(
    "query, cleaned",
    [
        ("Is guava keto friendly?", "guava"),
        ("can i eat rice on keto", "rice"),
        ("are figs keto-friendly", "figs"),
        ("keto bread", "keto bread"),
        ("isomalt", "isomalt"),
    ],
)
def test_questions_are_reduced_to_the_food(query, cleaned):
    assert clean_query(query) == cleaned


def test_plural_forms_match_singular_forms():
    for one, many in [("berry", "berries"), ("peach", "peaches"), ("radish", "radishes"), ("glass", "glasses")]:
        assert words(one) == words(many)
    assert words("Reese's") == words("reeses")


def test_home_page_search_form(rf):
    html = render_block(rf, "pages/home.html", "content", other_keto_foods=[])
    assert html.count("<h1") == 1
    assert 'data-action="submit->search#submit"' in html
    assert reverse("product_categories") in html


def test_home_page_describes_the_site(rf):
    html = render_block(rf, "pages/home.html", "meta")
    description = re.search(r'name="description" content="([^"]+)"', html)[1]
    assert len(description) <= 160
    assert html.count('rel="canonical"') == 1
