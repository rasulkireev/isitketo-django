"""Publish "Do Sugar Alcohols Count as Carbs on Keto?" and correct eleven sweetener, candy and gum pages.

Sources, all read on 2026-12-25:
- Calories per gram: 21 CFR 101.9(c)(1)(i)(F). When labels must list sugar alcohols: 21 CFR 101.9(c)(6)(iv).
- Glycemic index: Livesey 2003 (PMID 19087388), glucose = 100.
- EU labels: Regulation 1169/2011, Annex I. Carbohydrate is what people metabolise, includes polyols, and is listed apart
  from fibre.
- "Subtract half": UCSF Diabetes Teaching Center, archived copy of January 2025 (the old address now redirects). Its list of sugar alcohols does not include erythritol.
- Erythritol in urine: Hiele 1993 (PMID 8457525), 6 people. Absorption of maltitol, sorbitol and isomalt: Langkilde 1994
  (PMID 7859694), 9 people. Energy value of maltitol: Beaugerie 1990 (PMID 2379777), 6 people.
- Allulose: FDA guidance of October 2020 (Federal Register 2020-22901) and Iida 2010 (PMID 19765780).
- Heart studies: PMID 36849732 (erythritol) and 38842092 (xylitol). Polyglycitol syrup: EFSA 2009 (PMID 40123699).
- Labels: USDA FoodData Central branded foods, release of 2026-10-29. The IDs are in LABELS below.
- The count of 1,134 labels uses the newest label for each US barcode in that release, with at least 5 g of sugar alcohols
  per serving, no erythritol or allulose in the ingredients, and sugar alcohols no higher than carbs minus fiber plus 1 g.
  "5 g or less" allows 0.05 g for rounding.
"""

from datetime import datetime, timezone

from django.db import migrations

from core.content_corrections import apply_corrections, restore_corrections

BACKUP_KEY = "before_0011_correction"
SLUG = "do-sugar-alcohols-count-as-carbs-on-keto"
POST_LINK = f"/blog/{SLUG}"
USDA = "https://fdc.nal.usda.gov/food-details/{}/nutrients"
CFR = "https://www.ecfr.gov/current/title-21/section-101.9"
LIVESEY = "https://pubmed.ncbi.nlm.nih.gov/19087388/"
LANGKILDE = "https://pubmed.ncbi.nlm.nih.gov/7859694/"
EU_LABELS = "https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:02011R1169-20180101"
BEAUGERIE = "https://pubmed.ncbi.nlm.nih.gov/2379777/"
UCSF = (
    "https://web.archive.org/web/20250115044354/https://dtc.ucsf.edu/living-with-diabetes/diet-and-nutrition/understanding-carbohydrates/"
    "counting-carbohydrates/learning-to-read-labels/counting-sugar-alcohols/"
)

# Name, calories per gram, glycemic index, how much to subtract.
SUGAR_ALCOHOLS = [
    ("[Erythritol](/erythritol)", "0", 0, "All"),
    ("Mannitol", "1.6", 0, "Half"),
    ("Lactitol", "2.0", 6, "Half"),
    ("[Isomalt](/isomalt)", "2.0", 9, "Half"),
    ("Sorbitol", "2.6", 9, "Half"),
    ("[Xylitol](/xylitol)", "2.4", 13, "Half"),
    ("[Maltitol](/maltitol)", "2.1", 35, "Half"),
    ("[Polyglycitol syrup](/polyglycitol-syrup)", "3.0", 39, "Half"),
]

# Name, page, serving, sugar alcohol, total carbs, fiber, sugar alcohol grams, USDA ID.
LABELS = [
    ("Jolly Rancher Zero Sugar", "jolly-ranchers-sugar-free", "4 pieces", "isomalt, polyglycitol syrup", 15, 0, 15, 2599341),
    ("Life Savers Sugarfree Wint O Green", "life-savers-wint-o-green-sugar-free", "1 mint", "sorbitol", 3, 0, 3, 2675538),
    ("Russell Stover Sugar Free Pecan Delight", "russell-stover-sugar-free-chocolate-candy", "2 pieces", "maltitol", 19, 1, 15, 2676245),
    ("Atkins Caramel Nut Chew", None, "1 bar", "maltitol", 16, 5, 9, 2666217),
    ("Quest Chocolate Chip Cookie Dough", "quest-protein-bars", "1 bar", "erythritol", 21, 12, 5, 2669765),
    ("Halo Top Vanilla Bean", None, "2/3 cup", "erythritol", 21, 6, 8, 2670218),
]  # fmt: skip


def subtract_all(carbs, fiber, sugar_alcohol):
    return carbs - fiber - sugar_alcohol


def our_count(name, carbs, fiber, sugar_alcohol):
    return carbs - fiber - (sugar_alcohol if name == "erythritol" else sugar_alcohol / 2)


ALCOHOL_ROWS = "\n".join(f"| {name} | {calories} | {gi} | {part} |" for name, calories, gi, part in SUGAR_ALCOHOLS)


def label_row(name, page, serving, sugar_alcohol, carbs, fiber, grams, fdc_id):
    linked = f"[{name}](/{page})" if page else name
    fiber_text = f"{fiber} g fiber, " if fiber else ""
    figures = f"[{carbs} g carbs, {fiber_text}{grams} g sugar alcohols]({USDA.format(fdc_id)}) ({sugar_alcohol})"
    counted = our_count(sugar_alcohol, carbs, fiber, grams)
    return f"| {linked}, {serving} | {figures} | {subtract_all(carbs, fiber, grams)} g | **{counted:g} g** |"


LABEL_ROWS = "\n".join(label_row(*label) for label in LABELS)

CONTENT = f"""Yes, most sugar alcohols count in part. Erythritol is the exception: subtract all of it. For maltitol, sorbitol, isomalt, xylitol and the others, subtract half of the grams on the label. A candy with 15 g of carbs, all from maltitol, counts as 7.5 g, not 0 g.

## How to count them

1. Start with total carbs on the label.
2. Subtract the fiber.
3. Find the sugar alcohol in the ingredient list. Most names end in "-itol". Isomalt and hydrogenated starch hydrolysate are the exceptions.
4. If erythritol is the only one, subtract all of the sugar alcohol grams. If there is any other, or a mix, subtract half.

These steps are for US labels. In the EU and UK, the carbohydrate figure [already leaves out fiber]({EU_LABELS}), so skip step 2. It still includes sugar alcohols, which are listed as "polyols".

"Subtract half" is what the [UCSF Diabetes Teaching Center]({UCSF}) told people who count carbs (archived page, January 2025). That page did not mention erythritol. We treat erythritol differently because in a [small study](https://pubmed.ncbi.nlm.nih.gov/8457525/), six people passed nearly all of it in their urine without using it for energy.

## Which sugar alcohols count the most?

| Name | Cal. per g | Glycemic index | Subtract |
|---|---|---|---|
{ALCOHOL_ROWS}
| Table sugar | 4 | 65 | None |

Calories (Cal.) are the values in [US labeling rules]({CFR}). The rules give 3.0 for all hydrogenated starch hydrolysates, the group that includes polyglycitol syrup. The glycemic index shows how much a food raises blood sugar, with glucose at 100. Those figures come from a [2003 review]({LIVESEY}).

Half is a simple rule, not a measurement. Isomalt and sorbitol raise blood sugar very little, so half may be stricter than you need if blood sugar is your main concern. But the body can absorb more than half. In a [study of nine people]({LANGKILDE}) with an ileostomy (the small intestine empties into a bag), about 75% of maltitol, 73% of sorbitol and 60% of isomalt was absorbed. In [another study of six people]({BEAUGERIE}), about 90% of maltitol was digested. For maltitol, half may be too low.

## What this does to real labels

"Subtract all" is the net carb figure you get if you take off every gram of sugar alcohol.

| Product and serving | Label | Subtract all | Our count |
|---|---|---|---|
{LABEL_ROWS}

The Jolly Rancher candies look like 0 g of net carbs. But four pieces have 35 calories and no fat or protein, so those calories come from the sugar alcohols. Some of that energy is released by gut bacteria and never becomes blood sugar, so calories do not give you an exact carb count. They do show that the candy is not "free".

## How often does it matter?

Often. We checked 1,134 US labels with at least 5 g of sugar alcohols per serving and no erythritol or allulose:

- The middle (median) label had 6 g of net carbs if you subtract all of the sugar alcohols, and 12 g if you subtract half.
- 513 labels had 5 g or less with "subtract all". Only 87 of them, about 1 in 6, still did with "subtract half".
- 79% listed maltitol, one of the two that raise blood sugar the most.

The labels come from the [USDA branded food file](https://fdc.nal.usda.gov/download-datasets) released on October 29, 2026. We used the newest label for each barcode and left out a few whose figures did not add up. The labels date from 2019 to 2023, because newer records in the file do not give sugar alcohol grams. Recipes change, so check the package you have. Some products appear under more than one barcode.

## What about allulose?

Subtract all of it. Allulose is a sugar, not a sugar alcohol, but the body barely uses it. In a [study run by a company that makes it](https://pubmed.ncbi.nlm.nih.gov/19765780/), about 70% left the body in urine.

US labels include allulose in total carbs, but companies may [leave it out of total and added sugars](https://www.federalregister.gov/documents/2020/10/19/2020-22901/the-declaration-of-allulose-and-calories-from-allulose-on-nutrition-and-supplement-facts-labels). The label may not say how many grams there are. If it does not, you cannot work out the exact count.

## What if the label does not list sugar alcohols?

US companies [must list the grams]({CFR}) only when the package makes a claim about sugars or sugar alcohols, such as "sugar free". If you see one in the ingredients but no grams, count all of the carbs. On a US label, subtract the fiber first.

The exception is a sweetener made of erythritol with only a little stevia or monk fruit extract, such as a [Truvia](/truvia) packet. Nearly all of its carbs are erythritol, so you can subtract them.

## Can sugar alcohols stop ketosis?

We did not find a study that tested this in people eating sugar alcohols on a keto diet. A PubMed search on December 25, 2026 for erythritol or maltitol together with ketosis, ketogenic or ketone bodies returned nothing. Searches for other sugar alcohols do return papers, including some on xylitol given into a vein, which is not the same as eating it. So we can give you a way to count, but not a safe limit.

Keto diets often limit carbs to [20 to 50 g a day](https://pubmed.ncbi.nlm.nih.gov/29763005/). At 10.5 g, two Russell Stover pieces use about half of a 20 g limit.

## Before you eat a lot of them

- **Medical keto diets:** if you or your child follows a ketogenic diet for epilepsy or another condition, do not use this rule. Ask your diet team how to count sugar alcohols, including those in medicines.
- **Stomach:** sugar alcohols can cause [gas, bloating and diarrhea](https://www.accessdata.fda.gov/scripts/interactivenutritionfactslabel/assets/InteractiveNFL_SugarAlcohols_October2021.pdf).
- **Heart:** in studies of people being checked for heart disease, those with higher blood levels of [erythritol](https://pubmed.ncbi.nlm.nih.gov/36849732/) or [xylitol](https://pubmed.ncbi.nlm.nih.gov/38842092/) had a higher combined risk of heart attack, stroke or death. Small tests and lab work also suggested effects on blood clotting. This does not prove that eating them causes heart attacks or strokes. If you have heart disease or a history of clots or stroke, ask your doctor before you use them often.
- **Diabetes:** the American Diabetes Association [does not recommend using "net carbs"](https://diabetes.org/food-nutrition/reading-food-labels/making-sense-food-labels) and says to check total carbs first. If you take medicine for diabetes, ask your care team how to count, and do not change an insulin dose based on our figures.

*We checked the figures on December 25, 2026.*
"""  # noqa: E501

POST = {
    "title": "Do Sugar Alcohols Count as Carbs on Keto?",
    "description": (
        "Most count in part. Subtract all of the erythritol, but only half of maltitol, sorbitol, isomalt or xylitol. "
        "See the count for real labels."
    ),
    "tags": "sugar alcohols, net carbs, maltitol, erythritol, sugar free candy",
    "content": CONTENT,
}

HOW_TO_COUNT = f"[how to count sugar alcohols on keto]({POST_LINK})"

XYLITOL = f"""Xylitol is a sugar alcohol. It has [2.4 calories per gram]({CFR}), against 4 for [sugar](/sugar), and it raises blood sugar much less: its [glycemic index is 13]({LIVESEY}), against 65 for table sugar.

### How do you count xylitol?

Subtract half of it. If a food has 8 g of total carbs and 4 g of them are xylitol, count 6 g. See {HOW_TO_COUNT}.

A piece of gum has about 1 to 2 g of sugar alcohols, so it makes little difference. In baking it adds up: 100 g of xylitol counts as 50 g of carbs for the whole recipe.

### Using xylitol

It is about as sweet as sugar, so you can swap it 1:1 in recipes. It absorbs moisture faster than sugar does, and yeast cannot feed on it.

Xylitol can [help protect teeth](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC5320817/), which is one reason it is common in sugar-free [gum](/gum). Some people get [gas or an upset stomach](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC5093271/) from sugar alcohols. [Stevia](/stevia) is an alternative that is not a sugar alcohol.

In a [2024 study](https://pubmed.ncbi.nlm.nih.gov/38842092/) of people being checked for heart disease, those with higher blood levels of xylitol had a higher combined risk of heart attack, stroke or death. In a small test, a xylitol drink also made platelets, which help blood clot, more reactive. This does not prove that eating xylitol causes heart attacks or strokes.

*Correction, December 25, 2026: this page used to say that xylitol is calorie-free, does not affect blood sugar and does not count as carbs.*
"""  # noqa: E501

MALTITOL = f"""Maltitol is a sugar alcohol used in many sugar-free chocolates and bars, such as [Russell Stover Sugar Free](/russell-stover-sugar-free-chocolate-candy).

| Sweetener | Glycemic index | Calories per gram |
|---|---|---|
| Maltitol | 35 | 2.1 |
| Table sugar | 65 | 4 |
| [Erythritol](/erythritol) | 0 | 0 |

The glycemic index figures come from a [2003 review]({LIVESEY}). The calories are the values in [US labeling rules]({CFR}).

### How do you count maltitol?

Subtract half of it, not all of it. If a bar has 20 g of carbs after fiber and 14 g of them are maltitol, count 13 g, not 6 g. Even half may be generous: in a [study of nine people]({LANGKILDE}) with an ileostomy (the small intestine empties into a bag), about 75% of the maltitol was absorbed. See {HOW_TO_COUNT}.

### Alternatives

[Erythritol](/erythritol), [stevia](/stevia) and [monk fruit](/monk-fruit) sweeteners raise blood sugar little or not at all. Check the ingredient list, because many products mix sweeteners.

*Correction, December 25, 2026: this page used to say that maltitol is not much better than sugar. It raises blood sugar about half as much. We also added how to count it.*
"""  # noqa: E501

POLYGLYCITOL = f"""Polyglycitol syrup is a type of hydrogenated starch hydrolysate (HSH). It is [made of maltitol, sorbitol and larger sugar alcohols](https://pubmed.ncbi.nlm.nih.gov/40123699/). You will find it in sugar-free hard candy, such as [Jolly Rancher Zero Sugar](/jolly-ranchers-sugar-free).

Its [glycemic index is 39]({LIVESEY}), the highest of the eight sugar alcohols in that review. Table sugar is 65. US labels count [3 calories per gram]({CFR}) for this group of syrups, against 4 for sugar.

### How do you count polyglycitol syrup?

Subtract half of the sugar alcohol grams on the label, not all of them. If a candy has 15 g of carbs and all of them are sugar alcohols, count 7.5 g. See {HOW_TO_COUNT}.

### Can it upset your stomach?

Yes. The European Food Safety Authority [reviewed it in 2009](https://pubmed.ncbi.nlm.nih.gov/40123699/) and named gastric disturbance as the main reported side effect. It said that the expected intake from foods was close to the amounts that caused problems when people had them in one go, and higher than that for children.

### Alternatives

[Erythritol](/erythritol), [stevia](/stevia) and [monk fruit](/monk-fruit) raise blood sugar little or not at all.

*Correction, December 25, 2026: this page used to say that 1 g can cause stomach problems, but the source it linked was about isomalt. We also replaced our summary of the 2009 review with what its abstract says.*
"""  # noqa: E501

JOLLY_RANCHERS = f"""These figures come from the [US label of Jolly Rancher Zero Sugar hard candy]({USDA.format(2599341)}):

| Amount | Total carbs | Sugar alcohols | Our count |
|---|---|---|---|
| 4 pieces, 16 g | 15 g | 15 g | 7.5 g |
| 1 piece, 4 g | 3.8 g | 3.8 g | 1.9 g |

The main ingredients are [isomalt](/isomalt) and [polyglycitol syrup](/polyglycitol-syrup), two sugar alcohols. If you subtract all of them, the candy looks like 0 g of net carbs. But the body uses part of them: four pieces have 35 calories and no fat or protein. We subtract half. See {HOW_TO_COUNT}.

Too many sugar alcohols can upset your stomach.

### Alternatives

If chocolate is an option, [Lily's](/lilys-chocolate) is sweetened with [erythritol](/erythritol), the one sugar alcohol you can subtract in full.

*Correction, December 25, 2026: this page used to say that the candy has zero net carbs but is not keto because of its sweeteners. One or two pieces can fit if you count them. The label is from 2023, so check your bag.*
"""  # noqa: E501

LIFE_SAVERS = f"""These figures come from the [US label of Wint O Green Sugarfree mints]({USDA.format(2675538)}):

| Amount | Total carbs | Sugar alcohols | Our count |
|---|---|---|---|
| 1 mint, 3.5 g | 3 g | 3 g | 1.5 g |
| 4 mints, 14 g | 12 g | 12 g | 6 g |

The sweeteners are sorbitol, a sugar alcohol, and [aspartame](/aspartame), which is not one. Sorbitol raises blood sugar very little: its [glycemic index is 9]({LIVESEY}), against 65 for table sugar. The body still uses part of it, and each mint has 10 calories. We subtract half. See {HOW_TO_COUNT}.

Sorbitol can have a laxative effect if you eat a lot of it. People with phenylketonuria (PKU) need to avoid or limit aspartame.

*Correction, December 25, 2026: this page used to say that the mints contain maltitol, that sorbitol spikes blood sugar and that aspartame is a sugar alcohol. The 2023 label lists sorbitol and aspartame. Recipes change, so check your bag.*
"""  # noqa: E501

RUSSELL_STOVER = f"""These figures come from US labels. Both candies also have 1 g of fiber, which we subtract.

| Two pieces | Carbs | Sugar alcohols | Our count |
|---|---|---|---|
| [Assorted]({USDA.format(2676255)}) | 18 g | 15 g | 9.5 g |
| [Pecan Delight]({USDA.format(2676245)}) | 19 g | 15 g | 10.5 g |

If you subtract all of the sugar alcohols, two pieces look like 2 to 3 g of net carbs. But the main sweetener is [maltitol](/maltitol), and the body uses part of it. It raises blood sugar [about half as much as table sugar]({LIVESEY}), so we subtract half. See {HOW_TO_COUNT}.

Keto diets often limit carbs to [20 to 50 g a day](https://pubmed.ncbi.nlm.nih.gov/29763005/). Two pieces use about half of a 20 g limit.

### Alternatives

[Lily's chocolate](/lilys-chocolate) is sweetened with [erythritol](/erythritol) and [stevia](/stevia). Neither raises blood sugar much, if at all.

*Correction, December 25, 2026: this page used to say that maltitol is not much better than sugar, and it called stevia a sugar alcohol. We also updated the figures. The labels are from 2023, so check your box.*
"""  # noqa: E501

TRUVIA = f"""Truvia sweetener packets blend [erythritol](/erythritol) and [stevia](/stevia).

Packets come in different sizes. One [3 g packet]({USDA.format(2617324)}) has 3 g of carbs and 0 calories, and a [2 g packet]({USDA.format(2664306)}) has 2 g of carbs. The carbs come from erythritol, so you can subtract them. Your body absorbs erythritol but does not use it for energy: in a [small study](https://pubmed.ncbi.nlm.nih.gov/8457525/), nearly all of it left in urine. Other sugar alcohols are different. See {HOW_TO_COUNT}.

In a [2023 study](https://pubmed.ncbi.nlm.nih.gov/36849732/) of people being checked for heart disease, those with higher blood levels of erythritol had a higher combined risk of heart attack, stroke or death. This does not prove that eating erythritol was the cause.

### Check which Truvia you have

Some Truvia products are blends with real sugar. For example, the [brown sugar blend]({USDA.format(1634616)}) has 2 g of carbs and 5 calories per half teaspoon, and its second ingredient is sugar.

*Correction, December 25, 2026: this page used to say that the body cannot absorb erythritol. It does absorb it, but it does not use it for energy.*
"""  # noqa: E501

ISOMALT = f"""Isomalt is a sugar alcohol used in sugar-free hard candy, such as [Werther's Original Sugar Free](/werthers-original-sugar-free-hard-candies). It has [2 calories per gram]({CFR}), against 4 for [sugar](/sugar). Its [glycemic index is 9]({LIVESEY}), against 65 for table sugar, so it raises blood sugar very little.

### How do you count isomalt?

Subtract half of it. The body does absorb some: in a [study of nine people]({LANGKILDE}) with an ileostomy (the small intestine empties into a bag), about 60% of the isomalt was absorbed. If a candy has 14 g of carbs and all of them are isomalt, count 7 g. See {HOW_TO_COUNT}.

### Can it upset your stomach?

Yes. Large amounts have been [linked to gas and diarrhea](http://www.inchem.org/documents/jecfa/jecmono/v20je14.htm). Start with a small portion to see how you react.

### Alternatives

[Erythritol](/erythritol), [stevia](/stevia) and [monk fruit](/monk-fruit) raise blood sugar little or not at all.

*Correction, December 25, 2026: this page used to say that isomalt does not interfere with ketosis, and that people cannot digest sugar alcohols. We found no study that tested the first claim, and the body does absorb part of most sugar alcohols.*
"""  # noqa: E501

WERTHERS = f"""These figures come from the [US label of assorted Werther's Original Sugar Free candies]({USDA.format(2594239)}):

| 16 g serving | Amount |
|---|---|
| Total carbs | 15 g |
| Sugar alcohols | 14 g |
| Calories | 40 |
| If you subtract all sugar alcohols | 1 g |
| Our count, subtracting half | 8 g |

### Why not 1 g?

The sweetener is [isomalt](/isomalt), a sugar alcohol. It raises blood sugar very little: its [glycemic index is 9]({LIVESEY}), against 65 for table sugar. But the body still uses part of it. In a [study of nine people]({LANGKILDE}) with an ileostomy (the small intestine empties into a bag), about 60% of the isomalt was absorbed. So subtracting half is an estimate. See {HOW_TO_COUNT}.

One or two candies fit most keto days. A whole serving is harder to fit into a 20 g limit.

### Can they upset your stomach?

Yes, if you eat a lot. Large amounts of isomalt have been [linked to gas and diarrhea](http://www.inchem.org/documents/jecfa/jecmono/v20je14.htm).

*Correction, December 25, 2026: this page used to give 1 g of net carbs per serving and a glycemic index of 2. The label is from 2023, so check your bag.*
"""  # noqa: E501


def utc(*args):
    return datetime(*args, tzinfo=timezone.utc)


CORRECTIONS = {
    "xylitol": {
        "expect": {
            "updated_at": utc(2024, 9, 26, 7, 8, 16, 710),
            "rating": 5,
            "short_description": "Xylitol is keto-friendly and doesn't count towards daily carb limits.",
        },
        "rating": 4,
        "short_description": (
            "Xylitol fits keto in small amounts. It has fewer calories than sugar and raises blood sugar much less, "
            "but count half of it as carbs."
        ),
        "full_description": XYLITOL,
    },
    "maltitol": {
        "expect": {
            "updated_at": utc(2024, 9, 26, 7, 8, 32, 898976),
            "rating": 2,
            "short_description": "Maltitol is not keto, as it will spike your blood sugar.",
        },
        "short_description": (
            "Maltitol is a poor fit for keto. It raises blood sugar about half as much as table sugar, "
            "so count at least half of it as carbs."
        ),
        "full_description": MALTITOL,
    },
    "polyglycitol-syrup": {
        "expect": {
            "updated_at": utc(2024, 9, 26, 7, 7, 28, 706319),
            "rating": 1,
            "short_description": (
                "Polyglycitol syrup is just a blend of other non-keto sweeteners, so it is also not keto friendly."
            ),
        },
        "rating": 2,
        "short_description": (
            "Polyglycitol syrup is a poor fit for keto. It raises blood sugar more than most sugar alcohols, "
            "so count at least half of it as carbs."
        ),
        "full_description": POLYGLYCITOL,
    },
    "jolly-ranchers-sugar-free": {
        "expect": {
            "updated_at": utc(2024, 9, 26, 7, 7, 34, 3206),
            "rating": 1,
            "short_description": "Jolly Ranchers Sugar-Free are not keto due to their non-keto sweeteners.",
        },
        "rating": 3,
        "short_description": (
            "One or two sugar-free Jolly Ranchers can fit keto. Count about 2 g of carbs per piece, not 0 g, "
            "because the body uses part of the sweeteners."
        ),
        "full_description": JOLLY_RANCHERS,
    },
    "life-savers-wint-o-green-sugar-free": {
        "expect": {
            "updated_at": utc(2024, 9, 26, 7, 7, 4, 204743),
            "rating": 2,
            "short_description": "Life Savers Wint O Green mints are not keto-friendly, due to their sugar alcohols.",
        },
        "rating": 3,
        "short_description": (
            "A few sugar-free Wint O Green mints can fit keto. Count about 1.5 g of carbs per mint, "
            "because the body uses part of the sorbitol."
        ),
        "full_description": LIFE_SAVERS,
    },
    "russell-stover-sugar-free-chocolate-candy": {
        "expect": {
            "updated_at": utc(2024, 9, 26, 7, 7, 37, 48079),
            "rating": 1,
            "short_description": "These candies are not keto-friendly as they will spike blood sugar.",
        },
        "rating": 2,
        "short_description": (
            "Two pieces count as about 10 g of carbs, half of a 20 g keto limit. "
            "The label suggests 2 to 3 g, but the body uses part of the maltitol."
        ),
        "full_description": RUSSELL_STOVER,
    },
    "truvia": {
        "expect": {
            "updated_at": utc(2024, 9, 26, 7, 7, 14, 464963),
            "rating": 5,
            "short_description": "Truvia is keto because it combines two other keto-friendly sweeteners.",
        },
        "short_description": (
            "Truvia packets are keto-friendly. They are sweetened with erythritol and stevia, "
            "and you can subtract the 2 to 3 g of carbs, which come from erythritol."
        ),
        "full_description": TRUVIA,
    },
    "isomalt": {
        "expect": {
            "updated_at": utc(2024, 9, 26, 7, 7, 44, 834448),
            "rating": 3,
            "short_description": (
                "Isomalt's low glycemic index means it won't spike your blood sugar or interfere with your ketosis, "
                "making it keto-compatible. Watch out for its uncomfortable side effects around digestion."
            ),
        },
        "short_description": (
            "Isomalt can fit keto in small amounts. It raises blood sugar very little, but the body absorbs part of it, "
            "so count half of it as carbs."
        ),
        "full_description": ISOMALT,
    },
    "werthers-original-sugar-free-hard-candies": {
        "expect": {
            "updated_at": utc(2024, 9, 26, 7, 7, 50, 233824),
            "rating": 3,
            "short_description": "Werther's Original Sugar Free Hard Candies fit the keto diet in moderation.",
        },
        "short_description": (
            "One or two sugar-free Werther's can fit keto. A 16 g serving counts as about 8 g of carbs, not 1 g, "
            "because the body uses part of the isomalt."
        ),
        "full_description": WERTHERS,
    },
}


# These pages keep their other text, so only one claim is replaced: (old text, new text).
SENTENCES = {
    "gum": (
        "a keto-friendly sugar alcohol that does not count against your daily carb limit.",
        f"a sugar alcohol. Count half of it as carbs, which is about 0.5 to 1 g per piece ({HOW_TO_COUNT}; "
        "corrected December 25, 2026).",
    ),
    "aspartame": (
        "They're sugar alcohols, which humans can't digest, so you get the sweetness without the carbs.",
        f"They're sugar alcohols. You can subtract all of the erythritol from the carbs, but only half of the xylitol "
        f"({HOW_TO_COUNT}; corrected December 25, 2026).",
    ),
}


def correct_sentences(product_model):
    for slug, (old, new) in SENTENCES.items():
        product = product_model.objects.filter(slug=slug).first()
        if product is None:
            continue
        body = product.full_description
        if old not in body:
            print(f"\n  Skipped {slug}: the sentence is not on the page.")
            continue
        correction = {"expect": {"full_description": body}, "full_description": body.replace(old, new)}
        apply_corrections(product_model, {slug: correction}, BACKUP_KEY)


def restore_sentences(product_model):
    for slug, (old, new) in SENTENCES.items():
        product = product_model.objects.filter(slug=slug).first()
        backup = ((product and product.data) or {}).get(BACKUP_KEY)
        if backup:
            correction = {"full_description": backup["full_description"].replace(old, new)}
            restore_corrections(product_model, {slug: correction}, BACKUP_KEY)


def publish(apps, schema_editor):
    posts = apps.get_model("core", "BlogPost").objects
    if posts.filter(slug=SLUG).exists():
        print(f"\n  Skipped {SLUG}: a post already uses this slug.")
    else:
        posts.create(slug=SLUG, **POST)
    apply_corrections(apps.get_model("core", "Product"), CORRECTIONS, BACKUP_KEY)
    correct_sentences(apps.get_model("core", "Product"))


def unpublish(apps, schema_editor):
    restore_corrections(apps.get_model("core", "Product"), CORRECTIONS, BACKUP_KEY)
    restore_sentences(apps.get_model("core", "Product"))
    # Filtering on the full text keeps a post that was edited after it was published.
    apps.get_model("core", "BlogPost").objects.filter(slug=SLUG, **POST).delete()


class Migration(migrations.Migration):
    dependencies = [("core", "0010_correct_wasabi_serving_and_cancer_claims")]

    operations = [migrations.RunPython(publish, unpublish)]
