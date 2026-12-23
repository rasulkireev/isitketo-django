"""Helpers for data migrations that correct the text of existing food pages.

A correction is a dict keyed by product slug::

    {"expect": {field: current live value}, field: new value, ...}

A page is changed only while it still has the values in ``expect``. Include the live ``updated_at``
(the sitemap shows it), so that any later edit, even one to the body alone, is never overwritten. The previous values are kept in ``Product.data`` under ``backup_key``. Applied
migrations import these helpers, so keep their behaviour stable.
"""


def _fields(new):
    return [field for field in new if field != "expect"]


def apply_corrections(product_model, corrections, backup_key):
    for slug, new in corrections.items():
        product = product_model.objects.filter(slug=slug).first()
        if product is None:
            continue
        if any(getattr(product, field) != value for field, value in new["expect"].items()):
            print(f"\n  Skipped {slug}: the page changed after the correction was written.")
            continue
        backup = {field: getattr(product, field) for field in _fields(new)}
        product.data = {**(product.data or {}), backup_key: backup}
        for field in _fields(new):
            setattr(product, field, new[field])
        product.save()


def restore_corrections(product_model, corrections, backup_key):
    for product in product_model.objects.filter(slug__in=corrections):
        new = corrections[product.slug]
        data = dict(product.data or {})
        backup = data.pop(backup_key, None)
        if backup is None:
            continue
        if any(getattr(product, field) != new[field] for field in _fields(new)):
            print(f"\n  Kept {product.slug}: the page was edited after the correction.")
            continue
        for field, value in backup.items():
            setattr(product, field, value)
        product.data = data
        product.save()
