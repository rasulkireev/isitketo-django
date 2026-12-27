"""One public address for each food category.

Foods imported in 2024 have lowercase categories ("fruits"). Newer foods use ``FoodCategory`` ("Fruits"). Both spellings
are in the database, so compare categories without case and link to one address.
"""

# Categories stored in both spellings. Food pages and search engines already use the lowercase address.
LOWERCASE_ADDRESSES = {"beverages", "fruits", "other", "snacks", "vegetables"}


def public_category(category):
    lowered = category.lower()
    return lowered if lowered in LOWERCASE_ADDRESSES else category
