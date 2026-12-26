"""Rank food pages for the search box."""

import difflib
import re
import unicodedata

from django.db.models import Q

MIN_LENGTH = 3
LIMIT = 10
TEXT_LIMIT = 5
# People type whole questions into a box on a site called Is It Keto.
QUESTION = re.compile(r"^(?:is|are|can i (?:eat|have|drink))\s+(.+?)(?:\s+(?:on\s+)?keto(?:[\s-]+friendly)?)?\s*\?*$", re.I)


def clean_query(query):
    query = " ".join(query.split())
    question = QUESTION.match(query)
    return question[1] if question else query


def _singular(word):
    if len(word) <= 3 or word.endswith(("ss", "us")):  # "hummus" is not a plural.
        return word
    if len(word) > 4 and word.endswith("ies"):  # Not "pies".
        return word[:-3] + "y"
    if len(word) > 4 and word.endswith("ie"):  # So "cookie" matches "cookies".
        return word[:-2] + "y"
    if word.endswith(("oes", "ches", "shes", "xes", "sses")):
        return word[:-2]
    return word[:-1] if word.endswith("s") else word


def words(text):
    """Split into plain, singular words, so "Jalapeños" and "jalapeno" are the same."""
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode().lower()
    return [_singular(word) for word in re.findall(r"[a-z0-9]+", re.sub(r"['’]", "", text))]


def _without_brand(name):
    return re.split(r"\s+by\s+", name, flags=re.I)[0]


def _rank(wanted, name):
    """Return a sort key, lowest first, or None if the name does not match."""
    found = words(name)
    if found == wanted:
        kind = 0
    elif all(word in found for word in wanted):
        kind = 1
    elif all(word in found for word in wanted[:-1]) and any(word.startswith(wanted[-1]) for word in found):
        kind = 2  # The last word may still be half typed.
    elif len(wanted) == 1 and len(wanted[0]) >= 5 and any(word.endswith(wanted[0]) for word in found):
        kind = 3  # "pasta" in "NuPasta".
    else:
        return None
    # For "cheese", "Cheddar Cheese" is a better answer than a longer name or a brand that contains the word.
    food = words(_without_brand(name))
    return kind, not all(word in food for word in wanted), " by " in name.lower(), len(found)


def _match_names(wanted, query, products):
    ranked = []
    for product in products:
        rank = _rank(wanted, product["name"])
        if rank:
            name = product["name"].lower()
            # "Egg" and "Eggs" are separate pages. Put the one that was typed first.
            ranked.append((rank, name != query.lower(), name, product))
    ranked.sort(key=lambda item: item[:3])
    return [{**product, "match": "name" if rank[0] else "exact"} for rank, _, _, product in ranked[:LIMIT]]


def _fix_typos(wanted, products):
    """Replace unknown words with a very similar word from a food name. Short words and brands are left alone."""
    known = {word for product in products for word in words(_without_brand(product["name"]))}
    fixed = []
    for word in wanted:
        close = [] if word in known or len(word) < 5 else difflib.get_close_matches(word, known, n=1, cutoff=0.85)
        fixed.append(close[0] if close else word)
    return fixed


def search_foods(queryset, query):
    """Return up to ten foods as dicts with name, slug and match.

    match is "exact" when the food is what was typed, "name" when its name contains the words, "spelling" when it
    contains a similar word, and "text" when no name matches and only the page text mentions the phrase.
    """
    query = clean_query(query)
    wanted = words(query)
    if len(query) < MIN_LENGTH or not wanted:
        return []
    products = list(queryset.values("name", "slug"))
    foods = _match_names(wanted, query, products)
    if foods:
        return foods

    fixed = _fix_typos(wanted, products)
    if fixed != wanted:
        foods = _match_names(fixed, query, products)
        if foods:
            return [{**food, "match": "spelling"} for food in foods]

    mentions = queryset.filter(Q(short_description__icontains=query) | Q(full_description__icontains=query))
    return [{**food, "match": "text"} for food in mentions.order_by("name").values("name", "slug")[:TEXT_LIMIT]]
