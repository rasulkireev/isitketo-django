"""Rank food pages for the search box."""

import difflib
import re
import unicodedata

from django.db.models import Q

MIN_LENGTH = 3
LIMIT = 10
TEXT_LIMIT = 5
# People type whole questions into a box on a site called Is It Keto.
QUESTION = re.compile(
    r"^(?:is|are|can i (?:eat|have|drink))\s+(.+?)(?:\s+(?:on\s+)?keto(?:[\s-]+friendly)?)?\s*\?*$", re.I
)

# These words alone do not name a food, although other names contain them.
COMPANY_WORDS = {"the", "co", "company"}

# Other names for foods that have a page: "brinjal" used to find nothing.
OTHER_NAMES = {
    "aubergine": "eggplant",
    "balsamic": "vinegar",
    "balsamic vinegar": "vinegar",
    "beetroot": "beets",
    "bhindi": "okra",
    "bitter gourd": "bitter-melon",
    "brinjal": "eggplant",
    "broad beans": "fava-beans",
    "butter beans": "lima-beans",
    "carambola": "star-fruit",
    "coca cola zero sugar": "coke-zero",
    "coke zero sugar": "coke-zero",
    "courgette": "zucchini",
    "distilled vinegar": "vinegar",
    "edamame beans": "edamame",
    "four fruits preserves": "jam",
    "fruit preserves": "jam",
    "groundnuts": "peanuts",
    "hen of the woods": "maitake-mushrooms",
    "iceberg lettuce": "lettuce",
    "jambolan": "java-plums",
    "jamun": "java-plums",
    "jelly": "jam",
    "karela": "bitter-melon",
    "lotus biscoff": "biscoff-cookies",
    "lotus biscoff cookies": "biscoff-cookies",
    "lotus biscuits": "biscoff-cookies",
    "mangetout": "snow-peas",
    "pak choi": "bok-choy",
    "pasta sauce": "marinara-sauce",
    "pitaya": "dragon-fruit",
    "prawns": "shrimp",
    "red bull total zero": "red-bull-total-zero",
    "red wine vinegar": "vinegar",
    "rice vinegar": "vinegar",
    "rocket": "arugula",
    "romaine lettuce": "lettuce",
    "snap peas": "snow-peas",
    "spaghetti sauce": "marinara-sauce",
    "speculoos": "biscoff-cookies",
    "spring onions": "scallions",
    "sugar snap peas": "snow-peas",
    "swede": "rutabaga",
    "tapioca pearls": "tapioca-flour",
    "tapioca starch": "tapioca-flour",
    "the ryl co": "ryl-iced-tea",
    "the ryl company": "ryl-iced-tea",
    "tomato sauce": "marinara-sauce",
    "white vinegar": "vinegar",
    "white wine vinegar": "vinegar",
}


def clean_query(query):
    query = " ".join(query.split())
    question = QUESTION.match(query)
    return question[1] if question else query


def words(text):
    """Split into plain words, so "Jalapeños" and "jalapenos" are the same."""
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode().lower()
    return re.findall(r"[a-z0-9]+", re.sub(r"['’]", "", text))


def stem(word):
    """Give singular and plural forms the same ending: "berry" and "berries", "cookie" and "cookies"."""
    if len(word) > 4 and word.endswith("ies"):  # Not "pies".
        return word[:-2]
    if word.endswith(("oes", "ches", "shes", "xes", "sses")):
        return word[:-2]
    if len(word) > 3 and word.endswith("s") and not word.endswith(("ss", "us")):  # "hummus" is not a plural.
        word = word[:-1]
    if len(word) > 4 and word.endswith("ie"):
        return word[:-1]
    return re.sub(r"(?<=[^aeiou])y$", "i", word)


def _without_brand(name):
    return re.split(r"\s+by\s+", name, flags=re.I)[0]


def _rank(typed, name):
    """Return a sort key, lowest first, or None if the name does not match."""
    found = words(name)
    stems = [stem(word) for word in found]
    wanted = [stem(word) for word in typed]
    complete = [word in stems for word in wanted]
    last = typed[-1]
    if stems == wanted:
        kind = 0
    elif all(complete):
        kind = 1
    elif all(complete[:-1]) and any(word.startswith(last) for word in found):
        kind = 2  # The last word may still be half typed.
    elif len(typed) == 1 and len(wanted[0]) >= 5 and any(word.endswith(wanted[0]) for word in stems):
        kind = 3  # "pasta" in "NuPasta".
    else:
        return None
    # For "cheese", "Cheddar Cheese" is a better answer than a longer name or a brand that contains the word.
    food = [stem(word) for word in words(_without_brand(name))]
    return kind, not all(word in food for word in wanted), " by " in name.lower(), len(found)


def _match_names(typed, query, products):
    ranked = []

    def add(name, product, is_other_name):
        rank = _rank(typed, name)
        if rank is None:
            return
        if is_other_name and rank[0] > 1 and len(query) < max(5, len(name) * 2 / 3):
            return  # "Pita" is bread, not the start of "pitaya". Wait until most of the name is there.
        # A half-typed other name comes after foods that really have the word in their name.
        # "Egg" and "Eggs" are separate pages. Put the one that was typed first.
        name = name.lower()
        ranked.append(((is_other_name and rank[0] > 0, rank, name != query.lower(), name), product))

    for product in products:
        add(product["name"], product, False)
    pages = {product["slug"]: product for product in products}
    for other_name, slug in OTHER_NAMES.items():
        if slug in pages and not COMPANY_WORDS.issuperset(typed):
            add(other_name, pages[slug], True)
    ranked.sort(key=lambda item: item[0])
    foods = {}
    for (_, rank, _, _), product in ranked:
        foods.setdefault(product["slug"], {**product, "match": "name" if rank[0] else "exact"})
    return list(foods.values())[:LIMIT]


def _closest(word, known, foods):
    """Return a very similar known word, or the word itself. A loose match needs the same length and start."""
    options = []
    for form in {word, stem(word)}:
        for close in difflib.get_close_matches(form, known, n=10, cutoff=0.8):
            ratio = difflib.SequenceMatcher(None, close, form).ratio()
            if ratio >= 0.85 or (len(close) == len(form) and close[:2] == form[:2]):
                options.append((ratio, close in foods, close))  # "suger" is "Sugar" before "Super Bubble".
    return max(options)[2] if options else word


def _fix_typos(typed, products):
    """Replace unknown words with similar words from food names. Short words and brands are left alone."""
    pages = {product["slug"] for product in products}
    names = [words(_without_brand(product["name"])) for product in products]
    names += [words(other_name) for other_name, slug in OTHER_NAMES.items() if slug in pages]
    stems = {stem(word) for name in names for word in name}
    known = stems | {word for name in names for word in name}
    foods = {form for name in names if len(name) == 1 for form in (name[0], stem(name[0]))}
    return [word if len(word) < 5 or stem(word) in stems else _closest(word, known, foods) for word in typed]


def search_foods(queryset, query):
    """Return up to ten foods as dicts with name, slug and match.

    match is "exact" when the food is what was typed, also under another name, "name" when its name contains the words,
    "spelling" when it contains a similar word, and "text" when no name matches and only the page text mentions the
    phrase.
    """
    query = clean_query(query)
    typed = words(query)
    if len(query) < MIN_LENGTH or not typed:
        return []
    products = list(queryset.values("name", "slug"))
    foods = _match_names(typed, query, products)
    if foods:
        return foods

    fixed = _fix_typos(typed, products)
    if fixed != typed:
        foods = _match_names(fixed, query, products)
        if foods:
            return [{**food, "match": "spelling"} for food in foods]

    mentions = queryset.filter(Q(short_description__icontains=query) | Q(full_description__icontains=query))
    return [{**food, "match": "text"} for food in mentions.order_by("name").values("name", "slug")[:TEXT_LIMIT]]
