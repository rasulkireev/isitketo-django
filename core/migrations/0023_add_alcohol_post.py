"""Publish "How Much Alcohol Can You Drink on Keto?" and correct 13 pages about alcoholic drinks.

Sources, all read on 2027-01-01:
- Carbs, alcohol and weights: USDA FoodData Central, SR Legacy and FNDDS 2021-2023. The IDs are in DRINKS and MIXERS below.
  FNDDS counts 30 g per fl oz. Alcohol is given in US standard drinks of 14 g (NIAAA).
- Drinking limits: CDC, "About Moderate Alcohol Use" (January 2025); Dietary Guidelines for Americans, 2025-2030; NHS.
- Fat burning: Siler 1999 (PMID 10539756), 8 men; Suter 1992 (PMID 1545851), 8 men.
- Ketones: Wolfe 1976 (PMID 176179), 9 men; Lefevre 1970 (PMID 5456793).
- Wine on a ketogenic diet: Perez-Guisado 2008 (PMID 18950537), 31 of 40 people analyzed, no control group.
- Blood sugar: McLaughlan 1976 (PMID 1245714), 11 adults. Low blood sugar after drinking: MedlinePlus 000968.
- Blood alcohol in rats on a ketogenic diet: Elvig 2026 (PMID 41862734). Ignition interlock: Jones 2007 (PMID 16894360).
- Alcoholic ketoacidosis: MedlinePlus 000323.
- SGLT2 inhibitors: Goldenberg 2016 (PMID 28003053).
- The page corrections use the figures already on each page, except vodka and rose wine, which use USDA records.
"""

from datetime import datetime, timezone

from django.db import migrations

from core.content_corrections import apply_corrections, restore_corrections

BACKUP_KEY = "before_0023_correction"
SLUG = "how-much-alcohol-can-you-drink-on-keto"
POST_LINK = f"/blog/{SLUG}"
USDA = "https://fdc.nal.usda.gov/food-details/{}/nutrients"
PUBMED = "https://pubmed.ncbi.nlm.nih.gov/{}/"
CDC = "https://www.cdc.gov/alcohol/about-alcohol-use/moderate-alcohol-use.html"
DIABETES = "https://medlineplus.gov/ency/patientinstructions/000968.htm"
STANDARD_DRINK = "https://www.niaaa.nih.gov/alcohols-effects-health/what-standard-drink"
GRAMS_PER_US_DRINK = 14

# Name, amount, weight in grams, carbs and alcohol per 100 g, USDA ID.
DRINKS = [
    ("[Vodka](/vodka), [gin](/gin), [rum](/rum) or [whiskey](/whiskey)", "1.5 fl oz", 42, 0, 33.4, 174815),
    ("Hard seltzer", "12 fl oz", 360, 0.55, 3.2, 2710622),
    ("Low-carb light beer", "12 fl oz", 354, 0.73, 3.3, 169575),
    ("Sparkling wine, such as [Champagne](/champagne)", "5 fl oz", 150, 2.31, 9.5, 2710687),
    ("[Red](/red-table-wine) or [white](/white-table-wine) wine", "5 fl oz", 147, 2.61, 10.6, 173190),
    ("[Rosé](/rose-wine)", "5 fl oz", 151.5, 3.8, 9.6, 171908),
    ("[Light beer](/light-beer)", "12 fl oz", 354, 1.64, 3.1, 168749),
    ("[Regular beer](/regular-beer)", "12 fl oz", 356, 3.55, 3.9, 168746),
    ("[Sweet dessert wine](/sweet-dessert-wine)", "3.5 fl oz", 103, 13.69, 15.3, 173176),
    ("Margarita", "4 fl oz", 120, 16.06, 8.2, 2710638),
    ("Hard cider", "12 fl oz", 360, 5.92, 4, 2710621),
    ("Coffee liqueur", "1.5 fl oz", 52, 46.8, 21.7, 175097),
]  # fmt: skip

# Name, weight of 6 fl oz in grams, carbs minus fiber per 100 g, USDA ID.
MIXERS = [
    ("Club soda", 177.6, 0, 174842),
    ("Tonic water", 183, 8.8, 171869),
    ("Orange juice", 186, 10.2, 169098),
    ("Cola", 184.2, 10.36, 174852),
    ("Cranberry juice cocktail", 189.6, 13.52, 171903),
]


def grams(weight, per_100_g, drinks=1):
    return weight * per_100_g / 100 * drinks


def drink_row(name, amount, weight, carbs, alcohol, fdc_id):
    one, two = (f"{grams(weight, carbs, n):.1f} g" if carbs else "0 g" for n in (1, 2))
    us_drinks = grams(weight, alcohol) / GRAMS_PER_US_DRINK
    return f"| {name}, {amount} | [{one}]({USDA.format(fdc_id)}) | {two} | {us_drinks:.1f} |"


DRINK_ROWS = "\n".join(drink_row(*drink) for drink in DRINKS)
MIXER_ROWS = "\n".join(
    f"| {name} | [{grams(weight, carbs):.0f} g]({USDA.format(fdc_id)}) |" for name, weight, carbs, fdc_id in MIXERS
)

CONTENT = f"""Keto does not raise the normal limit. If you drink, the CDC says to stop at [one drink in a day for women and two for men]({CDC}), and less is better. Plain spirits have 0 g of carbs, so they fit a keto carb limit. A glass of dry wine has about 4 g. With these drinks you usually reach the alcohol limit before the carb limit.

Some people should not drink at all, and they are listed at the end. If you have diabetes, ask your care team first. If you do not drink now, keto is no reason to start.

## How many carbs are in one drink, and in two?

Keto diets often limit carbs to [20 to 50 g a day]({PUBMED.format(29763005)}). The lowest-carb drinks come first. The last column shows how much alcohol is in one serving, counted in [US standard drinks]({STANDARD_DRINK}) of 14 g.

| Drink | Carbs in one | Carbs in two | US drinks in one |
|---|---|---|---|
{DRINK_ROWS}

The figures are USDA averages, and brands differ. Two regular beers, margaritas or ciders use up a 20 g day. Two light beers use more than half of it.

Low carb does not mean low alcohol. A light beer has about 80% of the alcohol of a regular beer, and a shot of vodka has as much as a regular beer. Hard seltzers vary a lot. Ours is a can of about 4% alcohol by volume. A can at 7% is about 1.4 drinks. The spirits row is for 80 proof (40%), so a stronger shot is more than one drink.

## Watch the pour and the mixer

These figures only work for the amounts shown. An 8 fl oz pour of red wine counts as 1.8 drinks and has 6.1 g of carbs. A 750 ml bottle holds five glasses, with about 19 g of carbs in total. It may fit a carb limit, but it is more than five US drinks.

Mixers can add more carbs than the alcohol does. This is what 6 fl oz adds:

| Mixer, 6 fl oz | Net carbs |
|---|---|
{MIXER_ROWS}

Tonic water is not the same as soda water. Regular tonic is sweetened. Zero-sugar tonic and diet soda have little or no carbs.

## Does alcohol stop ketosis?

It can slow fat burning for some hours, but we found no study that measured ketones in people on a keto diet before and after a drink. We searched PubMed on January 1, 2027. The closest evidence:

- **Fat burning drops.** After 24 g of alcohol, a little under two US drinks, eight healthy men [burned 73% less fat]({PUBMED.format(10539756)}). In another study, eight men had about seven drinks' worth over a day, and their [fat burning fell by about a third]({PUBMED.format(1545851)}). The drop came during the hours when they drank and processed the alcohol, not overnight.
- **Ketones can go either way.** When alcohol was given into a vein to men who had fasted, their livers [turned a smaller share of fat into ketones]({PUBMED.format(176179)}). But when volunteers got nearly half of their calories from alcohol, their fasting ketones [rose about 30-fold after a week or so]({PUBMED.format(5456793)}). This did not happen when the diet was very low in fat. So a high ketone reading after heavy drinking is not a sign that your diet is working. Very heavy drinking can cause [alcoholic ketoacidosis](https://medlineplus.gov/ency/article/000323.htm), which usually needs hospital care. Get emergency help for vomiting, stomach pain, confusion or fast, deep breathing.
- **Wine did not prevent weight loss in one small study.** People with obesity ate a ketogenic diet [with 200 to 400 ml of red wine a day]({PUBMED.format(18950537)}) for 12 weeks. The 31 who were analyzed lost 14 kg on average. There was no group without wine, and nine others were left out, so it does not show that wine is harmless or helpful. That much wine is about 1.5 to 3 US drinks a day, which is over the CDC limit for women, and at the top also for men.

Alcohol also has calories, about 7 per gram. A shot of vodka has 97, and a glass of red wine has 125.

## Can low blood sugar be a problem?

Yes. Do not drink on an empty stomach, and do not count on a low-carb meal to protect you fully. In a [1976 study]({PUBMED.format(1245714)}), 11 adults ate a low-carb diet for two days. On the third day they had a low-carb breakfast and then a 1.5 oz whiskey every hour from 9:30 to 12:30. Blood sugar fell below 50 mg/dL in three of them. That is very low. The summary we read mentions no comparison group on normal food.

While your liver breaks down alcohol, it [releases less sugar]({DIABETES}), and the risk lasts for hours after the last drink. Low blood sugar can look like being drunk: confusion, shaking, sweating and tiredness. If someone passes out, call for emergency help and do not put food or drink in their mouth.

If you have diabetes, MedlinePlus says to [carry glucose tablets]({DIABETES}) and to check your blood sugar before, during and for up to 24 hours after drinking. If you are awake and can swallow, treat low blood sugar with sugar, even on keto.

## Will you get drunk faster on keto?

Maybe. We found no study that tested this in people on a keto diet. In a [2026 study]({PUBMED.format(41862734)}), rats on a ketogenic diet had higher blood alcohol than rats on normal food after the same exposure. That does not prove the same for you. Assume that your old limit may be too high, and do not drive.

Keto may also affect a breath test. In a [2007 report]({PUBMED.format(16894360)}), a man who never drank could not start his car because its alcohol lock gave a false reading. He was on a very low calorie diet that raised his ketones.

## Who should not drink?

The [US dietary guidelines for 2025 to 2030](https://www.realfood.gov/documents/DGA.pdf) no longer give a number of drinks. They say to drink less for better health. They say to avoid alcohol completely if you are pregnant, are recovering from alcohol use disorder, cannot control how much you drink, or have a condition or take a medicine that interacts with alcohol.

If you have diabetes, ask your care team first:

- **Insulin and some other diabetes medicines** can cause [seriously low blood sugar]({DIABETES}) when you drink.
- **SGLT2 inhibitors**, such as dapagliflozin and empagliflozin, can rarely cause ketoacidosis, a dangerous build-up of ketones, a type of acid, in the blood. Low-carb diets and heavy drinking are [both known triggers]({PUBMED.format(28003053)}). It can happen without very high blood sugar. These medicines are also used for [heart failure and kidney disease](https://medlineplus.gov/druginfo/meds/a614015.html). Whatever you take them for, ask before you start keto, not only before you drink.

In the UK, the NHS advises [no more than 14 units a week](https://www.nhs.uk/live-well/alcohol-advice/calculating-alcohol-units/), spread over three or more days. That is about eight US drinks in a week.

*We checked the figures on January 1, 2027.*
"""  # noqa: E501

POST = {
    "title": "How Much Alcohol Can You Drink on Keto?",
    "description": (
        "Keto does not raise the normal limit of one or two drinks a day. "
        "See the carbs in one and two servings of 12 drinks, and what alcohol does to ketosis."
    ),
    "tags": "alcohol on keto, low carb alcohol, keto drinks, alcohol and ketosis, carbs in wine",
    "content": CONTENT,
}

HOW_MUCH = f"[how much alcohol you can drink on keto]({POST_LINK})"

VODKA = f"""Plain vodka has no carbs. These are USDA's figures for [80 proof vodka]({USDA.format(174818)}):

| Amount | Net carbs | Calories |
|---|---|---|
| 1 fl oz, 28 g | 0 g | 64 |
| 1.5 fl oz shot, 42 g | 0 g | 97 |

All of the calories come from alcohol. It does not matter whether the vodka is made from wheat, corn or potatoes, because distilling leaves the starch and sugar behind.

### What can you mix it with?

Club soda, diet soda and zero-sugar tonic add little or no carbs. Six fl oz of [regular tonic]({USDA.format(171869)}) adds 16 g, and the same amount of [cranberry juice cocktail]({USDA.format(171903)}) adds 26 g.

Flavored vodkas differ. Some have only flavoring, and others have added sugar, so check the bottle or the producer's site.

### How much fits?

Carbs are not the limit here, alcohol is. The CDC says to stop at [one drink in a day for women and two for men]({CDC}), and that even moderate drinking may raise your risk of death and chronic disease, compared with not drinking. One drink is a 1.5 fl oz shot at 80 proof. Alcohol also slows fat burning for some hours, and drinking without food can cause low blood sugar. See {HOW_MUCH}.

*Correction, January 1, 2027: this page used to say that vodka will not kick you out of ketosis. We found no study that tested this in people on a keto diet. We also replaced the figures with USDA's and added mixers.*
"""  # noqa: E501


def utc(*args):
    return datetime(*args, tzinfo=timezone.utc)


CORRECTIONS = {
    "vodka": {
        "expect": {"updated_at": utc(2026, 12, 27, 0, 9, 24, 198745), "rating": 3},
        "rating": 4,
        "short_description": (
            "Plain vodka fits keto. It has 0 g of carbs in a 1.5 fl oz shot. "
            "Regular tonic, juice and some flavored vodkas add sugar."
        ),
        "full_description": VODKA,
    },
}

# Most of these short answers did not match the figures on their own page. Gin, whiskey and rum made claims about blood sugar
# or ketosis that the evidence does not support.
SHORT_ANSWERS = {
    "gin": "Plain gin fits keto. It has 0 g of carbs in a 1.5 fl oz shot. Regular tonic and other sweet mixers add sugar.",
    "whiskey": (
        "Plain whiskey fits keto. It has almost no carbs in a shot. "
        "Sweet mixers add sugar, and drinking without food can cause low blood sugar."
    ),
    "rum": "Plain rum fits keto. It has 0 g of carbs in a 1.5 fl oz shot. Cola, juice and other sweet mixers add sugar.",
    "superior-rum-by-bacardi": (
        "Bacardi Superior fits keto. Plain white rum has 0 g of carbs in a shot. Cola, juice and other sweet mixers add sugar."
    ),
    "vodka-soda-by-high-noon": (
        "One High Noon can fit keto, but it is not carb-free. Our record lists 4.6 g of carbs per 12 fl oz can. "
        "Check the can, because recipes change."
    ),
    "budweiser-light-beer-by-anheuser-busch": (
        "Bud Light is hard to fit into keto. A 12 fl oz bottle has 6.6 g of carbs, about a third of a 20 g daily limit."
    ),
    "ultra-light-beer-by-michelob": (
        "One Michelob Ultra can fit keto. A 12 fl oz bottle has about 3 g of carbs, less than most light beers."
    ),
    "light-beer": (
        "One light beer can fit keto, but it uses a lot of your carbs. "
        "A 12 fl oz can has about 5.8 g, over a quarter of a 20 g daily limit."
    ),
    "petite-sirah-wine": (
        "Petite Sirah can fit keto in small amounts. A 5 fl oz glass has about 3.9 g of carbs, about a fifth of a 20 g daily limit."
    ),
    "rose-wine": (
        "Rosé can fit keto in small amounts. A 5 fl oz glass has about 6 g of carbs, close to a third of a 20 g daily limit."
    ),
}  # fmt: skip

CLAIMS_ONLY = {"gin", "whiskey", "rum", "red-table-wine", "white-table-wine"}
NOTE = "\n\n*Correction, January 1, 2027: {} See also {}.*\n"
FIGURES_CHANGED = "the short answer at the top of this page did not match the figures here. Now it does."
CLAIMS_CHANGED = "we corrected what this page says about ketosis, blood sugar or serving size."

UNTESTED = (
    "Alcohol slows fat burning for some hours. Its effect on ketosis in people on a keto diet has not been well tested."
)
ONE_DRINK = f"One drink is 1.5 fl oz (45 ml) at 80 proof. The CDC says to stop at [one drink in a day for women and two for men]({CDC})."
HEALTH = (
    "Do not drink alcohol for your health. The CDC says that "
    f"[even moderate drinking may raise your risk]({CDC}) of death and chronic disease, compared with not drinking."
)

# Sentences to replace on each page: [(old text, new text), ...].
SENTENCES = {
    "gin": [
        ("making it an excellent choice for maintaining ketosis.", "so it does not use up your carb limit."),
        (
            "The main benefit for keto dieters is the ability to socialize and consume alcohol without breaking ketosis.",
            UNTESTED,
        ),
        (
            "A suggested serving is 1-2 jiggers (42-84g) mixed with keto-friendly mixers like soda water or on the rocks.",
            f"{ONE_DRINK} Soda water and zero-sugar tonic add little or no carbs.",
        ),
    ],
    "whiskey": [
        (
            "It won't significantly impact blood sugar levels or ketosis when consumed in moderation.",
            f"It adds almost no carbs, but alcohol can [lower blood sugar]({DIABETES}). {UNTESTED}",
        ),
        (
            "A suggested serving is 1-2 fl oz, ideally as an occasional treat rather than a regular part of the diet.",
            ONE_DRINK,
        ),
    ],
    "rum": [
        (
            "However, it's crucial to remember that alcohol consumption can temporarily halt ketosis as the body prioritizes "
            "metabolizing alcohol over fat.",
            UNTESTED,
        ),
        ("A suggested serving size is 1-2 fl oz, consumed occasionally and in moderation.", ONE_DRINK),
    ],
    "red-table-wine": [
        (
            "However, it's important to note that alcohol consumption can temporarily halt ketosis as the body prioritizes "
            "metabolizing alcohol over fat.",
            UNTESTED,
        ),
    ],
    "white-table-wine": [
        ("Drawbacks: Alcohol can hinder ketosis and fat burning.", f"Drawbacks: {UNTESTED}"),
        (
            "limit intake to 1-2 oz (30-60ml) occasionally, and factor it into your daily carb limit.",
            "measure a 5 fl oz glass and count its 3.8 g of carbs.",
        ),
    ],
    "rose-wine": [
        (
            "73 calories, primarily from carbohydrates (4.24g) with minimal protein (0.25g) and no fat.",
            "73 calories, mostly from alcohol, with 4.24g of carbohydrates, 0.25g of protein and no fat.",
        ),
        ("Alcohol can temporarily halt ketosis as the body prioritizes metabolizing alcohol over fat.", UNTESTED),
        (
            "It's best consumed with a low-carb meal to mitigate blood sugar spikes.",
            f"Do not drink it on an empty stomach, because alcohol can cause [low blood sugar]({DIABETES}).",
        ),
    ],
    "petite-sirah-wine": [("Alcohol can also hinder ketosis and fat burning temporarily.", UNTESTED)],
    "superior-rum-by-bacardi": [
        (
            "It won't directly impact blood sugar levels or kick you out of ketosis.",
            f"It adds no carbs, but alcohol can [lower blood sugar]({DIABETES}).",
        ),
        (
            "However, alcohol consumption can temporarily pause ketone production as the body prioritizes metabolizing alcohol.",
            UNTESTED,
        ),
        (
            "A suggested serving size would be 1-2 oz (30-60 ml) occasionally, as part of a well-planned keto meal.",
            ONE_DRINK,
        ),
    ],
    "vodka-soda-by-high-noon": [
        (
            "The absence of sugar and artificial sweeteners is also advantageous.",
            "Our record does not show how much of the carbs is sugar, so check the can.",
        ),
        (
            "However, it's important to note that alcohol consumption can temporarily halt ketone production as the body "
            "prioritizes metabolizing alcohol.",
            UNTESTED,
        ),
        ("While not nutritionally dense, the carbonated water content may aid hydration.", HEALTH),
        ("However, as with all alcoholic beverages, moderation is key for overall health and maintaining ketosis.", ""),
        ("(Word count: 249)", ""),
    ],
    "budweiser-light-beer-by-anheuser-busch": [
        ("Alcohol can temporarily halt ketosis as the body prioritizes metabolizing alcohol over fat.", UNTESTED),
    ],
}  # fmt: skip


# The live pages when these edits were written. A page that changed later is left alone.
UPDATED_AT = {
    "gin": utc(2026, 12, 27, 0, 9, 24, 150297),
    "whiskey": utc(2026, 12, 27, 0, 9, 24, 301560),
    "rum": utc(2026, 12, 27, 0, 9, 24, 324009),
    "red-table-wine": utc(2026, 12, 27, 0, 20, 19, 410738),
    "white-table-wine": utc(2026, 12, 28, 0, 10, 43, 92537),
    "rose-wine": utc(2026, 12, 27, 0, 9, 24, 83098),
    "petite-sirah-wine": utc(2026, 12, 27, 0, 9, 24, 196244),
    "light-beer": utc(2026, 12, 27, 0, 9, 24, 92587),
    "superior-rum-by-bacardi": utc(2026, 12, 27, 0, 9, 24, 294172),
    "vodka-soda-by-high-noon": utc(2024, 9, 26, 8, 30, 7, 49352),
    "budweiser-light-beer-by-anheuser-busch": utc(2024, 9, 26, 8, 43, 23, 783558),
    "ultra-light-beer-by-michelob": utc(2026, 12, 27, 0, 9, 24, 96833),
}


def text_edits(product):
    """Return the new fields for a page that keeps most of its text, or None if an old sentence is gone."""
    body = product.full_description
    new = {}
    for old, replacement in SENTENCES.get(product.slug, []):
        if old not in body:
            return None
        body = body.replace(old, replacement)
    if product.slug in SHORT_ANSWERS:
        new["short_description"] = SHORT_ANSWERS[product.slug]
    changed = CLAIMS_CHANGED if product.slug in CLAIMS_ONLY else FIGURES_CHANGED
    return {**new, "full_description": body.rstrip() + NOTE.format(changed, HOW_MUCH)}


def correct_text(product_model):
    for product in product_model.objects.filter(slug__in=UPDATED_AT):
        if BACKUP_KEY in (product.data or {}):
            continue
        new = text_edits(product)
        if new is None:
            print(f"\n  Skipped {product.slug}: the sentence is not on the page.")
            continue
        expect = {"updated_at": UPDATED_AT[product.slug], "full_description": product.full_description}
        apply_corrections(product_model, {product.slug: {"expect": expect, **new}}, BACKUP_KEY)


def restore_text(product_model):
    for product in product_model.objects.filter(slug__in=UPDATED_AT):
        backup = (product.data or {}).get(BACKUP_KEY)
        if backup:
            before = product_model(slug=product.slug, **backup)
            restore_corrections(product_model, {product.slug: text_edits(before)}, BACKUP_KEY)


def publish(apps, schema_editor):
    posts = apps.get_model("core", "BlogPost").objects
    if posts.filter(slug=SLUG).exists():
        print(f"\n  Skipped {SLUG}: a post already uses this slug.")
    else:
        posts.create(slug=SLUG, **POST)
    product_model = apps.get_model("core", "Product")
    apply_corrections(product_model, CORRECTIONS, BACKUP_KEY)
    correct_text(product_model)


def unpublish(apps, schema_editor):
    product_model = apps.get_model("core", "Product")
    restore_corrections(product_model, CORRECTIONS, BACKUP_KEY)
    restore_text(product_model)
    # Filtering on the full text keeps a post that was edited after it was published.
    apps.get_model("core", "BlogPost").objects.filter(slug=SLUG, **POST).delete()


class Migration(migrations.Migration):
    dependencies = [("core", "0022_peanut_butter_potatoes_crown_royal_and_caffeine")]

    operations = [migrations.RunPython(publish, unpublish)]
