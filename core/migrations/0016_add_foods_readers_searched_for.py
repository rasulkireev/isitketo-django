# flake8: noqa: E501
"""Add pages for five foods that readers typed into the food search and did not find, and name eggplant's other names.

Sources, read on 2026-12-29:
- USDA FoodData Central. The record number is in each link. Net carbs are carbs minus fiber.
- Marmite: UK label photo on Open Food Facts 5000184201199 (the typed serving size there is wrong). The New Zealand product is a different one (marmite.co.nz/faqs).
- Vegemite: vegemite.com.au product page.
- Aperol: sugar per liter from Vinmonopolet, Norway's state wine and spirits shop. Spritz recipe from aperol.com.
- Biscoff: US product pages on biscoff.com.
- Tyramine and MAOIs: MedlinePlus a682089 (phenelzine).
"""

from datetime import datetime

from django.db import migrations

from core.content_corrections import apply_corrections, restore_corrections

BACKUP_KEY = "before_0016_correction"
USDA = "https://fdc.nal.usda.gov/food-details/{}/nutrients"
KETO_LIMIT = "[20 to 50 g a day](https://pubmed.ncbi.nlm.nih.gov/29763005/)"
AHA = "https://www.heart.org/en/healthy-living/healthy-eating/eat-smart/nutrition-basics/alcohol-and-heart-health"
CDC = "https://www.cdc.gov/alcohol/about-alcohol-use/moderate-alcohol-use.html"
MARMITE_LABEL = "https://world.openfoodfacts.org/product/5000184201199"
MARMITE_NZ = "https://marmite.co.nz/faqs/"
VEGEMITE_SITE = "https://vegemite.com.au/products/vegemite/"
PHENELZINE = "https://medlineplus.gov/druginfo/meds/a682089.html"
APEROL_SUGAR = "https://www.vinmonopolet.no/Land/Italia/Aperol/p/11685201"
APEROL_SPRITZ = "https://www.aperol.com/aperol-spritz-cocktail/"
BISCOFF_COOKIES = "https://www.biscoff.com/us/our-products/biscoff-classic-cookies-88oz"
BISCOFF_SPREAD = "https://www.biscoff.com/us/our-products/biscoff-creamy-cookie-butter"

EDAMAME = f"""Edamame are young soybeans. They have far fewer carbs than most beans:

| Edamame, shelled | Amount | Net carbs |
|---|---|---|
| [Frozen, cooked]({USDA.format(168411)}) | 1/2 cup, 77.5 g | 2.9 g |
| Frozen, cooked | 1 cup, 155 g | 5.8 g |

Net carbs are total carbs minus fiber. A cup also has 18.5 g of protein. Keto diets often limit carbs to {KETO_LIMIT}, so half a cup is easy to fit. The weights are for the beans alone. You do not eat the pods.

### Is dry-roasted edamame keto?

It depends on the brand, so check the label. These are all for a 30 g serving:

| Dry-roasted edamame | Net carbs |
|---|---|
| [Market District, salted]({USDA.format(2452202)}) | 1 g |
| [Seapoint Farms, sea salt]({USDA.format(1875775)}) | 3 g |
| [Good Sense, salted]({USDA.format(2021966)}) | 6 g |

### Is edamame pasta keto?

It can fit, but it is not carb-free. A 2 oz (56 g) dry serving of [Explore Cuisine edamame spaghetti]({USDA.format(2609055)}) has 7 g of net carbs, and [Seapoint Farms edamame spaghetti]({USDA.format(2392297)}) has 9 g.

### Which other beans are low in carbs?

[Black soy beans](/black-soy-beans) are also soybeans and are low in carbs. Most other [beans](/beans) have much more. [Tofu](/tofu) is made from soybeans too.
"""

YEAST_SPREADS = f"""| Spread | Portion on the label | Carbs per portion | Carbs per 100 g |
|---|---|---|---|
| [Marmite, UK]({MARMITE_LABEL}) | 8 g | 2.4 g | 30 g |
| [Vegemite, Australia]({VEGEMITE_SITE}) | 5 g | Less than 1 g | 11.1 g |
"""
TOAST = f"""One 25 g slice of [white bread]({USDA.format(174924)}) has 11.7 g of net carbs. That is more than half of a 20 g daily limit. Try the spread on a [low-carb bread](/bread) or stir a little into a stew."""
MAOI = f"""### Who should be careful with it?

People who take an MAOI, such as phenelzine, can have a serious reaction to foods that are high in tyramine. [MedlinePlus]({PHENELZINE}) names fermented yeast products among the foods that may contain it. If you take one of these medicines, ask your doctor or pharmacist before you eat yeast spreads."""

MARMITE = f"""Marmite is a salty spread made from yeast. You use so little of it that the carbs stay low:

{YEAST_SPREADS}
The photo of the Marmite label shows 8 g for two slices of bread. If you use less, count 0.3 g of carbs for each gram. Labels in the UK leave fiber out of the carbs, so do not subtract it again.

### Is Marmite on toast keto?

It is hard to fit on regular bread. {TOAST}

### Is Marmite the same everywhere?

No. The Marmite sold in New Zealand comes from [a different company and has a different recipe]({MARMITE_NZ}). The figures above are for the UK one, so check the label on your jar.

### Is Marmite gluten-free?

No. The UK label lists barley, wheat, oats and rye.

### Is Marmite high in salt?

Yes. The UK label lists 0.86 g of salt in an 8 g portion.

{MAOI}
"""

VEGEMITE = f"""Vegemite is a salty Australian spread made from yeast. One serving has about 0.6 g of carbs:

{YEAST_SPREADS}
Australian labels leave fiber out of the carbs, so do not subtract it again.

### Is Vegemite on toast keto?

It is hard to fit on regular bread. {TOAST}

### Is Vegemite lower in carbs than Marmite?

Yes. For the same weight, Vegemite has a little over a third of the carbs in UK [Marmite](/marmite). Both have few carbs in a thin layer.

### Is Vegemite high in salt?

Yes. A 5 g serving has 165 mg of sodium.

{MAOI}
"""

APEROL = f"""Aperol is a sweet liqueur. Vinmonopolet, Norway's state-owned wine and spirits shop, lists [250 g of sugar per liter]({APEROL_SUGAR}). We used that figure, because we could not find one from the producer:

| Aperol | Sugar |
|---|---|
| 1 fl oz, 30 ml | 7.5 g |
| 2 fl oz, 60 ml | 15 g |

Keto diets often limit carbs to {KETO_LIMIT}, so 2 fl oz can use up three quarters of a 20 g limit.

### Is an Aperol Spritz keto?

No. The [producer's recipe]({APEROL_SPRITZ}) has 60 ml of Aperol, 90 ml of Prosecco and 30 ml of soda water. The Aperol alone brings 15 g of sugar. The Prosecco adds about 2 g of carbs, going by [USDA's estimate for sparkling wine]({USDA.format(2710687)}). That makes about 17 g in one glass.

### What can you drink instead?

- Brut [Prosecco](/prosecco) without the Aperol. USDA's estimate for sparkling wine is about 3.5 g of carbs per 5 fl oz.
- [Gin](/gin) with plain soda water has no carbs. Tonic water usually contains sugar.

Do not drink alcohol for your health. The American Heart Association says that [no research has proven]({AHA}) that alcohol improves heart health. The CDC says that [even moderate drinking may raise your risk]({CDC}) of death and chronic disease, compared with not drinking.
"""

BISCOFF = f"""Biscoff cookies are made mostly from wheat flour and sugar. They have no fiber on the US label, so all the carbs count:

| Lotus Biscoff | Amount | Carbs |
|---|---|---|
| [Classic cookies]({BISCOFF_COOKIES}) | 1 cookie, about 7.8 g | 5.8 g |
| Classic cookies | 4 cookies, 31 g | 23 g |
| [Creamy cookie butter]({BISCOFF_SPREAD}) | 1 tablespoon, 15 g | 8.5 g |
| Creamy cookie butter | 2 tablespoons, 30 g | 17 g |

The label gives the figures for 4 cookies and for 2 tablespoons. We divided them for the smaller amounts. Cookie sizes differ between packs, so check yours.

Keto diets often limit carbs to {KETO_LIMIT}. Four cookies are over a 20 g limit.

### Is Biscoff spread keto?

No. The spread is made from the cookies, with added oil and sugar. One tablespoon has more carbs than a cookie.

### Is speculoos the same as Biscoff?

Speculoos is a kind of spiced cookie, and Biscoff is the Lotus brand of it. Check the label of other brands too.

### What can you eat instead?

Look for cookies made with almond or coconut flour and a sweetener. We have pages on [Fat Snax cookies](/fat-snax-cookies), [Quest protein cookies](/quest-protein-cookie) and [homemade keto chocolate chip cookies](/keto-chocolate-chip-cookie). [How to count sugar alcohols](/blog/do-sugar-alcohols-count-as-carbs-on-keto) explains the numbers on their labels.
"""

EGGPLANT = f"""Eggplant is also called aubergine or brinjal. It is low in carbs, but a cup of cooked eggplant holds more than a cup of raw cubes:

| Eggplant | Amount | Net carbs |
|---|---|---|
| [Raw, cubes]({USDA.format(169228)}) | 1 cup, 82 g | 2.4 g |
| [Boiled, cubes]({USDA.format(169229)}) | 1/2 cup, 49.5 g | 3.1 g |
| Boiled, cubes | 1 cup, 99 g | 6.2 g |

Net carbs are total carbs minus fiber. Keto diets often limit carbs to {KETO_LIMIT}.

### Is fried eggplant keto?

Eggplant soaks up a lot of oil, which adds fat but no carbs. Breadcrumbs and flour do add carbs, so eggplant parmesan with a regular breaded crust is much harder to fit.

### What about baba ganoush and moussaka?

Baba ganoush is mostly eggplant, tahini, lemon and oil, so a small portion can fit. Recipes differ, and pita bread adds many carbs. Moussaka often contains potatoes and a sauce thickened with flour, so check the recipe.

*Update, December 29, 2026: we added cooked eggplant and its other names. We removed a claim that a compound in eggplant protects brain cells, because the page gave no source.*
"""

# slug: fields of the new page.
PAGES = {
    "edamame": {
        "name": "Edamame",
        "category": "Legumes and Pulses",
        "rating": 4,
        "short_description": (
            "Edamame can fit keto. Half a cup of shelled, cooked edamame has about 3 g of net carbs, "
            "and a full cup has about 6 g."
        ),
        "full_description": EDAMAME,
    },
    "marmite": {
        "name": "Marmite",
        "category": "Condiments and Sauces",
        "rating": 4,
        "short_description": (
            "Marmite can fit keto in a thin layer. The UK label lists 2.4 g of carbs per 8 g portion. "
            "Regular toast has far more."
        ),
        "full_description": MARMITE,
    },
    "vegemite": {
        "name": "Vegemite",
        "category": "Condiments and Sauces",
        "rating": 5,
        "short_description": (
            "Vegemite fits keto. A 5 g serving has less than 1 g of carbs. Regular toast is the problem, "
            "with about 12 g of net carbs a slice."
        ),
        "full_description": VEGEMITE,
    },
    "aperol": {
        "name": "Aperol",
        "category": "Alcoholic Beverages",
        "rating": 1,
        "short_description": (
            "Aperol does not fit most keto diets. It has about 15 g of sugar per 2 fl oz, "
            "and an Aperol Spritz has about 17 g of carbs."
        ),
        "full_description": APEROL,
    },
    "biscoff-cookies": {
        "name": "Biscoff Cookies",
        "category": "Desserts and Sweets",
        "rating": 1,
        "has_plural_title": True,
        "short_description": (
            "Biscoff cookies do not fit most keto diets. One cookie has about 6 g of carbs, "
            "and a serving of four has 23 g."
        ),
        "full_description": BISCOFF,
    },
}

CORRECTIONS = {
    "eggplant": {
        "expect": {
            "updated_at": datetime.fromisoformat("2024-09-26T07:07:29.629164+00:00"),
            "rating": 4,
            "short_description": (
                "Eggplant is low in carbs and a popular addition to recipes due to its capacity to absorb fats."
            ),
        },
        "short_description": (
            "Eggplant (aubergine or brinjal) can fit keto. A cup of raw cubes has about 2.4 g of net carbs, "
            "and a cup of boiled cubes has about 6 g."
        ),
        "full_description": EGGPLANT,
    },
}


def add_pages(apps, schema_editor):
    product_model = apps.get_model("core", "Product")
    for slug, fields in PAGES.items():
        if product_model.objects.filter(slug=slug).exists():
            print(f"\n  Skipped {slug}: the page already exists.")
            continue
        product_model.objects.create(slug=slug, **fields)
    apply_corrections(product_model, CORRECTIONS, BACKUP_KEY)


def remove_pages(apps, schema_editor):
    product_model = apps.get_model("core", "Product")
    restore_corrections(product_model, CORRECTIONS, BACKUP_KEY)
    for slug, fields in PAGES.items():
        # Keep a page that was edited or got a picture after it was added.
        product_model.objects.filter(slug=slug, image="", ai_generated_image="", **fields).delete()


class Migration(migrations.Migration):
    dependencies = [("core", "0015_add_portions_to_fruit_popcorn_and_beer")]

    operations = [migrations.RunPython(add_pages, remove_pages)]
