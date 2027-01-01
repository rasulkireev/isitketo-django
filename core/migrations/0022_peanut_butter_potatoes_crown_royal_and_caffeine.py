# flake8: noqa: E501
"""Add portions or label figures to ten pages and correct what five pages say about caffeine.

Readers typed peanut butter and potato into the food search on 2026-12-31. Sources, read on 2027-01-01:
- USDA FoodData Central, including labels that companies sent to it. The record number is in each link.
- Peanut butter: jif.com, peanutbutter.com (Skippy) and smuckers.com.
- Crown Royal: crownroyal.com, saq.com for the sugar in the canned lemonade, and the US rule for flavored spirits.
- Bitter melon: MedlinePlus. Caffeine: the two studies that the pages already cited, PubMed 28177691 and 7132651.
- Almond milk: bluediamond.com.
"""

from datetime import datetime

from django.db import migrations

from core.content_corrections import apply_corrections, restore_corrections

BACKUP_KEY = "before_0022_correction"
USDA = "https://fdc.nal.usda.gov/food-details/{}/nutrients"
KETO_LIMIT = "[20 to 50 g a day](https://pubmed.ncbi.nlm.nih.gov/29763005/)"
JIF = "https://www.jif.com/products/{}"
SKIPPY = "https://www.peanutbutter.com/product/{}/"
CROWN = "https://www.crownroyal.com/canadian-whisky/{}"
CAFFEINE_KETONES = "https://pubmed.ncbi.nlm.nih.gov/28177691/"
CAFFEINE_RATS = "https://pubmed.ncbi.nlm.nih.gov/7132651/"
NO_ALCOHOL_FOR_HEALTH = (
    "Alcohol can slow fat burning for a while. Do not drink it for your health. The CDC says that "
    "[even moderate drinking may raise your risk](https://www.cdc.gov/alcohol/about-alcohol-use/moderate-alcohol-use.html) "
    "of death and chronic disease, compared with not drinking."
)
CAFFEINE_STUDY = (
    f"In [a 2017 study of 10 healthy adults]({CAFFEINE_KETONES}), caffeine at breakfast raised ketones in a short test. "
    "The authors said the long-term effect was unknown."
)
CAFFEINE_NOTE = "*Correction, January 1, 2027: we removed a claim that caffeine helps with fat loss, because it had no source.*"

PEANUT_BUTTER = f"""Most plain peanut butter can fit keto in a 2 tablespoon serving. Each of these has 3 to 6 g of net carbs:

| Peanut butter, 2 tbsp | Net carbs | Carbs | Fiber | Added sugar |
|---|---|---|---|---|
| [Skippy No Sugar Added]({SKIPPY.format("creamy-peanut-butter-spread-no-sugar-added")}) | 3 g | 4 g | 1 g | 0 g |
| [Skippy Creamy]({SKIPPY.format("creamy-peanut-butter")}) | 4 g | 6 g | 2 g | 2 g |
| [Skippy Natural Super Chunk]({SKIPPY.format("natural-super-chunk-peanut-butter-spread")}) | 4 g | 6 g | 2 g | 2 g |
| [Jif No Added Sugar]({JIF.format("creamy/no-added-sugar-creamy-peanut-butter")}) | 4 g | 7 g | 3 g | 0 g |
| [Smucker's Natural Creamy](https://www.smuckers.com/peanut-butter/natural/natural-creamy-peanut-butter) | 4 g | 7 g | 3 g | 0 g |
| [Jif Natural Creamy]({JIF.format("natural/natural-creamy-peanut-butter")}) | 5 g | 8 g | 3 g | 2 g |
| [Jif Creamy]({JIF.format("creamy/creamy-peanut-butter")}) | 6 g | 8 g | 2 g | 2 g |

Net carbs are total carbs minus fiber, from the whole grams on the US labels. A difference of 1 g can come from rounding. Keto diets often limit carbs to {KETO_LIMIT}.

### How much peanut butter can you eat on keto?

Measure it, because it is easy to take more than 2 tablespoons. Four tablespoons of Jif Creamy have about 12 g of net carbs, more than half of a 20 g limit.

### Is natural peanut butter better for keto?

Not always. Jif Natural and Skippy Natural Super Chunk have 2 g of added sugar, the same as the regular versions. Look for "no added sugar", or for an ingredient list with only peanuts and salt.

### Is reduced-fat peanut butter keto?

It is harder to fit. USDA lists [about 11 g of net carbs]({USDA.format(172458)}) for 2 tablespoons (36 g), because carbs replace some of the fat.

### Which nut butter has fewer carbs?

Plain [almond butter](/almond-butter) has [about 2.7 g of net carbs]({USDA.format(168588)}) in 2 tablespoons (32 g). [Fix & Fogg](/fix-fogg-peanut-butter) has its own page.

*Update, January 1, 2027: we replaced a range of 4 to 13 g, which had no source, with figures from seven current labels. We no longer recommend [Peanut Butter Americano](/peanut-butter-americano-peanut-butter) as the lowest in carbs, because we could not confirm its figure.*
"""

AMERICANO = f"""We could not confirm that Peanut Butter Americano has only 1 g of net carbs, as this page used to say. We also could not find a current label.

These are the labels for two flavors in USDA's database. They are from 2021 and 2023:

| Peanut Butter Americano, 30 g | Net carbs | Carbs | Fiber |
|---|---|---|---|
| [Cinnamon Honey, 2023]({USDA.format(2587592)}) | 3 g | 5 g | 2 g |
| [Dark Chocolate, 2021]({USDA.format(1969519)}) | 4 g | 7 g | 3 g |

Net carbs are total carbs minus fiber. At those figures, both can fit a limit of {KETO_LIMIT}. Check the label on the jar.

### Is the brand still sold?

We do not know. On January 1, 2027, the address pbamericano.com led to an unrelated site, so do not use it to order.

### What can you buy instead?

Our [peanut butter page](/peanut-butter) compares seven current labels. The lowest has 3 g of net carbs in 2 tablespoons.

*Correction, January 1, 2027: this page called Peanut Butter Americano the most keto-friendly peanut butter, with 1 g of net carbs. We removed that and two shopping links.*
"""

POTATOES = f"""Potatoes do not fit most keto diets. One medium baked potato has more carbs than a 20 g daily limit allows:

| Potatoes | Amount | Net carbs |
|---|---|---|
| [Baked, with skin]({USDA.format(170093)}) | 1 medium, 173 g | 32.8 g |
| Baked, with skin | 1 small, 138 g | 26.2 g |
| [Boiled, no skin]({USDA.format(170440)}) | 1/2 cup, 78 g | 14.2 g |
| [Mashed, with milk and butter]({USDA.format(168555)}) | 1/2 cup, 105 g | 16.1 g |
| [Oven fries, from frozen]({USDA.format(169264)}) | 10 fries, 76 g | 17.9 g |
| [Raw]({USDA.format(170026)}) | 1/2 cup diced, 75 g | 11.5 g |

Net carbs are total carbs minus fiber. Keto diets often limit carbs to {KETO_LIMIT}.

### Are potato skins keto?

No. The skin of one baked potato (58 g) has [about 22 g of net carbs]({USDA.format(170034)}). It has more fiber than the inside, but also more carbs for its weight.

### Are sweet potatoes lower in carbs?

Not by much. One medium baked [sweet potato](/sweet-potatoes) (114 g) has [about 20 g of net carbs]({USDA.format(168483)}). For the same weight, it has only a little less than a baked potato.

### What can you eat instead of potatoes?

| Vegetable | 1/2 cup | Net carbs |
|---|---|---|
| [Radishes](/radishes), raw | 58 g | [1.0 g]({USDA.format(169276)}) |
| [Cauliflower](/cauliflower), boiled | 62 g | [1.1 g]({USDA.format(170397)}) |
| [Turnips](/turnips), boiled | 78 g | [2.4 g]({USDA.format(170058)}) |
| [Rutabaga](/rutabaga), boiled | 85 g | [4.3 g]({USDA.format(168455)}) |

Cauliflower works for mash. Radishes and turnips can be roasted or used in stews.

*Update, January 1, 2027: we added cooked potatoes. The old figure, 11.5 g for half a cup, was for raw potatoes. We also lowered the rating by one, to match sweet potatoes.*
"""

APRICOTS = f"""One or two fresh apricots can fit keto if you count them. A cup of halves or a handful of dried apricots is too much for most keto diets:

| Apricots | Amount | Net carbs |
|---|---|---|
| [Fresh]({USDA.format(171697)}) | 1 apricot, 35 g | 3.2 g |
| Fresh | 1 cup of halves, 155 g | 14.1 g |
| [Dried]({USDA.format(173941)}) | 1 half, 3.5 g | 1.9 g |
| Dried | 1/4 cup, 32.5 g | 18.0 g |
| [Canned in juice]({USDA.format(173937)}) | 1 half with juice, 36 g | 3.9 g |
| [Canned in heavy syrup]({USDA.format(171699)}) | 1 half with syrup, 40 g | 7.9 g |

Net carbs are total carbs minus fiber. Keto diets often limit carbs to {KETO_LIMIT}.

### Are dried apricots keto?

They are hard to fit. Two dried halves have slightly more net carbs than one fresh apricot, and a quarter cup uses up most of a 20 g limit.

### What fruit has fewer carbs?

| Raw fruit | Net carbs per 100 g |
|---|---|
| [Blackberries](/blackberries) | [4.3 g]({USDA.format(173946)}) |
| [Raspberries](/raspberries) | [5.4 g]({USDA.format(167755)}) |
| [Strawberries](/strawberries) | [5.7 g]({USDA.format(167762)}) |
| Apricots | [9.1 g]({USDA.format(171697)}) |

See [how much of each fruit has about 5 g of net carbs](/blog/how-much-fruit-can-you-eat-on-keto).

*Update, January 1, 2027: we added figures for one apricot, and for dried and canned apricots. This page used to say that apricots are not keto, based on a full cup.*
"""

BANANAS = f"""Bananas do not fit most keto diets. Even a small one uses up a 20 g daily limit:

| Raw banana | Amount | Net carbs |
|---|---|---|
| [Small, 6 to 7 inches]({USDA.format(173944)}) | 101 g | 20.4 g |
| Medium, 7 to 8 inches | 118 g | 23.9 g |
| Half a medium banana | 59 g | 11.9 g |
| Large, 8 to 9 inches | 136 g | 27.5 g |
| Sliced | 1 cup, 150 g | 30.4 g |

The weights are without the peel. Net carbs are total carbs minus fiber. Keto diets often limit carbs to {KETO_LIMIT}.

### Are green bananas keto?

We would not count on it. Green bananas have more starch and less sugar, but starch is a carb too. Some of that starch resists digestion, so the real effect may be smaller. We found no USDA record for green bananas, so we cannot give you a figure.

### Are very ripe bananas higher in carbs?

USDA's newer samples do not show that. Overripe bananas had [18.4 g of net carbs per 100 g]({USDA.format(1105073)}), and ripe ones had [21.3 g]({USDA.format(1105314)}). Both are too high for most keto diets.

### What can you use instead?

For a creamy smoothie, [avocado](/avocados) has about [1.8 g of net carbs per 100 g]({USDA.format(171705)}). For something sweet, try [strawberries](/strawberries), with about [5.7 g per 100 g]({USDA.format(167762)}).

*Update, January 1, 2027: we added more sizes, and green and overripe bananas.*
"""

BITTER_MELON = f"""Bitter melon fits keto well. It is also called bitter gourd or karela:

| Bitter melon | Amount | Net carbs |
|---|---|---|
| [Raw]({USDA.format(168393)}) | 1 cup of pieces, 93 g | 0.8 g |
| Raw | 1 whole, 124 g | 1.1 g |
| [Boiled, drained]({USDA.format(168394)}) | 1/2 cup of pieces, 62 g | 1.4 g |
| Boiled, drained | 1 cup of pieces, 124 g | 2.9 g |
| [Leafy tips, boiled]({USDA.format(168392)}) | 1 cup, 58 g | 2.8 g |

Net carbs are total carbs minus fiber. Keto diets often limit carbs to {KETO_LIMIT}.

### Who should be careful with bitter melon?

[MedlinePlus](https://medlineplus.gov/druginfo/natural/795.html), from the US National Library of Medicine, lists these cautions, among others. Ask a doctor or pharmacist first if one applies to you, or if you take any medicine:

- **Diabetes medicines.** Bitter melon might lower blood sugar. Together with these medicines, it could drop too low.
- **Pregnancy.** It is possibly unsafe by mouth, because some of its chemicals might harm the pregnancy.
- **Breastfeeding.** Avoid it, because there is not enough reliable information.
- **G6PD deficiency.** Avoid the seeds, because they might cause severe anemia.
- **Surgery.** Stop using it at least two weeks before a scheduled surgery.

### Does bitter melon help with diabetes?

MedlinePlus says that there is no good scientific evidence for that use. Do not take it in place of a medicine.

*Correction, January 1, 2027: this page gave 2.8 g of net carbs per cup without saying whether it was cooked. A cup of raw pieces has 0.8 g. We also added the cautions. On December 27, 2026, we removed claims about heart disease and cancer.*
"""

BOK_CHOY = f"""Bok choy is one of the lowest-carb vegetables, raw or cooked:

| Bok choy | Amount | Net carbs |
|---|---|---|
| [Raw]({USDA.format(170390)}) | 1 cup shredded, 70 g | 0.8 g |
| Raw | 1 leaf, 14 g | 0.2 g |
| Raw | 1 whole head, 840 g | 9.9 g |
| [Boiled, drained]({USDA.format(170391)}) | 1 cup shredded, 170 g | 1.3 g |

Net carbs are total carbs minus fiber. Keto diets often limit carbs to {KETO_LIMIT}. Bok choy is also called pak choi or Chinese white cabbage.

### Is baby bok choy keto?

Yes, it should be. It is a smaller bok choy, but USDA has no separate record for it. The figures for regular bok choy per 100 g are a fair guide: 1.2 g of net carbs raw and 0.8 g boiled.

### Is bok choy lower in carbs than cabbage?

Yes. A cup of shredded green [cabbage](/cabbage) has [about 2.3 g of net carbs]({USDA.format(169975)}), and the same amount of raw bok choy has 0.8 g.

### What adds carbs to cooked bok choy?

The sauce. Oyster, hoisin and teriyaki sauces usually contain sugar, and many stir-fry sauces contain starch. Garlic, ginger, sesame oil and soy sauce add little in small amounts.

*Update, January 1, 2027: we added cooked bok choy and a whole head. On December 27, 2026, we removed a claim that vitamin C can help prevent heart disease.*
"""

ALMOND_MILK = f"""Unsweetened almond milk fits keto. Sweetened versions have added sugar:

| Almond milk, 1 cup (240 ml) | Net carbs | Carbs |
|---|---|---|
| [Almond Breeze Unsweetened Original](https://www.bluediamond.com/brand/almond-breeze/ab-almondmilk/refrigerated-almondmilk/unsweetened-original/) | 0 to 1 g | 1 g |
| [Silk Unsweetened Vanilla]({USDA.format(2795569)}) | 1 g | 1 g |
| [Almond Breeze Original](https://www.bluediamond.com/brand/almond-breeze/ab-almondmilk/refrigerated-almondmilk/original/), sweetened | 7 to 8 g | 8 g |
| [Vanilla, sweetened]({USDA.format(168751)}), average | 15 g | 16 g |
| [Chocolate]({USDA.format(174820)}), average | 22 g | 23 g |

Net carbs are total carbs minus fiber. The brand figures are whole grams from US labels. Both Almond Breeze labels list less than 1 g of fiber, so we give a range. Keto diets often limit carbs to {KETO_LIMIT}.

### Is vanilla almond milk keto?

Only if the carton says "unsweetened". Sweetened vanilla has about 15 g of net carbs a cup, and Silk Unsweetened Vanilla has 1 g. "Original" does not mean unsweetened either: Almond Breeze Original has cane sugar.

### Is almond milk lower in carbs than milk?

Yes, if it is unsweetened. A cup of [whole milk](/milk) has [about 12 g of carbs]({USDA.format(171265)}).

### Is almond milk in a coffee shop keto?

Ask whether it is unsweetened, because it may have added sugar.

### Does almond milk have calcium?

Many brands add it, and vitamins A, D and E too. It has little protein: [about 1 g a cup]({USDA.format(174832)}), and whole milk has about 8 g.

*Update, January 1, 2027: we added figures for five kinds of almond milk.*
"""

COLBY_JACK = f"""Colby Jack fits keto. It is a mix of Colby and Monterey Jack, and both are low in carbs:

| Cheese | Amount | Net carbs | Fat |
|---|---|---|---|
| [Colby]({USDA.format(173416)}) | 1 oz, 28 g | 0.7 g | 9.1 g |
| [Monterey Jack]({USDA.format(170844)}) | 1 oz, 28 g | 0.2 g | 8.6 g |
| Colby Jack, half of each | 1 oz, 28 g | about 0.5 g | about 8.8 g |
| Colby Jack, half of each | 1 cup shredded, 113 g | about 1.8 g | about 35 g |

USDA's laboratory figures do not include Colby Jack, so we worked it out from the two cheeses. They have no fiber. Labels use whole grams, so a slice can say [0 g]({USDA.format(2389305)}) or [1 g]({USDA.format(2454179)}).

### Is shredded Colby Jack keto?

Yes, but it can have a little more. Some bags contain starch, which stops the cheese from sticking together. A [Kraft Heinz label from 2023]({USDA.format(2667482)}) lists modified cornstarch and 1 g of carbs for 1/4 cup (28 g). If you use a lot, shred a block yourself.

### How much can you eat?

Carbs will rarely be the limit. Four ounces have about 2 g, and keto diets often limit carbs to {KETO_LIMIT}. That much cheese has about 435 calories and 22 g of saturated fat.

*Update, January 1, 2027: we added figures for each cheese and for shredded bags. We removed claims that this cheese may help with weight control and that its saturated fat may be less harmful, because they had no source.*
"""

CROWN_ROYAL = f"""Regular Crown Royal fits keto. It is a whisky, and USDA lists 0 g of carbs for whisky of this strength. The flavored bottles are different, because they can contain sugar:

| Crown Royal | Alcohol | Carbs in a 1.5 fl oz shot |
|---|---|---|
| [Fine De Luxe]({CROWN.format("crown-royal-deluxe")}) | 40% | [0 g]({USDA.format(174815)}) |
| [Black]({CROWN.format("crown-royal-black")}) | 45% | [0 g]({USDA.format(171920)}) |
| [Regal Apple]({CROWN.format("crown-royal-regal-apple")}) | 35% | Not published |
| [Peach]({CROWN.format("crown-royal-peach")}) | 35% | Not published |
| [Vanilla]({CROWN.format("crown-royal-vanilla")}) | 35% | Not published |
| [Blackberry]({CROWN.format("blackberry")}) | 35% | Not published |

The zeros are USDA figures for plain spirits, not for this brand. Limited editions such as Salted Caramel and Chocolate are flavored too.

### Are Crown Royal Apple, Peach, Vanilla and Blackberry keto?

We cannot tell you. The product pages give no carbs or sugar, and US rules let flavored spirits be made [with or without added sugar](https://www.ecfr.gov/current/title-27/section-5.151). Some websites give exact figures, but we found no producer's source for them. If you want to be sure of 0 g, choose an unflavored bottle.

### Is the canned Crown Royal lemonade keto?

Not the one we could check. Quebec's state liquor store lists [39 g of sugar per liter](https://www.saq.com/en/15455577) for the Blackberry Lemonade, which is about 14 g in a 355 ml can. We found no figure for the US cans, so check the label.

### How many calories are in a shot?

A 1.5 fl oz shot at 40% alcohol has [about 97 calories]({USDA.format(174815)}). At 45% it has [about 110]({USDA.format(171920)}). They come from alcohol.

### What can you mix it with?

Water, ice, [seltzer](/seltzer) and zero-sugar soda such as [Coke Zero](/coke-zero) add few or no carbs. Regular cola, ginger ale and lemonade are full of sugar.

{NO_ALCOHOL_FOR_HEALTH}

*Update, January 1, 2027: we added the flavored bottles and the canned lemonade.*
"""

COFFEE = f"""Black coffee fits keto. What you add to it can change that:

| Coffee and extras | Amount | Carbs |
|---|---|---|
| [Brewed coffee, black]({USDA.format(171890)}) | 1 cup, 237 g | 0 g |
| [Espresso]({USDA.format(171891)}) | 1 fl oz, 30 g | 0.5 g |
| [Heavy cream]({USDA.format(170859)}) | 1 tablespoon, 15 g | 0.4 g |
| [Whole milk]({USDA.format(171265)}) | 1/4 cup, 61 g | 2.9 g |

Keto diets often limit carbs to {KETO_LIMIT}. Instead of [sugar](/sugar), you can use [stevia](/stevia) or [erythritol](/erythritol). A latte has far more [milk](/milk) than a splash, so count it. Unsweetened [almond milk](/almond-milk) has up to about 1 g of net carbs a cup.

### Does coffee raise ketones?

There is little to go on. {CAFFEINE_STUDY}

*Correction, January 1, 2027: this page said that coffee is keto because it increases ketones. It is keto because it has almost no carbs. We also removed a claim that caffeine helps with fat loss, because it had no source.*
"""


def at(value):
    return datetime.fromisoformat(value)


CORRECTIONS = {
    "peanut-butter": {
        "expect": {"updated_at": at("2024-09-26T07:08:20.686854+00:00"), "rating": 4},
        "short_description": "Peanut butter can fit keto if you measure it. Two tablespoons of seven common US kinds have 3 to 6 g of net carbs.",
        "full_description": PEANUT_BUTTER,
    },
    "peanut-butter-americano-peanut-butter": {
        "expect": {"updated_at": at("2024-09-26T07:07:15.519164+00:00"), "rating": 4},
        "short_description": "We could not confirm the 1 g of net carbs this page used to give. Older labels for two flavors list 3 and 4 g per 30 g.",
        "full_description": AMERICANO,
    },
    "potatoes": {
        "expect": {"updated_at": at("2024-09-26T07:07:11.733650+00:00"), "rating": 2},
        "rating": 1,
        "short_description": "Potatoes do not fit most keto diets. A medium baked potato has about 33 g of net carbs, and half a cup of mash has about 16 g.",
        "full_description": POTATOES,
    },
    "apricots": {
        "expect": {"updated_at": at("2024-09-26T07:08:10.761493+00:00"), "rating": 2},
        "rating": 3,
        "short_description": "One fresh apricot has about 3 g of net carbs, so one or two can fit keto. A quarter cup of dried apricots has about 18 g.",
        "full_description": APRICOTS,
    },
    "bananas": {
        "expect": {"updated_at": at("2024-09-26T07:08:22.449776+00:00"), "rating": 1},
        "short_description": "Bananas do not fit most keto diets. A medium banana has about 24 g of net carbs, and half of one has about 12 g.",
        "full_description": BANANAS,
    },
    "bitter-melon": {
        "expect": {"updated_at": at("2026-12-27T00:09:24.108823+00:00"), "rating": 5},
        "short_description": "Bitter melon fits keto. A cup of raw pieces has 0.8 g of net carbs, and a cup of boiled pieces has 2.9 g.",
        "full_description": BITTER_MELON,
    },
    "bok-choy": {
        "expect": {"updated_at": at("2026-12-27T00:09:24.371137+00:00"), "rating": 5},
        "short_description": "Bok choy fits keto. A cup of raw shredded bok choy has 0.8 g of net carbs, and a cup of boiled bok choy has 1.3 g.",
        "full_description": BOK_CHOY,
    },
    "almond-milk": {
        "expect": {"updated_at": at("2026-12-29T00:25:47.916667+00:00"), "rating": 5},
        "short_description": "Unsweetened almond milk fits keto, with up to about 1 g of net carbs a cup. Sweetened ones have about 7 to 22 g.",
        "full_description": ALMOND_MILK,
    },
    "colby-jack-cheese": {
        "expect": {"updated_at": at("2024-09-30T07:33:51.500818+00:00"), "rating": 5},
        "short_description": "Colby Jack fits keto. An ounce has about 0.5 g of carbs. Shredded bags can have about 1 g per ounce from added starch.",
        "full_description": COLBY_JACK,
    },
    "canadian-whiskey-by-crown-royal": {
        "expect": {"updated_at": at("2024-10-02T19:30:38.086049+00:00"), "rating": 4},
        "short_description": "Regular Crown Royal fits keto, with 0 g of carbs in a shot. The apple, peach, vanilla and blackberry bottles may contain sugar.",
        "full_description": CROWN_ROYAL,
    },
    "coffee": {
        "expect": {
            "updated_at": at("2024-09-26T07:07:13.106401+00:00"),
            "rating": 5,
            "short_description": "Coffee is keto-friendly, as it increases ketone levels.",
        },
        "short_description": "Black coffee fits keto, with about 0 g of carbs a cup. Milk, sugar and flavored syrups add carbs.",
        "full_description": COFFEE,
    },
}

OLD_STUDY = (
    "A [2017 study](https://www.ncbi.nlm.nih.gov/pubmed/28177691) found that people who consumed between 2.5 and 5.0 mg "
    "of caffeine per kg of body weight raised their blood ketone levels between 88% and 116%. Caffeine has also been "
    "shown to boost metabolism, enhance short-term energy levels, and help with fat loss."
)
OLD_ZEVIA = "[boost metabolism, enhance short-term energy levels, and accelerate fat loss](https://www.ncbi.nlm.nih.gov/pubmed/7132651)"
ZEVIA_NOTE = (
    f"(Correction, January 1, 2027: we removed a claim that caffeine speeds up fat loss. [The study it cited]({CAFFEINE_RATS}) "
    "was done on rats.)"
)

# Pages where only some sentences change: slug: [(old, new), ...]
SENTENCES = {
    "zipfizz-energy-drink-mix": [(OLD_STUDY, f"{CAFFEINE_STUDY}\n\n{CAFFEINE_NOTE}")],
    "zipfizz-energy-shots": [
        (OLD_STUDY, f"{CAFFEINE_STUDY}\n\n{CAFFEINE_NOTE}"),
        # This link had no page.
        ("[5-Hour Energy Shots](/5-hour-energy-shots)", "[5-Hour Energy Shots](/5-hour-energy-shots-regular-strength)"),
    ],
    "zevia-energy-drinks": [
        (f" In fact, caffeine has been shown to {OLD_ZEVIA}.", f" {ZEVIA_NOTE}"),
    ],
    "zevia-soda": [
        (f"except with added caffeine, which has been shown to {OLD_ZEVIA}.", f"except with added caffeine. {ZEVIA_NOTE}"),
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


class Migration(migrations.Migration):
    dependencies = [("core", "0021_net_carbs_first_in_metamucil_table")]

    operations = [migrations.RunPython(correct_pages, restore_pages)]
