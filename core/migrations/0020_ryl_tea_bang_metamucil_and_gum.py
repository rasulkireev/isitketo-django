# flake8: noqa: E501
"""Add a page for Ryl iced tea and correct eight pages for drinks, gum, Metamucil, olives and daikon.

Sources, read on 2026-12-31:
- Ryl: label pictures and product pages on drinkryl.com.
- Bang: label photos on Open Food Facts 0610764017932 (added by June 2026) and 0610764863577 (older), bangenergy.com, and Monster's annual reports for 2022 and 2023 on sec.gov.
- Crystal Light: kraftheinz.com. Extra gum: extragum.com.
- Metamucil: label pictures on metamucil.com and the drug label on DailyMed.
- Olives and daikon: USDA FoodData Central. The record number is in each link.
"""

from datetime import datetime

from django.db import migrations

from core.content_corrections import apply_corrections, restore_corrections

BACKUP_KEY = "before_0020_correction"
USDA = "https://fdc.nal.usda.gov/food-details/{}/nutrients"
KETO_LIMIT = "[20 to 50 g a day](https://pubmed.ncbi.nlm.nih.gov/29763005/)"
ROUNDING = "https://www.ecfr.gov/current/title-21/section-101.9"
SORBITOL_LABEL = "https://www.ecfr.gov/current/title-21/section-184.1835"
FDA_CAFFEINE = "https://www.fda.gov/consumers/consumer-updates/spilling-beans-how-much-caffeine-too-much"
SUGAR_ALCOHOLS = "/blog/do-sugar-alcohols-count-as-carbs-on-keto"
RYL = "https://drinkryl.com/products/{}"
BANG_CAN = "https://world.openfoodfacts.org/product/0610764017932"
BANG_OLD_CAN = "https://world.openfoodfacts.org/product/0610764863577"
BANG_FAQ = "https://www.bangenergy.com/en-us/products/"
MONSTER_2022 = "https://www.sec.gov/Archives/edgar/data/865752/000110465923027245/mnst-20221231x10k.htm"
MONSTER_2023 = "https://www.sec.gov/Archives/edgar/data/865752/000110465924029425/mnst-20231231x10k.htm"
CAFFEINE_KETONES = "https://pubmed.ncbi.nlm.nih.gov/28177691/"
CRYSTAL_LIGHT = "https://www.kraftheinz.com/crystal-light/products/{}"
EXTRA = "https://www.extragum.com/products/{}"
METAMUCIL = "https://www.metamucil.com/en-us/products/{}"
METAMUCIL_DRUG_LABEL = (
    "https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=a9824f73-5ea2-4a65-a926-3a57561441b8"
)
PKU = "People with phenylketonuria (PKU) need to avoid or limit aspartame, because it contains phenylalanine."

RYL_TEA = f"""Ryl iced tea fits keto. The cans we checked list 0 g of carbs, 0 g of sugar and 0 calories:

| Ryl iced tea, 1 can (16 fl oz) | Carbs | Sweeteners |
|---|---|---|
| [Green]({RYL.format("green-12")}) | 0 g | Stevia, monk fruit |
| [Peach]({RYL.format("peach-12")}) | 0 g | Stevia, monk fruit |
| [Jolly Rancher Green Apple]({RYL.format("jolly-rancher-green-apple-12-pack")}) | 0 g | Stevia, monk fruit |
| [Unsweetened Black]({RYL.format("unsweetened-black-tea-12-pack")}) | 0 g | None |

US labels can show [less than 0.5 g of carbs as 0 g]({ROUNDING}), so a can may have a trace.

### Which Ryl flavors have 5 calories?

The producer lists 5 calories a can for [Half & Half]({RYL.format("half-half")}), [Southern Sweet]({RYL.format("wallens-sweet-tea")}), and the Jolly Rancher [Cherry]({RYL.format("jolly-rancher-cherry-12-pack")}) and [Blue Raspberry]({RYL.format("jolly-rancher-blue-raspberry-12-pack")}) flavors. We could not read the carbs on their labels, so check the can.

### Which sweeteners does Ryl use?

The sweetened cans we checked use [stevia](/stevia) and [monk fruit](/monk-fruit). They list no aspartame, sucralose or sugar alcohols.

### Does Ryl tea have caffeine?

Yes. The producer lists about 15 mg per can for its regular flavors. The Jolly Rancher pages we checked give no figure. The FDA lists [37 mg for 12 fl oz of green tea and 113 to 247 mg for brewed coffee]({FDA_CAFFEINE}).
"""

BANG = f"""Bang can fit keto. A recent [Lime Pop Drop can]({BANG_CAN}) (16 fl oz) lists 2 g of carbs, 0 g of sugar and 0 calories. [An older can]({BANG_OLD_CAN}), possibly of another flavor, listed 0 g of carbs, so check yours. Keto diets often limit carbs to {KETO_LIMIT}.

### Which sweeteners are in Bang?

[Sucralose](/sucralose) and [acesulfame potassium](/acesulfame-potassium). The can we checked does not list aspartame or sugar alcohols.

### How much caffeine is in Bang?

A 16 fl oz can has [300 mg]({BANG_FAQ}). For most adults, the FDA cites [400 mg a day]({FDA_CAFFEINE}) as an amount not generally linked to negative effects. One can uses up three quarters of that. Some people are more sensitive, and some medicines and conditions add to the effect. If you are pregnant, trying to become pregnant or breastfeeding, the FDA suggests asking your health care provider about caffeine. The same FDA page says that medical experts advise against energy drinks for children and teens.

### Does the caffeine help with ketosis?

There is little to go on. In [a study of 10 healthy adults]({CAFFEINE_KETONES}), caffeine at breakfast raised ketones in a short test. The authors said the long-term effect was unknown, and they did not test energy drinks.

### Does Bang still have "Super Creatine"?

The can we checked does not list creatine. In September 2022, a US jury awarded Monster [about $293 million]({MONSTER_2022}) in a case about false advertising and trade secrets. The jury found that Bang's maker had falsely advertised the "Super Creatine" ingredient. Monster [bought the Bang business]({MONSTER_2023}) on July 31, 2023.

### Alternatives

[Monster Ultra](/monster-energy-drink-ultra) and [sugar-free Red Bull](/red-bull-sugar-free) are other energy drinks without sugar. [Zevia Energy](/zevia-energy-drinks) is sweetened with stevia.

*Correction, December 31, 2026: this page said that Bang has zero carbs, but a recent can lists 2 g. It also described lawsuits from 2019 as current and said that caffeine can aid ketosis. We replaced both with what we could check.*
"""

CRYSTAL_LIGHT_PAGE = f"""Crystal Light can fit keto if you count it. It has no sugar, but it is not free of carbs:

| Crystal Light | Serving | Carbs |
|---|---|---|
| [Pink Lemonade, pitcher packet]({CRYSTAL_LIGHT.format("00043000950197-pink-lemonade-naturally-flavored-powdered-drink-mix")}) | 1/5 packet, 3 g | 3 g |
| Pink Lemonade, the whole pitcher | 1 packet, 2 quarts | about 15 g |
| [Lemon Iced Tea, on-the-go packet]({CRYSTAL_LIGHT.format("00043000945117-lemon-iced-tea-powdered-drink-mix")}) | 1 packet, 2 g | 2 g |

The labels list 0 g of fiber, so there is nothing to subtract. Keto diets often limit carbs to {KETO_LIMIT}.

### Why does it have carbs without sugar?

The first ingredient is citric acid. US labels [work out carbs by subtraction]({ROUNDING}), so citric acid is included. The mix also has some maltodextrin, a starch-based carb that is not listed as sugar. The Lemon Iced Tea mix also lists corn syrup solids.

### Which sweeteners are in Crystal Light?

Pink Lemonade has [aspartame](/aspartame) and [acesulfame potassium](/acesulfame-potassium). The Lemon Iced Tea packets have aspartame too. {PKU} Other Crystal Light products may use different sweeteners, so check the package.

### What is lower in carbs?

Water with a squeeze of lemon, [seltzer](/seltzer) and unsweetened tea have few or no carbs.

*Correction, December 31, 2026: this page said that the mix has zero carbs, and also that it is not keto because of its sweeteners. The label lists 3 g of carbs per serving. We also added the warning for people with PKU.*
"""

METAMUCIL_PAGE = f"""Metamucil capsules and sugar-free powders can fit keto. The powders with real sugar have more net carbs, up to 17 g per serving:

| Metamucil | Serving | Carbs | Fiber | Net carbs |
|---|---|---|---|---|
| [Capsules]({METAMUCIL.format("fiber-capsules/fiber-capsules-original")}) | 5 capsules | 2 g | 2 g | 0 g |
| [Sugar-Free Orange]({METAMUCIL.format("fiber-powders/sugar-free-orange-smooth")}) | 1 rounded teaspoon | 5 g | 3 g | 2 g |
| Sugar-Free Orange | 2 rounded teaspoons | 10 g | 6 g | 4 g |
| [Premium Blend Sugar-Free Orange]({METAMUCIL.format("fiber-powders/metamucil-premium-blend")}) | 1 rounded teaspoon | 5 g | 3 g | 2 g |
| Premium Blend Sugar-Free Orange | 2 rounded teaspoons | 10 g | 5 g | 5 g |
| [Real Sugar Unflavored]({METAMUCIL.format("fiber-powders/metamucil-unflavored-fiber-powder")}) | 1 rounded teaspoon | 7 g | 3 g | 4 g |
| Real Sugar Unflavored | 2 rounded teaspoons | 13 g | 6 g | 7 g |
| [Real Sugar Orange]({METAMUCIL.format("fiber-powders/orange-smooth")}) | 1 rounded tablespoon | 12 g | 3 g | 9 g |
| Real Sugar Orange | 2 rounded tablespoons | 23 g | 6 g | 17 g |

Net carbs are total carbs minus fiber, from the whole grams on the US labels. Keto diets often limit carbs to {KETO_LIMIT}.

### Is sugar-free Metamucil keto?

One rounded teaspoon can fit, with about 2 g of net carbs. The ingredients include maltodextrin, a starch-based carb. If you take it three times a day, count about 6 g.

### Which Metamucil has aspartame?

The Sugar-Free Orange powder does. {PKU} The label of the on-the-go packets lists [25 mg of phenylalanine per packet]({METAMUCIL_DRUG_LABEL}). The Premium Blend uses [stevia](/stevia) instead, and the capsules have no sweetener.

### What should you know before taking it?

Follow the package. The [US drug label]({METAMUCIL_DRUG_LABEL}) says to mix each dose with at least 8 ounces of liquid, because too little can cause choking. Do not take it if you have trouble swallowing. Take it two hours or more before or after other medicines. Ask a doctor or pharmacist first if you take any.

### Is there a version without other carbs?

Plain [psyllium husk](/psyllium-husk) has no sugar or maltodextrin. It needs plenty of liquid too.

*Correction, December 31, 2026: this page said that no Metamucil powder fits keto. Its net carbs for two teaspoons match the current US labels, but the sugar-free powders can fit. We added more serving sizes and the warnings about PKU, choking and medicines.*
"""


def extra_gum(flavor, product, ingredients):
    return f"""Extra {flavor} gum can fit keto. The [label]({EXTRA.format(product)}) lists these figures for one stick (2.5 g):

| Extra {flavor} | 1 stick |
|---|---|
| Total carbs | 2 g |
| Sugar | 0 g |
| Sugar alcohol | 2 g |
| Carbs to count | about 1 g |

The sugar alcohol is mostly sorbitol. We count half of it as carbs ([how to count sugar alcohols on keto]({SUGAR_ALCOHOLS})). If you count all of it, a stick has 2 g. Five sticks would be 5 to 10 g, and keto diets often limit carbs to {KETO_LIMIT}.

### Which sweeteners does it have?

{ingredients} {PKU}

### Can you chew too much of it?

A lot of sorbitol can upset your stomach. US rules ask for [a warning about a laxative effect]({SORBITOL_LABEL}) on foods that could lead someone to eat 50 g of sorbitol in a day. A stick has about 2 g of all its sugar alcohols together, but some people react to less.

### Which gum has no aspartame?

Our [gum page](/gum) lists brands with xylitol, which we also count at half.

*Update, December 31, 2026: we added the current US label and the warning for people with PKU. We now count half of the sugar alcohol, so a stick counts as about 1 g instead of 2 g. We removed advice to chew only one or two sticks a day, because it had no source.*
"""


SPEARMINT = extra_gum(
    "Spearmint",
    "extra-spearmint-sugar-free-chewing-gum-15-stick-single-pack-single",
    "Sorbitol, hydrogenated starch hydrolysate, [aspartame](/aspartame), mannitol and [acesulfame potassium](/acesulfame-potassium).",
)
POLAR_ICE = extra_gum(
    "Polar Ice",
    "extra-polar-ice-sugar-free-chewing-gum-15-stick-single-pack-single",
    "Sorbitol, hydrogenated starch hydrolysate, [aspartame](/aspartame), mannitol and [acesulfame potassium](/acesulfame-potassium).",
)

OLIVES = f"""Olives are low in carbs and high in fat, so they fit keto well:

| Olives, canned or bottled | Amount | Net carbs | Fat | Sodium |
|---|---|---|---|---|
| [Green]({USDA.format(169096)}) | 10 olives, 27 g | 0.1 g | 4.1 g | 420 mg |
| [Black (ripe), large]({USDA.format(169094)}) | 10 olives, 44 g | 2.0 g | 4.8 g | 323 mg |
| [Black (ripe), jumbo]({USDA.format(169095)}) | 5 olives, 41.5 g | 1.3 g | 2.9 g | 305 mg |

Net carbs are total carbs minus fiber. Keto diets often limit carbs to {KETO_LIMIT}.

### Are green or black olives better for keto?

Green olives have fewer net carbs, but both fit. Green olives have about twice as much sodium for the same weight. US guidelines recommend that adults eat [less than 2,300 mg of sodium a day](https://www.fda.gov/food/nutrition-education-resources-materials/sodium-your-diet).

### Are Kalamata olives keto?

They should fit too, but we did not find a USDA record for them. Check the carbs and fiber on the jar.

### What about stuffed olives?

The stuffing changes the count, so check the label. Three green olives in a [dirty martini](/dirty-martini) add less than 0.1 g.

*Correction, December 31, 2026: this page said that green and black olives are nearly identical, and that olives help reduce the risk of heart disease. It gave 1.2 g of net carbs for ten medium olives, without saying which kind. We added USDA figures for both and removed the health claim.*
"""

DAIKON = f"""Daikon is one of the lowest-carb root vegetables:

| Daikon | Amount | Net carbs |
|---|---|---|
| [Raw]({USDA.format(168451)}) | 1 cup sliced, 116 g | 2.9 g |
| Raw | 1 whole, 7 inches long, 338 g | 8.5 g |
| [Boiled, drained]({USDA.format(168452)}) | 1 cup sliced, 147 g | 2.7 g |
| [Dried]({USDA.format(168453)}) | 1/4 cup, 29 g | 11.4 g |

Net carbs are total carbs minus fiber. Keto diets often limit carbs to {KETO_LIMIT}. Daikon is also called white radish, Chinese radish or Japanese radish.

### Is pickled daikon keto?

It depends on the recipe. Some recipes add sugar, so check the carbs on the label. We did not find a USDA record for it.

### Is daikon lower in carbs than potatoes or carrots?

Yes. Raw daikon has 2.5 g of net carbs per 100 g. Raw [carrots](/carrots) have 6.8 g and raw [potatoes](/potatoes) have [about 15 g]({USDA.format(170026)}). That makes daikon a useful swap in soups and stews.

*Update, December 31, 2026: we added cooked, dried and whole daikon. We removed notes about vitamin C and cancer research, because they do not help you decide whether daikon fits keto.*
"""

# slug: fields of the new page.
PAGES = {
    "ryl-iced-tea": {
        "name": "Ryl Iced Tea",
        "category": "Beverages",
        "rating": 5,
        "short_description": (
            "Ryl iced tea fits keto. The cans we checked list 0 g of carbs and 0 g of sugar. "
            "The sweetened ones use stevia and monk fruit."
        ),
        "full_description": RYL_TEA,
    },
}


def at(value):
    return datetime.fromisoformat(value)


CORRECTIONS = {
    "bang-energy-drinks": {
        "expect": {
            "updated_at": at("2024-09-26T07:07:20.569521+00:00"),
            "rating": 4,
            "short_description": "Bang Energy Drinks are keto-friendly, but their questionable marketing raises red flags.",
        },
        "short_description": "Bang energy drinks can fit keto. A recent can lists 2 g of carbs and no sugar. Each 16 fl oz can has 300 mg of caffeine.",
        "full_description": BANG,
    },
    "crystal-light-drink-mix-pink-lemonade": {
        "expect": {
            "updated_at": at("2024-09-26T07:07:30.168509+00:00"),
            "rating": 2,
            "short_description": "Despite its low carbs, this drink mix is non-keto due to its sweeteners.",
        },
        "rating": 3,
        "short_description": "Crystal Light can fit keto if you count it. A serving of Pink Lemonade mix has 3 g of carbs and no sugar. It contains aspartame.",
        "full_description": CRYSTAL_LIGHT_PAGE,
    },
    "metamucil": {
        "expect": {
            "updated_at": at("2024-09-26T07:07:33.472208+00:00"),
            "rating": 2,
            "short_description": "The original powdered Metamucil is not keto, but some Metamucil products are keto-friendly.",
        },
        "rating": 3,
        "short_description": "Sugar-free Metamucil can fit keto: a rounded teaspoon has about 2 g of net carbs. A tablespoon of the orange powder with sugar has 9 g.",
        "full_description": METAMUCIL_PAGE,
    },
    "extra-sugar-free-gum-spearmint-by-wrigley": {
        "expect": {
            "updated_at": at("2024-10-21T16:13:43.191484+00:00"),
            "rating": 3,
        },
        "short_description": "Extra Spearmint gum can fit keto. A stick has 2 g of sugar alcohol, which counts as about 1 g of carbs. It contains aspartame.",
        "full_description": SPEARMINT,
    },
    "extra-sugar-free-gum-polar-ice-by-wrigley": {
        "expect": {
            "updated_at": at("2024-10-21T16:14:15.068292+00:00"),
            "rating": 3,
        },
        "short_description": "Extra Polar Ice gum can fit keto. A stick has 2 g of sugar alcohol, which counts as about 1 g of carbs. It contains aspartame.",
        "full_description": POLAR_ICE,
    },
    "olives": {
        "expect": {
            "updated_at": at("2024-09-26T07:07:33.640614+00:00"),
            "rating": 4,
            "short_description": "Olives are a great, keto-friendly source of fatty acids.",
        },
        "short_description": "Olives fit keto. Ten green olives have about 0.1 g of net carbs, and ten large black olives have about 2 g.",
        "full_description": OLIVES,
    },
    "daikon-radishes": {
        "expect": {
            "updated_at": at("2026-12-27T00:09:24.210654+00:00"),
            "rating": 5,
        },
        "short_description": "Daikon fits keto. A cup of raw slices has about 2.9 g of net carbs, and a cup of boiled daikon has about 2.7 g.",
        "full_description": DAIKON,
    },
}

# Pages where only some sentences change: slug: [(old, new), ...]
SENTENCES = {
    "gum": [
        (
            "most sugar-free gum contains less desirable sweeteners such as [aspartame](/aspartame) and sorbitol, which aren't dealbreakers, but aren't ideal if you can choose a more keto-friendly gum.",
            f"many sugar-free gums contain sorbitol and [aspartame](/aspartame). A stick of [Extra Spearmint](/extra-sugar-free-gum-spearmint-by-wrigley), for example, has 2 g of sugar alcohol, so count about 1 g. {PKU}",
        ),
    ],
    "psyllium-husk": [
        (
            "The powdered fiber supplement [Metamucil](/metamucil) is primarily pysllium husk, though it is not keto due to its sweeteners.",
            "The fiber supplement [Metamucil](/metamucil) contains psyllium husk too. Some versions have added sugar, but the sugar-free powders and the capsules can fit keto (corrected December 31, 2026).",
        ),
    ],
    "metamucil-multi-health-psyllium-fiber-supplement-capsules": [
        (
            "Unlike the powdered forms of [Metamucil](/metamucil), the fiber supplement capsules are free of any sugars or non-keto sweeteners.",
            "Unlike the [Metamucil](/metamucil) powders, the capsules contain no sugar, maltodextrin or sweeteners.",
        ),
        (
            "The capsules contain only [psyllium husk](/psyllium-husk) and a few coloring agents, but no sweeteners.",
            "The capsules contain only [psyllium husk](/psyllium-husk) and gelatin, without sweeteners.",
        ),
        (
            "Each capsule contains 2 g of total carbs, but this is entirely from fiber, so they are 0 g net carbs per pill.",
            f"The [US label]({METAMUCIL.format('fiber-capsules/fiber-capsules-original')}) lists 2 g of total carbs for five capsules. All of it is fiber, so they have 0 g of net carbs (corrected December 31, 2026: this page used to say 2 g per capsule). The directions say to sit or stand upright, swallow one capsule at a time and drink at least 8 fl oz of liquid with each dose, because too little can cause choking. Do not take them if you have trouble swallowing. Take them two hours or more before or after medicines.",
        ),
    ],
}


def new_text(slug, text):
    for old, new in SENTENCES[slug]:
        if old not in text:
            return None
        text = text.replace(old, new, 1)
    return text


def correct_pages(apps, schema_editor):
    product_model = apps.get_model("core", "Product")
    for slug, fields in PAGES.items():
        if product_model.objects.filter(slug=slug).exists():
            print(f"\n  Skipped {slug}: the page already exists.")
            continue
        product_model.objects.create(slug=slug, **fields)
    apply_corrections(product_model, CORRECTIONS, BACKUP_KEY)
    for product in product_model.objects.filter(slug__in=SENTENCES):
        text = new_text(product.slug, product.full_description)
        if text is None:
            print(f"\n  Skipped {product.slug}: the page changed after the correction was written.")
            continue
        apply_corrections(product_model, {product.slug: {"expect": {}, "full_description": text}}, BACKUP_KEY)


def restore_pages(apps, schema_editor):
    product_model = apps.get_model("core", "Product")
    restore_corrections(product_model, CORRECTIONS, BACKUP_KEY)
    for product in product_model.objects.filter(data__has_key=BACKUP_KEY, slug__in=SENTENCES):
        text = new_text(product.slug, product.data[BACKUP_KEY]["full_description"])
        restore_corrections(product_model, {product.slug: {"full_description": text}}, BACKUP_KEY)
    for slug, fields in PAGES.items():
        # Keep a page that was edited or got a picture after it was added.
        product_model.objects.filter(slug=slug, image="", ai_generated_image="", **fields).delete()


class Migration(migrations.Migration):
    dependencies = [("core", "0019_mushroom_table_portions_and_jam")]

    operations = [migrations.RunPython(correct_pages, restore_pages)]
