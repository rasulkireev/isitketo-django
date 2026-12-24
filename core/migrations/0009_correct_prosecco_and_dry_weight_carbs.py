"""Correct sparkling wine carbs that were given per litre, and bean and corn carbs that were given for dry food.

Sources, all read on 2026-12-24:
- Sugar terms for sparkling wine: Regulation (EU) 2019/33, Article 47 and Annex III Part A. The Prosecco DOC consortium
  and the Champagne committee publish the same limits. The old Prosecco pages gave "12-17 g per 5 oz glass", which is
  the Extra Dry range in grams per litre. A 5 fl oz glass is 148 ml.
- Sparkling wine in general: USDA FoodData Central 2710687 (2.31 g carbs, 1 g sugars per 100 g; 30 g per fl oz). USDA
  builds this entry from table wine, so it is an estimate.
- Veuve Clicquot Yellow Label: 9 g/l dosage, from the producer's page.
- Beans and corn: USDA FoodData Central, SR Legacy. The old figures used 173734 (dry black beans), 173744 (dry kidney
  beans) and 170288 (dry field corn). Net carbs are carbs minus fiber.
- Daily carb range: PMID 29763005. Alcohol and low blood glucose: American Diabetes Association. Toxin in raw kidney
  beans: World Health Organization.
"""

from datetime import datetime, timezone

from django.db import migrations

from core.content_corrections import apply_corrections, restore_corrections

BACKUP_KEY = "before_0009_correction"
USDA = "https://fdc.nal.usda.gov/food-details/{}/nutrients"
EU_RULES = "https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:32019R0033"
KETO_LIMIT = "[20 to 50 g a day](https://pubmed.ncbi.nlm.nih.gov/29763005/)"
ALCOHOL_SAFETY = (
    "If you take insulin or a sulfonylurea for diabetes, drinking alcohol can cause "
    "[low blood glucose](https://diabetes.org/health-wellness/alcohol-and-diabetes), even hours after your last drink."
)

SUGAR_TABLE = """| Word on the label | Sugar per liter | 5 fl oz glass | 750 ml bottle |
|---|---|---|---|
| Brut Nature | Under 3 g | Under 0.5 g | Under 2.3 g |
| Extra Brut | Up to 6 g | Up to 0.9 g | Up to 4.5 g |
| Brut | Under 12 g | Under 1.8 g | Under 9 g |
| Extra Dry | 12 to 17 g | 1.8 to 2.5 g | 9 to 12.8 g |
| Dry | 17 to 32 g | 2.5 to 4.7 g | 12.8 to 24 g |
| Demi-Sec | 32 to 50 g | 4.7 to 7.4 g | 24 to 37.5 g |"""

TOTAL_CARBS = f"""Sugar is not the only carb in wine, so total carbs can be higher than the table shows. USDA's general entry for [sparkling wine]({USDA.format(2710687)}) works out to about 3.5 g of carbs in a 5 fl oz glass, including 1.5 g of sugar. USDA bases that entry on still wine, so use it as an estimate."""  # noqa: E501

PROSECCO = f"""The sweetness word on the bottle tells you how much sugar is in the wine. [EU rules]({EU_RULES}) set the limits, and the [Prosecco DOC consortium](https://www.prosecco.wine/en/prosecco/discover/types/) lists the same ones:

{SUGAR_TABLE}

We worked out the glass and bottle amounts from the limits per liter. If a label states an amount of sugar, the wine may differ from it by up to 3 g per liter, but it must still meet the limit for its sweetness word.

### Which Prosecco has the least sugar?

Look for Brut Nature, Extra Brut or Brut. **Extra Dry is sweeter than Brut**, and Dry is sweeter still.

Prosecco DOC Rosé uses the same words, from Brut Nature to Extra Dry.

The table is for fully sparkling Prosecco, called Spumante. Lightly sparkling Frizzante follows a different scale. On a Frizzante, "secco" or "dry" means at most 4 g of sugar per liter, or up to 9 g if the wine is acidic enough.

### How many carbs are in a glass of Prosecco?

{TOTAL_CARBS}

Keto diets often limit carbs to {KETO_LIMIT}. One glass of Brut or Extra Dry can fit, but several glasses add up. Juice, syrup and liqueurs in cocktails add more.

### Does Prosecco have more sugar than Champagne?

Not as a rule. [Champagne](/champagne) uses the same scale, so a Brut of either kind has under 12 g of sugar per liter. Within that limit, either one can be the sweeter wine.

{ALCOHOL_SAFETY}

*Correction, December 24, 2026: this page used to say that Prosecco has 12 to 17 g of carbs per 5 oz glass and is not keto-friendly. For an Extra Dry Prosecco, 12 to 17 g is the sugar in a whole liter.*
"""  # noqa: E501

LUNETTA = f"""The nutrition record behind this page lists 2 g of carbs and 110 calories for a 5 fl oz glass of Lunetta Prosecco. We could not find a nutrition label from the producer, so treat those figures as approximate. USDA's general estimate for [sparkling wine]({USDA.format(2710687)}) is higher, at about 3.5 g of carbs.

You can check the sugar yourself. Find the sweetness word on the bottle:

- **Brut:** under 1.8 g of sugar per 5 fl oz glass
- **Extra Dry:** 1.8 to 2.5 g
- **Dry:** 2.5 to 4.7 g

These amounts come from the [EU limits for sparkling wine]({EU_RULES}). Our [Prosecco page](/prosecco) has the full table, including amounts per bottle.

Keto diets often limit carbs to {KETO_LIMIT}, so one glass can fit if you count it.

{ALCOHOL_SAFETY}

*Correction, December 24, 2026: this page used to say that Lunetta has 12 to 17 g of carbs per 5 oz glass and is not keto-friendly. Its own nutrition record lists 2 g.*
"""  # noqa: E501

CHAMPAGNE = f"""Most Champagne has some sugar. The word on the label tells you how much. These are the [EU limits]({EU_RULES}), which the [Champagne committee](https://www.champagne.fr/en/about-champagne/how-champagne-is-made/dosage) also describes, except for Extra Brut:

{SUGAR_TABLE}

We worked out the glass and bottle amounts from the limits per liter. On Champagne, Dry often appears as "Sec". The sweetest style, Doux, has more than 50 g per liter. That is more than 7.4 g per glass and 37.5 g per bottle.

### How many carbs are in a glass of Champagne?

{TOTAL_CARBS}

Keto diets often limit carbs to {KETO_LIMIT}. One glass of Brut can fit, but several glasses add up. [Prosecco](/prosecco) uses the same sweetness words.

{ALCOHOL_SAFETY}

*Correction, December 24, 2026: this page used to say that Champagne has no sugar. Only the driest styles come close to that.*
"""  # noqa: E501

VEUVE = f"""Veuve Clicquot lists a [dosage of 9 g per liter](https://www.veuveclicquot.com/en-int/veuve-clicquot-yellow-label-brut-champagne-11003681.html) for its Brut Yellow Label. Dosage is the sugar added before the final cork. At that level, a 5 fl oz glass has about 1.3 g of added sugar and a 750 ml bottle has about 6.8 g.

As a Brut, the wine must have [under 12 g of sugar per liter]({EU_RULES}), or under 1.8 g per glass. The Demi-Sec from the same house is a sweeter style.

### How many carbs are in a glass?

{TOTAL_CARBS}

Keto diets often limit carbs to {KETO_LIMIT}, so one glass can fit if you count it. Our [Champagne page](/champagne) compares all the sweetness levels.

{ALCOHOL_SAFETY}

*Correction, December 24, 2026: this page used to say that this Champagne is not keto-friendly, and then that it fits keto well. It also gave its figures for a 1 oz pour.*
"""  # noqa: E501

BLACK_BEANS = f"""The figures depend on whether the beans are cooked or dry:

| Black beans | Amount | Net carbs |
|---|---|---|
| [Boiled]({USDA.format(173735)}) | 1/2 cup, 86 g | 12.9 g |
| Boiled | 1 cup, 172 g | 25.8 g |
| [Canned, with the liquid]({USDA.format(175188)}) | 1 cup, 240 g | 23.2 g |
| [Dry, before cooking]({USDA.format(173734)}) | 1 cup, 194 g | 90.9 g |

Net carbs are total carbs minus fiber. Keto diets often limit carbs to {KETO_LIMIT}, so one cup of cooked black beans can use up a whole day's limit.

### Can you have a small amount?

Two tablespoons of boiled black beans, about 22 g, have 3.2 g of net carbs. That can work as a topping if you count it.

[Black soy beans](/black-soy-beans) have far fewer carbs and can replace black beans in chili or soup. Our [beans page](/beans) compares more kinds.

*Correction, December 24, 2026: this page used to give 91 g of net carbs per cup without saying that the figure was for dry beans. A cup of cooked black beans has about 26 g.*
"""  # noqa: E501

KIDNEY_BEANS = f"""The figures depend on whether the beans are cooked or dry:

| Red kidney beans | Amount | Net carbs |
|---|---|---|
| [Boiled]({USDA.format(175194)}) | 1/2 cup, 89 g | 13.6 g |
| Boiled | 1 cup, 177 g | 27.3 g |
| [Canned, drained and rinsed]({USDA.format(175243)}) | 1 cup, 158 g | 23.4 g |
| [Dry, before cooking]({USDA.format(173744)}) | 1 cup, 184 g | 84.8 g |

Net carbs are total carbs minus fiber. Keto diets often limit carbs to {KETO_LIMIT}, so one cup of cooked kidney beans can use up a whole day's limit.

Do not eat kidney beans raw or undercooked. They contain a natural toxin that can cause severe vomiting and diarrhea. To destroy it, [soak dried beans for at least 12 hours, then boil them hard for at least 10 minutes](https://www.who.int/news-room/fact-sheets/detail/natural-toxins-in-food). Canned kidney beans have already been treated this way.

### Alternatives

[Black soy beans](/black-soy-beans) have far fewer carbs and can replace kidney beans in chili. Our [beans page](/beans) compares more kinds.

*Correction, December 24, 2026: this page used to give 84.8 g of net carbs per cup without saying that the figure was for dry beans. A cup of cooked kidney beans has about 27 g.*
"""  # noqa: E501

CORN = f"""These figures are for yellow sweet corn, the kind you eat on the cob or from a can:

| Sweet corn | Amount | Net carbs |
|---|---|---|
| [Boiled]({USDA.format(169999)}) | 1 medium ear, 103 g | 19.1 g |
| Boiled, cut off the cob | 1/2 cup, 75 g | 13.8 g |
| Boiled, cut off the cob | 1 cup, 149 g | 27.7 g |
| [Canned, drained]({USDA.format(169214)}) | 1 cup, 164 g | 20.2 g |

Net carbs are total carbs minus fiber. Keto diets often limit carbs to {KETO_LIMIT}, so one ear can use up most of a 20 g limit.

*Correction, December 24, 2026: this page used to give 111 g of net carbs per cup. That figure was for dry field corn, the grain, and not for sweet corn. A cup of boiled sweet corn has about 28 g.*
"""  # noqa: E501

CANNED_BLACK_BEANS = f"""USDA lists [canned black beans]({USDA.format(175188)}) with 39.7 g of carbs and 16.6 g of fiber per cup (240 g, including the liquid). That leaves these net carbs:

| Canned black beans, with the liquid | Net carbs |
|---|---|
| 1/4 cup, 60 g | 5.8 g |
| 1/2 cup, 120 g | 11.6 g |
| 1 cup, 240 g | 23.2 g |

Keto diets often limit carbs to {KETO_LIMIT}. Figures are rounded and brands differ, so check the label on your can. Half a cup of drained beans has more carbs, because the liquid no longer takes up part of the cup.

[Black soy beans](/black-soy-beans) have far fewer carbs. For beans you cook yourself, see [black beans](/black-beans).

*Correction, December 24, 2026: the short answer on this page used to say 20 g of net carbs per half cup. The USDA figures give about 12 g.*
"""  # noqa: E501


def utc(*args):
    return datetime(*args, tzinfo=timezone.utc)


CORRECTIONS = {
    "prosecco": {
        "expect": {
            "updated_at": utc(2024, 9, 26, 8, 43, 7, 338269),
            "rating": 2,
            "short_description": (
                "Prosecco is not keto-friendly. It contains significant carbs from residual sugar, typically 12-17g per "
                "5oz glass. This can quickly use up your daily carb allowance on a keto diet, potentially disrupting "
                "ketosis. Opt for drier wines or spirits instead."
            ),
        },
        "rating": 3,
        "short_description": (
            "One glass of Brut or Extra Dry Prosecco can fit keto. USDA's estimate for sparkling wine is about 3.5 g "
            "of carbs per 5 fl oz. Brut has less sugar."
        ),
        "full_description": PROSECCO,
    },
    "prosecco-by-lunetta": {
        "expect": {
            "updated_at": utc(2025, 1, 13, 17, 41, 3, 735398),
            "rating": 3,
            "short_description": (
                "Prosecco by Lunetta is not keto-friendly. It contains significant carbs from sugar, typically 12-17g "
                "per 5oz glass. The high carb content can quickly use up your daily carb allowance on a keto diet and "
                "potentially disrupt ketosis."
            ),
        },
        "short_description": (
            "One glass of Lunetta Prosecco can fit keto. The nutrition record we have lists about 2 g of carbs "
            "per 5 fl oz glass."
        ),
        "full_description": LUNETTA,
    },
    "champagne": {
        "expect": {
            "updated_at": utc(2025, 1, 13, 17, 41, 7, 11223),
            "rating": 2,
            "short_description": (
                "Champagne can be keto-friendly in moderation. It's low in carbs (about 1-2g per 5oz glass) and has no "
                "sugar. However, alcohol can slow ketosis, so limit intake. Opt for brut or extra brut varieties for "
                "the lowest carb content."
            ),
        },
        "rating": 3,
        "short_description": (
            "One glass of Brut Champagne can fit keto. It has under 1.8 g of sugar per 5 fl oz, and USDA estimates "
            "about 3.5 g of total carbs for sparkling wine."
        ),
        "full_description": CHAMPAGNE,
    },
    "nv-brut-champagne-by-veuve-clicquot": {
        "expect": {
            "updated_at": utc(2025, 1, 13, 17, 41, 3, 257064),
            "rating": 3,
            "short_description": (
                "NV Brut Champagne by Veuve Clicquot is not keto-friendly. While it's low in carbs (2-3g per glass), "
                "alcohol can disrupt ketosis. Occasional small amounts may fit some keto plans, but it's best to avoid "
                "or limit champagne for optimal ketosis."
            ),
        },
        "short_description": (
            "One glass of Veuve Clicquot Brut can fit keto. It has about 1.3 g of added sugar per 5 fl oz. "
            "USDA estimates 3.5 g of total carbs for sparkling wine."
        ),
        "full_description": VEUVE,
    },
    "black-beans": {
        "expect": {
            "updated_at": utc(2024, 9, 26, 7, 7, 18, 509117),
            "rating": 2,
            "short_description": "Black beans are not keto, as they're loaded with carbs.",
        },
        "rating": 1,
        "short_description": (
            "Black beans do not fit most keto diets. A cup of cooked black beans has about 26 g of net carbs, "
            "and half a cup has about 13 g."
        ),
        "full_description": BLACK_BEANS,
    },
    "kidney-beans": {
        "expect": {
            "updated_at": utc(2024, 9, 26, 7, 7, 53, 341473),
            "rating": 1,
            "short_description": "Kidney beans are not keto, as they contain an enormous amount of carbs.",
        },
        "short_description": (
            "Kidney beans do not fit most keto diets. A cup of cooked kidney beans has about 27 g of net carbs, "
            "and half a cup has about 14 g."
        ),
        "full_description": KIDNEY_BEANS,
    },
    "corn": {
        "expect": {
            "updated_at": utc(2024, 9, 26, 7, 8, 36, 911488),
            "rating": 1,
            "short_description": "Corn is decidedly not keto, as it's packed with carbs.",
        },
        "short_description": (
            "Corn does not fit most keto diets. A medium ear of sweet corn has about 19 g of net carbs, "
            "and a cup has about 28 g."
        ),
        "full_description": CORN,
    },
    "black-beans-canned": {
        "expect": {
            "updated_at": utc(2025, 2, 3, 10, 28, 20, 28574),
            "rating": 1,
            "short_description": (
                "Black beans are not keto-friendly. They're high in carbs (20g net carbs per 1/2 cup), which can quickly "
                "use up your daily carb limit on a keto diet. Opt for low-carb alternatives like green beans or "
                "zucchini instead."
            ),
        },
        "short_description": (
            "Canned black beans do not fit most keto diets. Half a cup, measured with the liquid, has about 12 g "
            "of net carbs. Drained beans have more."
        ),
        "full_description": CANNED_BLACK_BEANS,
    },
}


def correct_answers(apps, schema_editor):
    apply_corrections(apps.get_model("core", "Product"), CORRECTIONS, BACKUP_KEY)


def restore_answers(apps, schema_editor):
    restore_corrections(apps.get_model("core", "Product"), CORRECTIONS, BACKUP_KEY)


class Migration(migrations.Migration):
    dependencies = [("core", "0008_add_fruit_portions_post")]

    operations = [migrations.RunPython(correct_answers, restore_answers)]
