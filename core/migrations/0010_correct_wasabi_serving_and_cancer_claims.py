"""Correct the wasabi serving size and unsupported health claims, and add portions to guava and Pepsi Zero Sugar.

Sources, all read on 2026-12-25:
- USDA FoodData Central, SR Legacy: 171831 (Wasabi, a prepared paste), 168583 (wasabi root), 173157 (wasabi peas),
  173472 (prepared horseradish), 171833 (horseradish sauce), 173044 (guava), 167784 (guava nectar), 167755
  (raspberries), 167762 (strawberries), 173946 (blackberries). Net carbs are carbs minus fiber.
  The old wasabi page used a 5 g portion and called it a tablespoon. USDA gives 6.5 g per teaspoon, 20 g per tablespoon.
- Label photos on Open Food Facts: House Foods wasabi 0077377655522, Pepsi Zero Sugar 0012000018770 (12 fl oz) and
  0012000018800 (20 fl oz), Pepsi Max 3502110009357 (France).
- Horseradish as a substitute for wasabi: PMC7152468, section 28.8.6.
- Cancer: the National Cancer Institute fact sheet on cruciferous vegetables, reviewed in 2012. Aspartame: World Health
  Organization, 14 July 2023. Rounding to 0 g on US labels: 21 CFR 101.9(c)(6).
"""

from datetime import datetime, timezone

from django.db import migrations

from core.content_corrections import apply_corrections, restore_corrections

BACKUP_KEY = "before_0010_correction"
USDA = "https://fdc.nal.usda.gov/food-details/{}/nutrients"
LABEL = "https://world.openfoodfacts.org/product/{}"
KETO_LIMIT = "[20 to 50 g a day](https://pubmed.ncbi.nlm.nih.gov/29763005/)"
NCI = "https://www.cancer.gov/about-cancer/causes-prevention/risk/diet/cruciferous-vegetables-fact-sheet"

WASABI = f"""Most people eat wasabi as a paste. The amount makes a big difference:

| Wasabi | Amount | Net carbs |
|---|---|---|
| [Prepared paste]({USDA.format(171831)}) | 1 teaspoon, 6.5 g | 2.6 g |
| Prepared paste | 1 tablespoon, 20 g | 8.0 g |
| [Fresh root]({USDA.format(168583)}) | 5 g, grated | 0.8 g |

Net carbs are total carbs minus fiber. Keto diets often limit carbs to {KETO_LIMIT}, so a small dab fits easily, while a few tablespoons can use up much of the day's limit.

### Why does the paste have more carbs than the root?

Most wasabi products are [made with horseradish](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7152468/) instead of real wasabi, and the paste can have added starch or sweeteners. For example, [House Foods wasabi]({LABEL.format("0077377655522")}) lists horseradish, sorbitol, cornstarch, canola oil, salt and dextrose before wasabi powder. Its label gives 3 g of total carbs per teaspoon (6 g). It does not say how much of that is sorbitol, a sugar alcohol.

Brands differ, so check the serving size on the tube.

### Is wasabi with sushi keto?

Usually not, because of the rice. The wasabi is only a small part of the carbs. See our [sushi page](/sushi).

### Are wasabi peas keto?

Not in a normal serving. [Roasted wasabi peas]({USDA.format(173157)}) have about 16.4 g of net carbs per 28 g.

*Correction, December 25, 2026: this page used to give 2 g of net carbs for a tablespoon of wasabi. That figure was for 5 g, which is less than a teaspoon. We also removed a claim that wasabi may help prevent cancer.*
"""  # noqa: E501

HORSERADISH = f"""Prepared horseradish is grated horseradish root with vinegar. Horseradish sauce is a different product: it is creamy and has much more fat.

| Horseradish | Amount | Net carbs |
|---|---|---|
| [Prepared]({USDA.format(173472)}) | 1 teaspoon, 5 g | 0.4 g |
| Prepared | 1 tablespoon, 15 g | 1.2 g |
| [Sauce]({USDA.format(171833)}) | 1 teaspoon, 5.6 g | 0.5 g |

Net carbs are total carbs minus fiber. Keto diets often limit carbs to {KETO_LIMIT}, so a spoonful of either one fits.

Some brands add sugar, so check the ingredients. Cocktail sauce is usually horseradish mixed with ketchup, and [ketchup](/ketchup) adds more carbs.

Horseradish is also the main ingredient in many [wasabi](/wasabi) pastes, but those have more carbs per spoonful.

*Correction, December 25, 2026: this page used to say that horseradish may help prevent cancer. Studies in people have had [mixed results]({NCI}), so we removed it.*
"""  # noqa: E501

GUAVA = f"""Portion size decides whether guava fits:

| Guava | Amount | Net carbs |
|---|---|---|
| [Fresh]({USDA.format(173044)}) | 1 fruit, 55 g | 4.9 g |
| Fresh | 1/2 cup, 83 g | 7.4 g |
| Fresh | 1 cup, 165 g | 14.7 g |
| [Canned nectar]({USDA.format(167784)}) | 1 cup, 251 g | 38.3 g |

Net carbs are total carbs minus fiber. USDA's guava weighs 55 g. If yours is larger, weigh the part you eat and count 8.9 g of net carbs per 100 g.

Keto diets often limit carbs to {KETO_LIMIT}. One small guava can fit, but a cup can use up most of a 20 g limit.

### Which fruits have fewer carbs?

For the same weight, berries have less. Per 100 g, [blackberries]({USDA.format(173946)}) have 4.3 g of net carbs, [raspberries]({USDA.format(167755)}) have 5.4 g and [strawberries]({USDA.format(167762)}) have 5.7 g.

### What about guava juice, paste and dried guava?

Guava nectar has too many carbs for most keto diets, as the table shows. Guava paste and dried guava pack more carbs into each bite than the fresh fruit, and some have added sugar. Check the label before you eat them.

*Update, December 25, 2026: we added portion sizes and removed a claim that the vitamin C in guava can help prevent heart disease.*
"""  # noqa: E501

PEPSI_ZERO_SUGAR = f"""These figures come from US labels:

| Pepsi Zero Sugar | [12 fl oz can]({LABEL.format("0012000018770")}) | [20 fl oz bottle]({LABEL.format("0012000018800")}) |
|---|---|---|
| Total carbs | 0 g | 0 g |
| Sugar | 0 g | 0 g |
| Calories | 0 | 0 |
| Sodium | 40 mg | 65 mg |

US labels can show [less than 0.5 g of carbs as 0 g](https://www.ecfr.gov/current/title-21/section-101.9), so each serving may have a trace. The can also lists 38 mg of caffeine per 12 fl oz.

### Is Pepsi Max keto too?

Yes. The label on a [French bottle of Pepsi Max]({LABEL.format("3502110009357")}) lists 0 g of carbs and 0 g of sugar per 250 ml. It uses the same two sweeteners as Pepsi Zero Sugar in the US. Recipes differ between countries, so check your bottle.

### Which sweeteners does it have?

Pepsi Zero Sugar is sweetened with [aspartame](/aspartame) and [acesulfame potassium](/acesulfame-potassium), also called Ace-K.

In 2023, the World Health Organization published [two reviews of aspartame](https://www.who.int/news/item/14-07-2023-aspartame-hazard-and-risk-assessment-results-released). One group called it "possibly carcinogenic to humans", based on limited evidence. The other kept the daily limit at 40 mg per kg of body weight. By its estimate, an adult who weighs 70 kg (154 lb) would need more than 9 to 14 cans of diet soda a day to go over that limit. That assumes 200 to 300 mg of aspartame per can and none from other foods.

People with phenylketonuria (PKU) need to avoid or limit aspartame, because it contains phenylalanine. The can carries a warning.

### Alternatives

[Diet Pepsi](/diet-pepsi) and [Coke Zero](/coke-zero) also fit keto. For a soda without aspartame, look at [Zevia](/zevia-soda), which uses [stevia](/stevia).

*Update, December 25, 2026: we replaced an older figure of 0.2 g of net carbs with the current labels and added the 2023 reviews of aspartame.*
"""  # noqa: E501


def utc(*args):
    return datetime(*args, tzinfo=timezone.utc)


CORRECTIONS = {
    "wasabi": {
        "expect": {
            "updated_at": utc(2024, 9, 26, 7, 8, 29, 168096),
            "rating": 3,
            "short_description": (
                "At 2 g of net carbs per serving, Wasabi is a bit carb-heavy as far as condiments are concerned, but "
                "it's keto-friendly if you limit your serving size."
            ),
        },
        "short_description": (
            "Wasabi fits keto in small amounts. A teaspoon of wasabi paste has about 2.6 g of net carbs, and "
            "a tablespoon has about 8 g."
        ),
        "full_description": WASABI,
    },
    "horseradish": {
        "expect": {
            "updated_at": utc(2024, 9, 26, 7, 8, 22, 193819),
            "rating": 4,
            "short_description": (
                "While horseradish fits the keto diet in moderation, there are other toppings that can add spice to "
                "your food without adding carbs."
            ),
        },
        "short_description": (
            "Prepared horseradish fits keto. A teaspoon has about 0.4 g of net carbs, and a tablespoon has about 1.2 g."
        ),
        "full_description": HORSERADISH,
    },
    "guava": {
        "expect": {
            "updated_at": utc(2024, 9, 26, 7, 7, 40, 215549),
            "rating": 4,
            "short_description": (
                "At 4.9 g of net carbs per serving, guava is one of the few keto-compatible fruits."
            ),
        },
        "short_description": (
            "Guava can fit keto in small portions. One 55 g guava has about 4.9 g of net carbs, but a cup has about 15 g."
        ),
        "full_description": GUAVA,
    },
    "pepsi-zero-sugar": {
        "expect": {
            "updated_at": utc(2024, 9, 26, 7, 7, 12, 859410),
            "rating": 4,
            "short_description": (
                "Pepsi Zero Sugar is a keto friendly diet soda, as it's low on carbs and uses keto-compatible "
                "sweeteners."
            ),
        },
        "short_description": (
            "Pepsi Zero Sugar fits keto. The US label lists 0 g of carbs and 0 g of sugar in a 12 fl oz can. "
            "A French Pepsi Max label also lists 0 g."
        ),
        "full_description": PEPSI_ZERO_SUGAR,
    },
}

# These pages share one paragraph that turned lab findings into a claim about people. Only that text changes.
CANCER_CLAIM_PAGES = {
    "bok-choy": "bok choy",
    "broccoli-rabe": "broccoli rabe",
    "broccolini": "broccolini",
    "brussels-sprouts": "Brussels sprouts",
    "collard-greens": "collard greens",
    "daikon-radishes": "daikon radishes",
    "kohlrabi": "kohlrabi",
    "radishes": "radishes",
    "rutabaga": "rutabaga",
    "watercress": "watercress",
}
OLD_CLAIM = (
    "Scientists are interested in cruciferous vegetables because of evidence that suggests that they "
    f"[contain compounds that prevent cancer]({NCI}). More research is needed, but several studies have found that "
    "people who consume cruciferous vegetables like {name} are "
    "[less likely to develop lung](https://www.ncbi.nlm.nih.gov/pubmed/11078758) or "
    "[colon cancer](https://www.ncbi.nlm.nih.gov/pubmed/11117618)."
)
NEW_CLAIM = (
    "Some compounds in these vegetables slowed the development of cancer in rats and mice, but studies in people have "
    f"had [mixed results]({NCI}), according to a 2012 fact sheet from the US National Cancer Institute."
)


def without_claim(body, name):
    return body.replace(OLD_CLAIM.format(name=name), NEW_CLAIM)


def correct_answers(apps, schema_editor):
    product_model = apps.get_model("core", "Product")
    apply_corrections(product_model, CORRECTIONS, BACKUP_KEY)
    for slug, name in CANCER_CLAIM_PAGES.items():
        product = product_model.objects.filter(slug=slug).first()
        if product is None:
            continue
        body = without_claim(product.full_description, name)
        if body == product.full_description:
            print(f"\n  Skipped {slug}: the cancer paragraph is not on the page.")
            continue
        correction = {"expect": {"full_description": product.full_description}, "full_description": body}
        apply_corrections(product_model, {slug: correction}, BACKUP_KEY)


def restore_answers(apps, schema_editor):
    product_model = apps.get_model("core", "Product")
    restore_corrections(product_model, CORRECTIONS, BACKUP_KEY)
    for slug, name in CANCER_CLAIM_PAGES.items():
        product = product_model.objects.filter(slug=slug).first()
        backup = ((product and product.data) or {}).get(BACKUP_KEY)
        if backup:
            body = without_claim(backup["full_description"], name)
            restore_corrections(product_model, {slug: {"full_description": body}}, BACKUP_KEY)


class Migration(migrations.Migration):
    dependencies = [("core", "0009_correct_prosecco_and_dry_weight_carbs")]

    operations = [migrations.RunPython(correct_answers, restore_answers)]
