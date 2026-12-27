"""One public address for each food category.

Foods imported in 2024 have lowercase categories ("fruits"). Newer foods use ``FoodCategory`` ("Fruits"). Both spellings
are in the database, so compare categories without case and link to one address.
"""

from core.choices import FoodCategory

# Categories stored in both spellings. Food pages and search engines already use the lowercase address.
LOWERCASE_ADDRESSES = {"beverages", "fruits", "other", "snacks", "vegetables"}
ADDRESSES = {
    category.value.lower(): category.value
    for category in FoodCategory
    if category.value.lower() not in LOWERCASE_ADDRESSES
}


def public_category(category):
    """Return the same address for every spelling. Categories outside ``FoodCategory`` are lowercase."""
    lowered = category.lower()
    return ADDRESSES.get(lowered, lowered)
