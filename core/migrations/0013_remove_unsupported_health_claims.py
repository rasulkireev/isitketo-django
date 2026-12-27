# flake8: noqa: E501
"""Remove health claims that the evidence does not support from drink, vegetable, fruit and energy drink pages.

Sixty drink pages suggested that drinking may be good for your health, mostly for the heart. Other pages said that vitamin C or
vitamin B6 protects the heart, or that a vegetable fights cancer. Some cited studies did not support the sentence they
were attached to: the dementia link on the cauliflower page goes to a Cochrane review that found no clear benefit.

Sources, read on 2026-12-27 (heart.org, cdc.gov and ods.od.nih.gov block our server, so archived copies from
2026-12-21 to 2026-12-24 were read):
- Alcohol: American Heart Association, "Is drinking alcohol part of a healthy lifestyle?", reviewed 2025-09-30. CDC,
  "About Moderate Alcohol Use", 2025-01-14.
- Vitamins C and B6 and choline: NIH Office of Dietary Supplements, fact sheets for health professionals.
- Cancer: National Cancer Institute, fact sheets on cruciferous vegetables and on antioxidant supplements.

The texts below were read from the live pages on 2026-12-26 UTC. Only these exact sentences are replaced, so other edits on a
page are kept, and a page without them is left alone.
"""

import re

from django.db import migrations

from core.content_corrections import apply_corrections, restore_corrections

BACKUP_KEY = "before_0013_correction"
AHA = "https://www.heart.org/en/healthy-living/healthy-eating/eat-smart/nutrition-basics/alcohol-and-heart-health"
CDC = "https://www.cdc.gov/alcohol/about-alcohol-use/moderate-alcohol-use.html"
ODS = "https://ods.od.nih.gov/factsheets/{}-HealthProfessional/"
NCI = "https://www.cancer.gov/about-cancer/causes-prevention/risk/diet/cruciferous-vegetables-fact-sheet"

ALCOHOL_ADVICE = (
    f"Do not drink alcohol for your health. The American Heart Association says that [no research has proven]({AHA}) "
    "that alcohol improves heart health. The CDC says that "
    f"[even moderate drinking may raise your risk]({CDC}) of death and chronic disease, compared with not drinking."
)
CANCER_EVIDENCE = (
    "Some compounds in this vegetable family slowed the development of cancer in rats and mice, but studies in people "
    f"have had [mixed results]({NCI}), according to a 2012 fact sheet from the US National Cancer Institute."
)
ALCOHOL_NOTE = "we removed a suggestion that drinking this may be good for your health"
CANCER_NOTE = "we removed a suggestion that this food fights cancer"

VITAMIN_CLAIMS = {
    "C": (
        "an essential antioxidant that [can help prevent cardiovascular disease]"
        "(https://www.ncbi.nlm.nih.gov/pubmed/17884994)",
        "an essential antioxidant",
    ),
    "B6": (
        "which supports cardiovascular health and strengthens your nervous system",
        "which your body needs to use protein",
    ),
    "folate": (
        "an essential B vitamin that [may lower your risk for certain cancers](https://www.ncbi.nlm.nih.gov/pmc/articles/"
        "PMC6132377/#:~:text=Low%20or%20deficient%20folate%20status,risk%20in%20certain%20ethnic%20groups.)",
        "an essential B vitamin that your body needs to make DNA",
    ),
}
VITAMIN_NOTES = {
    ("C",): "we removed a claim that vitamin C can help prevent heart disease. "
    f"[Most trials of vitamin C supplements]({ODS.format('VitaminC')}) give no convincing evidence of that",
    ("B6",): "we removed a claim that vitamin B6 is good for your heart. "
    f"[Trials of B6 supplements]({ODS.format('VitaminB6')}) give little evidence of that",
    ("C", "B6"): "we removed claims that vitamins C and B6 are good for your heart. Trials of supplements give no "
    f"convincing evidence for [vitamin C]({ODS.format('VitaminC')}) and little for [vitamin B6]({ODS.format('VitaminB6')})",
}
FOLATE_NOTE = (
    ". We also removed a claim that folate may lower the risk of certain cancers, because "
    f"[studies disagree]({ODS.format('Folate')})"
)
B6_LIMIT = (
    f" Taking high doses of B6 for a long time can [damage nerves]({ODS.format('VitaminB6')}), "
    "so the US upper limit for adults is 100 mg a day."
)

# slug: [sentence that ALCOHOL_ADVICE replaces, other sentences to remove]
DRINKS = {
    "gran-spumante-by-ballatore": [
        "While sparkling wines can contain antioxidants, the high sugar content in Gran Spumante likely outweighs any potential benefits for those following a ketogenic diet.",
    ],
    "moscato-by-sutter-home": [
        "While wine can contain some beneficial antioxidants, the high sugar content of Moscato outweighs these potential benefits for keto dieters.",
    ],
    "peach-chardonnay-by-arbor-mist": [
        "While the drink may provide some antioxidants from the wine base, these potential benefits are outweighed by the high sugar content for those strictly adhering to a ketogenic lifestyle.",
    ],
    "pink-moscato-champagne-by-barefoot": [
        "While champagne may contain trace amounts of antioxidants, the high sugar content outweighs any potential health benefits for those strictly adhering to a ketogenic lifestyle.",
    ],
    "raspberry-vodka-by-smirnoff": [
        "Micronutrients: This beverage does not provide significant micronutrients or health benefits beyond potential stress reduction or social enjoyment when consumed responsibly.",
    ],
    "vodka-by-skyy": [
        "While it doesn't provide health benefits, its lack of congeners (byproducts of fermentation) may result in less severe hangovers compared to other alcoholic beverages.",
    ],
    "12-year-scotch-by-macallan": [
        "However, moderate alcohol consumption may have some health benefits, such as potentially reducing the risk of heart disease.",
    ],
    "black-label-scotch-whisky-by-johnnie-walker": [
        "It's worth noting that while whisky doesn't provide significant micronutrients, some studies suggest moderate consumption may have cardiovascular benefits.",
        "However, these potential benefits should be weighed against the risks associated with alcohol consumption.",
    ],
    "blueberry-vodka-by-stolichnaya": [
        "While there are no significant micronutrients or health benefits, it's worth noting that moderate alcohol consumption may have some cardiovascular benefits.",
        "However, these potential benefits should be weighed against the risks associated with alcohol consumption.",
    ],
    "bourbon-whiskey-by-makers-mark": [
        "While Maker's Mark Bourbon doesn't offer significant micronutrients or health benefits, it's important to note that moderate alcohol consumption has been associated with certain cardiovascular benefits in some studies.",
        "However, these potential benefits should be weighed against the risks and individual health goals.",
    ],
    "brandy": [
        "Some studies suggest moderate alcohol consumption may have cardiovascular benefits, though this is debated.",
        "However, it's important to remember that any potential health benefits are outweighed by the risks of excessive alcohol consumption.",
    ],
    "cabernet-sauvignon-wine": [
        "Potential benefits include the presence of resveratrol, an antioxidant associated with heart health.",
        "Red wine also contains other polyphenols that may offer health benefits.",
    ],
    "dry-table-wine": [
        "While not nutritionally dense, red wines may offer some health benefits due to antioxidants like resveratrol.",
        "However, these benefits should be weighed against the potential drawbacks of alcohol consumption on a ketogenic diet.",
    ],
    "gin": [
        "While gin doesn't provide significant micronutrients, some studies suggest moderate alcohol consumption may have cardiovascular benefits.",
        "However, these potential benefits should be weighed against the risks associated with alcohol consumption.",
    ],
    "gold-rum-by-bacardi": [
        "While Gold Rum doesn't provide significant micronutrients or health benefits, it's worth noting that moderate alcohol consumption has been associated with certain cardiovascular benefits in some studies.",
        "However, these potential benefits should be weighed against the risks of alcohol consumption.",
    ],
    "handmade-vodka-by-titos": [
        "While Tito's Vodka doesn't provide significant micronutrients, it's worth noting that moderate alcohol consumption has been associated with certain health benefits in some studies.",
        "However, these potential benefits should be weighed against the risks of alcohol consumption.",
    ],
    "irish-whiskey-by-jameson": [
        "While Jameson doesn't offer significant micronutrients or health benefits, it's worth noting that moderate alcohol consumption has been associated with certain cardiovascular benefits in some studies.",
        "However, these potential benefits should be weighed against the risks associated with alcohol consumption.",
    ],
    "kentucky-straight-bourbon-whiskey-by-woodford-reserve": [
        "While bourbon doesn't offer significant micronutrients, some studies suggest moderate alcohol consumption may have cardiovascular benefits.",
        "However, these potential benefits should be weighed against the risks associated with alcohol consumption.",
    ],
    "light-beer": [
        "While Light Beer doesn't offer significant micronutrients or health benefits, it's worth noting that moderate alcohol consumption has been associated with certain cardiovascular benefits in some studies.",
        "However, these potential benefits should be weighed against the risks of alcohol consumption and its impact on ketosis.",
    ],
    "macallan-12-single-malt-scotch-by-seasons-52": [
        "While scotch doesn't provide significant micronutrients, some studies suggest that moderate consumption of certain alcoholic beverages may have cardiovascular benefits.",
        "However, these potential benefits should be weighed against the risks associated with alcohol consumption.",
    ],
    "malibu-coke-by-malibu": [
        "While Malibu & Coke doesn't offer significant micronutrients or health benefits for keto dieters, it's worth noting that moderate alcohol consumption may have some cardiovascular benefits for the general population.",
        "However, these potential benefits are outweighed by the drink's high carb content for those strictly following a ketogenic diet.",
    ],
    "merlot-by-cavit": [
        "Red wine may offer additional health benefits, such as improved heart health and reduced inflammation, when consumed in moderation.",
        "It may also contain resveratrol, an antioxidant associated with potential health benefits.",
    ],
    "merlot-wine": [
        "While it offers some antioxidants, these benefits should be weighed against the potential negative effects of alcohol consumption.",
        "Red wine, including Merlot, contains resveratrol, an antioxidant with potential health benefits.",
    ],
    "old-fashioned": [
        "While the Old Fashioned doesn't offer significant health benefits, the bitters used in the cocktail may have some digestive benefits.",
        "However, these potential benefits are outweighed by the drawbacks for most keto dieters.",
    ],
    "patron-tequila-by-hooters": [
        "While tequila doesn't offer significant micronutrients, some studies suggest that agave-based spirits may have prebiotic properties.",
        "However, these potential benefits don't outweigh the risks of regular alcohol consumption on a ketogenic diet or overall health.",
    ],
    "petite-sirah-wine": [
        "While not a significant source of micronutrients, moderate red wine consumption has been associated with heart health benefits, though these should be weighed against the potential drawbacks of alcohol consumption.",
        "Additionally, red wine contains resveratrol, an antioxidant with potential health benefits.",
    ],
    "pinot-grigio-by-barefoot": [
        "While not nutritionally dense, moderate wine consumption has been associated with potential heart health benefits.",
    ],
    "pinot-gris-grigio-wine": [
        "Moderate wine consumption has been associated with potential heart health benefits.",
    ],
    "pinot-noir-wine": [
        "Benefits for keto dieters: Pinot Noir contains resveratrol, an antioxidant linked to heart health and potential longevity benefits.",
        "It may also help reduce inflammation.",
    ],
    "raspberry-vodka-by-stolichnaya": [
        "While there are no significant micronutrients or health benefits to mention, it's worth noting that moderate alcohol consumption may have some cardiovascular benefits.",
        "However, these potential benefits should be weighed against the risks associated with alcohol consumption.",
    ],
    "red-label-scotch-whisky-by-johnnie-walker": [
        "While Red Label Scotch Whisky doesn't offer significant micronutrients or health benefits, moderate alcohol consumption has been associated with certain cardiovascular benefits.",
        "However, these potential benefits should be weighed against the risks of alcohol consumption.",
        "It may also serve as a stress-reliever or social lubricant when consumed responsibly.",
    ],
    "red-table-wine": [
        "Potential benefits for keto dieters include the presence of resveratrol, an antioxidant linked to heart health and longevity.",
        "Red wine may also help increase HDL (good) cholesterol levels.",
    ],
    "rose-wine": [
        "Some studies suggest moderate wine consumption may have heart health benefits.",
        "While Rose Wine doesn't offer significant micronutrients, it contains small amounts of antioxidants.",
        "However, these benefits are outweighed by the potential to disrupt ketosis and contribute to carb intake.",
    ],
    "rum": [
        "While rum doesn't offer significant micronutrients, it's worth noting that some studies suggest moderate alcohol consumption may have potential benefits for heart health and longevity.",
        "Additionally, moderate alcohol consumption may have some cardiovascular benefits.",
        "However, these potential benefits should be weighed against the risks associated with alcohol consumption.",
    ],
    "rum-90-proof": [
        "While rum doesn't offer significant micronutrients or health benefits, it's worth noting that moderate alcohol consumption has been associated with certain cardiovascular benefits in some studies.",
        "However, these potential benefits should be weighed against the risks associated with alcohol consumption.",
    ],
    "rum-and-cola": [
        "While the drink doesn't offer significant micronutrients or health benefits, it's worth noting that moderate alcohol consumption may have some cardiovascular benefits.",
        "However, these potential benefits should be weighed against the challenges it presents to maintaining ketosis.",
    ],
    "rusty-nail": [
        "While the drink doesn't offer significant micronutrients or health benefits, it's worth noting that moderate alcohol consumption may have some cardiovascular benefits.",
        "However, these potential benefits should be weighed against the challenges it poses to maintaining ketosis.",
    ],
    "sauvignon-blanc-wine": [
        "Moderate wine consumption has been associated with potential cardiovascular benefits due to its antioxidant content.",
        "However, these benefits should be weighed against the risks of alcohol consumption.",
    ],
    "scotch-by-dewars": [
        "While Scotch doesn't offer significant micronutrients, it's worth noting that moderate alcohol consumption has been associated with certain health benefits, such as reduced risk of heart disease.",
        "However, these benefits are outweighed by risks at higher consumption levels.",
        "Potential benefits include social inclusion and stress relief.",
    ],
    "scotch-whisky-by-buchanans": [
        "While whisky doesn't provide significant micronutrients, some studies suggest moderate consumption may have cardiovascular benefits.",
        "However, these potential benefits should be weighed against the risks associated with alcohol consumption.",
    ],
    "silver-tequila-by-patron": [
        "While tequila doesn't offer significant micronutrients, some studies suggest that agave-based spirits may have prebiotic properties.",
        "However, these potential benefits are outweighed by the risks associated with alcohol consumption.",
    ],
    "superior-rum-by-bacardi": [
        "While Superior Rum doesn't offer significant micronutrients or health benefits, it's worth noting that moderate alcohol consumption has been associated with certain cardiovascular benefits in some studies.",
        "However, these potential benefits should be weighed against the risks of alcohol consumption.",
    ],
    "sweet-dessert-wine": [
        "While wine contains some antioxidants like resveratrol, the high sugar content of Sweet Dessert Wine outweighs these benefits for keto dieters.",
    ],
    "tequila": [
        "While tequila doesn't offer significant micronutrients or health benefits, some studies suggest that moderate alcohol consumption may have cardiovascular benefits.",
        "However, these potential benefits should be weighed against the risks associated with alcohol consumption.",
    ],
    "tequila-80-proof-by-taco-bell": [
        "While tequila doesn't offer significant micronutrients or health benefits, some studies suggest that moderate alcohol consumption may have cardiovascular benefits.",
        "However, these potential benefits should be weighed against the risks associated with alcohol consumption.",
    ],
    "tequila-80-proof-single-by-taco-bell": [
        "While tequila doesn't offer significant micronutrients, some studies suggest that the agavins (a type of sugar) in tequila may have prebiotic properties, though these are not present in the final distilled product.",
    ],
    "ultra-light-beer-by-michelob": [
        "While Ultra Light Beer doesn't offer significant micronutrients or health benefits, it's important to note that moderate alcohol consumption may have some cardiovascular benefits.",
        "However, these potential benefits should be weighed against the risks associated with alcohol consumption.",
    ],
    "vodka": [
        "While vodka doesn't offer significant micronutrients or health benefits, it's worth noting that moderate alcohol consumption has been associated with certain cardiovascular benefits in some studies.",
        "However, these potential benefits should be weighed against the risks of alcohol consumption.",
        "Potential benefits include social inclusion and stress relief.",
    ],
    "well-gin-by-cheesecake-factory": [
        "While Well Gin doesn't offer significant micronutrients or health benefits, it's worth noting that moderate alcohol consumption has been associated with certain health benefits in some studies.",
        "However, these potential benefits should be weighed against the risks of alcohol consumption.",
    ],
    "well-scotch-by-cheesecake-factory": [
        "While Well Scotch doesn't provide significant micronutrients, some studies suggest moderate alcohol consumption may have cardiovascular benefits.",
        "However, these potential benefits should be weighed against the risks associated with alcohol consumption.",
    ],
    "well-tequila-by-cheesecake-factory": [
        "While tequila doesn't offer significant micronutrients or health benefits, some studies suggest that agave-based spirits may have a lower impact on blood sugar compared to other alcohols.",
        "However, these potential benefits don't outweigh the risks of excessive alcohol consumption.",
    ],
    "whiskey": [
        "While whiskey doesn't offer significant micronutrients, some studies suggest moderate consumption may have cardiovascular benefits.",
        "However, these potential benefits should be weighed against the risks associated with alcohol consumption.",
    ],
    "whiskey-86-proof": [
        "While whiskey doesn't offer significant micronutrients, it contains antioxidants that may have some health benefits.",
        "However, these potential benefits don't outweigh the risks associated with alcohol consumption.",
    ],
    "whiskey-by-jack-daniels": [
        "However, some studies suggest moderate alcohol consumption may have cardiovascular benefits.",
    ],
    "white-rum-by-blue-chair-bay": [
        "While white rum doesn't offer significant micronutrients or health benefits, it's important to note that moderate alcohol consumption may have some cardiovascular benefits.",
        "However, these potential benefits should be weighed against the risks associated with alcohol consumption.",
    ],
    "white-table-wine": [
        "Some studies suggest moderate wine consumption may have cardiovascular benefits.",
    ],
    "zinfandel-wine": [
        "Red wine contains polyphenols that may support heart health and provide anti-inflammatory effects.",
        "Red wine also contains resveratrol, an antioxidant with potential health benefits.",
    ],
}  # fmt: skip
# slug: claims in VITAMIN_CLAIMS that the page makes
VITAMINS = {
    "5-hour-energy-shots-extra-strength": ("B6",),
    "5-hour-energy-shots-regular-strength": ("B6",),
    "bitter-melon": ("C", "folate"),
    "bok-choy": ("C",),
    "boysenberries": ("C",),
    "broccoli-rabe": ("C", "B6", "folate"),
    "broccolini": ("C",),
    "brussels-sprouts": ("C",),
    "cactus-pears": ("C",),
    "clementines": ("C",),
    "cloudberries": ("C",),
    "cranberries": ("C",),
    "daikon-radishes": ("C",),
    "gooseberries": ("C",),
    "jalapeno-peppers": ("C",),
    "kiwis": ("C",),
    "kohlrabi": ("C", "B6"),
    "mung-bean-sprouts": ("C", "folate"),
    "okra": ("C", "B6", "folate"),
    "radishes": ("C",),
    "red-cabbage": ("C",),
    "rutabaga": ("C",),
    "shiitake-mushrooms": ("B6",),
    "snow-peas": ("C",),
    "star-fruit": ("C",),
    "tangelos": ("C",),
    "watercress": ("C",),
    "zipfizz-energy-drink-mix": ("C", "B6"),
}  # fmt: skip

SULFORAPHANE = "It also contains sulforaphane, a compound with potential anti-cancer properties."
SUNFLOWER = ("and vitamin B6, which promotes cardiovascular health", "and vitamin B6, which your body needs to use protein")
# slug: ([(old text, new text)], correction note)
OTHER_PAGES = {
    "dirty-martini": ([
        ("Potential benefits include the low carb content and the presence of heart-healthy monounsaturated fats. However, it's crucial",
         "The low carb content is its main advantage on keto. However, it's crucial"),
        ("However, the primary consideration should be the impact of alcohol on overall health and ketosis maintenance.", ALCOHOL_ADVICE),
    ], ALCOHOL_NOTE),
    "draught-stout-beer-by-guinness": ([
        ("It also contains small amounts of B vitamins and antioxidants, which may offer some health benefits when consumed in moderation.", ALCOHOL_ADVICE),
    ], ALCOHOL_NOTE),
    "tequila-by-jose-cuervo": ([
        ("While tequila doesn't offer significant micronutrients or health benefits, some studies suggest that agavins (a type of sugar in agave) may have prebiotic properties. However, most of these are removed during the distillation process.", ALCOHOL_ADVICE),
    ], ALCOHOL_NOTE),
    "zucchini": ([
        ("vitamin C, which can protect against cardiovascular disease, and vitamin B6", "vitamin C and vitamin B6"),
    ], VITAMIN_NOTES[("C",)]),
    "sunflower-seeds": ([SUNFLOWER], VITAMIN_NOTES[("B6",)]),
    "south-forty-sunflower-seeds": ([SUNFLOWER], VITAMIN_NOTES[("B6",)]),
    "cauliflower": ([
        ("Choline is an essential nutrient that most people lack in their diets, and adequate intake [reduces the risk of liver disease](https://www.ncbi.nlm.nih.gov/pubmed/25320186?dopt=Abstract) and [dementia](https://www.ncbi.nlm.nih.gov/pubmed/12917896?dopt=Abstract).",
         f"Choline is an essential nutrient, and [getting too little can damage the liver]({ODS.format('Choline')})."),
    ], "we removed a claim that choline lowers the risk of dementia. The review we linked to found no clear benefit"),
    "peas": ([
        (" and may [protect against some cancers](https://www.ncbi.nlm.nih.gov/pubmed/15117556)", ""),
    ], CANCER_NOTE),
    "100-extra-virgin-olive-oil-by-no-name": ([
        ("various health benefits, including improved heart health and potential anti-cancer properties", "better heart health"),
    ], CANCER_NOTE),
    "cauliflower-with-salt-drained-cooked-boiled": ([
        ("Its anti-inflammatory properties and potential cancer-fighting compounds make it a nutritious addition to any diet, including keto.", CANCER_EVIDENCE),
    ], CANCER_NOTE),
    "cauliflower-with-salt-frozen-drained-cooked-boiled": ([
        ("Its anti-inflammatory properties and potential cancer-fighting compounds make it a nutritious addition to any diet, keto or otherwise.", CANCER_EVIDENCE),
    ], CANCER_NOTE),
    "cooked-broccoli": ([(SULFORAPHANE, CANCER_EVIDENCE)], CANCER_NOTE),
    "cooked-broccoli-fat-not-added-in-cooking": ([(SULFORAPHANE, CANCER_EVIDENCE)], CANCER_NOTE),
    "cooked-broccoli-from-fresh": ([(SULFORAPHANE, CANCER_EVIDENCE)], CANCER_NOTE),
    "cooked-broccoli-from-fresh-fat-added-in-cooking": ([(SULFORAPHANE, CANCER_EVIDENCE)], CANCER_NOTE),
    "cooked-broccoli-from-fresh-fat-not-added-in-cooking": ([(SULFORAPHANE, CANCER_EVIDENCE)], CANCER_NOTE),
    "cooked-broccoli-from-frozen": ([(SULFORAPHANE, CANCER_EVIDENCE)], CANCER_NOTE),
    "fresh-steamed-broccoli-by-ruby-tuesday": ([
        (SULFORAPHANE + " These micronutrients and phytochemicals provide additional health benefits beyond its macronutrient profile, making it a nutritious choice for overall health on a ketogenic diet.", CANCER_EVIDENCE),
    ], CANCER_NOTE),
}  # fmt: skip

# Wording around the removed sentences that would no longer fit.
DRINK_EDITS = {
    "brandy": [("compatibility with the diet and possible relaxation effects", "compatibility with the diet")],
    "cabernet-sauvignon-wine": [
        ("While Cabernet Sauvignon offers some potential health benefits, its carb content makes it", "The carb content of Cabernet Sauvignon makes it"),
    ],
    "red-table-wine": [
        ("rich flavor and potential health benefits when consumed in moderation", "rich flavor"),
        ("A suggested serving is 1-2 glasses (5-10 fl oz) occasionally", "A suggested serving is one 5 fl oz glass occasionally"),
    ],
    "scotch-by-dewars": [("However, there are important considerations. Alcohol can slow", "Alcohol can slow")],
    "sauvignon-blanc-wine": [("Health benefits: ", "Health: ")],
    "vodka": [("However, there are significant drawbacks to consider. Alcohol can slow", "Alcohol can slow")],
    "zinfandel-wine": [("Other benefits: ", "Health: ")],
}  # fmt: skip


def page_edits():
    """Return {slug: ([(old, new)], note)} for every page this migration changes."""
    pages = dict(OTHER_PAGES)
    for slug, (first, *others) in DRINKS.items():
        edits = [(first, ALCOHOL_ADVICE), *((sentence, "") for sentence in others), *DRINK_EDITS.get(slug, [])]
        pages[slug] = (edits, ALCOHOL_NOTE)
    for slug, claims in VITAMINS.items():
        edits = [VITAMIN_CLAIMS[claim] for claim in claims]
        if slug.startswith("5-hour-energy"):
            old, new = VITAMIN_CLAIMS["B6"]
            edits = [(old + ".", new + "." + B6_LIMIT)]
        note = VITAMIN_NOTES[tuple(claim for claim in claims if claim != "folate")]
        pages[slug] = (edits, note + FOLATE_NOTE if "folate" in claims else note)
    return pages


def corrected_body(body, edits, note):
    """Return the new text, or None when the page does not have the text that should be replaced."""
    for old, new in edits:
        if old not in body:
            return None
        body = body.replace(old, new)
    body = re.sub(r"\(Word count: \d+\)\s*$", "", body.rstrip())  # Left over from the text generator.
    body = re.sub(r"(?<=\S) {2,}(?=\S)", " ", body)
    return f"{body.rstrip()}\n\n*Correction, December 27, 2026: {note}.*\n"


def correct_claims(apps, schema_editor):
    product_model = apps.get_model("core", "Product")
    for product in product_model.objects.filter(slug__in=page_edits()):
        body = corrected_body(product.full_description, *page_edits()[product.slug])
        if body is None:
            print(f"\n  Skipped {product.slug}: the text to correct is not on the page.")
            continue
        correction = {"expect": {"full_description": product.full_description}, "full_description": body}
        apply_corrections(product_model, {product.slug: correction}, BACKUP_KEY)


def restore_claims(apps, schema_editor):
    product_model = apps.get_model("core", "Product")
    for product in product_model.objects.filter(slug__in=page_edits()):
        backup = (product.data or {}).get(BACKUP_KEY)
        if backup:
            values = {"full_description": corrected_body(backup["full_description"], *page_edits()[product.slug])}
            restore_corrections(product_model, {product.slug: values}, BACKUP_KEY)


class Migration(migrations.Migration):
    dependencies = [("core", "0012_match_short_answers_to_figures")]

    operations = [migrations.RunPython(correct_claims, restore_claims)]
