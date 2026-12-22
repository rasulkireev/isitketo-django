"""Correct food pages whose keto answer or carb figures were wrong.

Sources, all read on 2026-12-22:
- Tamarinds, raw: USDA FoodData Central 167763 (62.5 g carbs, 5.1 g fiber per 100 g).
- Dragon fruit: USDA FoodData Central 2709234 (16.24 g carbs, 1.8 g fiber per 100 g). The old
  figure came from 1871770, a dried product (82.1 g carbs, 1.8 g fiber per 100 g).
- Rum, 80 proof: USDA FoodData Central 174817 (0 g carbs).
- Sugar-free Halls: DailyMed labels for Honey Lemon, Cherry and Mountain Menthol.

Each row is changed only while it still shows the wrong text read on that date, so a later
edit is never overwritten. The previous values stay in ``data``. Reversing restores them, unless
the page was edited after the correction.
"""

from django.db import migrations

BACKUP_KEY = "before_0006_correction"
USDA = "https://fdc.nal.usda.gov/food-details/{}/nutrients"
DAILYMED = "https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid={}"

TAMARIND = f"""Raw tamarind pulp has 62.5 g of carbs and 5.1 g of fiber per 100 g. That leaves **57.4 g of net carbs**, according to [USDA FoodData Central]({USDA.format(167763)}).

| Raw tamarind pulp | Net carbs |
|---|---|
| 2 g (one small pod) | 1.1 g |
| 10 g | 5.7 g |
| 100 g | 57.4 g |

### Can you cook with tamarind on keto?

A small amount can work as a flavoring. If you use 10 g of raw pulp in a dish that serves four, each plate gets about 1.4 g of net carbs. Weigh it, because the carbs add up quickly.

Paste, concentrate, candy and drinks all differ from the raw fruit, and some have added [sugar](/sugar). Check the label for the serving size and total carbs.

For a sour flavor with fewer carbs, try a squeeze of [lime](/limes).

*Correction, December 22, 2026: this page used to call tamarind a great fit for keto. That answer was based on half of one 2 g pod.*
"""

DRAGON_FRUIT = f"""Fresh dragon fruit has 16.2 g of carbs and 1.8 g of fiber per 100 g. That leaves **14.4 g of net carbs**, according to [USDA FoodData Central]({USDA.format(2709234)}).

| Dragon fruit | Net carbs |
|---|---|
| Fresh, 25 g (a few small cubes) | 3.6 g |
| Fresh, 100 g | 14.4 g |
| Fresh, 200 g | 28.9 g |
| Dried, 28 g (1 oz) | 22.5 g |

Dried dragon fruit is far more concentrated than fresh. The dried figure comes from [one packaged product]({USDA.format(1871770)}), so check the label on yours.

### Using dragon fruit in a keto recipe

Treat it as a garnish. A few small cubes on top of unsweetened yogurt or chia pudding add color for about 3.6 g of net carbs. A smoothie or bowl made mostly of dragon fruit will not stay low in carbs.

### Lower-carb fruit

- [Raspberries](/raspberries)
- [Blackberries](/blackberries)
- [Strawberries](/strawberries)
- [Avocados](/avocados)

*Correction, December 22, 2026: this page used to give the carbs for 1 oz of dried dragon fruit without saying it was dried.*
"""

HALLS = f"""Sugar-free Halls are sweetened mainly with [isomalt](/isomalt), a sugar alcohol. The other sweeteners depend on the flavor:

| Flavor | Sweeteners on the label |
|---|---|
| [Honey Lemon]({DAILYMED.format("5d56ccd2-1c28-4750-9454-44809091ad2f")}) | Isomalt, sucralose |
| [Cherry]({DAILYMED.format("ea8dfe96-f6a4-4172-bf9e-ae3cf606ff50")}) | Isomalt, aspartame, acesulfame potassium |
| [Mountain Menthol]({DAILYMED.format("509f233e-ff01-8927-e063-6394a90a9929")}) | Isomalt, aspartame, acesulfame potassium |

### How many carbs are in a drop?

These labels list 5 calories or fewer per drop, but they do not list carbs. We cannot give you an exact net carb count. Isomalt is a carbohydrate that the body only partly absorbs, so sugar-free does not mean carb-free.

### What to watch

- **Amount.** Some of these labels warn that excessive consumption may have a laxative effect. Follow the directions on the package.
- **Aspartame.** Flavors with [aspartame](/aspartame) contain phenylalanine, which matters if you have phenylketonuria (PKU).
- **The right bag.** Regular Halls are a different product and are not sugar-free.

*Correction, December 22, 2026: this page used to say these drops contain maltitol and sorbitol and have zero carbs. The labels above do not support either claim.*
"""


def rum_body(record, wrong):
    return f"""The nutrition record behind this page lists {record}

For comparison, [USDA FoodData Central]({USDA.format(174817)}) lists 0 g of carbs for plain 80-proof rum. We could not find a nutrition label published by Captain Morgan, so treat our figure as approximate.

### What to watch

- **Mixers.** Regular cola and juice add sugar. Soda water and diet cola add little or none.
- **Alcohol.** Low in carbs does not mean no effect. Your body burns alcohol before fat, so a drink can slow fat burning for a while.
- **Other flavors.** Flavored rums and premixed cans can contain more sugar, so check each one.

*Correction, December 22, 2026: the short answer on this page used to say this rum has {wrong} of carbs. That did not match our own nutrition record.*
"""


CORRECTIONS = {
    "tamarind": {
        "expect": {"rating": 5, "short_description": "Tamarind is a great fit for the keto diet."},
        "rating": 2,
        "short_description": (
            "Tamarind is not keto-friendly. The raw pulp has about 57 g of net carbs per 100 g, "
            "so use only a small amount for flavor."
        ),
        "full_description": TAMARIND,
    },
    "dragon-fruit": {
        "expect": {
            "rating": 1,
            "short_description": "Dragon fruit is not keto, as it contains an enormous amount of carbs.",
        },
        "rating": 2,
        "short_description": (
            "Dragon fruit is not a good fit for keto. Fresh dragon fruit has about 14 g of net carbs per 100 g, "
            "and dried dragon fruit has far more."
        ),
        "full_description": DRAGON_FRUIT,
    },
    "sugar-free-cough-drops-by-halls": {
        "expect": {
            "rating": 4,
            "short_description": (
                "Sugar-free Halls cough drops are not ideal for keto. While sugar-free, they contain maltitol and "
                "sorbitol, sugar alcohols that can impact blood sugar and ketosis. Use sparingly if needed, but "
                "better alternatives exist for strict keto dieters."
            ),
        },
        "rating": 4,
        "short_description": (
            "Sugar-free Halls can fit a keto diet in small amounts. They have 5 calories or fewer per drop and are "
            "sweetened with isomalt, a sugar alcohol, not sugar."
        ),
        "full_description": HALLS,
    },
    "original-spiced-rum-1-oz-by-captain-morgan": {
        "expect": {
            "rating": 4,
            "short_description": (
                "Original Spiced Rum by Captain Morgan is not keto-friendly. It contains 11g of carbs per 1 oz "
                "serving, which is high for a keto diet. Alcohol also hinders ketosis. If consuming alcohol on keto, "
                "opt for lower-carb options like dry wines or spirits neat."
            ),
        },
        "rating": 4,
        "short_description": (
            "Captain Morgan Original Spiced Rum is low in carbs, with about 0.3 g per 1 oz. "
            "Choose a sugar-free mixer and drink in moderation."
        ),
        "full_description": rum_body(
            "60 calories, 0.3 g of carbs and no fiber in a 1 oz pour. That is **0.3 g of net carbs**.", "11 g"
        ),
    },
    "original-spiced-rum-125-oz-by-captain-morgan": {
        "expect": {
            "rating": 3,
            "short_description": (
                "Original Spiced Rum by Captain Morgan is not keto-friendly. It contains 86 calories and 11g of carbs "
                "per 1.25 oz serving. The high carb content can quickly use up your daily carb allowance on a keto "
                "diet, potentially disrupting ketosis."
            ),
        },
        "rating": 4,
        "short_description": (
            "Captain Morgan Original Spiced Rum is low in carbs, with about 0.4 g per 1.25 oz. "
            "Choose a sugar-free mixer and drink in moderation."
        ),
        "full_description": rum_body(
            "75 calories, 0.4 g of carbs and no fiber in a 1.25 oz pour. That is **0.4 g of net carbs**.", "11 g"
        ),
    },
    "black-spiced-rum-by-captain-morgan": {
        "expect": {
            "rating": 3,
            "short_description": (
                "Black Spiced Rum by Captain Morgan is not keto-friendly. It contains added sugars and carbs, "
                "typically 11g per 1.5 oz serving. Alcohol can also hinder ketosis. For keto, opt for clear spirits "
                "like vodka or gin in moderation."
            ),
        },
        "rating": 4,
        "short_description": (
            "Captain Morgan Black Spiced Rum is low in carbs, with 0 g per 1.5 oz in our nutrition record. "
            "Choose a sugar-free mixer and drink in moderation."
        ),
        "full_description": rum_body(
            "98 calories, 0 g of carbs and no fiber in a 1.5 oz pour. That is **0 g of net carbs**.", "11 g"
        ),
    },
}

FIELDS = ("rating", "short_description", "full_description")


def correct_answers(apps, schema_editor):
    Product = apps.get_model("core", "Product")
    for slug, new in CORRECTIONS.items():
        product = Product.objects.filter(slug=slug).first()
        if product is None:
            continue
        if any(getattr(product, field) != value for field, value in new["expect"].items()):
            print(f"\n  Skipped {slug}: the page changed after the correction was written.")
            continue
        backup = {field: getattr(product, field) for field in FIELDS}
        product.data = {**(product.data or {}), BACKUP_KEY: backup}
        for field in FIELDS:
            setattr(product, field, new[field])
        product.save()


def restore_answers(apps, schema_editor):
    Product = apps.get_model("core", "Product")
    for product in Product.objects.filter(slug__in=CORRECTIONS):
        data = dict(product.data or {})
        backup = data.pop(BACKUP_KEY, None)
        if backup is None:
            continue
        if any(getattr(product, field) != CORRECTIONS[product.slug][field] for field in FIELDS):
            print(f"\n  Kept {product.slug}: the page was edited after the correction.")
            continue
        for field in FIELDS:
            setattr(product, field, backup[field])
        product.data = data
        product.save()


class Migration(migrations.Migration):
    dependencies = [("core", "0005_generatedkeywords")]

    operations = [migrations.RunPython(correct_answers, restore_answers)]
