"""Publish "How Much Fruit Can You Eat on Keto?" and correct the grapes, plums and figs pages.

Sources, all read on 2026-12-23:
- Carbs, fiber and piece weights: USDA FoodData Central, SR Legacy (the IDs are in FRUITS below and in the links).
  Net carbs are carbs minus fiber. Weights are rounded to the nearest 5 g.
- Newer USDA figures for black plums and green kiwis: Foundation Foods, April 2026 release (2710837, 2710831).
- Daily carb range: StatPearls, "The Ketogenic Diet" (PMID 29763005).
- "Net carbs" has no legal definition: American Diabetes Association, "Get to Know Carbs".
"""

from datetime import datetime, timezone

from django.db import migrations

from core.content_corrections import apply_corrections, restore_corrections

BACKUP_KEY = "before_0008_correction"
USDA = "https://fdc.nal.usda.gov/food-details/{}/nutrients"
SLUG = "how-much-fruit-can-you-eat-on-keto"

# Name, page, weight with about 5 g of net carbs, the same amount in pieces, net carbs per 100 g, USDA ID.
FRUITS = [
    ("Blackberries", "blackberries", 115, "about 3/4 cup", "4.3", 173946),
    ("Raspberries", "raspberries", 90, "about 3/4 cup", "5.4", 167755),
    ("Strawberries", "strawberries", 90, "7 medium berries", "5.7", 167762),
    ("Grapefruit", "grapefruit", 70, "1/3 of a small fruit", "7.0", 173033),
    ("Watermelon", "watermelons", 70, "just under 1/2 cup, diced", "7.2", 167765),
    ("Cantaloupe", "cantaloupe", 70, "1/8 of a medium melon", "7.3", 169092),
    ("Peach", "peaches", 60, "about 2/5 of a medium fruit", "8.0", 169928),
    ("Mulberries", "mulberries", 60, "just under 1/2 cup", "8.1", 169913),
    ("Guava", "guava", 55, "1 fruit", "8.9", 173044),
    ("Apricots", "apricots", 55, "1 1/2 fruits", "9.1", 171697),
    ("Papaya", "papaya", 55, "just over 1/3 cup, in pieces", "9.1", 169926),
    ("Orange", "oranges", 55, "about 2/5 of a medium fruit", "9.4", 169097),
    ("Plum", "plums", 50, "3/4 of a fruit", "10.0", 169949),
    ("Clementine", "clementines", 50, "2/3 of a fruit", "10.3", 168195),
    ("Apple, with skin", "apples", 45, "1/4 of a medium fruit", "11.4", 171688),
    ("Green kiwi", "kiwis", 45, "about 2/3 of a fruit", "11.7", 168153),
    ("Pineapple", "pineapples", 45, "about 1/4 cup, in chunks", "11.7", 169124),
    ("Blueberries", "blueberries", 40, "30 berries", "12.1", 171711),
    ("Pear", "pears", 40, "under 1/4 of a medium fruit", "12.1", 169118),
    ("Mango", "mangoes", 35, "about 1/5 cup, in pieces", "13.4", 169910),
    ("Sweet cherries", "cherries", 35, "4 cherries", "13.9", 171719),
    ("Japanese persimmon", "persimmons", 35, "1/5 of a fruit", "15.0", 169941),
    ("Fresh fig", "figs", 30, "about 3/5 of a medium fruit", "16.3", 173021),
    ("Seedless grapes", "grapes", 30, "6 grapes", "17.2", 174683),
    ("Banana", "bananas", 25, "1/5 of a medium fruit", "20.2", 173944),
]

ROWS = "\n".join(
    f"| [{name}](/{page}) | {grams} g: {pieces} | [{net} g]({USDA.format(fdc_id)}) |"
    for name, page, grams, pieces, net, fdc_id in FRUITS
)

CONTENT = f"""You can fit some fruit into a keto diet, but the portions are small. About 5 g of net carbs is 3/4 cup of raspberries, seven medium strawberries, two thirds of a clementine or six grapes. If you limit net carbs to 20 g a day, one portion is a quarter of your day. How many fit depends on what else you eat.

## How much of each fruit has about 5 g of net carbs?

The lowest-carb fruits come first. Weights are for the part you eat, without pits or peel you throw away, and are rounded to the nearest 5 g. The last column links to the USDA record.

| Fruit | About 5 g of net carbs | Net carbs per 100 g |
|---|---|---|
{ROWS}

Net carbs here are total carbs minus fiber.

## Why 5 g?

Keto diets often limit carbs to [20 to 50 g a day](https://pubmed.ncbi.nlm.nih.gov/29763005/). If you count net carbs, a 5 g portion uses a quarter of a 20 g limit, or a tenth of a 50 g limit. We chose it because it is easy to scale. It is not a medical rule.

For example, if you have 10 g left for the day, you can double any row: 14 strawberries, or half a medium apple. If you have 5 g left, a whole kiwi (8 g) is already too much.

## Compare by weight, not by serving

A serving can be one small fruit or a full cup, so serving figures can mislead you. That includes the ones on our own food pages, and the verdicts based on them.

[Mulberries](/mulberries) and [plums](/plums) show the problem. A cup of mulberries has 11.3 g of net carbs and one plum has 6.6 g, so plums look like the better choice. But the cup weighs 140 g and the plum weighs 66 g. For the same weight, mulberries have fewer net carbs: 8.1 g per 100 g, against 10 g for plums.

Piece sizes vary too. A kitchen scale is more reliable than counting berries.

## Dried fruit and juice are different

Drying removes water and leaves the sugar, so 5 g of net carbs is a very small amount:

- **[Raisins](/raisins):** [about 13 raisins](https://fdc.nal.usda.gov/food-details/168165/nutrients)
- **[Prunes](/prunes):** [1 pitted prune](https://fdc.nal.usda.gov/food-details/168162/nutrients), at 5.4 g
- **Dried figs:** [1 fig](https://fdc.nal.usda.gov/food-details/174665/nutrients), at 4.5 g

Juice has almost no fiber and is easy to drink quickly. A [cup of fresh orange juice](https://fdc.nal.usda.gov/food-details/169098/nutrients) has about 25 g of net carbs, about twice as much as one medium orange.

## Which of these fruits has the fewest net carbs?

Of the sweet fruits in the table, blackberries have the fewest: 4.3 g per 100 g. [Avocado](/avocados) is also a fruit, and it is much lower. Half an avocado (about 100 g) has [about 2 g](https://fdc.nal.usda.gov/food-details/171705/nutrients).

## How exact are these numbers?

They are averages, so treat them as a guide. Variety, ripeness and size all change the result.

We used one USDA dataset, SR Legacy, for the whole table so that the fruits can be compared. It dates from 2018, and newer USDA figures do not always match it. [Black plums](https://fdc.nal.usda.gov/food-details/2710837/nutrients) come out at 12.1 g per 100 g instead of 10 g. [Green kiwis](https://fdc.nal.usda.gov/food-details/2710831/nutrients) are the same in both, at 11.7 g.

"Net carbs" also has [no legal definition](https://diabetes.org/food-nutrition/understanding-carbs/get-to-know-carbs) in the US, and the American Diabetes Association does not recognize the term. If your plan counts total carbs, these portions have more than 5 g. The gap is biggest for blackberries and raspberries, at about 11 g of total carbs, and guava, at about 8 g.

If you take medicine for diabetes, talk to your care team before you change how many carbs you eat.

*We checked the figures on December 23, 2026.*
"""  # noqa: E501

POST = {
    "title": "How Much Fruit Can You Eat on Keto?",
    "description": (
        "See how much of 25 fruits has about 5 g of net carbs, in grams and in pieces, from USDA figures. "
        "It is 3/4 cup of raspberries but only six grapes."
    ),
    "tags": "keto fruit, net carbs in fruit, low carb fruit, fruit portions",
    "content": CONTENT,
}

GRAPES = f"""Grapes are one of the higher-carb fruits. The figures depend on the type of grape:

| Grapes | Amount | Net carbs |
|---|---|---|
| Red or green seedless | [1 cup, 151 g]({USDA.format(174683)}) | 26 g |
| Red or green seedless | 10 grapes, 49 g | 8.4 g |
| American slip-skin | [1 cup, 92 g]({USDA.format(174682)}) | 15 g |

Net carbs are total carbs minus fiber. Keto diets often limit carbs to [20 to 50 g a day](https://pubmed.ncbi.nlm.nih.gov/29763005/), so one cup of seedless grapes can use up a whole day's limit.

If you want fruit, [raspberries](/raspberries) and [blackberries](/blackberries) have far fewer net carbs.

*Correction, December 23, 2026: this page used to give 15 g of net carbs per cup without saying that the figure was for American slip-skin grapes. A cup of common seedless grapes has about 26 g.*
"""  # noqa: E501

PLUMS = f"""One plum (2-1/8" diameter, 66 g) contains [6.6 g of net carbs]({USDA.format(169949)}). That is a sizeable amount for one small fruit. By weight, plums have more net carbs than [blackberries](/blackberries), [raspberries](/raspberries), [peaches](/peaches) and [guava](/guava).

Dried plums ([prunes](/prunes)) do not fit keto. They have [about 57 g of net carbs per 100 g]({USDA.format(168162)}), even without added sugar, because drying removes the water. Canned plums may be packed in syrup, so check the label.

*Correction, December 23, 2026: this page used to say that plums are one of the most keto-friendly fruits, and that packaged plums contain tons of added sugar. Plain prunes are high in carbs from the fruit's own sugar.*
"""  # noqa: E501

FIGS = f"""One medium fig (2-1/4" diameter, 50 g) contains [8.1 g of net carbs]({USDA.format(173021)}). That's on the high side, but you can still squeeze in small amounts. Consider limiting yourself to half a fig.

Dried figs do not fit keto. They have [about 54 g of net carbs per 100 g]({USDA.format(174665)}), even without added sugar, because drying removes the water. Canned figs may be packed in syrup, so check the label.

*Correction, December 23, 2026: this page used to say that packaged figs contain tons of added sugar. Plain dried figs are high in carbs from the fruit's own sugar.*
"""  # noqa: E501

CORRECTIONS = {
    "grapes": {
        "expect": {
            "updated_at": datetime(2024, 9, 26, 7, 8, 21, 970473, tzinfo=timezone.utc),
            "rating": 2,
            "short_description": "As delicious as they are, grapes unfortunately are not keto.",
        },
        "short_description": (
            "A cup of red or green seedless grapes has about 26 g of net carbs, too much for most keto diets. "
            "Ten grapes have about 8 g."
        ),
        "full_description": GRAPES,
    },
    "plums": {
        "expect": {
            "updated_at": datetime(2024, 9, 26, 7, 8, 31, 197337, tzinfo=timezone.utc),
            "rating": 4,
            "short_description": (
                "At 6.6 g of net carbs per serving, plums are one of the few keto-compatible fruits."
            ),
        },
        "short_description": (
            "One plum has 6.6 g of net carbs. It can fit a keto day if you count it. "
            "By weight, blackberries and raspberries have about half as many."
        ),
        "full_description": PLUMS,
    },
    "figs": {
        "expect": {
            "updated_at": datetime(2024, 9, 26, 7, 8, 36, 764810, tzinfo=timezone.utc),
            "rating": 3,
            "short_description": "Figs fit the keto diet in moderation.",
        },
        "full_description": FIGS,
    },
}


def publish(apps, schema_editor):
    posts = apps.get_model("core", "BlogPost").objects
    if posts.filter(slug=SLUG).exists():
        print(f"\n  Skipped {SLUG}: a post already uses this slug.")
    else:
        posts.create(slug=SLUG, **POST)
    apply_corrections(apps.get_model("core", "Product"), CORRECTIONS, BACKUP_KEY)


def unpublish(apps, schema_editor):
    restore_corrections(apps.get_model("core", "Product"), CORRECTIONS, BACKUP_KEY)
    # Filtering on the full text keeps a post that was edited after it was published.
    apps.get_model("core", "BlogPost").objects.filter(slug=SLUG, **POST).delete()


class Migration(migrations.Migration):
    dependencies = [("core", "0007_correct_propel_and_snickers_protein")]

    operations = [migrations.RunPython(publish, unpublish)]
