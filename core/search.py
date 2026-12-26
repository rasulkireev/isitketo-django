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


def _stem(word):
    """Drop plural endings. "berry", "berries" and the half-typed "berri" all become "berri"."""
    if len(word) <= 3 or word.endswith(("ss", "us")):  # "hummus" is not a plural.
        return word
    if len(word) > 4 and word.endswith(("ies", "ie")):  # Not "pies".
        return word.removesuffix("s")[:-1]
    if word.endswith(("oes", "ches", "shes", "xes", "sses")):
        return word[:-2]
    if re.search(r"[^aeiou]y$", word):
        return word[:-1] + "i"
    return word.removesuffix("s")


def words(text):
    """Split into plain word stems, so "Jalapeños" and "jalapeno" are the same."""
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode().lower()
    return [_stem(word) for word in re.findall(r"[a-z0-9]+", re.sub(r"['’]", "", text))]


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


def _similar(word, known):
    """Return the closest known word, or None. A loose match must have the same length and the same start."""
    for close in difflib.get_close_matches(word, known, n=5, cutoff=0.8):
        if difflib.SequenceMatcher(None, close, word).ratio() >= 0.85:
            return close
        if len(close) == len(word) and close[:2] == word[:2]:
            return close
    return None


def _fix_typos(wanted, products):
    """Replace unknown words with a very similar word from a food name. Short words and brands are left alone."""
    names = [words(_without_brand(product["name"])) for product in products]
    known = {word for name in names for word in name}
    foods = {name[0] for name in names if len(name) == 1}  # Try these first: "suger" is "Sugar", not "Super Bubble".
    return [
        word if word in known or len(word) < 5 else _similar(word, foods) or _similar(word, known) or word
        for word in wanted
    ]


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
