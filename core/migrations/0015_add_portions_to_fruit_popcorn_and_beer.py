# flake8: noqa: E501
"""Add portions and sourced figures to four fruit pages, popcorn and three beers, and match short answers to their pages.

Sources, read on 2026-12-28:
- USDA FoodData Central, SR Legacy. The record number is in each link. Net carbs are carbs minus fiber.
- Guinness Draught and Extra Stout: guinness.com/en-us product pages. Guinness 0.0: the FAQ on guinness.com/en.
- Stella Artois: US label photo on Open Food Facts 0786150000052.
"""

from datetime import datetime

from django.db import migrations

from core.content_corrections import apply_corrections, restore_corrections

BACKUP_KEY = "before_0015_correction"
USDA = "https://fdc.nal.usda.gov/food-details/{}/nutrients"
KETO_LIMIT = "[20 to 50 g a day](https://pubmed.ncbi.nlm.nih.gov/29763005/)"
AHA = "https://www.heart.org/en/healthy-living/healthy-eating/eat-smart/nutrition-basics/alcohol-and-heart-health"
CDC = "https://www.cdc.gov/alcohol/about-alcohol-use/moderate-alcohol-use.html"
GUINNESS = "https://www.guinness.com/en-us/beers/guinness-{}"
GUINNESS_FAQ = "https://www.guinness.com/en/frequently-asked-questions"
STELLA_LABEL = "https://world.openfoodfacts.org/product/0786150000052"

LOWER_CARB_FRUIT = f"""| Raw fruit | Net carbs per 100 g |
|---|---|
| [Blackberries]({USDA.format(173946)}) | 4.3 g |
| [Raspberries]({USDA.format(167755)}) | 5.4 g |
| [Strawberries]({USDA.format(167762)}) | 5.7 g |
"""

PERSIMMONS = f"""Persimmons have more carbs than most fresh fruit, so even half of one is a lot:

| Persimmons | Amount | Net carbs |
|---|---|---|
| [Japanese, raw]({USDA.format(169941)}) | 1/4 fruit, 42 g | 6.3 g |
| Japanese, raw | 1/2 fruit, 84 g | 12.6 g |
| Japanese, raw | 1 fruit, 168 g | 25.2 g |
| [Japanese, dried]({USDA.format(169942)}) | 1 fruit, 34 g | 20.0 g |

Net carbs are total carbs minus fiber. Keto diets often limit carbs to {KETO_LIMIT}, so one persimmon can use up a whole day's limit.

### Are Fuyu persimmons keto?

No. Fuyu and Hachiya are both Japanese persimmons. USDA has one record for raw Japanese persimmons and does not list the two kinds separately. If you have a kitchen scale, count 15 g of net carbs per 100 g.

### Are American persimmons lower in carbs?

No. By weight, [American persimmons]({USDA.format(169943)}) have more total carbs: 33.5 g per 100 g, compared with 18.6 g for Japanese persimmons. They are much smaller, so one 25 g fruit has 8.4 g. USDA does not list their fiber, so we cannot give net carbs.

### What fruit can you eat instead?

These have less than half the carbs for the same weight:

{LOWER_CARB_FRUIT}
*Update, December 28, 2026: we added smaller portions, dried persimmons and American persimmons.*
"""

KIWIS = f"""One small green kiwi can fit if you count it. Golden kiwis have more carbs:

| Kiwis | Amount | Net carbs |
|---|---|---|
| [Green, raw]({USDA.format(168153)}) | 1/2 fruit, 34.5 g | 4.0 g |
| Green, raw | 1 fruit, 69 g | 8.0 g |
| Green, raw | 1 cup of slices, 180 g | 21.0 g |
| [SunGold, raw]({USDA.format(168211)}) | 1 fruit, 81 g | 11.7 g |

Net carbs are total carbs minus fiber. If you have a kitchen scale, count 11.7 g per 100 g of green kiwi and 14.4 g per 100 g of SunGold kiwi.

### How many kiwis can you eat on keto?

Keto diets often limit carbs to {KETO_LIMIT}. One green kiwi uses up 40% of a 20 g limit, so half a kiwi is easier to fit. Two green kiwis have 16 g of net carbs.

### Are golden kiwis keto?

They are harder to fit. A SunGold kiwi is a little bigger than a green one and has less than half the fiber for the same weight, so each fruit has about 3.6 g more net carbs.

### What fruit has fewer carbs?

{LOWER_CARB_FRUIT}
Kiwis are a good source of vitamin C. One green kiwi has [64 mg]({USDA.format(168153)}), which is 71% of the daily value.

*Update, December 28, 2026: we added portions and golden kiwis. On December 27 we removed a claim that vitamin C can help prevent heart disease. [Most trials of vitamin C supplements](https://ods.od.nih.gov/factsheets/VitaminC-HealthProfessional/) give no convincing evidence of that.*
"""

MANDARINS = f"""A few segments can fit, but a whole mandarin uses up a large part of a day's carbs. USDA lists mandarins and tangerines together:

| Mandarins | Amount | Net carbs |
|---|---|---|
| [Raw]({USDA.format(169105)}) | 1 small, 76 g | 8.8 g |
| Raw | 1 medium, 88 g | 10.2 g |
| Raw | 1 large, 120 g | 13.8 g |
| [Canned in juice, drained]({USDA.format(168184)}) | 1 cup, 189 g | 15.5 g |
| [Canned in light syrup]({USDA.format(169924)}) | 1 cup, 252 g | 39.0 g |

Net carbs are total carbs minus fiber. Keto diets often limit carbs to {KETO_LIMIT}. One medium mandarin uses up about half of a 20 g limit.

### Are clementines lower in carbs than mandarins?

Only slightly. A clementine is a small kind of mandarin. One [clementine]({USDA.format(168195)}) weighs about 74 g and has 7.6 g of net carbs. See also [clementines](/clementines), [tangerines](/tangerines) and [satsumas](/satsumas).

### What fruit has fewer carbs?

{LOWER_CARB_FRUIT}
*Update, December 28, 2026: we added portions and canned mandarins.*
"""

CRANBERRIES = f"""Fresh cranberries can fit. Most dried cranberries and canned sauces cannot, because they are sweetened:

| Cranberries | Amount | Net carbs |
|---|---|---|
| [Raw, whole]({USDA.format(171722)}) | 1/2 cup, 50 g | 4.2 g |
| Raw, whole | 1 cup, 100 g | 8.4 g |
| [Dried, sweetened]({USDA.format(171723)}) | 1/4 cup, 40 g | 31.0 g |
| [Canned sauce, sweetened]({USDA.format(173961)}) | 1 slice, 57 g | 22.4 g |
| [Unsweetened juice]({USDA.format(168117)}) | 1 cup, 253 g | 30.6 g |

Net carbs are total carbs minus fiber. Keto diets often limit carbs to {KETO_LIMIT}.

### Are dried cranberries keto?

Usually not. A quarter cup of sweetened dried cranberries has more carbs than a 20 g limit allows for the whole day. Unsweetened ones have no added sugar, but drying still concentrates the carbs, so check the label.

### Is cranberry sauce keto?

Canned sauce usually is not, because it is sweetened. You can make your own with fresh cranberries and a sweetener such as [erythritol](/erythritol). A 12 oz (340 g) bag of raw cranberries has about 28.5 g of net carbs, so if the sauce makes eight servings, each has about 3.6 g from the berries. [How to count sugar alcohols](/blog/do-sugar-alcohols-count-as-carbs-on-keto) explains which sweeteners add carbs.

### Is cranberry juice keto?

No, not even without added sugar. A cup of unsweetened juice has 30.6 g of net carbs. [Diet cranberry juice]({USDA.format(171896)}) is different: 8 fl oz of Ocean Spray's has about 2 g of carbs in USDA's record. Recipes change, so check the bottle.

*Update, December 28, 2026: we added portions, sauce and juice. On December 27 we removed a claim that vitamin C can help prevent heart disease. [Most trials of vitamin C supplements](https://ods.od.nih.gov/factsheets/VitaminC-HealthProfessional/) give no convincing evidence of that.*
"""

POPCORN = f"""One cup can fit if you count it, but it is easy to eat several:

| Popcorn | Amount | Net carbs |
|---|---|---|
| [Air-popped]({USDA.format(167959)}) | 1 cup, 8 g | 5.1 g |
| Air-popped | 3 cups, 24 g | 15.2 g |
| [Popped in oil, salted]({USDA.format(170247)}) | 1 cup, 11 g | 5.2 g |
| [Microwave, butter flavor]({USDA.format(173141)}) | 1 cup, 7.9 g | 3.7 g |
| Microwave, butter flavor | 1 bag, 87 g | 41.1 g |
| [Cheese flavor]({USDA.format(167960)}) | 1 cup, 11 g | 4.6 g |
| [Caramel]({USDA.format(167552)}) | 1 oz, 28.35 g | 21.0 g |

Net carbs are total carbs minus fiber. Keto diets often limit carbs to {KETO_LIMIT}, so three cups of air-popped popcorn use up most of a 20 g limit.

### Is popcorn a carb?

Mostly, yes. Air-popped popcorn is about 78% carbs by weight. Less than a fifth of those carbs are fiber.

### Is popcorn with butter keto?

Butter adds fat and almost no carbs, so it does not change the count. The portion still decides.

### Is movie theater popcorn keto?

It is hard to fit unless you eat only a cup or two. If the popcorn is popped in oil, count about 5 g of net carbs per cup, or ask the theater for its nutrition figures.

### What can you eat instead?

- Plain [pork rinds](/pork-rinds) have [0 g of carbs]({USDA.format(167961)}) and a similar crunch.
- [Pecans](/pecans) have [1.2 g]({USDA.format(170182)}) of net carbs per ounce.

*Correction, December 28, 2026: this page used to give one figure, 13.8 g for a 100-calorie pack, without a source. We replaced it with portions from USDA.*
"""

BEERS = f"""| Beer | Amount | Carbs |
|---|---|---|
| [Light beer]({USDA.format(168749)}) | 12 fl oz | 5.8 g |
| [Guinness Draught]({GUINNESS.format("draught")}) | 12 fl oz | 9.4 g |
| [Stella Artois]({STELLA_LABEL}) | 11.2 fl oz bottle | 10.7 g |
| [Guinness Extra Stout]({GUINNESS.format("extra-stout")}) | 12 fl oz | 11 g |
| [Regular beer]({USDA.format(168746)}) | 12 fl oz | 12.6 g |

The Stella bottle is smaller. 12 fl oz of Stella would have about 11.5 g.
"""
BEER_LIMIT = f"Keto diets often limit carbs to {KETO_LIMIT}, so one beer can use up about half of a 20 g limit."
ALCOHOL_ADVICE = (
    f"Do not drink alcohol for your health. The American Heart Association says that [no research has proven]({AHA}) "
    f"that alcohol improves heart health. The CDC says that [even moderate drinking may raise your risk]({CDC}) "
    "of death and chronic disease, compared with not drinking."
)

STELLA = f"""The US label lists [10.7 g of carbs and 140 calories]({STELLA_LABEL}) per 11.2 fl oz bottle. {BEER_LIMIT}

### Is Stella Artois low in carbs?

Not compared with light beer:

{BEERS}
Light beers differ, so check the brand. See [beer](/beer) for more.

{ALCOHOL_ADVICE}

*Correction, December 28, 2026: this page used to give 10.3 g of carbs. We changed it to the 10.7 g on the US label and added other beers.*
"""

GUINNESS_DRAUGHT = f"""Guinness lists [9.4 g of carbs and 125 calories]({GUINNESS.format("draught")}) per 12 fl oz in the US. A 16 fl oz pint has about 12.5 g. {BEER_LIMIT}

### Is Guinness lower in carbs than other beer?

It has fewer carbs than regular beer and more than light beer:

{BEERS}
### Is Guinness 0.0 keto?

It is harder to fit than Guinness Draught. The [international Guinness site]({GUINNESS_FAQ}) lists 3.8 g of carbs per 100 ml for Guinness 0.0 and 3 g for Guinness Draught. That makes about 13.5 g per 12 fl oz of Guinness 0.0. US figures may differ.

{ALCOHOL_ADVICE}

*Correction, December 28, 2026: this page used to give 18 g of carbs per pint. We changed it to the figure from Guinness. On December 27 we removed a suggestion that drinking this may be good for your health.*
"""

GUINNESS_EXTRA_STOUT = f"""Guinness lists [11 g of carbs and 180 calories]({GUINNESS.format("extra-stout")}) per 12 fl oz in the US. Keto diets often limit carbs to {KETO_LIMIT}, so one beer can use up more than half of a 20 g limit.

### Is Extra Stout different from Guinness Draught?

Yes. In the US it is stronger, with 5.6% alcohol instead of 4.2%, and has slightly more carbs than [Guinness Draught](/draught-stout-beer-by-guinness):

{BEERS}
{ALCOHOL_ADVICE}

*Correction, December 28, 2026: the short answer on this page gave about 20 g of carbs per 12 fl oz and the text gave 14 g. Both now use the figure from Guinness.*
"""


def at(value):
    return datetime.fromisoformat(value)


CORRECTIONS = {
    "persimmons": {
        "expect": {
            "updated_at": at("2024-09-26T07:08:25.725515+00:00"),
            "rating": 1,
            "short_description": "Persimmons are not keto, as they contain an enormous amount of carbs.",
        },
        "short_description": (
            "Persimmons do not fit most keto diets. One persimmon has about 25 g of net carbs, "
            "and even a quarter of one has about 6 g."
        ),
        "full_description": PERSIMMONS,
    },
    "kiwis": {
        "expect": {
            "updated_at": at("2026-12-27T00:09:24.120286+00:00"),
            "rating": 3,
            "short_description": "Kiwis fit the keto diet in moderation.",
        },
        "short_description": (
            "Kiwis can fit keto in small portions. One green kiwi has about 8 g of net carbs. "
            "A golden kiwi has about 12 g."
        ),
        "full_description": KIWIS,
    },
    "mandarins": {
        "expect": {
            "updated_at": at("2024-09-26T07:07:39.171423+00:00"),
            "rating": 2,
            "short_description": "Mandarins are not keto, as they're too high in carbs.",
        },
        "short_description": (
            "Mandarins are hard to fit into keto. A small one has about 9 g of net carbs, "
            "and a large one has about 14 g."
        ),
        "full_description": MANDARINS,
    },
    "cranberries": {
        "expect": {
            "updated_at": at("2026-12-27T00:09:24.078879+00:00"),
            "rating": 3,
            "short_description": "Cranberries fit the keto diet in moderation.",
        },
        "short_description": (
            "Fresh cranberries can fit keto. Half a cup has about 4 g of net carbs. "
            "Sweetened dried cranberries have about 31 g per quarter cup."
        ),
        "full_description": CRANBERRIES,
    },
    "popcorn": {
        "expect": {
            "updated_at": at("2024-09-26T07:07:57.116003+00:00"),
            "rating": 2,
            "short_description": "Popcorn is not keto-friendly, as it's high in carbs.",
        },
        "short_description": (
            "Popcorn is hard to fit into keto. A cup of air-popped popcorn has about 5 g of net carbs, "
            "and three cups have about 15 g."
        ),
        "full_description": POPCORN,
    },
    "lager-by-stella-artois": {
        "expect": {"updated_at": at("2024-09-26T08:41:10.199357+00:00"), "rating": 1},
        "short_description": (
            "Stella Artois does not fit most keto diets. An 11.2 fl oz bottle has 10.7 g of carbs, "
            "about half of a 20 g daily limit."
        ),
        "full_description": STELLA,
    },
    "draught-stout-beer-by-guinness": {
        "expect": {"updated_at": at("2026-12-27T00:09:24.188890+00:00"), "rating": 1},
        "short_description": (
            "Guinness Draught does not fit most keto diets. It has 9.4 g of carbs per 12 fl oz, "
            "and a 16 fl oz pint has about 12.5 g."
        ),
        "full_description": GUINNESS_DRAUGHT,
    },
    "extra-stout-by-guinness": {
        "expect": {"updated_at": at("2025-01-13T18:22:55.603258+00:00"), "rating": 1},
        "short_description": (
            "Guinness Extra Stout does not fit most keto diets. It has 11 g of carbs per 12 fl oz, "
            "more than half of a 20 g daily limit."
        ),
        "full_description": GUINNESS_EXTRA_STOUT,
    },
    # These three only get a figure in the short answer. It comes from the page itself.
    "clementines": {
        "expect": {
            "updated_at": at("2026-12-27T00:09:24.118394+00:00"),
            "rating": 3,
            "short_description": "Clementines fit the keto diet in moderation.",
        },
        "short_description": (
            "Clementines can fit keto in small portions. One clementine has about 7.6 g of net carbs, "
            "more than a third of a 20 g daily limit."
        ),
    },
    "tangerines": {
        "expect": {
            "updated_at": at("2024-09-26T07:07:51.200531+00:00"),
            "rating": 2,
            "short_description": "Tangerines are not keto, as they're too high in carbs.",
        },
        "short_description": (
            "Tangerines are hard to fit into keto. A medium one has about 10 g of net carbs, "
            "half of a 20 g daily limit."
        ),
    },
    "satsumas": {
        "expect": {
            "updated_at": at("2024-09-26T07:08:21.647257+00:00"),
            "rating": 2,
            "short_description": "Satsumas are not keto, as they're too high in carbs.",
        },
        "short_description": (
            "Satsumas are hard to fit into keto. A medium one has about 10 g of net carbs, "
            "half of a 20 g daily limit."
        ),
    },
}

SHORT_ANSWER_NOTE = (
    "\n\n*Correction, December 28, 2026: the short answer at the top of this page did not match the figures here. "
    "Now it does.*\n"
)
# slug: (live updated_at, new short answer). The figures come from the page itself.
SHORT_ANSWERS = {
    "movie-theater-butter-popcorn-by-pop-secret": (
        "2024-09-26T07:20:03.551262+00:00",
        "Pop Secret Movie Theater Butter popcorn is hard to fit into keto. Four cups have about 11 g of net carbs, more than half of a 20 g daily limit.",
    ),
    "popcorn-by-skinny-pop": (
        "2024-09-26T07:21:17.500261+00:00",
        "SkinnyPop popcorn is hard to fit into keto. A 28 g serving, about 3 3/4 cups, has about 13 g of net carbs.",
    ),
    "natural-simply-salted-popcorn-by-orville-redenbachers": (
        "2024-09-26T07:56:46.336787+00:00",
        "Orville Redenbacher's Simply Salted popcorn is hard to fit into keto. It has about 3 g of net carbs per cup, and 4.5 cups have about 15 g.",
    ),
    "lightly-buttered-popcorn-by-no-name": (
        "2024-09-26T07:22:22.239891+00:00",
        "No Name Lightly Buttered Popcorn does not fit most keto diets. A 1 oz serving has about 12 g of net carbs.",
    ),
    "oil-popped-white-popcorn": (
        "2024-09-26T07:20:28.819301+00:00",
        "Oil-popped white popcorn is hard to fit into keto. One cup has about 5 g of net carbs, so a few cups can use up most of a 20 g daily limit.",
    ),
    "white-popcorn-by-orville-redenbachers": (
        "2024-09-26T07:54:28.727015+00:00",
        "Orville Redenbacher's white popcorn does not fit most keto diets. Three tablespoons of unpopped kernels have about 23 g of net carbs.",
    ),
    "butter-popcorn-by-act-ii": (
        "2024-09-26T07:59:49.778796+00:00",
        "Act II Butter Popcorn is hard to fit into keto. One popped cup has about 3 g of carbs, so several cups can use up most of a 20 g daily limit.",
    ),
    "snickers-bar-186-oz-by-snickers": (
        "2024-09-26T08:26:06.027441+00:00",
        "Snickers does not fit keto. A 1.86 oz bar has about 31 g of net carbs, more than a 20 g daily limit.",
    ),
    "american-cheese": (
        "2024-09-30T07:33:28.343993+00:00",
        "American cheese can fit keto. A 1 oz slice has about 2 g of carbs. Brands differ, so check the label.",
    ),
    "white-table-wine": (
        "2026-12-27T00:09:24.173169+00:00",
        "White table wine can fit keto in small amounts. A 5 fl oz glass has about 3.8 g of carbs, almost a fifth of a 20 g daily limit.",
    ),
    "pinot-grigio-by-barefoot": (
        "2026-12-27T00:09:24.175073+00:00",
        "Barefoot Pinot Grigio can fit keto in small amounts. A 4 fl oz glass has about 3.1 g of carbs, and a 5 fl oz glass has about 3.9 g.",
    ),
}


def correct_answers(apps, schema_editor):
    product_model = apps.get_model("core", "Product")
    apply_corrections(product_model, CORRECTIONS, BACKUP_KEY)
    for product in product_model.objects.filter(slug__in=SHORT_ANSWERS):
        updated_at, short = SHORT_ANSWERS[product.slug]
        correction = {
            "expect": {"updated_at": at(updated_at)},
            "short_description": short,
            "full_description": product.full_description.rstrip() + SHORT_ANSWER_NOTE,
        }
        apply_corrections(product_model, {product.slug: correction}, BACKUP_KEY)


def restore_answers(apps, schema_editor):
    product_model = apps.get_model("core", "Product")
    restore_corrections(product_model, CORRECTIONS, BACKUP_KEY)
    for product in product_model.objects.filter(slug__in=SHORT_ANSWERS):
        backup = (product.data or {}).get(BACKUP_KEY)
        if backup:
            values = {
                "short_description": SHORT_ANSWERS[product.slug][1],
                "full_description": backup["full_description"].rstrip() + SHORT_ANSWER_NOTE,
            }
            restore_corrections(product_model, {product.slug: values}, BACKUP_KEY)


class Migration(migrations.Migration):
    dependencies = [("core", "0014_add_portions_to_six_pages")]

    operations = [migrations.RunPython(correct_answers, restore_answers)]
