import re

import pytest
from django.urls import reverse

from core import views
from core.models import Product
from core.search import clean_query, stem, words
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
    "Hummus",
    "NuPasta",
    "Quest Protein Cookie",
    "Scallions",
    "French Fries",
    "Lily's Chocolate",
    "Polyglycitol syrup",
    "Kidney Beans",
    "Acorn Squash",
    "Sushi",
    "Sugar",
    "Apples",
    "Maple Syrup",
    "Gum by Super Bubble",
    "Collagen Peptides by Live Conscious",
]


class FakeLogger:
    def __init__(self, logs):
        self.logs = logs

    def info(self, event, **values):
        self.logs.append(values)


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


@pytest.mark.parametrize(
    "query, first, match",
    [
        ("cucum", "Cucumbers", "name"),
        ("hummu", "Hummus", "name"),
        ("pasta", "NuPasta", "name"),
        ("quest protein cookies", "Quest Protein Cookie", "exact"),
        ("quest protein cooki", "Quest Protein Cookie", "exact"),
        ("strawberri", "Strawberries", "exact"),
        ("strawberr", "Strawberries", "name"),
        ("cucumeber", "Cucumbers", "spelling"),
        ("strawbery", "Strawberries", "spelling"),
        ("pomalo", "Pomelos", "spelling"),
        ("poly", "Polyglycitol syrup", "name"),
        ("french fry", "French Fries", "exact"),
        ("fry", "French Fries", "name"),
        ("lily chocolate", "Lily's Chocolate", "exact"),
        ("kidny beans", "Kidney Beans", "spelling"),
        ("acorn suash", "Acorn Squash", "spelling"),
        ("suger", "Sugar", "spelling"),
        ("aples", "Apples", "spelling"),
    ],
)
def test_half_typed_and_misspelled_words(search, query, first, match):
    food = search(query)[0]
    assert (food["name"], food["match"]) == (first, match)


def test_spelling_guesses_ignore_brands_and_loose_matches(search):
    """These used to list "Collagen Peptides by Live Conscious" and "Scallions"."""
    assert search("couscous") == []
    assert search("scallop") == []
    assert search("liver") == []


def test_page_text_is_used_only_when_no_name_matches(search):
    assert search("miso soup") == [{"name": "Tempeh", "slug": "tempeh", "match": "text"}]


@pytest.mark.parametrize("query", ["", "  ", "eg", "???", "is it keto", "oat milk"])
def test_no_results(search, query):
    assert search(query) == []


def test_searches_are_logged_with_the_number_of_results(search, monkeypatch):
    logs = []
    monkeypatch.setattr(views, "logger", FakeLogger(logs))
    search("oat milk")
    search("eggs" * 100)
    assert logs[0] == {"query": "oat milk", "results": 0, "match": None}
    assert len(logs[1]["query"]) == 100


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
    for one, many in [("berry", "berries"), ("peach", "peaches"), ("radish", "radishes"), ("glass", "glasses"), ("cookie", "cookies"), ("pie", "pies"), ("fry", "fries"), ("lily", "lilys")]:
        assert stem(one) == stem(many)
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
