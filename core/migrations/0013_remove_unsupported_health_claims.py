# flake8: noqa: E501
"""Remove health claims that the evidence does not support from drink, vegetable, fruit and energy drink pages.

About 50 drink pages told readers that moderate drinking may be good for the heart. Other pages said that vitamin C or
vitamin B6 protects the heart, or that a vegetable fights cancer. Some cited studies did not support the sentence they
were attached to: the dementia link on the cauliflower page goes to a Cochrane review that found no clear benefit.

Sources, read on 2026-12-27 (heart.org, cdc.gov and ods.od.nih.gov block our server, so archived copies from
2026-12-21 to 2026-12-24 were read):
- Alcohol: American Heart Association, "Is drinking alcohol part of a healthy lifestyle?", reviewed 2025-09-30. CDC,
  "About Moderate Alcohol Use", 2025-01-14.
- Vitamins C and B6 and choline: NIH Office of Dietary Supplements, fact sheets for health professionals.
- Cancer: National Cancer Institute, fact sheets on cruciferous vegetables and on antioxidant supplements.

The texts below were read from the live pages on 2026-12-26 UTC. A page that changed since then is left alone.
"""

import re
from datetime import datetime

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
}
VITAMIN_NOTES = {
    ("C",): "we removed a claim that vitamin C can help prevent heart disease. "
    f"[Most trials of vitamin C supplements]({ODS.format('VitaminC')}) give no convincing evidence of that",
    ("B6",): "we removed a claim that vitamin B6 is good for your heart. "
    f"[Trials of B6 supplements]({ODS.format('VitaminB6')}) give little evidence of that",
    ("C", "B6"): "we removed claims that vitamins C and B6 are good for your heart. Trials of supplements give no "
    f"convincing evidence for [vitamin C]({ODS.format('VitaminC')}) and little for [vitamin B6]({ODS.format('VitaminB6')})",
}
B6_LIMIT = (
    f" Taking high doses of B6 for a long time can [damage nerves]({ODS.format('VitaminB6')}), "
    "so the US upper limit for adults is 100 mg a day."
)

# slug: (live updated_at, [sentence that ALCOHOL_ADVICE replaces, other sentences to remove])
DRINKS = {
    "12-year-scotch-by-macallan": ("2024-10-02T19:30:35.598933+00:00", [
        "However, moderate alcohol consumption may have some health benefits, such as potentially reducing the risk of heart disease.",
    ]),
    "black-label-scotch-whisky-by-johnnie-walker": ("2024-10-02T19:30:39.354823+00:00", [
        "It's worth noting that while whisky doesn't provide significant micronutrients, some studies suggest moderate consumption may have cardiovascular benefits.",
        "However, these potential benefits should be weighed against the risks associated with alcohol consumption.",
    ]),
    "blueberry-vodka-by-stolichnaya": ("2024-09-26T08:28:50.312259+00:00", [
        "While there are no significant micronutrients or health benefits, it's worth noting that moderate alcohol consumption may have some cardiovascular benefits.",
        "However, these potential benefits should be weighed against the risks associated with alcohol consumption.",
    ]),
    "bourbon-whiskey-by-makers-mark": ("2024-10-02T19:30:18.455171+00:00", [
        "While Maker's Mark Bourbon doesn't offer significant micronutrients or health benefits, it's important to note that moderate alcohol consumption has been associated with certain cardiovascular benefits in some studies.",
        "However, these potential benefits should be weighed against the risks and individual health goals.",
    ]),
    "brandy": ("2024-10-02T19:31:29.68011+00:00", [
        "Some studies suggest moderate alcohol consumption may have cardiovascular benefits, though this is debated.",
        "However, it's important to remember that any potential health benefits are outweighed by the risks of excessive alcohol consumption.",
    ]),
    "cabernet-sauvignon-wine": ("2024-09-26T08:40:02.782168+00:00", [
        "Potential benefits include the presence of resveratrol, an antioxidant associated with heart health.",
        "Red wine also contains other polyphenols that may offer health benefits.",
    ]),
    "dry-table-wine": ("2024-09-26T08:42:10.987153+00:00", [
        "While not nutritionally dense, red wines may offer some health benefits due to antioxidants like resveratrol.",
        "However, these benefits should be weighed against the potential drawbacks of alcohol consumption on a ketogenic diet.",
    ]),
    "gin": ("2024-09-26T07:20:07.606734+00:00", [
        "While gin doesn't provide significant micronutrients, some studies suggest moderate alcohol consumption may have cardiovascular benefits.",
        "However, these potential benefits should be weighed against the risks associated with alcohol consumption.",
    ]),
    "gold-rum-by-bacardi": ("2024-10-02T19:37:50.455134+00:00", [
        "While Gold Rum doesn't provide significant micronutrients or health benefits, it's worth noting that moderate alcohol consumption has been associated with certain cardiovascular benefits in some studies.",
        "However, these potential benefits should be weighed against the risks of alcohol consumption.",
    ]),
    "handmade-vodka-by-titos": ("2024-09-26T08:25:40.145801+00:00", [
        "While Tito's Vodka doesn't provide significant micronutrients, it's worth noting that moderate alcohol consumption has been associated with certain health benefits in some studies.",
        "However, these potential benefits should be weighed against the risks of alcohol consumption.",
    ]),
    "irish-whiskey-by-jameson": ("2024-10-02T19:30:19.803232+00:00", [
        "While Jameson doesn't offer significant micronutrients or health benefits, it's worth noting that moderate alcohol consumption has been associated with certain cardiovascular benefits in some studies.",
        "However, these potential benefits should be weighed against the risks associated with alcohol consumption.",
    ]),
    "kentucky-straight-bourbon-whiskey-by-woodford-reserve": ("2024-10-02T19:31:13.438081+00:00", [
        "While bourbon doesn't offer significant micronutrients, some studies suggest moderate alcohol consumption may have cardiovascular benefits.",
        "However, these potential benefits should be weighed against the risks associated with alcohol consumption.",
    ]),
    "light-beer": ("2024-09-26T08:41:01.702938+00:00", [
        "While Light Beer doesn't offer significant micronutrients or health benefits, it's worth noting that moderate alcohol consumption has been associated with certain cardiovascular benefits in some studies.",
        "However, these potential benefits should be weighed against the risks of alcohol consumption and its impact on ketosis.",
    ]),
    "macallan-12-single-malt-scotch-by-seasons-52": ("2024-10-02T19:30:56.257432+00:00", [
        "While scotch doesn't provide significant micronutrients, some studies suggest that moderate consumption of certain alcoholic beverages may have cardiovascular benefits.",
        "However, these potential benefits should be weighed against the risks associated with alcohol consumption.",
    ]),
    "malibu-coke-by-malibu": ("2024-10-02T19:38:10.533258+00:00", [
        "While Malibu & Coke doesn't offer significant micronutrients or health benefits for keto dieters, it's worth noting that moderate alcohol consumption may have some cardiovascular benefits for the general population.",
        "However, these potential benefits are outweighed by the drink's high carb content for those strictly following a ketogenic diet.",
    ]),
    "merlot-by-cavit": ("2024-09-26T08:42:50.104744+00:00", [
        "Red wine may offer additional health benefits, such as improved heart health and reduced inflammation, when consumed in moderation.",
        "It may also contain resveratrol, an antioxidant associated with potential health benefits.",
    ]),
    "merlot-wine": ("2024-09-26T08:40:54.08821+00:00", [
        "While it offers some antioxidants, these benefits should be weighed against the potential negative effects of alcohol consumption.",
        "Red wine, including Merlot, contains resveratrol, an antioxidant with potential health benefits.",
    ]),
    "old-fashioned": ("2024-10-02T19:31:02.108839+00:00", [
        "While the Old Fashioned doesn't offer significant health benefits, the bitters used in the cocktail may have some digestive benefits.",
        "However, these potential benefits are outweighed by the drawbacks for most keto dieters.",
    ]),
    "patron-tequila-by-hooters": ("2024-10-02T19:34:24.966125+00:00", [
        "While tequila doesn't offer significant micronutrients, some studies suggest that agave-based spirits may have prebiotic properties.",
        "However, these potential benefits don't outweigh the risks of regular alcohol consumption on a ketogenic diet or overall health.",
    ]),
    "petite-sirah-wine": ("2024-09-26T08:42:41.05938+00:00", [
        "While not a significant source of micronutrients, moderate red wine consumption has been associated with heart health benefits, though these should be weighed against the potential drawbacks of alcohol consumption.",
        "Additionally, red wine contains resveratrol, an antioxidant with potential health benefits.",
    ]),
    "pinot-grigio-by-barefoot": ("2024-09-26T08:41:51.455693+00:00", [
        "While not nutritionally dense, moderate wine consumption has been associated with potential heart health benefits.",
    ]),
    "pinot-gris-grigio-wine": ("2024-09-26T08:40:34.463555+00:00", [
        "Moderate wine consumption has been associated with potential heart health benefits.",
    ]),
    "pinot-noir-wine": ("2024-09-26T08:42:06.659581+00:00", [
        "Benefits for keto dieters: Pinot Noir contains resveratrol, an antioxidant linked to heart health and potential longevity benefits.",
        "It may also help reduce inflammation.",
    ]),
    "raspberry-vodka-by-stolichnaya": ("2024-09-26T08:29:32.167131+00:00", [
        "While there are no significant micronutrients or health benefits to mention, it's worth noting that moderate alcohol consumption may have some cardiovascular benefits.",
        "However, these potential benefits should be weighed against the risks associated with alcohol consumption.",
    ]),
    "red-label-scotch-whisky-by-johnnie-walker": ("2024-10-02T19:30:59.063302+00:00", [
        "While Red Label Scotch Whisky doesn't offer significant micronutrients or health benefits, moderate alcohol consumption has been associated with certain cardiovascular benefits.",
        "However, these potential benefits should be weighed against the risks of alcohol consumption.",
        "It may also serve as a stress-reliever or social lubricant when consumed responsibly.",
    ]),
    "red-table-wine": ("2024-09-26T08:39:24.012366+00:00", [
        "Potential benefits for keto dieters include the presence of resveratrol, an antioxidant linked to heart health and longevity.",
        "Red wine may also help increase HDL (good) cholesterol levels.",
    ]),
    "rose-wine": ("2024-09-26T08:39:48.368158+00:00", [
        "Some studies suggest moderate wine consumption may have heart health benefits.",
    ]),
    "rum": ("2024-10-02T19:37:09.015808+00:00", [
        "While rum doesn't offer significant micronutrients, it's worth noting that some studies suggest moderate alcohol consumption may have potential benefits for heart health and longevity.",
        "Additionally, moderate alcohol consumption may have some cardiovascular benefits.",
        "However, these potential benefits should be weighed against the risks associated with alcohol consumption.",
    ]),
    "rum-90-proof": ("2024-10-02T19:37:26.2589+00:00", [
        "While rum doesn't offer significant micronutrients or health benefits, it's worth noting that moderate alcohol consumption has been associated with certain cardiovascular benefits in some studies.",
        "However, these potential benefits should be weighed against the risks associated with alcohol consumption.",
    ]),
    "rum-and-cola": ("2024-10-02T19:38:46.384286+00:00", [
        "While the drink doesn't offer significant micronutrients or health benefits, it's worth noting that moderate alcohol consumption may have some cardiovascular benefits.",
        "However, these potential benefits should be weighed against the challenges it presents to maintaining ketosis.",
    ]),
    "rusty-nail": ("2024-10-02T19:32:00.352432+00:00", [
        "While the drink doesn't offer significant micronutrients or health benefits, it's worth noting that moderate alcohol consumption may have some cardiovascular benefits.",
        "However, these potential benefits should be weighed against the challenges it poses to maintaining ketosis.",
    ]),
    "sauvignon-blanc-wine": ("2024-09-26T08:39:53.229522+00:00", [
        "Moderate wine consumption has been associated with potential cardiovascular benefits due to its antioxidant content.",
        "However, these benefits should be weighed against the risks of alcohol consumption.",
    ]),
    "scotch-by-dewars": ("2024-10-02T19:30:17.531788+00:00", [
        "While Scotch doesn't offer significant micronutrients, it's worth noting that moderate alcohol consumption has been associated with certain health benefits, such as reduced risk of heart disease.",
        "However, these benefits are outweighed by risks at higher consumption levels.",
        "Potential benefits include social inclusion and stress relief.",
    ]),
    "scotch-whisky-by-buchanans": ("2024-10-02T19:31:24.048886+00:00", [
        "While whisky doesn't provide significant micronutrients, some studies suggest moderate consumption may have cardiovascular benefits.",
        "However, these potential benefits should be weighed against the risks associated with alcohol consumption.",
    ]),
    "silver-tequila-by-patron": ("2024-10-02T19:34:04.759381+00:00", [
        "While tequila doesn't offer significant micronutrients, some studies suggest that agave-based spirits may have prebiotic properties.",
        "However, these potential benefits are outweighed by the risks associated with alcohol consumption.",
    ]),
    "superior-rum-by-bacardi": ("2024-10-02T19:37:06.158528+00:00", [
        "While Superior Rum doesn't offer significant micronutrients or health benefits, it's worth noting that moderate alcohol consumption has been associated with certain cardiovascular benefits in some studies.",
        "However, these potential benefits should be weighed against the risks of alcohol consumption.",
    ]),
    "sweet-dessert-wine": ("2024-09-26T08:40:13.963764+00:00", [
        "While wine contains some antioxidants like resveratrol, the high sugar content of Sweet Dessert Wine outweighs these benefits for keto dieters.",
    ]),
    "tequila": ("2024-10-02T19:33:42.213628+00:00", [
        "While tequila doesn't offer significant micronutrients or health benefits, some studies suggest that moderate alcohol consumption may have cardiovascular benefits.",
        "However, these potential benefits should be weighed against the risks associated with alcohol consumption.",
    ]),
    "tequila-80-proof-by-taco-bell": ("2024-10-02T19:34:18.431047+00:00", [
        "While tequila doesn't offer significant micronutrients or health benefits, some studies suggest that moderate alcohol consumption may have cardiovascular benefits.",
        "However, these potential benefits should be weighed against the risks associated with alcohol consumption.",
    ]),
    "tequila-80-proof-single-by-taco-bell": ("2024-10-02T19:34:45.907822+00:00", [
        "While tequila doesn't offer significant micronutrients, some studies suggest that the agavins (a type of sugar) in tequila may have prebiotic properties, though these are not present in the final distilled product.",
    ]),
    "ultra-light-beer-by-michelob": ("2024-09-26T08:42:16.126249+00:00", [
        "While Ultra Light Beer doesn't offer significant micronutrients or health benefits, it's important to note that moderate alcohol consumption may have some cardiovascular benefits.",
        "However, these potential benefits should be weighed against the risks associated with alcohol consumption.",
    ]),
    "vodka": ("2024-09-26T08:24:59.781377+00:00", [
        "While vodka doesn't offer significant micronutrients or health benefits, it's worth noting that moderate alcohol consumption has been associated with certain cardiovascular benefits in some studies.",
        "However, these potential benefits should be weighed against the risks of alcohol consumption.",
        "Potential benefits include social inclusion and stress relief.",
    ]),
    "well-gin-by-cheesecake-factory": ("2024-09-26T07:22:14.187518+00:00", [
        "While Well Gin doesn't offer significant micronutrients or health benefits, it's worth noting that moderate alcohol consumption has been associated with certain health benefits in some studies.",
        "However, these potential benefits should be weighed against the risks of alcohol consumption.",
    ]),
    "well-scotch-by-cheesecake-factory": ("2024-10-02T19:32:04.272962+00:00", [
        "While Well Scotch doesn't provide significant micronutrients, some studies suggest moderate alcohol consumption may have cardiovascular benefits.",
        "However, these potential benefits should be weighed against the risks associated with alcohol consumption.",
    ]),
    "well-tequila-by-cheesecake-factory": ("2024-10-02T19:34:28.199873+00:00", [
        "While tequila doesn't offer significant micronutrients or health benefits, some studies suggest that agave-based spirits may have a lower impact on blood sugar compared to other alcohols.",
        "However, these potential benefits don't outweigh the risks of excessive alcohol consumption.",
    ]),
    "whiskey": ("2024-10-02T19:30:02.835842+00:00", [
        "While whiskey doesn't offer significant micronutrients, some studies suggest moderate consumption may have cardiovascular benefits.",
        "However, these potential benefits should be weighed against the risks associated with alcohol consumption.",
    ]),
    "whiskey-86-proof": ("2024-10-02T19:30:40.624527+00:00", [
        "While whiskey doesn't offer significant micronutrients, it contains antioxidants that may have some health benefits.",
        "However, these potential benefits don't outweigh the risks associated with alcohol consumption.",
    ]),
    "whiskey-by-jack-daniels": ("2024-10-02T19:30:23.509996+00:00", [
        "However, some studies suggest moderate alcohol consumption may have cardiovascular benefits.",
    ]),
    "white-rum-by-blue-chair-bay": ("2024-10-02T19:38:09.354761+00:00", [
        "While white rum doesn't offer significant micronutrients or health benefits, it's important to note that moderate alcohol consumption may have some cardiovascular benefits.",
        "However, these potential benefits should be weighed against the risks associated with alcohol consumption.",
    ]),
    "white-table-wine": ("2024-09-26T08:39:41.40665+00:00", [
        "Some studies suggest moderate wine consumption may have cardiovascular benefits.",
    ]),
    "zinfandel-wine": ("2024-09-26T08:42:22.971848+00:00", [
        "Red wine contains polyphenols that may support heart health and provide anti-inflammatory effects.",
        "Red wine also contains resveratrol, an antioxidant with potential health benefits.",
    ]),
}  # fmt: skip
# slug: (live updated_at, claims in VITAMIN_CLAIMS that the page makes)
VITAMINS = {
    "5-hour-energy-shots-extra-strength": ("2024-09-26T07:07:27.885479+00:00", ("B6",)),
    "5-hour-energy-shots-regular-strength": ("2024-09-26T07:08:15.004348+00:00", ("B6",)),
    "bitter-melon": ("2024-09-26T07:07:56.939378+00:00", ("C",)),
    "bok-choy": ("2026-12-25T00:09:20.375874+00:00", ("C",)),
    "boysenberries": ("2024-09-26T07:08:14.051505+00:00", ("C",)),
    "broccoli-rabe": ("2026-12-25T00:09:20.37843+00:00", ("C", "B6")),
    "broccolini": ("2026-12-25T00:09:20.381293+00:00", ("C",)),
    "brussels-sprouts": ("2026-12-25T00:09:20.383938+00:00", ("C",)),
    "cactus-pears": ("2024-09-26T07:08:23.286185+00:00", ("C",)),
    "clementines": ("2024-09-26T07:08:09.779421+00:00", ("C",)),
    "cloudberries": ("2024-09-26T07:08:17.289091+00:00", ("C",)),
    "cranberries": ("2024-09-26T07:07:03.222164+00:00", ("C",)),
    "daikon-radishes": ("2026-12-25T00:09:20.388801+00:00", ("C",)),
    "gooseberries": ("2024-09-26T07:07:45.425151+00:00", ("C",)),
    "jalapeno-peppers": ("2024-09-26T07:08:16.48018+00:00", ("C",)),
    "kiwis": ("2024-09-26T07:08:13.495545+00:00", ("C",)),
    "kohlrabi": ("2026-12-25T00:09:20.391326+00:00", ("C", "B6")),
    "mung-bean-sprouts": ("2024-09-26T07:08:14.749821+00:00", ("C",)),
    "okra": ("2024-09-26T07:08:03.572662+00:00", ("C", "B6")),
    "radishes": ("2026-12-25T00:09:20.393889+00:00", ("C",)),
    "red-cabbage": ("2024-09-26T07:08:17.029588+00:00", ("C",)),
    "rutabaga": ("2026-12-25T00:09:20.396288+00:00", ("C",)),
    "shiitake-mushrooms": ("2024-09-26T07:08:29.992523+00:00", ("B6",)),
    "snow-peas": ("2024-09-26T07:08:13.095132+00:00", ("C",)),
    "star-fruit": ("2024-09-26T07:08:19.742148+00:00", ("C",)),
    "tangelos": ("2024-09-26T07:07:17.634933+00:00", ("C",)),
    "watercress": ("2026-12-25T00:09:20.398727+00:00", ("C",)),
    "zipfizz-energy-drink-mix": ("2024-09-26T07:07:54.069801+00:00", ("C", "B6")),
}  # fmt: skip

SULFORAPHANE = "It also contains sulforaphane, a compound with potential anti-cancer properties."
SUNFLOWER = ("and vitamin B6, which promotes cardiovascular health", "and vitamin B6, which your body needs to use protein")
# slug: (live updated_at, [(old text, new text)], correction note)
OTHER_PAGES = {
    "dirty-martini": ("2024-10-02T19:35:28.955585+00:00", [
        ("Potential benefits include the low carb content and the presence of heart-healthy monounsaturated fats. However, it's crucial",
         "The low carb content is its main advantage on keto. However, it's crucial"),
        ("However, the primary consideration should be the impact of alcohol on overall health and ketosis maintenance.", ALCOHOL_ADVICE),
    ], ALCOHOL_NOTE),
    "draught-stout-beer-by-guinness": ("2024-09-26T08:41:49.416117+00:00", [
        ("It also contains small amounts of B vitamins and antioxidants, which may offer some health benefits when consumed in moderation.", ALCOHOL_ADVICE),
    ], ALCOHOL_NOTE),
    "tequila-by-jose-cuervo": ("2024-10-02T19:33:57.513365+00:00", [
        ("While tequila doesn't offer significant micronutrients or health benefits, some studies suggest that agavins (a type of sugar in agave) may have prebiotic properties. However, most of these are removed during the distillation process.", ALCOHOL_ADVICE),
    ], ALCOHOL_NOTE),
    "zucchini": ("2024-09-26T07:08:31.338149+00:00", [
        ("vitamin C, which can protect against cardiovascular disease, and vitamin B6", "vitamin C and vitamin B6"),
    ], VITAMIN_NOTES[("C",)]),
    "sunflower-seeds": ("2024-09-26T07:07:30.501484+00:00", [SUNFLOWER], VITAMIN_NOTES[("B6",)]),
    "south-forty-sunflower-seeds": ("2024-09-26T07:08:18.076307+00:00", [SUNFLOWER], VITAMIN_NOTES[("B6",)]),
    "cauliflower": ("2024-09-26T07:08:18.879113+00:00", [
        ("Choline is an essential nutrient that most people lack in their diets, and adequate intake [reduces the risk of liver disease](https://www.ncbi.nlm.nih.gov/pubmed/25320186?dopt=Abstract) and [dementia](https://www.ncbi.nlm.nih.gov/pubmed/12917896?dopt=Abstract).",
         f"Choline is an essential nutrient, and [getting too little can damage the liver]({ODS.format('Choline')})."),
    ], "we removed a claim that choline lowers the risk of dementia. The review we linked to found no clear benefit"),
    "peas": ("2024-09-26T07:08:35.882581+00:00", [
        (" and may [protect against some cancers](https://www.ncbi.nlm.nih.gov/pubmed/15117556)", ""),
    ], CANCER_NOTE),
    "100-extra-virgin-olive-oil-by-no-name": ("2024-09-30T07:32:52.187506+00:00", [
        ("various health benefits, including improved heart health and potential anti-cancer properties", "better heart health"),
    ], CANCER_NOTE),
    "cauliflower-with-salt-drained-cooked-boiled": ("2024-09-30T07:43:52.642977+00:00", [
        ("Its anti-inflammatory properties and potential cancer-fighting compounds make it a nutritious addition to any diet, including keto.", CANCER_EVIDENCE),
    ], CANCER_NOTE),
    "cauliflower-with-salt-frozen-drained-cooked-boiled": ("2024-09-30T07:45:03.385435+00:00", [
        ("Its anti-inflammatory properties and potential cancer-fighting compounds make it a nutritious addition to any diet, keto or otherwise.", CANCER_EVIDENCE),
    ], CANCER_NOTE),
    "cooked-broccoli": ("2024-09-26T08:29:32.107758+00:00", [(SULFORAPHANE, CANCER_EVIDENCE)], CANCER_NOTE),
    "cooked-broccoli-fat-not-added-in-cooking": ("2024-09-26T08:25:19.637271+00:00", [(SULFORAPHANE, CANCER_EVIDENCE)], CANCER_NOTE),
    "cooked-broccoli-from-fresh": ("2024-09-26T08:26:34.156345+00:00", [(SULFORAPHANE, CANCER_EVIDENCE)], CANCER_NOTE),
    "cooked-broccoli-from-fresh-fat-added-in-cooking": ("2024-09-26T08:28:25.346346+00:00", [(SULFORAPHANE, CANCER_EVIDENCE)], CANCER_NOTE),
    "cooked-broccoli-from-fresh-fat-not-added-in-cooking": ("2024-09-26T08:29:22.409082+00:00", [(SULFORAPHANE, CANCER_EVIDENCE)], CANCER_NOTE),
    "cooked-broccoli-from-frozen": ("2024-09-26T08:27:42.009286+00:00", [(SULFORAPHANE, CANCER_EVIDENCE)], CANCER_NOTE),
    "fresh-steamed-broccoli-by-ruby-tuesday": ("2024-09-26T08:32:03.063222+00:00", [
        (SULFORAPHANE + " These micronutrients and phytochemicals provide additional health benefits beyond its macronutrient profile, making it a nutritious choice for overall health on a ketogenic diet.", CANCER_EVIDENCE),
    ], CANCER_NOTE),
}  # fmt: skip

# Wording around the removed sentences that would no longer fit.
DRINK_EDITS = {
    "brandy": [("compatibility with the diet and possible relaxation effects", "compatibility with the diet")],
    "cabernet-sauvignon-wine": [
        ("While Cabernet Sauvignon offers some potential health benefits, its carb content makes it", "The carb content of Cabernet Sauvignon makes it"),
    ],
    "red-table-wine": [("rich flavor and potential health benefits when consumed in moderation", "rich flavor")],
    "scotch-by-dewars": [("However, there are important considerations. Alcohol can slow", "Alcohol can slow")],
    "sauvignon-blanc-wine": [("Health benefits: ", "Health: ")],
    "vodka": [("However, there are significant drawbacks to consider. Alcohol can slow", "Alcohol can slow")],
    "zinfandel-wine": [("Other benefits: ", "Health: ")],
}  # fmt: skip


def page_edits():
    """Return {slug: (updated_at, [(old, new)], note)} for every page this migration changes."""
    pages = dict(OTHER_PAGES)
    for slug, (updated_at, (first, *others)) in DRINKS.items():
        edits = [(first, ALCOHOL_ADVICE), *((sentence, "") for sentence in others), *DRINK_EDITS.get(slug, [])]
        pages[slug] = (updated_at, edits, ALCOHOL_NOTE)
    for slug, (updated_at, vitamins) in VITAMINS.items():
        edits = [VITAMIN_CLAIMS[vitamin] for vitamin in vitamins]
        if slug.startswith("5-hour-energy"):
            old, new = VITAMIN_CLAIMS["B6"]
            edits = [(old + ".", new + "." + B6_LIMIT)]
        pages[slug] = (updated_at, edits, VITAMIN_NOTES[vitamins])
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
    for slug, (updated_at, edits, note) in page_edits().items():
        product = product_model.objects.filter(slug=slug).first()
        if product is None:
            continue
        body = corrected_body(product.full_description, edits, note)
        if body is None:
            print(f"\n  Skipped {slug}: the text to correct is not on the page.")
            continue
        correction = {"expect": {"updated_at": datetime.fromisoformat(updated_at)}, "full_description": body}
        apply_corrections(product_model, {slug: correction}, BACKUP_KEY)


def restore_claims(apps, schema_editor):
    product_model = apps.get_model("core", "Product")
    for slug, (_, edits, note) in page_edits().items():
        product = product_model.objects.filter(slug=slug).first()
        backup = ((product and product.data) or {}).get(BACKUP_KEY)
        if backup:
            values = {"full_description": corrected_body(backup["full_description"], edits, note)}
            restore_corrections(product_model, {slug: values}, BACKUP_KEY)


class Migration(migrations.Migration):
    dependencies = [("core", "0012_match_short_answers_to_figures")]

    operations = [migrations.RunPython(correct_claims, restore_claims)]
