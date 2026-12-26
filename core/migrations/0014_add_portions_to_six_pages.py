# flake8: noqa: E501
"""Add portions and sourced figures to the pomelo, fava bean, bean, carrot, baby carrot and Hellmann's pages.

Also add the medicine warning to grapefruit and tangelos, and match seven short answers to the figures on their pages.

Sources, read on 2026-12-27:
- USDA FoodData Central, SR Legacy. The record number is in each link. Net carbs are carbs minus fiber.
- Hellmann's: US label photo on Open Food Facts 0048001213487; USDA branded records 2566516 (Light), 2757115 (Olive Oil,
  2026) and 2268322 (Avocado Oil); Open Food Facts 5000184321057 (rapeseed oil jar sold in Hong Kong). hellmanns.com
  blocks our server.
- Pomelo and medicines: FDA, "Grapefruit Juice and Some Drugs Don't Mix", archived copy from 2026-12-16.
- Wine figures on the pages match SR Legacy 174833, 174835, 173190 and 173185 (5 fl oz, 147 to 148 g).
- Fava beans: MedlinePlus on G6PD deficiency (encyclopedia 000528 and genetics page).
- Carrots and cancer: PMID 21864090, the study the old page linked to. It tested juice extracts on leukemia cells.
"""

from datetime import datetime

from django.db import migrations

from core.content_corrections import apply_corrections, restore_corrections

BACKUP_KEY = "before_0014_correction"
USDA = "https://fdc.nal.usda.gov/food-details/{}/nutrients"
LABEL = "https://world.openfoodfacts.org/product/{}"
KETO_LIMIT = "[20 to 50 g a day](https://pubmed.ncbi.nlm.nih.gov/29763005/)"
FDA = "https://www.fda.gov/consumers/consumer-updates/grapefruit-juice-and-some-drugs-dont-mix"

POMELOS = f"""Portion size decides whether pomelo fits. These figures are for raw pomelo without the peel:

| Pomelo | Amount | Net carbs |
|---|---|---|
| [Raw]({USDA.format(167754)}) | 1/3 cup of sections, 63 g | 5.4 g |
| Raw | 1/2 cup of sections, 95 g | 8.2 g |
| Raw | 1 cup of sections, 190 g | 16.4 g |
| Raw | 1 whole fruit, 609 g | 52.5 g |

Net carbs are total carbs minus fiber. Keto diets often limit carbs to {KETO_LIMIT}. A cup uses up most of a 20 g limit, while a few segments can fit if you eat few other carbs that day. If you have a kitchen scale, count 8.6 g of net carbs per 100 g.

### Can you eat pomelo if you take medicine?

**Check first.** Grapefruit juice changes how some medicines work, including some for cholesterol and high blood pressure. The FDA says that [pomelo might have the same effect]({FDA}), and that you should not eat it if your medicine interacts with grapefruit juice. Read the leaflet or ask your pharmacist.

### Is grapefruit a better choice than pomelo?

Only slightly. For the same weight, raspberries and strawberries have fewer carbs than both:

| Raw fruit | Net carbs per 100 g |
|---|---|
| [Raspberries]({USDA.format(167755)}) | 5.4 g |
| [Strawberries]({USDA.format(167762)}) | 5.7 g |
| [Grapefruit]({USDA.format(173033)}) | 7.0 g |
| [Pomelo]({USDA.format(167754)}) | 8.6 g |
| [Oranges]({USDA.format(169097)}) | 9.4 g |

*Update, December 27, 2026: we added portions and the warning about medicines, and changed the rating from 1 to 2, the same as [grapefruit](/grapefruit).*
"""

FAVA_BEANS = f"""Fava beans are also called broad beans. Young beans have fewer carbs than mature ones:

| Fava beans | Amount | Net carbs |
|---|---|---|
| [Mature, boiled]({USDA.format(173753)}) | 1/2 cup, 85 g | 12.1 g |
| Mature, boiled | 1 cup, 170 g | 24.2 g |
| [Mature, canned]({USDA.format(173754)}) | 1/2 cup, 128 g | 11.1 g |
| [Young, boiled]({USDA.format(170378)}) | 100 g | 6.5 g |

Net carbs are total carbs minus fiber. Keto diets often limit carbs to {KETO_LIMIT}, so half a cup of mature beans can use up more than half of a day's limit. A small portion of young fava beans is easier to fit.

**Do not eat fava beans if you have G6PD deficiency.** They can [make red blood cells break down](https://medlineplus.gov/ency/article/000528.htm). The condition is inherited, and [many people do not know they have it](https://medlineplus.gov/genetics/condition/glucose-6-phosphate-dehydrogenase-deficiency/). Dark urine, yellow skin and shortness of breath are possible signs. Get medical help if you notice them.

### Are roasted fava beans keto?

They are hard to fit, because roasted beans are dry and the carbs are more concentrated. [Dry fava beans]({USDA.format(175205)}) have about 9 g of net carbs per ounce (28 g) before any coating. Check the label on the bag.

### What can you use instead?

- Boiled [soybeans]({USDA.format(174271)}) have about 2 g of net carbs per half cup. [Black soybeans](/black-soy-beans) are one kind.
- Boiled [green beans](/green-beans) have [2.9 g]({USDA.format(169141)}) per half cup.

See how [other beans](/beans) compare.

*Correction, December 27, 2026: this page used to give 25.5 g of net carbs per cup. We changed it to USDA's figure for boiled beans and added the G6PD warning.*
"""

BEANS = f"""Most beans are too high in carbs for keto, even in a small side dish. Soybeans and green beans are the exceptions. These figures are for half a cup of boiled beans without salt:

| Boiled beans | Weight | Net carbs |
|---|---|---|
| [Soybeans]({USDA.format(174271)}) | 86 g | 2.0 g |
| [Green beans]({USDA.format(169141)}) | 62.5 g | 2.9 g |
| [Fava beans]({USDA.format(173753)}) | 85 g | 12.1 g |
| [Lentils]({USDA.format(172421)}) | 99 g | 12.1 g |
| [Black-eyed peas]({USDA.format(173759)}) | 85.5 g | 12.2 g |
| [Great northern beans]({USDA.format(175191)}) | 88.5 g | 12.5 g |
| [Black beans]({USDA.format(173735)}) | 86 g | 12.9 g |
| [Lima beans]({USDA.format(174253)}) | 94 g | 13.0 g |
| [Red kidney beans]({USDA.format(175194)}) | 88.5 g | 13.6 g |
| [Navy beans]({USDA.format(173746)}) | 91 g | 14.2 g |
| [Pinto beans]({USDA.format(175200)}) | 85.5 g | 14.7 g |
| [Chickpeas]({USDA.format(173757)}) | 82 g | 16.3 g |

Net carbs are total carbs minus fiber. Keto diets often limit carbs to {KETO_LIMIT}, so half a cup of most beans uses up more than half of a 20 g limit.

### Which beans can you eat on keto?

- **[Black soybeans](/black-soy-beans)** are the easiest swap in chili, soups and refried beans. USDA's figure above is for soybeans in general, so check the label on your can.
- **[Green beans](/green-beans)** are eaten as whole young pods, and they have far fewer carbs than dried beans.

### Are canned beans different?

They can be. Brands use different serving weights, and some add sugar, mostly to baked beans. Use the total carbs and fiber on the label.

Read more about [black beans](/black-beans), [kidney beans](/kidney-beans), [fava beans](/fava-beans), [lima beans](/lima-beans), [navy beans](/navy-beans), [pinto beans](/pinto-beans), [black-eyed peas](/black-eyed-peas) and [lentils](/lentils).

*Correction, December 27, 2026: the old table did not say whether its figures were for cooked or canned beans. Every row is now for boiled beans and links to its USDA record.*
"""

CARROTS = f"""Carrots have more carbs than leafy vegetables, but a small portion can fit:

| Carrots | Amount | Net carbs |
|---|---|---|
| [Raw]({USDA.format(170393)}) | 1 medium, 61 g | 4.1 g |
| Raw | 1 cup chopped, 128 g | 8.7 g |
| [Boiled]({USDA.format(170394)}) | 1/2 cup of slices, 78 g | 4.1 g |
| [Baby carrots, raw]({USDA.format(168568)}) | 8 medium, 80 g | 4.3 g |
| [Canned carrot juice]({USDA.format(170491)}) | 1 cup, 236 g | 20.0 g |

Net carbs are total carbs minus fiber. Keto diets often limit carbs to {KETO_LIMIT}. One medium carrot uses up about a fifth of a 20 g limit, and a cup of carrot juice uses up all of it.

### Do cooked carrots have more carbs than raw carrots?

Not for the same weight. Boiled carrots have 5.2 g of net carbs per 100 g, and raw carrots have 6.8 g. Glazed carrots have added sugar, so they have more.

### Can carrots replace potatoes?

Yes, in small amounts. [Boiled potatoes]({USDA.format(170440)}) have 18.2 g of net carbs per 100 g, more than three times as much as boiled carrots. You can roast carrots, mash them or add a few to a stew.

[Radishes](/radishes) are lower still, with [1.8 g]({USDA.format(169276)}) per 100 g raw.

### Are baby carrots different?

They have slightly fewer carbs. See [baby carrots](/baby-carrots) for the count per carrot.

*Correction, December 27, 2026: we removed a claim that carrots reduce the risk of some cancers. The [study we linked to](https://pubmed.ncbi.nlm.nih.gov/21864090/) tested carrot juice extracts on leukemia cells in a lab, not in people.*
"""

BABY_CARROTS = f"""Count the carrots, because a handful adds up slowly and a bag adds up fast:

| Raw baby carrots | Amount | Net carbs |
|---|---|---|
| [Baby carrots]({USDA.format(168568)}) | 1 medium, 10 g | 0.5 g |
| Baby carrots | 8 medium, 80 g | 4.3 g |
| Baby carrots | 16 medium, 160 g | 8.5 g |

Net carbs are total carbs minus fiber. Keto diets often limit carbs to {KETO_LIMIT}, so eight baby carrots use up about a fifth of a 20 g limit.

### Do baby carrots have fewer carbs than regular carrots?

Slightly. Raw baby carrots have 5.3 g of net carbs per 100 g, and [regular raw carrots]({USDA.format(170393)}) have 6.8 g. See [carrots](/carrots) for cooked carrots and carrot juice.

### What can you dip instead?

These vegetables have fewer carbs for the same weight:

| Raw vegetable | Net carbs per 100 g |
|---|---|
| [Celery]({USDA.format(169988)}) | 1.4 g |
| [Radishes]({USDA.format(169276)}) | 1.8 g |
| [Cucumber with peel]({USDA.format(168409)}) | 3.1 g |
| [Baby carrots]({USDA.format(168568)}) | 5.3 g |

Count the dip too. See our [ranch dressing](/ranch-dressing) page.

*Correction, December 27, 2026: this page used to say that a cup has about 8 g of net carbs. USDA's 8.2 g is for 100 g and still includes the fiber. We also changed the rating from 2 to 3, the same as [carrots](/carrots).*
"""

HELLMANNS = f"""These are the figures on US labels, per tablespoon:

| Hellmann's mayonnaise | Weight | Total carbs | Fat |
|---|---|---|---|
| [Real]({LABEL.format("0048001213487")}) | 13 g | 0 g | 10 g |
| [Olive Oil]({USDA.format(2757115)}) | 15 g | 1 g | 6 g |
| [Avocado Oil]({USDA.format(2268322)}) | 15 g | 1 g | 7 g |
| [Light]({USDA.format(2566516)}) | 15 g | 1 g | 3.5 g |

Keto diets often limit carbs to {KETO_LIMIT}, so a tablespoon or two of any of them fits. Real mayonnaise has the fewest carbs and the most fat.

### Is it really zero carbs?

Close to it. Real mayonnaise contains a little sugar, and US labels can show [less than 0.5 g of carbs as 0 g](https://www.ecfr.gov/current/title-21/section-101.9). That only matters if you eat a lot of it.

### Is Hellmann's Light keto?

It can be. It has more water and added starch, but still only 1 g of carbs per tablespoon.

### Is it the same outside the US?

Not always. One jar made with [rapeseed oil]({LABEL.format("5000184321057")}) lists 1.3 g of carbs per 100 g, which is about 0.2 g per 15 g. Recipes change, so check your jar.

### How do other brands compare?

See [mayonnaise](/mayonnaise), [Duke's](/dukes-mayonnaise), [Kraft](/kraft-mayonnaise) and [Primal Kitchen](/primal-kitchen-mayonnaise).

*Correction, December 27, 2026: we added the light and oil versions, changed the fat in real mayonnaise from 11 g to the 10 g on the label, and fixed the spelling of Hellmann's.*
"""


def at(value):
    return datetime.fromisoformat(value)


CORRECTIONS = {
    "pomelos": {
        "expect": {
            "updated_at": at("2024-09-26T07:08:11.299638+00:00"),
            "rating": 1,
            "short_description": "Pomelos are not keto, as they contain an enormous amount of carbs.",
        },
        "rating": 2,
        "short_description": (
            "Pomelo is hard to fit into keto. A cup of sections has about 16 g of net carbs. "
            "A third of a cup has about 5 g and can fit."
        ),
        "full_description": POMELOS,
    },
    "fava-beans": {
        "expect": {
            "updated_at": at("2024-09-26T07:08:18.606089+00:00"),
            "rating": 1,
            "short_description": "Fava beans are not keto, as they contain an enormous amount of carbs.",
        },
        "short_description": (
            "Fava beans do not fit most keto diets. A cup of boiled fava beans has about 24 g of net carbs, "
            "and half a cup has about 12 g."
        ),
        "full_description": FAVA_BEANS,
    },
    "beans": {
        "expect": {
            "updated_at": at("2024-09-26T07:07:44.585094+00:00"),
            "rating": 2,
            "short_description": (
                "All bean varieties are too carb-heavy for keto with the exception of black soy beans."
            ),
        },
        "short_description": (
            "Most beans do not fit keto. Half a cup of boiled beans has about 12 to 16 g of net carbs. "
            "Soybeans have about 2 g and green beans about 3 g."
        ),
        "full_description": BEANS,
    },
    "carrots": {
        "expect": {
            "updated_at": at("2024-09-26T07:07:43.815047+00:00"),
            "rating": 3,
            "short_description": "Carrots are keto-friendly in moderation.",
        },
        "short_description": (
            "Carrots can fit keto in small portions. A medium raw carrot has about 4 g of net carbs, "
            "and a cup of chopped carrots has about 9 g."
        ),
        "full_description": CARROTS,
    },
    "baby-carrots": {
        "expect": {
            "updated_at": at("2025-01-13T18:32:38.040447+00:00"),
            "rating": 2,
        },
        "rating": 3,
        "short_description": (
            "Baby carrots can fit keto in small portions. Eight medium baby carrots have about 4 g of net carbs, "
            "or about 0.5 g each."
        ),
        "full_description": BABY_CARROTS,
    },
    "hellmans-mayonnaise": {
        "expect": {
            "updated_at": at("2024-09-26T07:07:05.589269+00:00"),
            "rating": 5,
            "short_description": "At less than 1 g of net carbs, Hellman's mayonnaise is great for keto.",
        },
        "name": "Hellmann's Mayonnaise",
        "short_description": (
            "Hellmann's Real Mayonnaise fits keto. The US label lists 0 g of carbs per tablespoon. "
            "The light, olive oil and avocado oil versions have 1 g."
        ),
        "full_description": HELLMANNS,
    },
}

SHORT_ANSWER_NOTE = (
    "\n\n*Correction, December 27, 2026: the short answer at the top of this page did not match the figures here. "
    "Now it does.*\n"
)
MEDICINES = """

### Can you eat {fruit} if you take medicine?

**Check first.** Grapefruit juice changes how some medicines work, including some for cholesterol and high blood pressure. {advice} Read the leaflet or ask your pharmacist.

*Update, December 27, 2026: we added the warning about medicines.*
"""
# slug: (short answer on the page, new short answer or None, text to add at the end)
ADDITIONS = {
    "cooked-broccoli": (
        "Yes, cooked broccoli is keto-friendly. It's low in net carbs (about 4g per cup) and high in fiber. Broccoli provides essential nutrients while fitting well within keto macros, making it an excellent vegetable choice for this diet.",
        "Cooked broccoli can fit keto. A cup (189 g) has about 7 g of net carbs, and half a cup has about 3.6 g.",
        SHORT_ANSWER_NOTE,
    ),
    "cabernet-sauvignon-wine": (
        "Cabernet Sauvignon wine is generally keto-friendly in moderation. It's low in carbs (about 2-3g per 5oz glass) and has no sugar. However, alcohol can slow ketosis, so limit intake and account for the calories in your daily macros.",
        "Cabernet Sauvignon can fit keto in small amounts. A 5 fl oz glass has about 3.8 g of carbs, almost a fifth of a 20 g daily limit.",
        SHORT_ANSWER_NOTE,
    ),
    "pinot-noir-wine": (
        "Pinot Noir wine can be keto-friendly in moderation. It's low in carbs (2-3g per 5oz glass) and doesn't spike blood sugar. However, alcohol can slow ketosis, so limit intake. Enjoy occasionally as part of a balanced keto diet.",
        "Pinot Noir can fit keto in small amounts. A 5 fl oz glass has about 3.4 g of carbs, about a sixth of a 20 g daily limit.",
        SHORT_ANSWER_NOTE,
    ),
    "red-table-wine": (
        "Red table wine can be keto-friendly in moderation. It's low in carbs (2-3g per 5oz glass) and doesn't spike blood sugar. However, alcohol can slow ketosis, so limit intake. Dry wines are best; sweet wines have more carbs.",
        "Red table wine can fit keto in small amounts. A 5 fl oz glass has about 3.8 g of carbs, almost a fifth of a 20 g daily limit.",
        SHORT_ANSWER_NOTE,
    ),
    "dry-table-wine": (
        "Yes, dry table wine is keto-friendly. It contains minimal carbs (usually 0-2g per 5oz glass) and doesn't significantly impact blood sugar. Moderation is key, as alcohol can slow ketosis. Choose dry wines over sweet varieties for best keto compliance.",
        "Dry table wine can fit keto in small amounts. A 3.5 fl oz glass has about 2.8 g of carbs, and a 5 fl oz glass has about 4 g.",
        SHORT_ANSWER_NOTE,
    ),
    "gold-rum-by-bacardi": (
        "Gold Rum by Bacardi is not keto-friendly. It contains carbohydrates from added sugars, typically around 0.4g per 1.5 oz serving. While this is low, any carbs can affect ketosis. Pure spirits like vodka or whiskey are better keto options.",
        "Bacardi Gold Rum can fit keto in small amounts. Our figures show 0 g of carbs in a 1 oz shot. Mixers can add sugar.",
        SHORT_ANSWER_NOTE,
    ),
    "white-rum-by-blue-chair-bay": (
        "White Rum by Blue Chair Bay is not keto-friendly. While pure spirits are typically zero-carb, flavored rums often contain added sugars. It's best to avoid flavored alcohols on keto and opt for unflavored spirits mixed with keto-friendly mixers instead.",
        "Blue Chair Bay White Rum can fit keto in small amounts. Our figures show 0 g of carbs in a 1.5 oz shot. Mixers and flavored rums can add sugar.",
        SHORT_ANSWER_NOTE,
    ),
    "grapefruit": (
        "Grapefruit is not keto, as it's too high in carbs.",
        None,
        MEDICINES.format(
            fruit="grapefruit",
            advice=f"The FDA lists [examples of these medicines]({FDA}). Do not eat grapefruit if your medicine interacts with it.",
        ),
    ),
    "tangelos": (
        "Tangelos fit the keto diet in moderation.",
        None,
        MEDICINES.format(
            fruit="tangelos",
            advice=f"The FDA says that [tangelos might have the same effect]({FDA}), and that you should not eat them if your medicine interacts with grapefruit juice.",
        ),
    ),
}


def correct_answers(apps, schema_editor):
    product_model = apps.get_model("core", "Product")
    apply_corrections(product_model, CORRECTIONS, BACKUP_KEY)
    for product in product_model.objects.filter(slug__in=ADDITIONS):
        old, new, added = ADDITIONS[product.slug]
        correction = {
            "expect": {"short_description": old},
            "short_description": new or old,
            "full_description": product.full_description.rstrip() + added,
        }
        apply_corrections(product_model, {product.slug: correction}, BACKUP_KEY)


def restore_answers(apps, schema_editor):
    product_model = apps.get_model("core", "Product")
    restore_corrections(product_model, CORRECTIONS, BACKUP_KEY)
    for product in product_model.objects.filter(slug__in=ADDITIONS):
        backup = (product.data or {}).get(BACKUP_KEY)
        if backup:
            old, new, added = ADDITIONS[product.slug]
            values = {"short_description": new or old, "full_description": backup["full_description"].rstrip() + added}
            restore_corrections(product_model, {product.slug: values}, BACKUP_KEY)


class Migration(migrations.Migration):
    dependencies = [("core", "0013_remove_unsupported_health_claims")]

    operations = [migrations.RunPython(correct_answers, restore_answers)]
