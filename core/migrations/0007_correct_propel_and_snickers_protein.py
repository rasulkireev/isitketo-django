"""Correct the Propel and Snickers Hi Protein pages against their labels.

Sources, all read on 2026-12-22:
- Propel powder packets: 2026 label photos on Open Food Facts for Raspberry Lemonade, Berry, Watermelon and
  Kiwi Strawberry (3 g packet, 5 calories, 0 g carbs) and Lemon (less than 1 g carbs).
- Propel bottle: Strawberry Lemonade label photo on Open Food Facts (20 fl oz, 0 g carbs).
- Snickers Hi Protein: label photos on Open Food Facts for two versions of the US original bar (220 calories: 20 g
  carbs, 7 g fiber; 240 calories: 6 g fiber, with glare over the carbs, which start with 1 and are 7% DV; both 4 g
  sugars including 3 g added), the US Peanut Butter bar (19 g carbs, 3 g fiber, 9 g sugar alcohol) and the 55 g
  European bar (20 g carbs, 9.4 g sugars).
- Rounding of carbs on US labels: 21 CFR 101.9(c)(6).
- Daily carb ranges: StatPearls, "Low-Carbohydrate Diet", 2026 (PMID 30725769).
"""

from datetime import datetime, timezone

from django.db import migrations

from core.content_corrections import apply_corrections, restore_corrections

BACKUP_KEY = "before_0007_correction"
LABEL = "https://world.openfoodfacts.org/product/{}"

PROPEL = f"""These are the total carbs on the US labels we checked:

| Propel product | Serving | Total carbs |
|---|---|---|
| Bottled water: [Strawberry Lemonade]({LABEL.format("0052000041538")}) | 20 fl oz bottle | 0 g |
| Powder: [Berry]({LABEL.format("0052000066258")}), [Watermelon]({LABEL.format("0052000066357")}), [Kiwi Strawberry]({LABEL.format("05208603")}), [Raspberry Lemonade]({LABEL.format("05209000")}) | 3 g packet | 0 g |
| Powder: [Lemon]({LABEL.format("05209107")}) | 3 g packet | Less than 1 g |

### What about the maltodextrin in Propel powder?

The packets do contain maltodextrin, which is a carb. But a whole packet weighs 3 g and has 5 calories, so there is very little of it.

Zero on the label may not mean exactly zero. [US labeling rules](https://www.law.cornell.edu/cfr/text/21/101.9) allow 0 g when a serving has less than 0.5 g of carbs. Those traces can add up if you drink several packets a day.

### Which sweeteners are in Propel?

The ingredient lists we could read, for the bottle and the packets, all include [sucralose](/sucralose) and [acesulfame potassium](/acesulfame-potassium). None of them lists aspartame, stevia or xylitol.

The Lemon and Raspberry Lemonade packets also list sugar, with a note that it adds a "dietarily insignificant amount".

### Check other Propel products

Propel also sells energy, immune support and protein powders. We have not checked those labels, so look at the total carbs on the package.

*Correction, December 23, 2026: this page used to say that Propel powder packets are not keto because they contain maltodextrin. The labels show that the amount is too small to support that answer.*
"""  # noqa: E501

SNICKERS = f"""These figures are for one bar, from the labels we checked:

| Snickers Hi Protein bar | Carbs | Fiber | Sugars | Protein |
|---|---|---|---|---|
| [US original]({LABEL.format("0040000581475")}) | 19 to 20 g | 6 to 7 g | 4 g | 20 g |
| [US Peanut Butter]({LABEL.format("0040000597865")}) | 19 g | 3 g | 4 g | 20 g |
| [European bar, 55 g]({LABEL.format("5060402908248")}) | 20 g | Not listed | 9.4 g | 20 g |

The US original has two values because we found two versions of its label. The 220-calorie version lists 20 g of carbs and 7 g of fiber. The 240-calorie version lists 6 g of fiber and about 19 g of carbs, but glare hides part of that number in the photo we used.

US carb figures include fiber. European figures [leave it out](https://www.legislation.gov.uk/eur/2011/1169/annex/I), so do not subtract fiber from them. Recipes differ between countries and change over time, so check your wrapper.

### Is a Snickers protein bar OK on a low-carb diet?

It depends on your daily limit. A [2026 medical reference](https://pubmed.ncbi.nlm.nih.gov/30725769/) gives these typical ranges:

- **Very low-carb diets, which often lead to ketosis: about 20 to 50 g of carbs a day.** The US original bar has about 13 g of carbs after fiber. That is more than half of a 20 g limit.
- **Other low-carb diets: about 50 to 150 g a day.** One bar can fit if you count it.

### Why there is no exact net carb count

The original bar's second ingredient is glycerin, which counts toward total carbs, and its label does not list sugar alcohols. The US Peanut Butter label does list them: 9 g per bar.

### Is it high in sugar?

The US bars have 4 g of sugars, including 3 g of added sugars. The European bar has 9.4 g.

*Correction, December 23, 2026: this page used to say that this bar contains high amounts of added sugars. The US label lists 3 g.*
"""  # noqa: E501

CORRECTIONS = {
    "propel": {
        "expect": {
            "updated_at": datetime(2024, 9, 26, 7, 7, 41, 894932, tzinfo=timezone.utc),
            "rating": 4,
            "short_description": "Propel Water is keto, but Propel Powder Packets are not.",
        },
        "short_description": (
            "Regular Propel water and powder packets both fit keto. The labels we checked list 0 g of carbs per bottle "
            "and less than 1 g per packet."
        ),
        "full_description": PROPEL,
    },
    "hi-protein-bar-by-snickers": {
        "expect": {
            "updated_at": datetime(2024, 9, 26, 8, 27, 2, 367514, tzinfo=timezone.utc),
            "rating": 2,
            "name": "Hi Protein Bar by Snickers",
            "short_description": (
                "Hi Protein Bar by Snickers is not keto-friendly. It contains high amounts of carbs and added sugars, "
                "which can quickly exceed the daily carb limit for ketosis. The protein content doesn't offset its "
                "incompatibility with a strict keto diet."
            ),
        },
        "name": "Snickers Hi Protein Bar",
        "short_description": (
            "A Snickers Hi Protein bar is a poor fit for keto. The US original has about 13 g of carbs after fiber. "
            "It can fit a less strict low-carb diet."
        ),
        "full_description": SNICKERS,
    },
}


def correct_answers(apps, schema_editor):
    apply_corrections(apps.get_model("core", "Product"), CORRECTIONS, BACKUP_KEY)


def restore_answers(apps, schema_editor):
    restore_corrections(apps.get_model("core", "Product"), CORRECTIONS, BACKUP_KEY)


class Migration(migrations.Migration):
    dependencies = [("core", "0006_correct_wrong_keto_answers")]

    operations = [migrations.RunPython(correct_answers, restore_answers)]
