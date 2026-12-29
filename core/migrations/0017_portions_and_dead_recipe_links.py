# flake8: noqa: E501
"""Add portions to seven food pages, correct tofu, Coke Zero and Diet Coke, and remove links to a closed recipe site.

Sources, read on 2026-12-29:
- USDA FoodData Central. The record number is in each link. Net carbs are carbs minus fiber.
- Spam: nutrition labels on spam.com.
- Coke Zero: US label photo on Open Food Facts 0049000042566.
- Aspartame: World Health Organization, 14 July 2023. Processed meat: World Health Organization questions and answers.

recipe-search.isitketo.org has no DNS record any more, so every link to it failed.
"""

import re
from datetime import datetime

from django.db import migrations

from core.content_corrections import apply_corrections, restore_corrections

BACKUP_KEY = "before_0017_correction"
USDA = "https://fdc.nal.usda.gov/food-details/{}/nutrients"
KETO_LIMIT = "[20 to 50 g a day](https://pubmed.ncbi.nlm.nih.gov/29763005/)"
SPAM_PAGE = "https://www.spam.com/varieties/spam-{}"
WHO_MEAT = "https://www.who.int/news-room/questions-and-answers/item/cancer-carcinogenicity-of-the-consumption-of-red-meat-and-processed-meat"
WHO_ASPARTAME = "https://www.who.int/news/item/14-07-2023-aspartame-hazard-and-risk-assessment-results-released"
COKE_ZERO_LABEL = "https://world.openfoodfacts.org/product/0049000042566"
ROUNDING = "https://www.ecfr.gov/current/title-21/section-101.9"

LOWER_CARB_FRUIT = f"""| Raw fruit | Net carbs per 100 g |
|---|---|
| [Blackberries]({USDA.format(173946)}) | 4.3 g |
| [Raspberries]({USDA.format(167755)}) | 5.4 g |
| [Strawberries]({USDA.format(167762)}) | 5.7 g |
"""

RASPBERRIES = f"""Raspberries have fewer carbs than most fruit, because more than half of their carbs are fiber:

| Raspberries | Amount | Net carbs |
|---|---|---|
| [Raw]({USDA.format(167755)}) | 10 raspberries, 19 g | 1.0 g |
| Raw | 1/2 cup, 61.5 g | 3.3 g |
| Raw | 1 cup, 123 g | 6.7 g |
| [Frozen, unsweetened]({USDA.format(168209)}) | 1 cup, 140 g | 11.6 g |
| [Frozen, sweetened]({USDA.format(167757)}) | 1 cup, 250 g | 54.4 g |

Net carbs are total carbs minus fiber.

### How many raspberries can you eat on keto?

Keto diets often limit carbs to {KETO_LIMIT}. Half a cup uses up about a sixth of a 20 g limit, and a full cup uses up a third. [How much fruit you can eat on keto](/blog/how-much-fruit-can-you-eat-on-keto) compares portions of 25 fruits.

### Are frozen raspberries keto?

Yes, if they are unsweetened. USDA lists more net carbs for frozen berries than for fresh ones, and a cup of them also weighs more. Check the ingredients for sugar or syrup: sweetened ones have about eight times the carbs of a cup of fresh raspberries.

### Are raspberries or blackberries lower in carbs?

Blackberries are slightly lower:

{LOWER_CARB_FRUIT}
*Update, December 29, 2026: we added portions and frozen raspberries. We removed claims that raspberries strengthen the immune system and are rich in vitamin A.*
"""

SPAM = f"""Classic Spam and six other kinds list 1 g of carbs for a 2 oz (56 g) serving. The sweeter flavors have more:

| Spam | Carbs per 2 oz | Sodium per 2 oz |
|---|---|---|
| [Classic]({SPAM_PAGE.format("classic")}) | 1 g | 790 mg |
| [Less Sodium]({SPAM_PAGE.format("less-sodium")}) | 1 g | 580 mg |
| [Lite]({SPAM_PAGE.format("lite")}) | 1 g | 580 mg |
| [Oven Roasted Turkey]({SPAM_PAGE.format("oven-roasted-turkey")}) | 1 g | 520 mg |
| [Hickory Smoke]({SPAM_PAGE.format("hickory-smoke")}) | 1 g | 640 mg |
| [With bacon]({SPAM_PAGE.format("with-real-hormel-bacon")}) | 1 g | 520 mg |
| [Hot & Spicy]({SPAM_PAGE.format("hot-and-spicy")}) | 1 g | 600 mg |
| [Jalapeño]({SPAM_PAGE.format("jalapeno")}) | 2 g | 650 mg |
| [Gochujang]({SPAM_PAGE.format("gochujang-flavored")}) | 2 g | 490 mg |
| [Korean BBQ]({SPAM_PAGE.format("korean-bbq")}) | 3 g | 600 mg |
| [Teriyaki]({SPAM_PAGE.format("teriyaki")}) | 5 g | 670 mg |
| [Tocino]({SPAM_PAGE.format("tocino")}) | 7 g | 420 mg |

These labels list no fiber, so all the carbs count. US labels round to the nearest gram. A 12 oz can has six servings, so a whole can of Classic has about 6 g of carbs.

### Why does Spam have carbs?

Classic Spam contains modified potato starch and sugar.

### Is Spam musubi keto?

Not the usual kind, because it is made with rice. The Spam is not the problem. The rice and the sweet sauce are.

### Is Spam a healthy choice?

It is salty: a serving of Classic has 34% of the daily value for sodium. It is also a processed meat. The World Health Organization says there is [convincing evidence that eating processed meat causes colorectal cancer]({WHO_MEAT}). Low in carbs does not mean you should eat it every day.

*Update, December 29, 2026: we replaced the old list of flavors with figures from the labels on spam.com and removed shopping links.*
"""

BROCCOLINI = f"""Broccolini, also sold as baby broccoli, is one of the lowest-carb vegetables. This compares it with similar ones, for 85 g (3 oz) each:

| Vegetable | Net carbs per 85 g |
|---|---|
| [Broccoli raab, raw]({USDA.format(170381)}) | 0.1 g |
| [Broccolini, about 7 pieces]({USDA.format(2424770)}) | 1.0 g |
| [Chinese broccoli, raw]({USDA.format(169404)}) | 1.8 g |
| [Broccoli, raw]({USDA.format(170379)}) | 3.4 g |

Net carbs are total carbs minus fiber. The broccolini figure comes from a Mann's label, which lists 5 g of carbs and 4 g of fiber. USDA has no laboratory figures for broccolini.

### Is broccolini the same as broccoli?

No. It is a cross between [broccoli](/broccoli) and Chinese broccoli, with longer, thinner stalks. You can eat the whole stalk.

### Does cooking add carbs?

Butter, oil, garlic and lemon juice add few or none. Sweet sauces and breadcrumbs do, so check frozen broccolini that comes with a sauce.

*Update, December 29, 2026: we changed 2 g of net carbs per cup, which had no source, to the figure on a label. On December 27 we removed a claim that vitamin C can help prevent heart disease.*
"""

DURIANS = f"""Durian has more carbs than most fresh fruit:

| Durian | Amount | Net carbs |
|---|---|---|
| [Raw or frozen]({USDA.format(168192)}) | 1/4 cup, 61 g | 14.2 g |
| Raw or frozen | 1/2 cup, 121.5 g | 28.3 g |
| Raw or frozen | 1 cup, 243 g | 56.6 g |

Net carbs are total carbs minus fiber. If you have a kitchen scale, count 23.3 g per 100 g of flesh. Keto diets often limit carbs to {KETO_LIMIT}, so half a cup is over a 20 g limit.

### Is durian high in fat?

It has more fat than most fruit, 5.3 g per 100 g. That does not change the carbs. The same weight of [avocado]({USDA.format(171705)}) has 14.7 g of fat and 1.8 g of net carbs.

### What fruit can you eat instead?

{LOWER_CARB_FRUIT}
*Update, December 29, 2026: we added smaller portions.*
"""

BREADFRUIT = f"""Breadfruit is a starchy fruit, and people eat it like potatoes or bread:

| Breadfruit | Amount | Net carbs |
|---|---|---|
| [Raw]({USDA.format(171714)}) | 1/4 of a small fruit, 96 g | 21.3 g |
| Raw | 1/2 cup, 110 g | 24.4 g |
| Raw | 1 cup, 220 g | 48.9 g |
| [Seeds, roasted]({USDA.format(170595)}) | 1 oz, 28.35 g | 9.7 g |

Net carbs are total carbs minus fiber. Keto diets often limit carbs to {KETO_LIMIT}, so half a cup is over a 20 g limit. Roasting or boiling does not remove the starch.

### What can you eat instead of breadfruit?

- [Cauliflower](/cauliflower), mashed or roasted, in place of a starchy side dish.
- [Turnips](/turnips) or [jicama](/jicama) for something closer to potatoes. They have more carbs than cauliflower, so count them.

*Update, December 29, 2026: we added smaller portions and breadfruit seeds.*
"""

MULBERRIES = f"""A handful of fresh mulberries can fit. Dried ones have far more carbs:

| Mulberries | Amount | Net carbs |
|---|---|---|
| [Raw]({USDA.format(169913)}) | 10 berries, 15 g | 1.2 g |
| Raw | 1/2 cup, 70 g | 5.7 g |
| Raw | 1 cup, 140 g | 11.3 g |
| [Dried, GreenWise]({USDA.format(2398184)}) | 1/4 cup, 40 g | 22.0 g |

Net carbs are total carbs minus fiber. Keto diets often limit carbs to {KETO_LIMIT}. A cup of fresh mulberries uses up more than half of a 20 g limit.

### Are dried mulberries keto?

No, not in a normal serving. Drying removes the water, so the sugar is concentrated even when nothing is added. Brands differ, so check the label.

### Which berries have fewer carbs?

{LOWER_CARB_FRUIT}
Mulberries have 8.1 g per 100 g.

*Update, December 29, 2026: we added smaller portions and dried mulberries. We changed the rating, because half a cup can fit.*
"""

TOFU = f"""Plain tofu is low in carbs, whether it is firm, soft or silken:

| Tofu | Amount | Net carbs |
|---|---|---|
| [Extra firm]({USDA.format(174290)}) | 1/5 block, 91 g | 0.2 g |
| [Firm]({USDA.format(172448)}) | 1/2 cup, 126 g | 2.5 g |
| [Soft]({USDA.format(172449)}) | 1/2 cup, 124 g | 1.2 g |
| [Silken, extra firm]({USDA.format(172462)}) | 1 slice, 84 g | 1.6 g |
| [Silken, soft]({USDA.format(174292)}) | 1 slice, 84 g | 2.4 g |
| [Fried]({USDA.format(172451)}) | 1 oz, 28.35 g | 1.4 g |

Net carbs are total carbs minus fiber. Brands differ, so check the label. Keto diets often limit carbs to {KETO_LIMIT}.

### Is silken tofu keto?

Yes. USDA's figures for one brand of silken tofu, regular Mori-Nu, are 1.6 to 2.4 g of net carbs per 84 g. Silken tofu holds more water than firm tofu and has less protein.

### Is fried tofu keto?

Plain fried tofu can fit. Restaurants often coat tofu in starch or flour and serve it in a sweet sauce, and both add carbs.

### What else can you make a vegetarian keto meal with?

[Edamame](/edamame) are young soybeans, with about 3 g of net carbs per half cup. [Eggs](/eggs) and [cheese](/cheese) are also low in carbs.

*Correction, December 29, 2026: this page used to give 2 to 8 g of net carbs per half cup, without a source. We replaced that with figures from USDA.*
"""

ASPARTAME = f"""In 2023, the World Health Organization published [two reviews of aspartame]({WHO_ASPARTAME}). One group called it "possibly carcinogenic to humans", based on limited evidence. The other kept the daily limit at 40 mg per kg of body weight. By its estimate, an adult who weighs 70 kg (154 lb) would need more than 9 to 14 cans of diet soda a day to go over that limit. That assumes 200 to 300 mg of aspartame per can and none from other foods.

People with phenylketonuria (PKU) need to avoid or limit aspartame, because it contains phenylalanine."""

COKE_ZERO = f"""The US label on a [12 fl oz can]({COKE_ZERO_LABEL}) lists:

| Coca-Cola Zero Sugar | 12 fl oz can |
|---|---|
| Total carbs | 0 g |
| Sugar | 0 g |
| Calories | 0 |
| Sodium | 40 mg |

US labels can show [less than 0.5 g of carbs as 0 g]({ROUNDING}), so a can may have a trace. "Coke Zero" is the older name of Coca-Cola Zero Sugar.

### Which sweeteners does it have?

Coke Zero is sweetened with [aspartame](/aspartame) and [acesulfame potassium](/acesulfame-potassium), also called Ace-K.

{ASPARTAME}

### What is the difference between Coke Zero and Diet Coke?

Both have 0 g of carbs. In the US, [Diet Coke](/diet-coke) is sweetened with aspartame only. Coke Zero also has Ace-K.

### Alternatives

[Pepsi Zero Sugar](/pepsi-zero-sugar) uses the same two sweeteners. For a soda without aspartame, look at [Zevia](/zevia-soda), which uses [stevia](/stevia).

*Update, December 29, 2026: we added the current US label and the 2023 reviews of aspartame. We removed a claim that some people find sweeteners stop ketosis, because it had no source, and two shopping links.*
"""

DIET_COKE = f"""Diet Coke has [0 g of carbs]({USDA.format(2743985)}) on the US label. Labels can show [less than 0.5 g as 0 g]({ROUNDING}), so a serving may have a trace.

### Which sweetener does it have?

In the US, regular Diet Coke is sweetened with [aspartame](/aspartame). Other countries and flavors can use a different mix. [Diet Coke with lime](https://world.openfoodfacts.org/product/0049000560916), for example, also lists [acesulfame potassium](/acesulfame-potassium) in the US.

{ASPARTAME}

### Alternatives

[Coke Zero](/coke-zero) and [Diet Pepsi](/diet-pepsi) also have 0 g of carbs. For a soda without aspartame, look at [Zevia](/zevia-soda), which uses [stevia](/stevia).

*Correction, December 29, 2026: this page used to say that Diet Coke is sweetened with acesulfame potassium and did not mention aspartame. The US label lists aspartame.*
"""


def at(value):
    return datetime.fromisoformat(value)


CORRECTIONS = {
    "raspberries": {
        "expect": {
            "updated_at": at("2024-09-26T07:08:12.206641+00:00"),
            "rating": 4,
            "short_description": "In moderation, raspberries fit the keto diet.",
        },
        "short_description": (
            "Raspberries can fit keto. Half a cup has about 3 g of net carbs, and a full cup has about 7 g. "
            "Avoid frozen ones with added sugar."
        ),
        "full_description": RASPBERRIES,
    },
    "spam": {
        "expect": {"updated_at": at("2024-09-26T07:08:07.376652+00:00"), "rating": 4},
        "short_description": (
            "Spam can fit keto. Classic Spam has 1 g of carbs per 2 oz serving. Tocino has 7 g. "
            "It is also salty, with 790 mg of sodium."
        ),
        "full_description": SPAM,
    },
    "broccolini": {
        "expect": {"updated_at": at("2026-12-27T00:09:24.374981+00:00"), "rating": 5},
        "short_description": (
            "Broccolini fits keto. About 7 pieces (85 g) have 1 g of net carbs: "
            "5 g of carbs minus 4 g of fiber, according to a US label."
        ),
        "full_description": BROCCOLINI,
    },
    "durians": {
        "expect": {
            "updated_at": at("2024-09-26T07:08:27.075280+00:00"),
            "rating": 1,
            "short_description": "Durians are not keto, as they contain an enormous amount of carbs.",
        },
        "short_description": (
            "Durian does not fit most keto diets. A cup has about 57 g of net carbs, "
            "and even a quarter cup has about 14 g."
        ),
        "full_description": DURIANS,
    },
    "breadfruit": {
        "expect": {
            "updated_at": at("2024-09-26T07:07:02.309681+00:00"),
            "rating": 1,
            "short_description": "Breadfruit is not keto, as it contains an enormous amount of carbs.",
        },
        "short_description": (
            "Breadfruit does not fit most keto diets. A cup has about 49 g of net carbs, and half a cup has about 24 g."
        ),
        "full_description": BREADFRUIT,
    },
    "mulberries": {
        "expect": {
            "updated_at": at("2024-09-26T07:08:15.537024+00:00"),
            "rating": 2,
            "short_description": "Mulberries are not keto, as they're too high in carbs.",
        },
        "rating": 3,
        "short_description": (
            "Fresh mulberries can fit keto in small portions. Half a cup has about 6 g of net carbs. "
            "Dried mulberries have about 22 g per quarter cup."
        ),
        "full_description": MULBERRIES,
    },
    "tofu": {
        "expect": {
            "updated_at": at("2024-09-26T07:07:14.669983+00:00"),
            "rating": 4,
            "short_description": "Tofu is a great low carb option for those on a vegan or vegetarian keto diet.",
        },
        "short_description": (
            "Tofu fits keto. Half a cup of firm tofu has about 2.5 g of net carbs, "
            "and an 84 g slice of soft silken tofu has about 2.4 g."
        ),
        "full_description": TOFU,
    },
    "coke-zero": {
        "expect": {
            "updated_at": at("2024-09-26T07:08:10.929992+00:00"),
            "rating": 4,
            "short_description": "Coke Zero is one of the most popular keto-friendly diet sodas available.",
        },
        "short_description": (
            "Coke Zero fits keto. The US label lists 0 g of carbs and 0 g of sugar in a 12 fl oz can. "
            "It is sweetened with aspartame and Ace-K."
        ),
        "full_description": COKE_ZERO,
    },
    "diet-coke": {
        "expect": {
            "updated_at": at("2024-09-26T07:07:04.909173+00:00"),
            "rating": 5,
            "short_description": "Diet Coke is keto-friendly, as it's a zero-carb beverage.",
        },
        "short_description": (
            "Diet Coke fits keto. The US label lists 0 g of carbs. In the US it is sweetened with aspartame."
        ),
        "full_description": DIET_COKE,
    },
}

RECIPE_SITE = "recipe-search.isitketo.org"
RECIPE_LINK = re.compile(r"\[([^\]]+)\]\(https?://recipe-search\.isitketo\.org[^)]*\)")
# Sentences that make no sense without the link, or that need a link to a new page. Links are removed first.
SENTENCES = {
    "almond-flour": (
        "KetoHub lists around 500 different keto recipes that use almond flour, from keto cookies to keto pizza.",
        "You can use it for anything from keto cookies to keto pizza.",
    ),
    "beyond-burger": (
        "Or try out one of these delicious keto burger recipes.",
        "Or wrap it in [lettuce](/lettuce) instead of a bun.",
    ),
    "black-soy-beans": (
        "to chili or to make refried beans.",
        "to chili or to make refried beans. [Edamame](/edamame) are young soybeans and are low in carbs too.",
    ),
    "coconut-flour": (
        "KetoHub lists around 600 keto recipes that use coconut flour, from keto cookies to keto porridge.",
        "You can use it for anything from keto cookies to keto porridge.",
    ),
    "garlic": ("Over one-third of recipes on KetoHub contain garlic! So if you're", "If you're"),
    "ham": (" If you're still stuck, try some of these terrific keto-friendly recipes.", ""),
    "pepperoni": (" Check out these keto-friendly recipes to get inspired.", ""),
    "prosecco": (
        "Juice, syrup and liqueurs in cocktails add more.",
        "Juice, syrup and liqueurs in cocktails add more: a Spritz made with [Aperol](/aperol) has about 17 g.",
    ),
    "salami": (" If you're looking for inspiration, check out these keto-friendly salami recipes.", ""),
    "tuna": ("Search for recipes like tuna casserole", "Try tuna casserole"),
}


def new_text(slug, text):
    text = RECIPE_LINK.sub(r"\1", text)
    old, new = SENTENCES.get(slug, ("", ""))
    return text.replace(old, new, 1) if old else text


def correct_pages(apps, schema_editor):
    product_model = apps.get_model("core", "Product")
    apply_corrections(product_model, CORRECTIONS, BACKUP_KEY)
    linked = product_model.objects.filter(full_description__contains=RECIPE_SITE)
    for product in linked | product_model.objects.filter(slug__in=SENTENCES):
        text = new_text(product.slug, product.full_description)
        if text != product.full_description:
            apply_corrections(product_model, {product.slug: {"expect": {}, "full_description": text}}, BACKUP_KEY)


def restore_pages(apps, schema_editor):
    product_model = apps.get_model("core", "Product")
    restore_corrections(product_model, CORRECTIONS, BACKUP_KEY)
    for product in product_model.objects.filter(data__has_key=BACKUP_KEY).exclude(slug__in=CORRECTIONS):
        text = new_text(product.slug, product.data[BACKUP_KEY]["full_description"])
        restore_corrections(product_model, {product.slug: {"full_description": text}}, BACKUP_KEY)


class Migration(migrations.Migration):
    dependencies = [("core", "0016_add_foods_readers_searched_for")]

    operations = [migrations.RunPython(correct_pages, restore_pages)]
