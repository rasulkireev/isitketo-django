"""Move net carbs next to the serving in the Metamucil table, because phones cut off the last column."""

import re

from django.db import migrations

OLD_HEADER = "| Metamucil | Serving | Carbs | Fiber | Net carbs |"
NEW_HEADER = "| Metamucil | Serving | Net carbs | Carbs | Fiber |"
ROW = re.compile(r"^(\| [^|\n]+ \| [^|\n]+ \|) (\d+ g) \| (\d+ g) \| (\d+ g) \|$", re.M)


def _change(apps, old, new, order):
    product = apps.get_model("core", "Product").objects.filter(slug="metamucil").first()
    if product is None or old not in product.full_description:
        return
    text = product.full_description.replace(old, new, 1)
    product.full_description = ROW.sub(order, text)
    product.save()


def net_carbs_first(apps, schema_editor):
    _change(apps, OLD_HEADER, NEW_HEADER, r"\1 \4 | \2 | \3 |")


def net_carbs_last(apps, schema_editor):
    _change(apps, NEW_HEADER, OLD_HEADER, r"\1 \3 | \4 | \2 |")


class Migration(migrations.Migration):
    dependencies = [("core", "0020_ryl_tea_bang_metamucil_and_gum")]

    operations = [migrations.RunPython(net_carbs_first, net_carbs_last)]
