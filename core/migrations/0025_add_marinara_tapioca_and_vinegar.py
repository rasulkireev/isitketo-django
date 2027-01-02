# flake8: noqa: E501
"""Add marinara sauce, tapioca flour and vinegar, which a reader looked for and did not find, and portions for seven foods.

Sources, read on 2027-01-02:
- USDA FoodData Central, SR Legacy. The record number is in each link. Net carbs are carbs minus fiber.
- Pasta sauces, Bob's Red Mill and Marukan: US labels on each producer's own site. Yo Mama's and Marukan show the label as a picture.
"""

from datetime import datetime

from django.db import migrations

from core.content_corrections import apply_corrections, restore_corrections

BACKUP_KEY = "before_0025_correction"
USDA = "https://fdc.nal.usda.gov/food-details/{}/nutrients"
KETO_LIMIT = "[20 to 50 g a day](https://pubmed.ncbi.nlm.nih.gov/29763005/)"
FRUIT_POST = "/blog/how-much-fruit-can-you-eat-on-keto"
RAOS = "https://www.raos.com/products/marinara-sauce"
PREGO = "https://www.campbells.com/prego/products/italian-sauces/{}-italian-sauce/"
RAGU = "https://www.ragu.com/our-sauces/old-world-style-sauces/old-world-style-traditional-spaghetti-sauce/"
CLASSICO = "https://www.kraftheinz.com/classico/products/{}"
YO_MAMAS = "https://yomamasfoods.com/products/original-marinara"
BOBS = "https://www.bobsredmill.com/tapioca-flour.html"
MARUKAN = "https://www.marukan-usa.com/products/{}/"

MARINARA = f"""Marinara and other tomato pasta sauces can fit keto if you measure them. Brands differ a lot. These are US labels for half a cup, read on January 2, 2027:

| Sauce | Net carbs | Added sugar |
|---|---|---|
| [Yo Mama's Original Marinara]({YO_MAMAS}) | 4 g | 0 g |
| [Rao's Homemade Marinara]({RAOS}) | 5 g | 0 g |
| [Prego No Sugar Added Traditional]({PREGO.format("no-sugar-added-traditional")}) | 7 g | 0 g |
| [Classico Tomato & Basil]({CLASSICO.format("00041129274606-tomato-basil-pasta-sauce")}) | 7 g | 0 g |
| [Classico Marinara with Plum Tomatoes]({CLASSICO.format("00041129632406-marinara-pasta-sauce-with-plum-tomatoes-olive-oil")}) | 7 g | 1 g |
| [Prego Marinara]({PREGO.format("marinara")}) | 8 g | 0 g |
| [Prego Traditional]({PREGO.format("traditional")}) | 9 g | 4 g |
| [Ragú Old World Style Traditional]({RAGU}) | 10 g | less than 1 g |

Net carbs are total carbs minus fiber. Labels round to whole grams, so a difference of 1 g may mean nothing. Keto diets often limit carbs to {KETO_LIMIT}.

### Is sauce without added sugar always keto?

No. Tomatoes and onions have sugar of their own. Prego Marinara has no added sugar and still has 8 g of net carbs in half a cup. Compare total carbs and fiber, not only added sugar.

### How much sauce is half a cup?

It is 8 tablespoons, about 118 to 125 g on these labels. It is easy to pour more. A full cup doubles the figures above.

### Is plain tomato sauce lower in carbs?

Often. [Canned tomato sauce]({USDA.format(170054)}) is mostly tomato puree, and half a cup (122.5 g) has 4.7 g of net carbs on average. You can add olive oil, garlic and basil yourself.

### What can you put it on?

The pasta matters more than the sauce. A cup of [cooked spaghetti]({USDA.format(169737)}) (124 g) has 36 g of net carbs. A cup of cooked [spaghetti squash](/spaghetti-squash) has 7.8 g, so with half a cup of Rao's it comes to about 13 g. [Zucchini](/zucchini) and [shirataki noodles](/shirataki-noodles) have less.
"""

TAPIOCA = f"""Tapioca flour is almost pure starch, so it does not work as a flour on keto. It is made from cassava root and is also sold as tapioca starch.

| Tapioca | Amount | Net carbs |
|---|---|---|
| [Flour, Bob's Red Mill]({BOBS}) | 4 teaspoons, 10 g | 9 g |
| Flour | 1/4 cup, 30 g | about 27 g |
| [Pearls, dry]({USDA.format(169717)}) | 1/4 cup, 38 g | 33.4 g |

The label lists 0 g of fiber. We worked out the quarter cup from the label. Keto diets often limit carbs to {KETO_LIMIT}.

### Can you use a little to thicken a sauce?

Yes, if you count it. A tablespoon (about 7.5 g) has about 7 g of net carbs. In a pot for four people, that is less than 2 g each. [Xanthan gum](/xanthan-gum) thickens with far less.

### Is cornstarch or arrowroot better?

No. They have about the same carbs by the spoon:

| Starch | 1 tablespoon | Net carbs |
|---|---|---|
| [Cornstarch]({USDA.format(169698)}) | 8 g | 7.2 g |
| [Arrowroot flour]({USDA.format(170684)}) | 8 g | 6.8 g |

### What can you bake with instead?

[Almond flour](/almond-flour) and [coconut flour](/coconut-flour) have far fewer net carbs. They do not become stretchy like tapioca, so use a recipe that was written for them.

### Is cassava flour the same thing?

No. Cassava flour is made from the whole root, and tapioca is only the starch. Cassava is a starchy root too, with 36 g of net carbs in 100 g of [raw cassava]({USDA.format(169985)}).

### What about modified or resistant tapioca starch?

Some low-carb breads and wraps use it. It is a different ingredient, so go by the carbs and fiber on that product's own label.
"""

VINEGAR = f"""Plain vinegar fits keto. White vinegar has no carbs worth counting. Balsamic and seasoned rice vinegar are the ones to measure:

| Vinegar | 1 tablespoon | Net carbs |
|---|---|---|
| [White, distilled]({USDA.format(172237)}) | 14.9 g | 0 g |
| [Rice, unseasoned, Marukan]({MARUKAN.format("genuine-brewed-rice-vinegar")}) | 15 ml | 0 g |
| [Red wine]({USDA.format(172240)}) | 14.9 g | less than 0.1 g |
| [Apple cider]({USDA.format(173469)}) | 14.9 g | 0.1 g |
| [Balsamic]({USDA.format(172241)}) | 16 g | 2.7 g |
| [Rice, seasoned, Marukan]({MARUKAN.format("seasoned-gourmet-rice-vinegar")}) | 15 ml | 6 g |

Keto diets often limit carbs to {KETO_LIMIT}.

### Is balsamic vinegar keto?

A little can fit. Two tablespoons have 5.4 g of carbs. Balsamic glaze is thicker and sweeter, so check its label.

### Is rice vinegar keto?

Unseasoned rice vinegar is. Seasoned rice vinegar, the kind made for sushi rice, has sugar and salt added. The Marukan label lists 5 g of added sugar per tablespoon.

### Are pickles keto?

[Pickles](/pickles) in plain vinegar and salt usually are. Sweet pickles have sugar added.

### Is apple cider vinegar better for keto?

Not for carbs. See our page on [apple cider vinegar](/apple-cider-vinegar). Apple cider vinegar [gummies](/apple-cider-vinegar-gummies) are different, because they have added sugar.
"""

SPAGHETTI_SQUASH = f"""Spaghetti squash can fit keto, and it has far fewer carbs than pasta:

| Food | 1 cup | Net carbs |
|---|---|---|
| [Spaghetti squash, cooked]({USDA.format(169299)}) | 155 g | 7.8 g |
| [Spaghetti squash, raw cubes]({USDA.format(169298)}) | 101 g | 5.5 g |
| [Spaghetti, cooked]({USDA.format(169737)}) | 124 g | 36.0 g |

Net carbs are total carbs minus fiber. Keto diets often limit carbs to {KETO_LIMIT}. Go by the cooked figure, because that is how you eat it. Two cups have 15.7 g.

### What sauce fits?

Butter, olive oil, pesto and cheese add few carbs. Tomato sauce adds more: half a cup of [marinara sauce](/marinara-sauce) has about 4 to 10 g of net carbs, depending on the brand.

### What has fewer carbs than spaghetti squash?

[Zucchini](/zucchini) noodles and [shirataki noodles](/shirataki-noodles) do.

*Update, January 2, 2027: we added the cooked portion. The page used to give only the figure for raw squash, without saying so.*
"""

SNOW_PEAS = f"""Snow peas and sugar snap peas fit keto in a normal portion. USDA uses one record for both:

| Snow peas or sugar snap peas | Amount | Net carbs |
|---|---|---|
| [Raw]({USDA.format(170010)}) | 10 pods, 34 g | 1.7 g |
| Raw | 1 cup whole, 63 g | 3.1 g |
| Raw | 1 cup chopped, 98 g | 4.9 g |
| [Boiled, drained]({USDA.format(170011)}) | 1 cup, 160 g | 6.8 g |
| [Frozen, boiled]({USDA.format(170418)}) | 1 cup, 160 g | 9.5 g |

Net carbs are total carbs minus fiber. A cooked cup has more, because more pods fit in it. Keto diets often limit carbs to {KETO_LIMIT}.

### Are sugar snap peas sweeter than snow peas?

They taste sweeter, but USDA does not list them apart. Count them the same way.

### Are green peas keto too?

They are harder to fit. A cup of [boiled green peas]({USDA.format(170420)}) (160 g) has 16.2 g of net carbs, more than twice as much as boiled snow peas. See our page on [peas](/peas).

### What adds carbs in a stir-fry?

Usually the sauce. Sugar, honey and cornstarch in a stir-fry sauce add carbs. [Soy sauce](/soy-sauce) without added sugar has little.

*Update, January 2, 2027: we added cooked and frozen portions and sugar snap peas.*
"""

LETTUCE = f"""Lettuce fits keto. Every common kind has less than 1.5 g of net carbs in a cup:

| Raw lettuce, shredded | 1 cup | Net carbs |
|---|---|---|
| [Red leaf]({USDA.format(168431)}) | 28 g | 0.4 g |
| [Romaine or cos]({USDA.format(169247)}) | 47 g | 0.6 g |
| [Green leaf]({USDA.format(169249)}) | 36 g | 0.6 g |
| [Butter, Boston or Bibb]({USDA.format(168429)}) | 55 g | 0.6 g |
| [Iceberg]({USDA.format(169248)}) | 72 g | 1.3 g |

Net carbs are total carbs minus fiber. Iceberg has the most here, partly because a cup of it weighs more.

### How many carbs are in a whole head?

A medium head of iceberg (539 g) has 9.5 g of net carbs, and a small one (324 g) has 5.7 g. A whole head of butter lettuce (163 g) has 1.8 g.

### Which lettuce is best for wraps?

Use large, flexible leaves. A large butter lettuce leaf (15 g) has 0.2 g of net carbs, and an outer romaine leaf (28 g) has 0.3 g. That is a good swap for [bread](/bread) or tortillas.

### Is salad keto?

The lettuce is. Watch sweet [dressings](/salad-dressing), croutons, dried fruit and candied nuts.

*Correction, January 2, 2027: this page used to say that a whole head has about 5.6 g of net carbs. That is close for a small iceberg head or a head of green leaf, but a medium iceberg has 9.5 g. We also added five kinds of lettuce.*
"""

JAVA_PLUMS = f"""Java plums, also called jamun or jambolan, are too high in carbs for a full portion on keto. USDA lists total carbs but no fiber, so we cannot give net carbs:

| [Java plums, raw]({USDA.format(168150)}) | Total carbs |
|---|---|
| 3 small fruits, 9 g | 1.4 g |
| 100 g | 15.6 g |
| 1 cup, 135 g | 21.0 g |

Net carbs are total carbs minus fiber, so count the total until there is a fiber figure. Keto diets often limit carbs to {KETO_LIMIT}, so a cup can use up a strict limit. USDA's fruits are very small, about 3 g each. Larger ones have more, so weigh them.

### Is gulab jamun the same as jamun?

No. Gulab jamun is a dessert of fried milk dough in sugar syrup. It does not fit keto.

### Which fruit has fewer carbs?

[Raspberries](/raspberries) have 5.4 g of net carbs per 100 g, and [blackberries](/blackberries) have 4.3 g. [Plums](/plums) have 10 g. [How much fruit you can eat on keto]({FRUIT_POST}) compares portions of 25 fruits.

*Correction, January 2, 2027: this page used to call 21 g per cup net carbs. That is the total, because USDA has no fiber figure for this fruit.*
"""

NECTARINES = f"""A whole nectarine is hard to fit into keto, but half of one can work. Count by size:

| [Nectarines, raw]({USDA.format(169914)}) | Net carbs |
|---|---|
| 1/2 cup slices, 71.5 g | 6.3 g |
| 1 small, 129 g | 11.4 g |
| 1 medium, 142 g | 12.6 g |
| 1 large, 156 g | 13.8 g |

Net carbs are total carbs minus fiber. Keto diets often limit carbs to {KETO_LIMIT}. One medium nectarine uses up more than half of a 20 g limit.

### Are white nectarines lower in carbs than yellow ones?

We do not know. USDA's record does not separate them.

### Are peaches better than nectarines?

Only slightly. [Peaches](/peaches) have 8.0 g of net carbs [per 100 g]({USDA.format(169928)}), and nectarines have 8.9 g.

### Which fruit has fewer carbs?

[Raspberries](/raspberries) have 5.4 g per 100 g, and [blackberries](/blackberries) have 4.3 g. [How much fruit you can eat on keto]({FRUIT_POST}) compares portions of 25 fruits.

*Update, January 2, 2027: we added portions by size and a comparison with peaches.*
"""

PINEAPPLE = f"""Pineapple is too high in sugar for a normal portion on keto. A cup of fresh chunks can use up a strict 20 g limit:

| Pineapple | Amount | Net carbs |
|---|---|---|
| [Fresh]({USDA.format(169124)}) | 1 thin slice, 56 g | 6.6 g |
| Fresh | 1/2 cup chunks, 82.5 g | 9.7 g |
| Fresh | 1 cup chunks, 165 g | 19.3 g |
| [Canned in juice, drained]({USDA.format(167767)}) | 1 cup chunks, 181 g | 25.8 g |
| [Canned in light syrup, with liquid]({USDA.format(169127)}) | 1 cup, 252 g | 31.9 g |
| [Canned in heavy syrup, with liquid]({USDA.format(169944)}) | 1 cup, 254 g | 49.3 g |
| [Juice, unsweetened]({USDA.format(168187)}) | 1 cup, 250 g | 31.7 g |

Net carbs are total carbs minus fiber. Keto diets often limit carbs to {KETO_LIMIT}.

### Can you have a little pineapple?

Yes, if you count it. A few small pieces weighing 25 g have about 3 g of net carbs.

### Is pineapple juice keto?

No. A cup of unsweetened juice has 31.7 g of net carbs, and even 1 fl oz in a cocktail adds about 4 g.

### Which fruit has fewer carbs?

[Raspberries](/raspberries) have 5.4 g of net carbs per 100 g, and fresh pineapple has 11.7 g. [How much fruit you can eat on keto]({FRUIT_POST}) compares portions of 25 fruits.

*Update, January 2, 2027: we added fresh, canned and juice portions. We removed a claim that an enzyme in pineapple fights inflammation, because it had no source.*
"""

SHALLOTS = f"""Shallots fit keto in the small amounts that most recipes use:

| Shallots and onions | Amount | Net carbs |
|---|---|---|
| [Shallots, raw]({USDA.format(170499)}) | 1 tablespoon chopped, 10 g | 1.4 g |
| Shallots, raw | 100 g | 13.6 g |
| [Shallots, freeze-dried]({USDA.format(170082)}) | 1 tablespoon, 0.9 g | 0.6 g |
| [Onions, raw]({USDA.format(170000)}) | 1 tablespoon chopped, 10 g | 0.8 g |
| Onions, raw | 100 g | 7.6 g |

Net carbs are total carbs minus fiber. Keto diets often limit carbs to {KETO_LIMIT}.

### Are shallots or onions better for keto?

[Onions](/onions). By weight, shallots have almost twice the net carbs. In a dressing or sauce with a tablespoon or two, the difference is small. If you roast shallots whole as a side dish, weigh them.

### What has fewer carbs than shallots?

Chives and the green part of [scallions](/scallions) give a mild onion taste for fewer carbs.

*Update, January 2, 2027: we added weights and onions. We lowered the rating from 5 to 4, the same as onions, because shallots have more carbs by weight.*
"""

PAGES = {
    "marinara-sauce": {
        "name": "Marinara Sauce",
        "category": "Condiments and Sauces",
        "rating": 3,
        "short_description": "Marinara and pasta sauce can fit keto if you measure it. Half a cup has about 4 to 10 g of net carbs, depending on the brand.",
        "full_description": MARINARA,
    },
    "tapioca-flour": {
        "name": "Tapioca Flour",
        "category": "breads",
        "rating": 1,
        "short_description": "Tapioca flour does not fit keto as a flour. A quarter cup has about 27 g of net carbs. A spoonful to thicken a sauce can work.",
        "full_description": TAPIOCA,
    },
    "vinegar": {
        "name": "Vinegar",
        "category": "Condiments and Sauces",
        "rating": 5,
        "short_description": "White, wine, cider and plain rice vinegar fit keto, with about 0 g of carbs. Balsamic has 2.7 g a tablespoon, and seasoned rice vinegar 6 g.",
        "full_description": VINEGAR,
    },
}


def at(value):
    return datetime.fromisoformat(value)


CORRECTIONS = {
    "spaghetti-squash": {
        "expect": {"updated_at": at("2026-12-29T00:25:47.943132+00:00"), "rating": 4},
        "short_description": "Spaghetti squash can fit keto. A cup of cooked squash has 7.8 g of net carbs, and a cup of cooked spaghetti has 36 g.",
        "full_description": SPAGHETTI_SQUASH,
    },
    "snow-peas": {
        "expect": {"updated_at": at("2026-12-27T00:09:24.123895+00:00"), "rating": 4},
        "short_description": "Snow peas and sugar snap peas fit keto. A cup of raw pods has 3.1 g of net carbs, and a cup of boiled ones has 6.8 g.",
        "full_description": SNOW_PEAS,
    },
    "lettuce": {
        "expect": {"updated_at": at("2024-09-26T07:07:53.534463+00:00"), "rating": 5},
        "short_description": "Lettuce fits keto. A cup of shredded romaine has 0.6 g of net carbs, and a cup of iceberg has 1.3 g.",
        "full_description": LETTUCE,
    },
    "java-plums": {
        "expect": {"updated_at": at("2024-09-26T07:08:30.253895+00:00"), "rating": 1},
        "short_description": "Java plums (jamun) do not fit keto in a full portion. A cup has 21 g of carbs. A few small ones have about 1.4 g.",
        "full_description": JAVA_PLUMS,
    },
    "nectarines": {
        "expect": {"updated_at": at("2024-09-26T07:07:10.502322+00:00"), "rating": 2},
        "short_description": "A whole nectarine is hard to fit into keto. A medium one has 12.6 g of net carbs. Half a cup of slices has 6.3 g.",
        "full_description": NECTARINES,
    },
    "pineapple": {
        "expect": {"updated_at": at("2024-10-21T16:13:41.727451+00:00"), "rating": 1},
        "short_description": "Pineapple does not fit most keto diets. A cup of fresh chunks has 19.3 g of net carbs, and a thin slice has 6.6 g.",
        "full_description": PINEAPPLE,
    },
    "shallots": {
        "expect": {"updated_at": at("2026-12-29T00:25:47.969227+00:00"), "rating": 5},
        "rating": 4,
        "short_description": "Shallots fit keto in small amounts. A tablespoon, chopped, has 1.4 g of net carbs, almost twice as much as onions.",
        "full_description": SHALLOTS,
    },
}


def add_pages(apps, schema_editor):
    product_model = apps.get_model("core", "Product")
    for slug, fields in PAGES.items():
        if product_model.objects.filter(slug=slug).exists():
            print(f"\n  Skipped {slug}: the page already exists.")
        else:
            product_model.objects.create(slug=slug, **fields)
    apply_corrections(product_model, CORRECTIONS, BACKUP_KEY)


def remove_pages(apps, schema_editor):
    product_model = apps.get_model("core", "Product")
    restore_corrections(product_model, CORRECTIONS, BACKUP_KEY)
    for slug, fields in PAGES.items():
        # Filtering on every field keeps a page that was edited after it was added.
        product_model.objects.filter(slug=slug, **fields).delete()


class Migration(migrations.Migration):
    dependencies = [("core", "0024_correct_spirit_pages")]

    operations = [migrations.RunPython(add_pages, remove_pages)]
