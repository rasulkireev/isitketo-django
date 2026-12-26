"""Make short answers agree with the figures on the same page, and correct taro, lentils, Diet Pepsi and gin.

The short answers on newer pages were generated before the figures below them. The search snippet shows the short
answer, so readers saw numbers that the page itself contradicts. SHORT_ANSWERS holds the figures each page already
shows; they were read from the live pages on 2026-12-26 and were not checked against a current package.

Sources for the rewritten pages, all read on 2026-12-26:
- USDA FoodData Central, SR Legacy: 168486 (taro, cooked), 169308 (taro, raw), 168865 (taro chips), 168488 (taro leaves,
  steamed), 170058 (turnips, boiled), 169276 (radishes, raw), 172421 (lentils, boiled), 172420 (lentils, raw),
  174815 (gin, rum, vodka and whiskey, 80 proof), 171869 (tonic water), 173681 (Alaska pollock, cooked). Net carbs are carbs minus fiber.
- Raw taro: PMID 36091877 and the North Carolina State plant database. Alcohol: PMID 10539756 and diabetes.org.
- Diet Pepsi: label photos of a US 12 fl oz can on Open Food Facts, 01280504.
"""

from datetime import datetime

from django.db import migrations

from core.content_corrections import apply_corrections, restore_corrections

BACKUP_KEY = "before_0012_correction"
USDA = "https://fdc.nal.usda.gov/food-details/{}/nutrients"
KETO_LIMIT = "[20 to 50 g a day](https://pubmed.ncbi.nlm.nih.gov/29763005/)"
DIET_PEPSI_LABEL = "https://world.openfoodfacts.org/product/01280504"

TARO = f"""Taro is a starchy root, and you eat it cooked. These are the figures for cooked taro and for foods made from the plant:

| Food | Amount | Net carbs |
|---|---|---|
| [Cooked taro]({USDA.format(168486)}) | 1/2 cup sliced, 66 g | 19.5 g |
| Cooked taro | 1 cup sliced, 132 g | 38.9 g |
| [Taro chips]({USDA.format(168865)}) | 1 oz, 28 g | 17.1 g |
| [Taro leaves, steamed]({USDA.format(168488)}) | 1 cup, 145 g | 2.9 g |

Net carbs are total carbs minus fiber. Keto diets often limit carbs to {KETO_LIMIT}, so half a cup of cooked taro uses up almost all of a 20 g limit. If you weigh taro before you cook it, count [22.4 g of net carbs per 100 g]({USDA.format(169308)}).

### Can you eat taro raw?

No. Raw or undercooked taro can cause [itching and pain](https://pubmed.ncbi.nlm.nih.gov/36091877/) when you eat it. The leaves [need cooking too](https://plants.ces.ncsu.edu/plants/colocasia-esculenta/).

### What can you use instead?

Some root vegetables have far fewer carbs. Per 100 g:

- Cooked taro has 29.5 g of net carbs.
- Boiled [turnips](/turnips) have [3.1 g]({USDA.format(170058)}).
- Raw [radishes](/radishes) have [1.8 g]({USDA.format(169276)}).

*Correction, December 26, 2026: this page used to give 23.3 g of net carbs per cup. That figure is for raw taro. A cup of cooked taro has about 39 g.*
"""  # noqa: E501

LENTILS = f"""The numbers look very different for dry and cooked lentils, because lentils soak up water as they cook:

| Lentils | Amount | Total carbs | Fiber | Net carbs |
|---|---|---|---|---|
| [Boiled]({USDA.format(172421)}) | 1/2 cup, 99 g | 19.9 g | 7.8 g | 12.1 g |
| Boiled | 1 cup, 198 g | 39.9 g | 15.6 g | 24.2 g |
| [Dry]({USDA.format(172420)}) | 1/4 cup, 48 g | 30.4 g | 5.1 g | 25.3 g |

Net carbs are total carbs minus fiber. Keto diets often limit carbs to {KETO_LIMIT}. A cup of boiled lentils is more than a 20 g limit, and half a cup uses up more than half of it.

### Why do labels show different figures?

Brands use different serving weights and list different amounts of fiber. On our pages, 1/4 cup of dry lentils has 10 g of net carbs from [Brown's Best](/lentils-by-browns-best) (32 g), 18 g from [Great Value](/lentils-by-great-value) and 24 g from [Goya](/dry-lentils-by-goya) (45 g). Check the label on your bag, and weigh the lentils if you can.

### What can you use instead?

[Black soybeans](/black-soy-beans) have far fewer net carbs than lentils, and you can use them in soups and stews.

*Correction, December 26, 2026: this page used to give 29.6 g of net carbs per 100 g. It did not say that this was for dry lentils, and it subtracted 30.5 g of fiber. USDA lists 10.7 g of fiber, so 100 g of dry lentils has about 52.7 g of net carbs.*
"""  # noqa: E501

DIET_PEPSI = f"""These figures come from the [label of a US 12 fl oz can]({DIET_PEPSI_LABEL}):

| Diet Pepsi | 12 fl oz can |
|---|---|
| Total carbs | 0 g |
| Sugar | 0 g |
| Calories | 0 |
| Sodium | 35 mg |
| Caffeine | 35 mg |

US labels can show [less than 0.5 g of carbs as 0 g](https://www.ecfr.gov/current/title-21/section-101.9), so a can may have a trace.

### Which sweeteners does it have?

Two: [aspartame](/aspartame) and [acesulfame potassium](/acesulfame-potassium), also called Ace-K. [Pepsi Zero Sugar](/pepsi-zero-sugar) uses the same two. That page explains what the World Health Organization said about aspartame in 2023.

**If you have phenylketonuria (PKU):** the can warns that Diet Pepsi contains phenylalanine, which comes from aspartame. People with PKU have to limit phenylalanine and [should avoid products with aspartame](https://medlineplus.gov/ency/article/001166.htm).

Recipes can change and can differ between countries, so check your can.

### Is there a soda without aspartame?

[Zevia](/zevia-soda) is sweetened with [stevia](/stevia).

*Correction, December 26, 2026: this page used to name acesulfame potassium as the sweetener and leave out aspartame.*
"""  # noqa: E501

GIN = f"""Plain gin has no carbs. USDA lists [0 g of carbs for 80-proof gin, rum, vodka and whiskey]({USDA.format(174815)}), and about 64 calories per fluid ounce. Those calories come from alcohol.

### Watch the mixer

Carbs in gin drinks come from what you add. Regular [tonic water]({USDA.format(171869)}) has about 32 g of carbs in 12 fl oz, more than a 20 g daily limit. Juice and simple syrup add sugar too. Plain soda water has none.

Flavored gins and canned gin drinks can have added sugar. Our figures are for plain gin, so check the label or the brand's website for anything else.

### What does alcohol do on keto?

It can slow fat burning for a few hours, even when the drink has no carbs. In a [study of eight healthy men](https://pubmed.ncbi.nlm.nih.gov/10539756/), 24 g of alcohol, a little less than two US standard drinks, cut fat burning by 73%.

**If you take insulin or a sulfonylurea for diabetes:** alcohol can cause [low blood sugar](https://diabetes.org/health-wellness/alcohol-and-diabetes), most of all without food. Ask your care team before you drink.

*Correction, December 26, 2026: this page used to say that New Amsterdam gin has 16 g of carbs per ounce. The 64 calories in that figure come from alcohol, not carbs. We changed the rating from 1 to 4, the same as our other gin pages.*
"""  # noqa: E501


def at(value):
    return datetime.fromisoformat(value)


CORRECTIONS = {
    "taro": {
        "expect": {
            "updated_at": at("2024-09-26T07:07:35.630692+00:00"),
            "rating": 1,
            "short_description": "Taro is not keto, as it contains an enormous amount of carbs.",
        },
        "short_description": (
            "Taro does not fit most keto diets. A cup of cooked taro has about 39 g of net carbs, "
            "and half a cup has about 19.5 g."
        ),
        "full_description": TARO,
    },
    "lentils": {
        "expect": {
            "updated_at": at("2025-02-03T10:26:42.499176+00:00"),
            "rating": 1,
            "short_description": (
                "Lentils are not keto-friendly. They're high in carbs (20g per 100g), which can quickly use up your "
                "daily carb limit on a keto diet. Keto typically restricts carbs to 20-50g per day, making lentils "
                "incompatible with this low-carb approach."
            ),
        },
        "short_description": (
            "Lentils do not fit most keto diets. A cup of boiled lentils has about 24 g of net carbs, "
            "and half a cup has about 12 g."
        ),
        "full_description": LENTILS,
    },
    "diet-pepsi": {
        "expect": {
            "updated_at": at("2024-09-26T07:07:07.811303+00:00"),
            "rating": 5,
            "short_description": "Diet Pepsi is keto-friendly, as it contains no carbs.",
        },
        "short_description": (
            "Diet Pepsi fits keto. The US label lists 0 g of carbs and 0 g of sugar in a 12 fl oz can. "
            "It is sweetened with aspartame and Ace-K."
        ),
        "full_description": DIET_PEPSI,
    },
    "gin-by-new-amsterdam": {
        "expect": {
            "updated_at": at("2024-09-26T07:20:30.252547+00:00"),
            "rating": 1,
            "short_description": (
                "Yes, gin by New Amsterdam is keto-friendly. It contains zero carbs and is distilled from grains, with "
                "the sugars removed during distillation. Enjoy in moderation, as alcohol can slow ketosis, but it "
                "won't directly impact carb intake."
            ),
        },
        "rating": 4,
        "short_description": (
            "Plain New Amsterdam gin fits keto, because plain gin has 0 g of carbs. "
            "Mixers and flavored gins can add sugar, so check those."
        ),
        "full_description": GIN,
    },
}


def share_of_limit(net):
    """Compare a serving with the strict end of the usual keto range, 20 g a day."""
    if net > 20:
        return "more than a 20 g daily limit"
    if net >= 15:
        return "most of a 20 g daily limit"
    if net > 10:
        return "more than half of a 20 g daily limit"
    return "half of a 20 g daily limit"


# slug: (live updated_at, name, serving, net carbs shown on the page)
SERVINGS = {
    "garbanzo-beans-by-great-value": ("2025-02-03T10:29:20.510899+00:00", "Great Value Garbanzo Beans", "Half a cup (130 g)", 16),
    "pinto-beans-by-hannaford": ("2025-02-03T10:29:06.758023+00:00", "Hannaford Pinto Beans", "Half a cup (130 g)", 15),
    "kidney-beans-by-great-value": ("2025-02-03T10:29:16.230847+00:00", "Great Value Kidney Beans", "Half a cup (130 g)", 11),
    "cannellini-beans-by-bushs-best": ("2025-02-03T10:28:33.482245+00:00", "Bush's Best Cannellini Beans", "Half a cup", 12),
    "steamed-lentils-by-trader-joes": ("2025-02-03T10:26:36.585033+00:00", "Trader Joe's Steamed Lentils", "Half a cup (100 g)", 15),
    "lentils-by-simple-truth": ("2025-02-03T10:26:39.860293+00:00", "Simple Truth Lentils", "Half a cup (130 g)", 16),
    "small-whole-green-lentils-by-trader-joes": ("2025-02-03T10:26:48.226768+00:00", "Trader Joe's Small Whole Green Lentils", "A quarter cup dry", 15),
    "dry-lentils-by-goya": ("2025-02-03T10:26:37.538315+00:00", "Goya Dry Lentils", "A quarter cup dry (45 g)", 24),
    "lentils-by-browns-best": ("2025-02-03T10:26:42.354551+00:00", "Brown's Best Lentils", "A quarter cup dry (32 g)", 10),
    "lentils-by-essential-everyday": ("2025-02-03T10:26:49.836772+00:00", "Essential Everyday Lentils", "A quarter cup dry (35 g)", 16),
    "lentils-by-kroger": ("2025-02-03T10:26:44.960186+00:00", "Kroger Lentils", "A quarter cup dry (35 g)", 18),
    "green-lentils-by-simple-truth-organic": ("2025-02-03T10:26:49.836960+00:00", "Simple Truth Organic Green Lentils", "A quarter cup dry", 18),
    "lentils-by-great-value": ("2025-02-03T10:26:33.846980+00:00", "Great Value Lentils", "A quarter cup dry", 18),
    "jodhpur-lentils-by-tasty-bite": ("2025-02-03T10:26:45.684040+00:00", "Tasty Bite Jodhpur Lentils", "Half a pack (5 oz)", 12),
    "madras-lentils-by-tasty-bite": ("2025-02-03T10:26:37.453940+00:00", "Tasty Bite Madras Lentils", "Half a pack (140 g)", 11),
    "cooked-lentils": ("2025-02-03T10:26:36.348310+00:00", "Cooked lentils", "100 g cooked with fat", 11),
    "cooked-lentils-fat-not-added-in-cooking": ("2025-02-03T10:26:34.080210+00:00", "Cooked lentils", "A cup (191 g)", 23),
    "cooked-lentils-fat-added-in-cooking": ("2025-02-03T10:26:33.079702+00:00", "Cooked lentils", "A cup cooked with fat (196 g)", 22),
    "lentils-mature-seeds-with-salt-cooked-boiled": ("2025-02-03T10:26:39.821143+00:00", "Boiled lentils", "A cup (198 g)", 24),
    "cooked-dry-beans": ("2025-02-03T10:29:16.702771+00:00", "Cooked beans", "A cup", 27),
    "cooked-pinto-calico-or-red-beans-fat-not-added-in-cooking": ("2025-02-03T10:29:08.939906+00:00", "Pinto, calico and red beans", "A cup cooked (173 g)", 27),
}  # fmt: skip

# slug: (live updated_at, new short answer, new rating or None)
OTHER_ANSWERS = {
    "pinto-beans-by-southern-home": (
        "2025-02-03T10:29:16.204113+00:00",
        "Southern Home Pinto Beans are hard to fit into keto. A quarter cup dry (36 g) has about 8 g of net carbs, "
        "a large part of a 20 g daily limit.",
        None,
    ),
    "sugar-free-low-calorie-syrup-by-golden-griddle": (
        "2025-06-09T12:31:04.016910+00:00",
        "A quarter cup of this syrup has 8 g of total carbs. Our figures do not show how much is sugar alcohol, "
        "so check the label before you count net carbs.",
        None,
    ),
    "low-carb-sugar-free-syrup-by-sunny-acres": (
        "2025-06-09T12:31:04.977963+00:00",
        "A quarter cup of this syrup has 14 g of total carbs. Our figures do not show how much is sugar alcohol, "
        "so check the label before you count net carbs.",
        None,
    ),
    "sugar-free-low-calorie-syrup-by-carys": (
        "2025-06-09T12:31:07.257757+00:00",
        "Cary's sugar-free syrup can fit keto in small amounts. Two tablespoons have about 3 g of carbs, so count them.",
        3,
    ),
    "peanut-butter-by-keto-kookie": (
        "2025-06-23T15:26:29.264277+00:00",
        "Two Keto Kookie Peanut Butter cookies (50 g) have 16 g of carbs and 3 g of fiber. "
        "Check the label for sugar alcohols, which can lower the net carbs.",
        None,
    ),
    "alaska-pollock-by-pure-catch": (
        "2024-10-02T19:32:27.737070+00:00",
        "This pollock is hard to fit into keto. A 170 g serving has 16 g of carbs. "
        "Plain cooked pollock has none, so check the label for a coating.",
        None,
    ),
    "matcha-collagen-by-vital-proteins": (
        "2025-07-03T16:13:37.700916+00:00",
        "Matcha Collagen is hard to fit into strict keto. A 14 g scoop has about 5 g of net carbs, not 0 g. "
        "That is a quarter of a 20 g daily limit.",
        None,
    ),
    "keto-os-max-raspberry-lemonade-by-pruvit": (
        "2024-09-26T08:25:14.322300+00:00",
        "Keto OS Max Raspberry Lemonade is hard to fit into strict keto. A 19 g packet has 6 g of carbs, "
        "almost a third of a 20 g daily limit.",
        None,
    ),
    "cauliflower-in-a-cheddar-cheese-sauce-by-wegmans": (
        "2024-09-30T07:43:38.138664+00:00",
        "This side dish is hard to fit into keto. Half a cup (118 g) has about 9 g of net carbs, "
        "almost half of a 20 g daily limit.",
        None,
    ),
}  # fmt: skip

NOTE = (
    "\n\n*Correction, December 26, 2026: the short answer at the top of this page did not match the figures here. "
    "Now it does.*\n"
)
# Text to replace in the bodies: a leftover from the text generator, and sentences that contradict the same page.
BODY_EDITS = {
    "cannellini-beans-by-bushs-best": [("(Word count: 249)", "")],
    "low-carb-sugar-free-syrup-by-sunny-acres": [
        ("7-14g net carbs", "3.5-7g of carbs"),
        ("A single 1/4 cup serving consumes", "If all 14g count, a single 1/4 cup serving uses"),
    ],
    "sugar-free-low-calorie-syrup-by-golden-griddle": [
        ("At 8g net carbs per serving, it consumes", "If all 8g count, one serving uses"),
    ],
    "peanut-butter-by-keto-kookie": [
        ("these cookies contain **13g net carbs**", "these cookies contain **up to 13g net carbs**"),
        ("The 13g net carbs represent", "If none of the carbs are sugar alcohols, the 13g represent"),
        ("(6.5g net carbs)", "(up to 6.5g net carbs)"),
    ],
    "lentils-by-great-value": [
        ("exceeds the typical daily carb limit for keto (20-50g)", "uses most of a 20g daily limit"),
    ],
    "lentils-by-kroger": [("exceeds many people's entire daily allowance", "uses most of a 20g daily limit")],
}


def short_answers():
    """Return {slug: (updated_at, short answer, rating or None)} for the pages that keep their body text."""
    answers = dict(OTHER_ANSWERS)
    for slug, (updated_at, name, serving, net) in SERVINGS.items():
        text = f"{name} do not fit most keto diets. {serving} has about {net} g of net carbs, {share_of_limit(net)}."
        answers[slug] = (updated_at, text, None)
    return answers


def corrected_body(slug, body):
    for old, new in BODY_EDITS.get(slug, []):
        body = body.replace(old, new)
    return body.rstrip() + NOTE


def new_values(slug, body, short, rating):
    values = {"short_description": short, "full_description": corrected_body(slug, body)}
    return values if rating is None else {**values, "rating": rating}


def correct_answers(apps, schema_editor):
    product_model = apps.get_model("core", "Product")
    apply_corrections(product_model, CORRECTIONS, BACKUP_KEY)
    for slug, (updated_at, short, rating) in short_answers().items():
        product = product_model.objects.filter(slug=slug).first()
        if product is None:
            continue
        values = new_values(slug, product.full_description, short, rating)
        correction = {"expect": {"updated_at": at(updated_at)}, **values}
        apply_corrections(product_model, {slug: correction}, BACKUP_KEY)


def restore_answers(apps, schema_editor):
    product_model = apps.get_model("core", "Product")
    restore_corrections(product_model, CORRECTIONS, BACKUP_KEY)
    for slug, (_, short, rating) in short_answers().items():
        product = product_model.objects.filter(slug=slug).first()
        backup = ((product and product.data) or {}).get(BACKUP_KEY)
        if backup:
            values = new_values(slug, backup["full_description"], short, rating)
            restore_corrections(product_model, {slug: values}, BACKUP_KEY)


class Migration(migrations.Migration):
    dependencies = [("core", "0011_add_sugar_alcohols_post")]

    operations = [migrations.RunPython(correct_answers, restore_answers)]
