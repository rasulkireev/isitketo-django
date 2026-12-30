# flake8: noqa: E501
"""Correct the sweeteners on the two sugar-free Red Bull pages and add PKU warnings to eight sodas with aspartame.

Sources, read on 2026-12-30:
- Red Bull Sugarfree and Red Bull Zero: ingredients and nutrition pages on redbull.com/us-en. 12 fl oz figures from label photos on Open Food Facts 0611269716467 and 0611269002423.
- Red Bull Sugarfree with aspartame: USDA branded record 2493128, a variety pack published in 2023.
- Diet Dr Pepper and the Canada Dry, A&W and Sunkist Zero Sugar sodas: kdpproductfacts.com, the producer's catalog. It lists no "diet" version of the last three.
- Barq's Zero Sugar: USDA branded record 2744016. Fanta Zero Sugar: coca-cola.com.
- Mountain Dew Zero Sugar and Diet Mountain Dew: label photos on Open Food Facts 0012000192722 and 0012000001345.
- Caffeine: FDA consumer update.
"""

from datetime import datetime

from django.db import migrations

from core.content_corrections import apply_corrections, restore_corrections

BACKUP_KEY = "before_0018_correction"
PHOTO_KEY = "before_0018_photo"
PHOTO_PAGE = "red-bull-total-zero"
USDA = "https://fdc.nal.usda.gov/food-details/{}/nutrients"
OFF = "https://world.openfoodfacts.org/product/{}"
KDP = "https://www.kdpproductfacts.com/product/{}"
WHO_ASPARTAME = "https://www.who.int/news/item/14-07-2023-aspartame-hazard-and-risk-assessment-results-released"
ROUNDING = "https://www.ecfr.gov/current/title-21/section-101.9"
FANTA = "https://www.coca-cola.com/us/en/brands/fanta/products/orange-zero-sugar"
RED_BULL = "https://www.redbull.com/us-en/energydrink/products/red-bull-{}-ingredients-list"
FDA_CAFFEINE = "https://www.fda.gov/consumers/consumer-updates/spilling-beans-how-much-caffeine-too-much"
SUGAR_ALCOHOLS = "/blog/do-sugar-alcohols-count-as-carbs-on-keto"

ASPARTAME = f"""In 2023, the World Health Organization published [two reviews of aspartame]({WHO_ASPARTAME}). One group called it "possibly carcinogenic to humans", based on limited evidence. The other kept the daily limit at 40 mg per kg of body weight. By its estimate, an adult who weighs 70 kg (154 lb) would need more than 9 to 14 cans of diet soda a day to go over that limit. That assumes 200 to 300 mg of aspartame per can and none from other foods."""

PKU = "People with phenylketonuria (PKU) need to avoid or limit aspartame, because it contains phenylalanine."
TRACE = f"US labels can show [less than 0.5 g of carbs as 0 g]({ROUNDING}), so a can may have a trace."
ACE_K = "[acesulfame potassium](/acesulfame-potassium), also called Ace-K"
UPDATE = "*Update, December 30, 2026: we added the current US label, a warning for people with PKU and the 2023 reviews of aspartame. We removed a claim that some people find sweeteners stop ketosis, because it had no source, and two shopping links.*"


def soda(intro, sweeteners, alternatives, extra=""):
    return f"""{intro}

### Which sweeteners does it have?

{sweeteners}

{PKU}

{ASPARTAME}
{extra}
### Alternatives

{alternatives} For a soda without aspartame, look at [Zevia](/zevia-soda), which uses [stevia](/stevia).

{UPDATE}
"""


GINGER_ALE = soda(
    f"""The US label of [Canada Dry Zero Sugar Ginger Ale]({KDP.format("a0e3h000003LJxwAAG/canada-dry-zero-sugar-ginger-ale-12-fl-oz-us")}) lists 0 g of carbs and 0 g of sugar in a 12 fl oz can. {TRACE}

The producer's US catalog now lists this soda as "Zero Sugar". It has no "Diet" ginger ale from Canada Dry.""",
    f"The label lists [aspartame](/aspartame) and {ACE_K}.",
    "Plain [seltzer](/seltzer) has no carbs and no sweeteners.",
    """
### Is regular ginger ale keto?

No. Regular ginger ale is sweetened with sugar or corn syrup. Check that the can says "Zero Sugar" or "Diet".
""",
)

AW = soda(
    f"""The US label of [A&W Zero Sugar Root Beer]({KDP.format("a0e3h000003LJuUAAW/aw-zero-sugar-root-beer-12-fl-oz-us")}) lists 0 g of carbs and 0 g of sugar in a 12 fl oz can. {TRACE} It has no caffeine.

The producer's US catalog now lists this soda as "Zero Sugar". It has no "Diet" root beer from A&W.""",
    f"The label lists [aspartame](/aspartame) and {ACE_K}.",
    "[Barq's Zero Sugar](/diet-barqs-root-beer) is another root beer with 0 g of carbs and the same two sweeteners.",
)

BARQS = soda(
    f"""The US label of [Barq's Zero Sugar Root Beer]({USDA.format(2744016)}) lists 0 g of carbs and 0 g of sugar in a 12 fl oz can. {TRACE}

Coca-Cola's US site now lists this soda as [Barq's Zero Sugar](https://www.coca-cola.com/us/en/brands/barq-s), and says that it is caffeine free. Regular Barq's has caffeine and sugar.""",
    f"The label lists [aspartame](/aspartame) and {ACE_K}.",
    "[A&W Zero Sugar](/diet-aw-root-beer) is another root beer with 0 g of carbs and the same two sweeteners.",
)

DR_PEPPER = soda(
    f"""The US label of [Diet Dr Pepper]({KDP.format("a0e3h000003LK0AAAW/diet-dr-pepper-12-fl-oz-us")}) lists 0 g of carbs and 0 g of sugar in a 12 fl oz can. {TRACE} A can has about 41 mg of caffeine.""",
    "[Aspartame](/aspartame) is the only sweetener on the label.",
    "[Diet Coke](/diet-coke) also has 0 g of carbs, and aspartame is its only sweetener.",
    f"""
### Is Dr Pepper Zero Sugar keto?

Yes. [Dr Pepper Zero Sugar]({KDP.format("a0e3h000003LK0ZAAW/dr-pepper-zero-sugar-12-fl-oz-us")}) also has 0 g of carbs in a 12 fl oz can. It is sweetened with aspartame and {ACE_K}, so the PKU warning applies to it too.
""",
)

SUNKIST = soda(
    f"""The US label of [Sunkist Zero Sugar Orange]({KDP.format("a0e3h000003LKAaAAO/sunkist-zero-sugar-orange-flavored-soda-12-fl-oz-us")}) lists 0 g of carbs and 0 g of sugar in a 12 fl oz can. {TRACE} A can has about 19 mg of caffeine.

The producer's US catalog now lists this soda as "Zero Sugar". It has no "Diet" Sunkist.""",
    f"The label lists [aspartame](/aspartame) and {ACE_K}.",
    "[Fanta Zero Sugar](/fanta-zero) is an orange soda with the same two sweeteners. Its label says that it has no caffeine.",
)

FANTA_ZERO = soda(
    f"""The US label of [Fanta Zero Sugar Orange]({FANTA}) lists 1 g of carbs and 0 g of sugar in a 20 fl oz bottle. It has no caffeine.

Regular Fanta is not keto. Our page on [Fanta orange soda](/orange-soda-12-oz-by-fanta) has its figures.""",
    f"The label lists [aspartame](/aspartame) and {ACE_K}. Fanta recipes differ between countries, so check the label where you live.",
    "[Sunkist Zero Sugar](/diet-sunkist) is an orange soda with the same two sweeteners, but it has some caffeine.",
)

MOUNTAIN_DEW = soda(
    f"""The US label of [Mountain Dew Zero Sugar]({OFF.format("0012000192722")}) lists 0 g of carbs and 0 g of sugar in a 16.9 fl oz bottle. {TRACE}""",
    f"The label lists [aspartame](/aspartame), {ACE_K}, and [sucralose](/sucralose).",
    "[Pepsi Zero Sugar](/pepsi-zero-sugar) and [Coke Zero](/coke-zero) also have 0 g of carbs.",
    f"""
### Is Diet Mountain Dew keto?

Yes. [Diet Mountain Dew]({OFF.format("0012000001345")}) lists less than 1 g of carbs in a single-serve bottle. Its ingredients include a little concentrated orange juice. It has the same three sweeteners, so the PKU warning applies to it too.
""",
).replace(
    "and two shopping links.*",
    "and two shopping links. The page also called sucralose a sugar alcohol, which it is not.*",
)

CAFFEINE = f"""An 8.4 fl oz can has 80 mg of caffeine, and a 12 fl oz can has 114 mg. The FDA says that [400 mg a day]({FDA_CAFFEINE}) is not generally linked to negative effects in most adults, but people differ in how sensitive they are. The label says the drink is not recommended for children, for pregnant or nursing women, or for people who are sensitive to caffeine."""

SUGARFREE = f"""Red Bull Sugarfree is low in carbs, but not carb-free:

| Red Bull Sugarfree, US | Carbs | Sugar |
|---|---|---|
| [8.4 fl oz can]({RED_BULL.format("sugarfree")}) | 2 g | 0 g |
| [12 fl oz can]({OFF.format("0611269716467")}) | 3 g | 0 g |

[Regular Red Bull](/red-bull) has far more, because it contains sugar.

### Does Red Bull Sugarfree have aspartame?

Not in the current US recipe. Red Bull lists [sucralose](/sucralose) and {ACE_K}.

Older US cans did have [aspartame](/aspartame). It is on [a 2023 label]({USDA.format(2493128)}). If you have phenylketonuria (PKU), read the ingredients on the can, because old stock and cans from other countries may differ. Aspartame contains phenylalanine.

### Is Red Bull Sugarfree or Red Bull Zero better for keto?

Both can fit. [Red Bull Zero](/red-bull-total-zero) lists more carbs, but most of them are [erythritol](/erythritol). After you subtract it, a 12 fl oz can has about 2 g of net carbs. The same size of Sugarfree has 3 g.

### How much caffeine does it have?

{CAFFEINE}

*Correction, December 30, 2026: this page used to say that Red Bull Sugarfree is sweetened with aspartame and that its carbs come from it. We also removed a claim that taurine protects against high blood pressure and a suggestion to choose this drink if coffee makes you jittery.*
"""

ZERO = f"""Red Bull Zero has more carbs on the label than its name suggests, but most of them are [erythritol](/erythritol), which you can subtract:

| Red Bull Zero, US | Carbs | Erythritol | Net carbs |
|---|---|---|---|
| [12 fl oz can]({OFF.format("0611269002423")}) | 8 g | 6 g | 2 g |

An [8.4 fl oz can]({RED_BULL.format("zero")}) has 5 g of carbs. Red Bull's site does not say how much of that is erythritol, so check the can. Both sizes have 0 g of sugar. [How to count sugar alcohols on keto]({SUGAR_ALCOHOLS}) explains why erythritol does not count.

### Which sweeteners does it have?

Red Bull lists erythritol, [sucralose](/sucralose) and [monk fruit](/monk-fruit) extract. The label does not list [aspartame](/aspartame).

### Is this the same as Red Bull Total Zero?

Red Bull's US site no longer lists Total Zero. It lists Red Bull Zero and [Red Bull Sugarfree](/red-bull-sugar-free). If you have an older can, use the figures and ingredients on it. If you have phenylketonuria (PKU), check it for aspartame.

### How much caffeine does it have?

{CAFFEINE}

*Correction, December 30, 2026: this page described the older Total Zero. It said that the drink has less than 0.5 g of net carbs and that most of its carbs come from aspartame. We also removed a claim that taurine protects against high blood pressure and a suggestion to choose this drink if coffee makes you jittery.*
"""


def at(value):
    return datetime.fromisoformat(value)


CORRECTIONS = {
    "canada-dry-diet-ginger-ale": {
        "expect": {
            "updated_at": at("2024-09-26T07:08:08.137849+00:00"),
            "rating": 4,
            "short_description": "Canada Dry Diet Ginger Ale is a keto friendly diet soda, as it's low on carbs and uses keto-compatible sweeteners.",
        },
        "short_description": "Canada Dry Zero Sugar (diet) ginger ale fits keto. The US label lists 0 g of carbs in a 12 fl oz can. It is sweetened with aspartame and Ace-K.",
        "full_description": GINGER_ALE,
    },
    "diet-aw-root-beer": {
        "expect": {
            "updated_at": at("2024-09-26T07:08:05.113539+00:00"),
            "rating": 4,
            "short_description": "Diet A&W Root Beer is a keto friendly diet soda, as it's low on carbs and uses keto-compatible sweeteners.",
        },
        "short_description": "A&W Zero Sugar (diet) root beer fits keto. The US label lists 0 g of carbs in a 12 fl oz can. It is sweetened with aspartame and Ace-K.",
        "full_description": AW,
    },
    "diet-barqs-root-beer": {
        "expect": {
            "updated_at": at("2024-09-26T07:08:15.758412+00:00"),
            "rating": 4,
            "short_description": "Diet Barq's Root Beer is a keto friendly diet soda, as it's low on carbs and uses keto-compatible sweeteners.",
        },
        "short_description": "Barq's Zero Sugar (diet) root beer fits keto. The US label lists 0 g of carbs in a 12 fl oz can. It is sweetened with aspartame and Ace-K.",
        "full_description": BARQS,
    },
    "diet-dr-pepper": {
        "expect": {
            "updated_at": at("2024-09-26T07:08:27.305661+00:00"),
            "rating": 4,
            "short_description": "Diet Dr. Pepper is a keto-friendly diet soda.",
        },
        "short_description": "Diet Dr Pepper fits keto. The US label lists 0 g of carbs in a 12 fl oz can. It is sweetened with aspartame.",
        "full_description": DR_PEPPER,
    },
    "diet-sunkist": {
        "expect": {
            "updated_at": at("2024-09-26T07:07:06.45442+00:00"),
            "rating": 4,
            "short_description": "Diet Sunkist Orange Soda is a keto friendly diet soda, as it's low on carbs and uses keto-compatible sweeteners.",
        },
        "short_description": "Sunkist Zero Sugar (diet) fits keto. The US label lists 0 g of carbs in a 12 fl oz can. It is sweetened with aspartame and Ace-K.",
        "full_description": SUNKIST,
    },
    "fanta-zero": {
        "expect": {
            "updated_at": at("2024-09-26T07:08:05.290811+00:00"),
            "rating": 4,
            "short_description": "Fanta Zero Sugar Orange is a keto friendly diet soda, as it's low on carbs and uses keto-compatible sweeteners.",
        },
        "short_description": "Fanta Zero Sugar Orange fits keto. The US label lists 1 g of carbs in a 20 fl oz bottle. It is sweetened with aspartame and Ace-K.",
        "full_description": FANTA_ZERO,
    },
    "mountain-dew-zero-sugar": {
        "expect": {
            "updated_at": at("2024-09-26T07:07:34.211889+00:00"),
            "rating": 4,
            "short_description": "Mountain Dew's new Zero Sugar option is keto-friendly, as it's zero carbs and uses only keto-friendly sweeteners.",
        },
        "short_description": "Mountain Dew Zero Sugar fits keto, and so does Diet Mountain Dew. The US labels list 0 g and less than 1 g of carbs. Both contain aspartame.",
        "full_description": MOUNTAIN_DEW,
    },
    "red-bull-sugar-free": {
        "expect": {
            "updated_at": at("2024-09-26T07:08:32.25997+00:00"),
            "rating": 4,
            "short_description": "An 8.4 oz can of Red Bull Sugar Free contains just 1.8 g of net carbs, making it a keto-friendly energy drink.",
        },
        "short_description": "Red Bull Sugarfree can fit keto. An 8.4 fl oz can has 2 g of carbs and 0 g of sugar. The current US recipe has no aspartame.",
        "full_description": SUGARFREE,
    },
    "red-bull-total-zero": {
        "expect": {
            "updated_at": at("2024-09-26T07:08:20.523059+00:00"),
            "rating": 5,
            "name": "Red Bull Total Zero",
            "short_description": "Red Bull Total Zero contains less than 0.5 g of net carbs, making it a keto-friendly drink.",
        },
        "name": "Red Bull Zero",
        "rating": 4,
        "short_description": "Red Bull Zero can fit keto. A 12 fl oz can has about 2 g of net carbs: 8 g of carbs, minus 6 g of erythritol.",
        "full_description": ZERO,
    },
}

SUCRALOSE = "[sucralose](/sucralose), a common keto-friendly sugar alcohol"
KETOSIS_CLAIM = """A small number of people have found that sucralose can interfere with their ketosis. If you're not sure whether your body reacts negatively to sucralose, experiment with 5-Hour Energy Shots in small portions before integrating it into your normal diet.

"""
SHOT = [
    (SUCRALOSE, "[sucralose](/sucralose), a sweetener that is not a sugar alcohol"),
    (KETOSIS_CLAIM, ""),
]
TAB_CLAIM = """A small number of people have found that artificial sweeteners can interfere with their ketosis. If you're not sure whether your body reacts negatively to artificial sweeteners, experiment with TaB in small portions before integrating it into your normal diet."""
RED_BULL_OLD = "There's [Red Bull Sugar Free](https://amzn.to/36eLxqS), which delivers the same energy punch with just 3 g of carbs, and [Red Bull Total Zero](https://amzn.to/2FgSDPY), which has all of the caffeine of the original version and none of the carbs."
RED_BULL_NEW = "An 8.4 fl oz can of [Red Bull Sugarfree](/red-bull-sugar-free) has 2 g of carbs. A 12 fl oz can of [Red Bull Zero](/red-bull-total-zero) has about 2 g of net carbs, after you subtract the erythritol."
# Pages where only a sentence changes: slug: [(old, new), ...]
SENTENCES = {
    "5-hour-energy-shots-extra-strength": SHOT,
    "5-hour-energy-shots-regular-strength": SHOT,
    "red-bull": [(RED_BULL_OLD, RED_BULL_NEW)],
    "tab-cola": [(TAB_CLAIM, PKU)],
    "zipfizz-energy-drink-mix": [
        (
            "alternatives such as [black coffee](/coffee) or [Red Bull Total Zero](/red-bull-total-zero)",
            "[black coffee](/coffee)",
        )
    ],
}

SHORT_ANSWERS = {
    "red-bull": (
        "Classic Red Bull contains too much sugar to be keto-friendly, but zero-sugar and zero-calorie alternatives are available.",
        "Regular Red Bull does not fit keto. An 8.4 fl oz can has about 28 g of carbs. Red Bull Sugarfree has 2 g.",
    ),
}


def new_text(slug, text):
    for old, new in SENTENCES[slug]:
        if old not in text:
            return None
        text = text.replace(old, new, 1)
    return text


def remove_photo(product_model):
    """The Red Bull Zero page has a photo of an old Total Zero can marked "zero carb". Keep the file, but do not show it."""
    product = product_model.objects.filter(slug=PHOTO_PAGE, data__has_key=BACKUP_KEY).first()
    if product and "total-zero" in product.image.name:
        photo = {"image": product.image.name, "compressed_image": product.compressed_image.name}
        product.data = {**product.data, PHOTO_KEY: photo}
        product.image = product.compressed_image = ""
        product.save()


def restore_photo(product_model):
    product = product_model.objects.filter(slug=PHOTO_PAGE, data__has_key=PHOTO_KEY).first()
    if product:
        photo = product.data.pop(PHOTO_KEY)
        if not product.image:
            product.image, product.compressed_image = photo["image"], photo["compressed_image"]
        product.save()


def correct_pages(apps, schema_editor):
    product_model = apps.get_model("core", "Product")
    apply_corrections(product_model, CORRECTIONS, BACKUP_KEY)
    remove_photo(product_model)
    for product in product_model.objects.filter(slug__in=SENTENCES):
        text = new_text(product.slug, product.full_description)
        if text is None:
            print(f"\n  Skipped {product.slug}: the page changed after the correction was written.")
            continue
        fields = {"expect": {}, "full_description": text}
        old, new = SHORT_ANSWERS.get(product.slug, (None, None))
        if product.short_description == old:
            fields["short_description"] = new
        apply_corrections(product_model, {product.slug: fields}, BACKUP_KEY)


def restore_pages(apps, schema_editor):
    product_model = apps.get_model("core", "Product")
    restore_photo(product_model)
    restore_corrections(product_model, CORRECTIONS, BACKUP_KEY)
    for product in product_model.objects.filter(data__has_key=BACKUP_KEY, slug__in=SENTENCES):
        backup = product.data[BACKUP_KEY]
        fields = {"full_description": new_text(product.slug, backup["full_description"])}
        if "short_description" in backup:
            fields["short_description"] = SHORT_ANSWERS[product.slug][1]
        restore_corrections(product_model, {product.slug: fields}, BACKUP_KEY)


class Migration(migrations.Migration):
    dependencies = [("core", "0017_portions_and_dead_recipe_links")]

    operations = [migrations.RunPython(correct_pages, restore_pages)]
