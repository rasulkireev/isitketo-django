# flake8: noqa: E501
"""Correct the mushroom table, add portions to seven pages and add a page for jam.

Sources, read on 2026-12-30:
- USDA FoodData Central. The record number is in each link. Net carbs are carbs minus fiber.
- Morels and enoki: FDA investigations from 2023 and 2022. Raw sprouts: FDA advice on produce.
- Jameson: the producer's labels on e-label.pernod-ricard.com (figures for 30 ml and 100 ml).
- Bombay Citron Presse and Noilly Prat: sugar per liter from Vinmonopolet, Norway's state wine and spirits shop.
- Bonne Maman Four Fruits: label photo on bonnemaman.us.
"""

from datetime import datetime

from django.db import migrations

from core.content_corrections import apply_corrections, restore_corrections

BACKUP_KEY = "before_0019_correction"
USDA = "https://fdc.nal.usda.gov/food-details/{}/nutrients"
KETO_LIMIT = "[20 to 50 g a day](https://pubmed.ncbi.nlm.nih.gov/29763005/)"
FDA_MORELS = "https://www.fda.gov/food/outbreaks-foodborne-illness/investigation-illnesses-morel-mushrooms-may-2023"
FDA_ENOKI = "https://www.fda.gov/food/outbreaks-foodborne-illness/outbreak-investigation-listeria-monocytogenes-enoki-mushrooms-november-2022"
FDA_PRODUCE = "https://www.fda.gov/food/buy-store-serve-safe-food/selecting-and-serving-produce-safely"
JAMESON_LABEL = "https://e-label.pernod-ricard.com/{}"
BOMBAY = "https://www.bombaysapphire.com/us/en/faq/"
CITRON_PRESSE = "https://www.vinmonopolet.no/Land/England/Bombay-Citron-Press%C3%A9/p/14526601"
NOILLY_PRAT = "https://www.vinmonopolet.no/Land/Frankrike/Languedoc-Roussillon/Noilly-Prat-Original-Dry/p/1299601"
FOUR_FRUITS = "https://bonnemaman.us/products/four-fruits-preserves"
FRUIT_POST = "/blog/how-much-fruit-can-you-eat-on-keto"
ALCOHOL = """Alcohol can slow fat burning for a while. Do not drink it for your health. The American Heart Association says that [no research has proven](https://www.heart.org/en/healthy-living/healthy-eating/eat-smart/nutrition-basics/alcohol-and-heart-health) that alcohol improves heart health. The CDC says that [even moderate drinking may raise your risk](https://www.cdc.gov/alcohol/about-alcohol-use/moderate-alcohol-use.html) of death and chronic disease, compared with not drinking."""

MUSHROOMS = f"""| Raw mushrooms | Amount | Net carbs | Protein | Fat |
|---|---|---|---|---|
| [Morel](/morel-mushrooms) ([USDA]({USDA.format(168423)})) | 1 cup, 66 g | 1.5 g | 2.1 g | 0.4 g |
| [White](/white-mushrooms) ([USDA]({USDA.format(169251)})) | 1 cup sliced, 70 g | 1.6 g | 2.2 g | 0.2 g |
| [Chanterelle](/chanterelle-mushrooms) ([USDA]({USDA.format(168422)})) | 1 cup, 54 g | 1.7 g | 0.8 g | 0.3 g |
| [Portabella](/portabella-mushrooms) ([USDA]({USDA.format(169255)})) | 1 cup diced, 86 g | 2.2 g | 1.8 g | 0.3 g |
| [Maitake](/maitake-mushrooms) ([USDA]({USDA.format(169403)})) | 1 cup diced, 70 g | 3.0 g | 1.4 g | 0.1 g |
| [Oyster](/oyster-mushrooms) ([USDA]({USDA.format(168580)})) | 1 cup sliced, 86 g | 3.3 g | 2.8 g | 0.4 g |
| [Enoki](/enoki-mushrooms) ([USDA]({USDA.format(169382)})) | 1 cup sliced, 65 g | 3.3 g | 1.7 g | 0.2 g |
| [Shiitake](/shiitake-mushrooms) ([USDA]({USDA.format(169242)})) | 6 whole, 114 g | 4.9 g | 2.6 g | 0.6 g |

Net carbs are total carbs minus fiber. All of these are low in carbs and almost free of fat."""


def mushroom(intro, sections=""):
    return f"""{intro}
{sections}
### Which mushrooms have the fewest carbs?

{MUSHROOMS}

*Correction, December 30, 2026: the table on this page had protein and fat the wrong way round, so it said that mushrooms are a source of fat. We also added weights and links to the USDA records.*
"""


MOREL = mushroom(
    f"""A cup of raw morels (66 g) has 1.5 g of net carbs and 2.1 g of protein. That weight is for measuring only: do not eat morels raw.
""",
    f"""### Can you eat morels raw?

No. People have become ill after eating raw or undercooked morels. The FDA says that [cooking lowers the risk but does not remove it]({FDA_MORELS}). It also warns that false morels can look like real ones. They are toxic even when cooked, and even experts find wild mushrooms hard to identify.
""",
)

WHITE = mushroom(
    "White mushrooms, also called button mushrooms, are among the lowest-carb mushrooms. A cup of raw slices (70 g) has 1.6 g of net carbs and 2.2 g of protein.",
    f"""
### How many carbs are in cooked mushrooms?

Mushrooms shrink when you cook them, so a cooked cup holds more of them:

| White mushrooms | Amount | Net carbs |
|---|---|---|
| [Stir-fried]({USDA.format(169253)}) | 1 cup sliced, 108 g | 2.4 g |
| [Boiled]({USDA.format(169252)}) | 1 cup, 156 g | 4.8 g |
| [Canned, drained]({USDA.format(169254)}) | 1/2 cup, 78 g | 2.1 g |
""",
)

CHANTERELLE = mushroom(
    "Chanterelle mushrooms are low in carbs. A cup of raw chanterelles (54 g) has 1.7 g of net carbs and 0.8 g of protein."
)

PORTABELLA = mushroom(
    f"Portabella mushrooms are low in carbs. A cup of raw diced portabella (86 g) has 2.2 g of net carbs. A cup of [grilled slices]({USDA.format(169243)}) (121 g) has 2.7 g."
)

MAITAKE = mushroom(
    "Maitake mushrooms, also called hen of the woods, are low in carbs. A cup of raw diced maitake (70 g) has 3.0 g of net carbs and 1.4 g of protein."
)

OYSTER = mushroom(
    "Oyster mushrooms are low in carbs. A cup of raw slices (86 g) has 3.3 g of net carbs. At 2.8 g, they have the most protein per cup in the table below."
)

ENOKI = mushroom(
    f"""Enoki mushrooms are low in carbs. These are USDA's figures for raw enoki:

| Enoki mushrooms, raw | Net carbs |
|---|---|
| [1 cup sliced, 65 g]({USDA.format(169382)}) | 3.3 g |
| 100 g | 5.1 g |

That is more than twice as much as white mushrooms, which have 2.3 g per 100 g, but a cup still fits easily. Keto diets often limit carbs to {KETO_LIMIT}.
""",
    f"""### Can you eat enoki raw?

It is safer to cook them. Enoki have been linked to Listeria infections. The CDC and FDA tell people who are pregnant, aged 65 or older, or have a weakened immune system to [cook enoki thoroughly and not eat them raw]({FDA_ENOKI}).

### What adds carbs to enoki dishes?

Usually the sauce or the coating. Sugar in a hot pot or stir-fry sauce, flour, and cornstarch all add carbs.
""",
)

SHIITAKE = mushroom(
    "Raw shiitake mushrooms are fairly low in carbs. Six whole ones (114 g) have 4.9 g of net carbs and 2.6 g of protein.",
    f"""
### Are cooked or dried shiitake keto?

Watch the portion. USDA's record for cooked shiitake lists far more carbs than its record for raw or stir-fried ones:

| Shiitake | Amount | Net carbs |
|---|---|---|
| [Stir-fried]({USDA.format(168435)}) | 1 cup sliced, 97 g | 4.0 g |
| [Cooked]({USDA.format(168437)}) | 4 mushrooms, 72 g | 8.8 g |
| Cooked | 1 cup pieces, 145 g | 17.8 g |
| [Dried]({USDA.format(168436)}) | 4 mushrooms, 15 g | 9.6 g |

A few dried shiitake in a soup for several people add little to each bowl.
""",
)

SPROUTS = f"""Bean sprouts can fit keto. How you cook them changes the count:

| Mung bean sprouts | 1 cup | Net carbs |
|---|---|---|
| [Raw]({USDA.format(169957)}) | 104 g | 4.3 g |
| [Boiled, drained]({USDA.format(169137)}) | 124 g | 4.2 g |
| [Stir-fried]({USDA.format(169138)}) | 124 g | 10.8 g |

Net carbs are total carbs minus fiber. Keto diets often limit carbs to {KETO_LIMIT}. A sweet stir-fry sauce adds more carbs.

### Are soybean sprouts keto?

Yes, in a normal portion. A cup of [steamed soybean sprouts]({USDA.format(168460)}) (94 g) has 5.4 g of net carbs and 8 g of protein. Boiled mung bean sprouts have 2.5 g of protein per cup.

### Can you eat bean sprouts raw?

Raw sprouts can carry Salmonella, Listeria and E. coli, because they grow in warm, humid conditions. The FDA says that children, older adults, pregnant women and people with a weakened immune system [should not eat raw or lightly cooked sprouts]({FDA_PRODUCE}).

### Are mung beans keto?

Not really. The whole beans have far more carbs than the sprouts. A cup of [boiled mung beans]({USDA.format(174257)}) (202 g) has 23.3 g of net carbs.

*Update, December 30, 2026: we added cooked sprouts, soybean sprouts and the advice on raw sprouts.*
"""

LIMA_BEANS = f"""Lima beans, also called butter beans, are high in carbs. Even half a cup uses up much of a day's carbs on keto:

| Lima beans, cooked | 1/2 cup | Net carbs |
|---|---|---|
| [Frozen Fordhook]({USDA.format(169954)}) | 85 g | 11.9 g |
| [Canned large]({USDA.format(174254)}) | 120.5 g | 12.2 g |
| [Large, cooked from dry]({USDA.format(174253)}) | 94 g | 13.0 g |
| [Frozen baby]({USDA.format(169956)}) | 90 g | 13.2 g |
| [Baby, cooked from dry]({USDA.format(172422)}) | 91 g | 14.2 g |
| [Green, cooked from fresh]({USDA.format(169135)}) | 85 g | 15.5 g |

Net carbs are total carbs minus fiber. Keto diets often limit carbs to {KETO_LIMIT}.

### Are baby lima beans or butter beans lower in carbs?

No. Baby limas and butter beans are kinds of lima bean, and they have about the same carbs.

### What can you eat instead?

[Black soy beans](/black-soy-beans), [edamame](/edamame) and green beans have far fewer carbs. Our [beans page](/beans) compares 12 kinds.

*Update, December 30, 2026: we added half-cup portions for six kinds of lima beans. The page used to give one figure for a cup, without saying how the beans were prepared.*
"""

FIGS = f"""Fresh figs are high in sugar for their size, so count them one by one:

| Figs | Amount | Net carbs |
|---|---|---|
| [Fresh]({USDA.format(173021)}) | 1 small, 40 g | 6.5 g |
| Fresh | 1 medium, 50 g | 8.1 g |
| Fresh | 1 large, 64 g | 10.4 g |
| [Dried]({USDA.format(174665)}) | 1 fig, 8.4 g | 4.5 g |
| Dried | 1/4 cup, 37 g | 20.0 g |

Net carbs are total carbs minus fiber. Keto diets often limit carbs to {KETO_LIMIT}. One medium fresh fig uses up about 40% of a 20 g limit.

### Are dried figs keto?

Not in a normal portion. They have about 54 g of net carbs per 100 g, even without added sugar, because drying removes the water. A quarter cup uses up a whole 20 g limit.

### What about fig jam and canned figs?

Fig jam is mostly sugar, like other kinds of [jam](/jam). Canned figs may be packed in syrup, so check the label.

### Which fruit has fewer carbs?

[Raspberries](/raspberries) have 5.4 g of net carbs per 100 g, and fresh figs have 16.3 g. [How much fruit you can eat on keto]({FRUIT_POST}) compares portions of 25 fruits.

*Update, December 30, 2026: we added portions for small, large and dried figs.*
"""

JAMESON = f"""Jameson Irish Whiskey has no carbs. The flavored versions and the canned drinks are different. These figures come from the producer's labels:

| Jameson | Carbs per 100 ml | Carbs per serving |
|---|---|---|
| [Original]({JAMESON_LABEL.format("L002YV")}) | 0 g | 0 g in a 1.5 fl oz (44 ml) shot |
| [Black Barrel]({JAMESON_LABEL.format("L003C2")}) | 0 g | 0 g in a shot |
| [Cold Brew]({JAMESON_LABEL.format("L01901")}) | 0 g | 0 g in a shot |
| [Orange]({JAMESON_LABEL.format("L02478")}) | 4 g | 1.8 g in a shot |
| [Ginger & Lime, canned drink]({JAMESON_LABEL.format("L004L1")}) | 7 g | about 25 g in 12 fl oz (355 ml) |
| [Lemonade, canned drink]({JAMESON_LABEL.format("L012MC")}) | 8 g | about 28 g in 12 fl oz |

We worked out the servings from the figures per 100 ml. The figures per 100 ml are whole grams, so 0 g may hide a trace. The canned drinks are the 5% alcohol versions, and other versions may differ.

### Is Jameson Orange keto?

One shot can fit, because it has about 1.8 g of carbs, all from sugar. Two shots have about 3.5 g.

### What can you mix with Jameson?

Water, ice, [seltzer](/seltzer) and zero-sugar soda add no carbs. Regular ginger ale, cola and lemonade are full of sugar.

### How many calories are in Jameson?

The label lists 66 calories per 30 ml, which is about 97 in a 1.5 fl oz shot. They come from alcohol.

{ALCOHOL}

*Update, December 30, 2026: we added the producer's figures for six Jameson products.*
"""

BOMBAY_SAPPHIRE = f"""Bombay Sapphire is a dry gin with no carbs. In the US it is [47% alcohol]({BOMBAY}), which is 94 proof. For [gin and other spirits of 94 proof]({USDA.format(173663)}), USDA lists 0 g of carbs and about 116 calories in 1.5 fl oz (42 g).

### Is a gin and tonic keto?

Not with regular tonic. A 12 fl oz can of [tonic water]({USDA.format(171869)}) (366 g) has about 32 g of carbs. Zero-sugar tonic or [seltzer](/seltzer) with a squeeze of lime avoids that.

### Do all Bombay gins have no carbs?

No. [Bombay Citron Pressé]({CITRON_PRESSE}) has 63 g of sugar per liter, which is about 2.8 g in a 1.5 fl oz shot. Check any flavored gin for added sugar.

{ALCOHOL}

*Update, December 30, 2026: we added sourced figures, tonic water and Citron Pressé. We removed a suggestion that gin may provide antioxidants, because it had no source.*
"""

DIRTY_MARTINI = f"""A dirty martini has very few carbs, because gin and vodka have none. This is an example with common amounts:

| Ingredient | Amount | Carbs |
|---|---|---|
| [Vodka or gin]({USDA.format(174815)}), 80 proof | 2 fl oz | 0 g |
| [Dry vermouth, Noilly Prat]({NOILLY_PRAT}) | 1/2 fl oz (15 ml) | 0.3 g of sugar |
| [Green olives]({USDA.format(169096)}) | 3 olives, 8 g | less than 0.1 g net |

That makes about 0.4 g in total. We found no carb figure for olive brine. It is mostly salt water, so it should add little.

### How many calories are in a dirty martini?

Two fluid ounces of 80-proof vodka have about 128 calories. The vermouth and olives add a little more. A larger pour adds about 64 calories per fluid ounce.

### Which martinis are not keto?

Watch for juice, syrup, sweet vermouth and liqueurs. Espresso martinis, lemon drops, appletinis and French martinis usually contain at least one of them.

### Is the olive brine a problem?

Probably not for carbs, although we found no figure for it. It is very salty, so keep that in mind if you limit salt.

{ALCOHOL}

*Update, December 30, 2026: we replaced figures without a source with an example that you can check. We also removed a note about vitamin E and iron, because three olives have very little of either.*
"""

JAM = f"""Regular jam is mostly sugar. A tablespoon can use up more than half of a strict 20 g limit:

| Jam, jelly or preserves | 1 tablespoon | Net carbs |
|---|---|---|
| [Regular jam or preserves]({USDA.format(169641)}) | 20 g | 13.6 g |
| [Regular jelly]({USDA.format(169642)}) | 21 g | 14.5 g |
| [Bonne Maman Four Fruits Preserves]({FOUR_FRUITS}) | 20 g | 13 g |
| [Sweetened with fruit juice]({USDA.format(170280)}) | 19 g | 9.9 g |
| [Reduced sugar]({USDA.format(167706)}) | 17 g | 6.1 g |
| [Smucker's Sugar Free Strawberry]({USDA.format(2771879)}) | 17 g | 5 g |

Net carbs are total carbs minus fiber. Keto diets often limit carbs to {KETO_LIMIT}.

### Is sugar-free jam keto?

A teaspoon can fit, but "sugar free" does not mean carb-free. Smucker's Sugar Free Strawberry has 0 g of sugar and still lists 5 g of carbs per tablespoon. Its ingredients include polydextrose and maltodextrin. Brands differ, so check the total carbs and fiber on the label.

### Is jam without added sugar keto?

Usually not. Jam that is sweetened with fruit juice still has about 10 g of net carbs per tablespoon.

### What can you use instead?

Mash fresh [raspberries](/raspberries) with a fork. A quarter cup of raspberries (31 g) has 1.7 g of net carbs, and you can add a sweetener such as [erythritol](/erythritol). Remember to count the [bread](/bread) too.

We also have a page on [low-sugar jams and marmalades](/jams-preserves-marmalades-low-sugar).
"""

# slug: fields of the new page.
PAGES = {
    "jam": {
        "name": "Jam",
        "category": "Condiments and Sauces",
        "rating": 1,
        "short_description": (
            "Regular jam does not fit keto. One tablespoon has about 13.6 g of net carbs, mostly sugar. "
            "Sugar-free jam can still have about 5 g."
        ),
        "full_description": JAM,
    },
}


def at(value):
    return datetime.fromisoformat(value)


CORRECTIONS = {
    "morel-mushrooms": {
        "expect": {
            "updated_at": at("2024-09-26T07:07:57.51351+00:00"),
            "rating": 5,
            "short_description": "Morel mushrooms are one of the most keto-friendly vegetables you can find. At a mere 1.5 g of net carbs per serving, they have the versatility to fit into almost any meal.",
        },
        "short_description": "Morel mushrooms fit keto. A cup (66 g) has about 1.5 g of net carbs. Always cook them, because raw morels can make you ill.",
        "full_description": MOREL,
    },
    "white-mushrooms": {
        "expect": {
            "updated_at": at("2024-09-26T07:07:43.446602+00:00"),
            "rating": 5,
            "short_description": "White mushrooms are one of the most keto-friendly vegetables you can find. At a mere 1.6 g of net carbs per serving, they have the versatility to fit into almost any meal.",
        },
        "short_description": "White mushrooms fit keto. A cup of raw slices (70 g) has about 1.6 g of net carbs, and a cup of boiled ones has about 4.8 g.",
        "full_description": WHITE,
    },
    "chanterelle-mushrooms": {
        "expect": {
            "updated_at": at("2024-09-26T07:08:27.927514+00:00"),
            "rating": 5,
            "short_description": "Chanterelle mushrooms are one of the most keto-friendly vegetables you can find. At a mere 1.7 g of net carbs per serving, they have the versatility to fit into almost any meal.",
        },
        "short_description": "Chanterelle mushrooms fit keto. A cup of raw chanterelles (54 g) has about 1.7 g of net carbs.",
        "full_description": CHANTERELLE,
    },
    "portabella-mushrooms": {
        "expect": {
            "updated_at": at("2024-09-26T07:07:56.253551+00:00"),
            "rating": 5,
            "short_description": "Portabella mushrooms are one of the most keto-friendly vegetables you can find. At a mere 2.2 g of net carbs per serving, they have the versatility to fit into almost any meal.",
        },
        "short_description": "Portabella mushrooms fit keto. A cup of raw diced portabella has about 2.2 g of net carbs, and a cup of grilled slices has 2.7 g.",
        "full_description": PORTABELLA,
    },
    "maitake-mushrooms": {
        "expect": {
            "updated_at": at("2024-09-26T07:07:56.64848+00:00"),
            "rating": 5,
            "short_description": "Maitake mushrooms are one of the most keto-friendly vegetables you can find. At a mere 3 g of net carbs per serving, they have the versatility to fit into almost any meal.",
        },
        "short_description": "Maitake mushrooms fit keto. A cup of raw diced maitake (70 g) has about 3 g of net carbs.",
        "full_description": MAITAKE,
    },
    "oyster-mushrooms": {
        "expect": {
            "updated_at": at("2024-09-26T07:07:35.949973+00:00"),
            "rating": 4,
            "short_description": "At only 3.3 g of net carbs per serving, oyster mushrooms are an excellent, keto friendly vegetable option.",
        },
        "short_description": "Oyster mushrooms fit keto. A cup of raw slices (86 g) has about 3.3 g of net carbs and 2.8 g of protein.",
        "full_description": OYSTER,
    },
    "enoki-mushrooms": {
        "expect": {
            "updated_at": at("2024-09-26T07:08:09.306247+00:00"),
            "rating": 4,
            "short_description": "At only 3.3 g of net carbs per serving, enoki mushrooms are an excellent, keto friendly vegetable option.",
        },
        "short_description": "Yes, enoki mushrooms are low in carbs and fit keto. A cup of raw slices (65 g) has about 3.3 g of net carbs.",
        "full_description": ENOKI,
    },
    "shiitake-mushrooms": {
        "expect": {
            "updated_at": at("2026-12-27T00:09:24.144569+00:00"),
            "rating": 4,
            "short_description": "At only 4.9 g of net carbs per serving, shiitake mushrooms are an excellent, keto friendly vegetable option.",
        },
        "short_description": "Shiitake mushrooms can fit keto. Six raw ones have about 4.9 g of net carbs, but a full cup of cooked pieces has about 18 g.",
        "full_description": SHIITAKE,
    },
    "mung-bean-sprouts": {
        "expect": {
            "updated_at": at("2026-12-27T00:09:24.129521+00:00"),
            "rating": 4,
            "short_description": "At only 4.3 g of net carbs per serving, mung bean sprouts are an excellent, keto friendly vegetable option.",
        },
        "short_description": "Bean sprouts can fit keto. A cup of raw or boiled mung bean sprouts has about 4 g of net carbs. Stir-fried, a cup has about 11 g.",
        "full_description": SPROUTS,
    },
    "lima-beans": {
        "expect": {
            "updated_at": at("2024-09-26T07:08:36.111305+00:00"),
            "rating": 1,
            "short_description": "Lima beans are far too starchy to be compatible with keto eating.",
        },
        "short_description": "Lima beans (butter beans) do not fit most keto diets. Half a cup, cooked, has about 12 to 16 g of net carbs.",
        "full_description": LIMA_BEANS,
    },
    "figs": {
        "expect": {
            "updated_at": at("2026-12-23T00:43:31.901718+00:00"),
            "rating": 3,
            "short_description": "Figs fit the keto diet in moderation.",
        },
        "short_description": "One fresh fig can fit keto, but more is hard. A medium fig has about 8 g of net carbs, and a small dried one has about 4.5 g.",
        "full_description": FIGS,
    },
    "irish-whiskey-by-jameson": {
        "expect": {
            "updated_at": at("2026-12-27T00:09:24.332349+00:00"),
            "rating": 3,
            "short_description": "Irish Whiskey by Jameson is keto-friendly. It contains zero carbs and no sugar. However, alcohol can slow ketosis, so moderation is key. Stick to straight whiskey without mixers to maintain ketosis while enjoying occasionally.",
        },
        "short_description": "Jameson Irish Whiskey fits keto. The label lists 0 g of carbs. Jameson Orange has about 1.8 g of sugar in a 1.5 fl oz shot.",
        "full_description": JAMESON,
    },
    "gin-by-bombay-sapphire": {
        "expect": {
            "updated_at": at("2024-09-26T07:21:14.997435+00:00"),
            "rating": 4,
            "short_description": "Yes, gin is keto-friendly. Bombay Sapphire gin contains zero carbs and sugar. Distilled spirits like gin are generally safe for keto diets when consumed plain. However, be cautious with mixers, as they can add carbs.",
        },
        "short_description": "Bombay Sapphire fits keto. It has 0 g of carbs. Regular tonic water adds about 32 g per 12 fl oz can, so use zero-sugar tonic.",
        "full_description": BOMBAY_SAPPHIRE,
    },
    "dirty-martini": {
        "expect": {
            "updated_at": at("2026-12-27T00:09:24.320365+00:00"),
            "rating": 4,
            "short_description": "A Dirty Martini is keto-friendly. It's made with gin or vodka, which have zero carbs, and olive brine, which is low in carbs. The olives used for garnish are also low-carb. Just avoid any added sugars or sweet mixers.",
        },
        "short_description": "A dirty martini fits keto. Gin and vodka have no carbs. Half an ounce of dry vermouth and three olives add about 0.4 g.",
        "full_description": DIRTY_MARTINI,
    },
}

# Pages where only a sentence changes: slug: [(old, new), ...]
SENTENCES = {
    "the-ultimate-dirty-martini-by-outback-steakhouse": [
        (
            "For keto dieters, the benefits include enjoying a flavorful alcoholic beverage without compromising ketosis. The olive brine may provide small amounts of electrolytes, which can be beneficial for maintaining hydration on a keto diet.",
            "Our page on the [dirty martini](/dirty-martini) lists the carbs by ingredient and the calories in the vodka or gin. Alcohol does not help you stay hydrated.",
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
    dependencies = [("core", "0018_correct_diet_drink_sweeteners")]

    operations = [migrations.RunPython(correct_pages, restore_pages)]
