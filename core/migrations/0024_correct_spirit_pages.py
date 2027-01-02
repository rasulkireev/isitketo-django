# flake8: noqa: E501
"""Rewrite 37 pages about plain spirits. Most of them said that the drink does not affect ketosis or blood sugar.

Sources, read on 2027-01-02:
- Carbs, calories and alcohol: USDA FoodData Central, SR Legacy and FNDDS 2021-2023. The record number is in each link.
  US drinks are 14 g of alcohol (NIAAA). FNDDS counts 30 g per fl oz.
- Brand figures and strengths: each producer's own site, linked on the page. Where a page says "our record", the figure
  is the one the page already had. The pour sizes are worked out from the calories in that record.
- Drinking limits: CDC, "About Moderate Alcohol Use" (January 2025). Low blood sugar: MedlinePlus 000968.
- Fat burning: Siler 1999 (PMID 10539756), 8 men. Ketosis: see migration 0023. We found no study that measured it in people on a keto diet before and after a drink.
"""

import re
from dataclasses import dataclass
from datetime import datetime

from django.db import migrations

from core.content_corrections import apply_corrections, restore_corrections

BACKUP_KEY = "before_0024_correction"
USDA = "https://fdc.nal.usda.gov/food-details/{}/nutrients"
CDC = "https://www.cdc.gov/alcohol/about-alcohol-use/moderate-alcohol-use.html"
DIABETES = "https://medlineplus.gov/ency/patientinstructions/000968.htm"
FAT_BURNING = "https://pubmed.ncbi.nlm.nih.gov/10539756/"
GRAMS_PER_US_DRINK = 14

# Proof: USDA ID, then carbs, calories and grams of alcohol per 100 g.
STRENGTHS = {
    80: (174815, 0, 231, 33.4),
    86: (171919, 0.1, 250, 36.0),
    90: (171920, 0, 263, 37.9),
    100: (173664, 0, 295, 42.5),
}
POURS = [("1 fl oz", 27.8), ("1.5 fl oz", 42)]

TONIC = f"Soda water and zero-sugar tonic add little or no carbs. Six fl oz of [regular tonic]({USDA.format(171869)}) adds 16 g."
COLA = f"Water, ice, soda water and zero-sugar soda add little or no carbs. Six fl oz of [regular cola]({USDA.format(174852)}) adds 19 g."
MIXERS = {"vodka": TONIC, "gin": TONIC, "tequila": TONIC, "rum": COLA, "whisky": COLA, "brandy": COLA}
SWEET = {
    "vodka": "Regular tonic and juice add sugar.",
    "gin": "Regular tonic adds sugar.",
    "tequila": "Margarita mix and juice add sugar.",
    "rum": "Cola and juice add sugar.",
    "whisky": "Cola and other sweet mixers add sugar.",
    "brandy": "Fruit brandies often have added sugar.",
}

NO_STUDY = "We found no study that tested this in people on a keto diet."
LOW_SUGAR = "alcohol can lower blood sugar"
FIXED = {
    "both": f"this page used to say that this drink does not affect ketosis or blood sugar. {NO_STUDY} We know that {LOW_SUGAR}.",
    "ketosis": f"this page used to suggest that this drink does not affect ketosis. {NO_STUDY}",
    "blood": f"this page used to say that this drink does not directly affect blood sugar. In fact, {LOW_SUGAR}.",
    "citron": "this page used to give 100 calories for 1 fl oz. That is too many for a vodka of normal strength.",
    "pour": "this page used to give the wrong size for the calories it listed.",
    "hooters": "this page used to guess a 1.5 fl oz serving for 80 calories. That many calories match about 1.25 fl oz.",
    "general": "we replaced what this page said about ketosis and serving size.",
}


@dataclass
class Spirit:
    slug: str
    updated_at: str
    rating: int
    kind: str
    fixed: str
    name: str
    intro: str
    proofs: tuple
    extra: str

    def rows(self):
        for proof in self.proofs:
            fdc_id, carbs, calories, alcohol = STRENGTHS[proof]
            for amount, weight in POURS:
                net = "less than 0.1 g" if carbs else "0 g"
                drinks = weight * alcohol / 100 / GRAMS_PER_US_DRINK
                label = f"[{proof} proof]({USDA.format(fdc_id)}), {amount}"
                yield f"| {label} | {net} | {weight * calories / 100:.0f} | {drinks:.1f} |"

    @property
    def short_description(self):
        carbs = "0 g of carbs" if self.proofs[-1] != 86 else "almost no carbs"
        if self.fixed == "citron":
            return (
                f"{self.name} should fit keto. Our record lists 0 g of carbs, but check the bottle. {SWEET[self.kind]}"
            )
        return f"{self.name} fits keto. It has {carbs} in a 1.5 fl oz shot. {SWEET[self.kind]}"

    @property
    def full_description(self):
        table = "\n".join(self.rows())
        extra = f"{self.extra}\n\n" if self.extra else ""
        text = f"""{self.intro}

These are USDA's averages for plain spirits. The last column counts US standard drinks of 14 g of alcohol:

| Strength and amount | Net carbs | Calories | US drinks |
|---|---|---|---|
{table}

The calories come from the alcohol.

### What can you mix it with?

{MIXERS[self.kind]}

{extra}### How much fits?

Alcohol is the limit here, not carbs. The CDC says to stop at [one drink in a day for women and two for men]({CDC}). It also says that even moderate drinking may raise your risk of death and chronic disease, compared with not drinking. Do not drink if you are or might be pregnant, are under 21, are recovering from alcohol use disorder, or cannot control how much you drink. The same goes for some medical conditions, such as some liver diseases, and for medicine that interacts with alcohol. If you do not drink now, do not start.

Alcohol [slows fat burning]({FAT_BURNING}) for some hours. Its effect on ketosis in people on a keto diet has not been well tested. It can also cause [low blood sugar]({DIABETES}), most of all on an empty stomach. The risk can last for hours after the last drink. Sweet mixers can raise blood sugar. Some diabetes medicines make a low more likely, so if you have diabetes, ask your care team before you drink. Read more about [how much alcohol you can drink on keto](/blog/how-much-alcohol-can-you-drink-on-keto).

*Correction, January 2, 2027: {FIXED[self.fixed]}*
"""
        return re.sub(r"\(USDA:(\d+)\)", lambda match: f"({USDA.format(match[1])})", text)


SPIRITS = [
    Spirit(
        slug="12-year-scotch-by-macallan",
        updated_at="2026-12-27T00:09:24.215576+00:00",
        rating=3,
        kind="whisky",
        fixed="ketosis",
        name="The Macallan 12 Year",
        intro="The Macallan 12 Year is a single malt Scotch whisky. Plain Scotch has almost no carbs.",
        proofs=(80, 86),
        extra="""### Why two strengths?

We could not open the producer's site to check how strong this bottle is. Look at the label: 40% alcohol is 80 proof, and 43% is 86 proof.""",
    ),
    Spirit(
        slug="macallan-12-single-malt-scotch-by-seasons-52",
        updated_at="2026-12-27T00:09:24.311876+00:00",
        rating=3,
        kind="whisky",
        fixed="both",
        name="The Macallan 12",
        intro="This is The Macallan 12, a single malt Scotch whisky, as served at Seasons 52. Plain Scotch has almost no carbs.",
        proofs=(80, 86),
        extra="""### How big is the pour at Seasons 52?

Our record lists 140 calories and 0 g of carbs, but not the size. That many calories match about 2 fl oz at 86 proof, which is about 1.4 US drinks. That is already more than the CDC's daily limit for women. Ask for the size if you count drinks.""",
    ),
    Spirit(
        slug="brandy",
        updated_at="2026-12-27T00:09:24.307501+00:00",
        rating=3,
        kind="brandy",
        fixed="both",
        name="Plain brandy",
        intro="Brandy is distilled from wine or fermented fruit. Plain brandy, including [cognac and applejack](USDA:2710699), has 0 g of carbs.",
        proofs=(80,),
        extra="""### Is blackberry or cherry brandy keto?

Often not. Many bottles sold as fruit brandy are sweetened, more like a [liqueur](USDA:2710623), which has about 15 g of carbs in 1.5 fl oz on average. Check for added sugar. Cocktails can be sweet too: a [Brandy Alexander](USDA:2710627) has about 17 g of carbs in 3 fl oz.""",
    ),
    Spirit(
        slug="citron-vodka-by-absolut",
        updated_at="2024-09-26T08:28:14.863346+00:00",
        rating=3,
        kind="vodka",
        fixed="citron",
        name="Absolut Citron",
        intro="Absolut Citron is a lemon-flavored vodka. Our record lists 0 g of carbs, but we could not open the producer's site to check it. The figures below apply if the bottle says 40% alcohol, which is 80 proof.",
        proofs=(80,),
        extra="""### Do all lemon vodkas have no carbs?

No. Some flavored vodkas have only flavoring, and others have added sugar. Words such as "lemonade" on the label are a reason to check.""",
    ),
    Spirit(
        slug="gold-rum-by-bacardi",
        updated_at="2026-12-27T00:20:19.406173+00:00",
        rating=3,
        kind="rum",
        fixed="both",
        name="Bacardi Gold",
        intro="Bacardi Gold is a plain aged rum. Our record lists 0 g of carbs, the same as USDA lists for plain rum.",
        proofs=(80,),
        extra="""### Which Bacardi bottles have sugar?

Check the flavored ones. Our records list about 2 g of carbs in 1 fl oz of [Bacardi Limón](/limon-by-bacardi), and 3.5 g in 1.5 fl oz of the [coconut rum](/coconut-rum-by-bacardi).""",
    ),
    Spirit(
        slug="handmade-vodka-by-titos",
        updated_at="2026-12-27T00:09:24.201473+00:00",
        rating=4,
        kind="vodka",
        fixed="blood",
        name="Tito's Handmade Vodka",
        intro="Tito's is a plain vodka made from corn. The producer lists [98 calories in 1.5 fl oz](https://www.titosvodka.com/contact-faqs), close to USDA's figure for any vodka of this strength.",
        proofs=(80,),
        extra="""### Is Tito's gluten-free?

Yes. It is made from corn, and the producer says that it is [certified gluten-free](https://www.titosvodka.com/contact-faqs).""",
    ),
    Spirit(
        slug="vodka-by-titos",
        updated_at="2024-09-26T08:26:20.474233+00:00",
        rating=4,
        kind="vodka",
        fixed="both",
        name="Tito's vodka",
        intro="Tito's is a plain vodka made from corn. The producer lists [98 calories in 1.5 fl oz](https://www.titosvodka.com/contact-faqs), close to USDA's figure for any vodka of this strength.",
        proofs=(80,),
        extra="""### Is Tito's gluten-free?

Yes. It is made from corn, and the producer says that it is [certified gluten-free](https://www.titosvodka.com/contact-faqs).""",
    ),
    Spirit(
        slug="rum-80-proof-by-taco-bell",
        updated_at="2024-10-02T19:37:27.518808+00:00",
        rating=3,
        kind="rum",
        fixed="pour",
        name="Plain 80 proof rum",
        intro="Some Taco Bell Cantina restaurants serve alcohol. Plain 80 proof rum has 0 g of carbs.",
        proofs=(80,),
        extra="""### How big is the pour?

Our record lists 70 calories. That matches about 1.1 fl oz, not a full 1.5 fl oz shot. If it comes in a frozen drink or soda, the mixer can add a lot of sugar.""",
    ),
    Spirit(
        slug="rum-80-proof-single-by-taco-bell",
        updated_at="2024-10-02T19:37:51.957428+00:00",
        rating=3,
        kind="rum",
        fixed="pour",
        name="Plain 80 proof rum",
        intro="Some Taco Bell Cantina restaurants serve alcohol. Plain 80 proof rum has 0 g of carbs.",
        proofs=(80,),
        extra="""### How big is a single?

Our record lists 120 calories for a single. That matches about 1.9 fl oz, or 1.2 US drinks. That is already more than the CDC's daily limit for women. If it comes in a frozen drink or soda, the mixer can add a lot of sugar.""",
    ),
    Spirit(
        slug="rum-80-proof-double-by-taco-bell",
        updated_at="2024-10-02T19:38:28.122603+00:00",
        rating=3,
        kind="rum",
        fixed="ketosis",
        name="Plain 80 proof rum",
        intro="Some Taco Bell Cantina restaurants serve alcohol. Plain 80 proof rum has 0 g of carbs, also in a double.",
        proofs=(80,),
        extra="""### How big is a double?

Our record lists 250 calories for a double. That matches about 3.9 fl oz, or 2.6 US drinks. That is more than the CDC's daily limit for women and for men.""",
    ),
    Spirit(
        slug="tequila-80-proof-by-taco-bell",
        updated_at="2026-12-27T00:09:24.317479+00:00",
        rating=3,
        kind="tequila",
        fixed="pour",
        name="Plain 80 proof tequila",
        intro="Some Taco Bell Cantina restaurants serve alcohol. Plain 80 proof tequila has 0 g of carbs.",
        proofs=(80,),
        extra="""### How big is the pour?

Our record lists 70 calories. That matches about 1.1 fl oz, not a full 1.5 fl oz shot. If it comes in a frozen drink or soda, the mixer can add a lot of sugar.""",
    ),
    Spirit(
        slug="tequila-80-proof-single-by-taco-bell",
        updated_at="2026-12-27T00:09:24.356407+00:00",
        rating=3,
        kind="tequila",
        fixed="both",
        name="Plain 80 proof tequila",
        intro="Some Taco Bell Cantina restaurants serve alcohol. Plain 80 proof tequila has 0 g of carbs.",
        proofs=(80,),
        extra="""### How big is a single?

Our record lists 120 calories for a single. That matches about 1.9 fl oz, or 1.2 US drinks. That is already more than the CDC's daily limit for women. If it comes in a frozen drink or soda, the mixer can add a lot of sugar.""",
    ),
    Spirit(
        slug="rum-90-proof",
        updated_at="2026-12-27T00:09:24.327292+00:00",
        rating=3,
        kind="rum",
        fixed="ketosis",
        name="Plain 90 proof rum",
        intro="Rum of 90 proof is 45% alcohol, stronger than the usual 80 proof. Plain rum has 0 g of carbs at any strength.",
        proofs=(80, 90),
        extra="""### What changes with a stronger rum?

Not the carbs. A 1.5 fl oz shot at 90 proof has about 13 more calories than one at 80 proof, and it counts as a little more than one drink.""",
    ),
    Spirit(
        slug="scotch-by-dewars",
        updated_at="2026-12-27T00:09:24.287058+00:00",
        rating=4,
        kind="whisky",
        fixed="both",
        name="Dewar's Scotch",
        intro="Dewar's is a blended Scotch whisky. The producer says that it has [no fat, sugar or carbohydrates](https://www.dewars.com/us/en/faq/).",
        proofs=(80,),
        extra="",
    ),
    Spirit(
        slug="scotch-whisky-by-buchanans",
        updated_at="2026-12-27T00:09:24.341939+00:00",
        rating=4,
        kind="whisky",
        fixed="both",
        name="Buchanan's Scotch",
        intro="Buchanan's is a blended Scotch whisky. Our record lists 0 g of carbs. We found no nutrition figures on the producer's site.",
        proofs=(80,),
        extra="""### What about the flavored Buchanan's bottles?

Do not assume that they have no carbs. We could not find figures for them, and flavored whisky drinks often have added sugar.""",
    ),
    Spirit(
        slug="silver-tequila-by-patron",
        updated_at="2026-12-27T00:09:24.349022+00:00",
        rating=3,
        kind="tequila",
        fixed="both",
        name="Patrón Silver",
        intro="Patrón Silver is a tequila made from 100% agave. The producer lists [0 g of carbs and 98 calories in 1.5 fl oz](https://www.patrontequila.com/faqs.html), with no added sugar.",
        proofs=(80,),
        extra="""### Do all tequilas have no added sugar?

No. Patrón says that [tequilas can have added sugars](https://www.patrontequila.com/faqs.html), although its own do not. Liqueurs are a different product, even when a tequila brand makes them.""",
    ),
    Spirit(
        slug="patron-tequila-by-hooters",
        updated_at="2026-12-27T00:09:24.289421+00:00",
        rating=3,
        kind="tequila",
        fixed="hooters",
        name="Patrón tequila",
        intro="Patrón is a tequila made from 100% agave. The producer lists [0 g of carbs and 98 calories in 1.5 fl oz](https://www.patrontequila.com/faqs.html), with no added sugar.",
        proofs=(80,),
        extra="""### How big is the pour at Hooters?

Our record lists 80 calories. That matches about 1.25 fl oz, a little less than a standard 1.5 fl oz drink.""",
    ),
    Spirit(
        slug="tequila",
        updated_at="2026-12-27T00:09:24.345466+00:00",
        rating=4,
        kind="tequila",
        fixed="both",
        name="Plain tequila",
        intro="Tequila is distilled from blue agave. The agave sugar turns into alcohol, so plain tequila has 0 g of carbs.",
        proofs=(80,),
        extra="""### Does the kind of tequila matter?

Not much for carbs. Blanco, reposado and añejo differ mainly in how long they age. Some tequilas have sweetener added. The producer of Patrón says that [tequilas can have added sugars](https://www.patrontequila.com/faqs.html), although its own do not. Flavored tequilas are more likely to have sugar, so check the bottle.

### Is a margarita keto?

Usually not. A 4 fl oz [margarita](USDA:2710638) has about 19 g of carbs from the sweet ingredients. USDA's typical drink is larger, about 7.5 fl oz, with 36 g. Tequila with soda water and a squeeze of lime avoids most of that.""",
    ),
    Spirit(
        slug="tequila-by-don-julio",
        updated_at="2024-10-02T19:33:55.908016+00:00",
        rating=3,
        kind="tequila",
        fixed="ketosis",
        name="Don Julio tequila",
        intro="Don Julio is a tequila made from blue agave. Our record lists 0 g of carbs and 97 calories in 1.5 fl oz, which matches USDA's figures for plain spirits.",
        proofs=(80,),
        extra="",
    ),
    Spirit(
        slug="tequila-by-jose-cuervo",
        updated_at="2026-12-27T00:09:24.217983+00:00",
        rating=4,
        kind="tequila",
        fixed="ketosis",
        name="Plain Jose Cuervo tequila",
        intro="Jose Cuervo is a tequila brand. Our record lists 0 g of carbs for the plain tequila. We could not open the producer's site to check it.",
        proofs=(80,),
        extra="""### Are Jose Cuervo margaritas keto?

Do not assume so. Ready-to-drink margaritas and margarita mixes usually contain sugar. On average, a 4 fl oz [margarita](USDA:2710638) has about 19 g of carbs. USDA's typical drink is larger, about 7.5 fl oz, with 36 g.""",
    ),
    Spirit(
        slug="vodka-by-absolut",
        updated_at="2024-09-26T08:26:52.986901+00:00",
        rating=3,
        kind="vodka",
        fixed="both",
        name="Plain Absolut vodka",
        intro="Absolut is a plain vodka from Sweden. Our record lists 0 g of carbs, the same as USDA lists for any plain vodka.",
        proofs=(80,),
        extra="""### Are flavored Absolut vodkas keto?

We could not open the producer's site to check them. Our record for [Absolut Citron](/citron-vodka-by-absolut) lists 0 g of carbs. Canned drinks and premixed cocktails are different and can have sugar.""",
    ),
    Spirit(
        slug="vodka-by-grey-goose",
        updated_at="2024-09-26T08:27:42.638101+00:00",
        rating=3,
        kind="vodka",
        fixed="both",
        name="Grey Goose",
        intro="Grey Goose is a plain vodka made from wheat in France. The producer lists [0 g of carbs and 98 calories in 1.5 fl oz](https://www.greygoose.com/faqs.html).",
        proofs=(80,),
        extra="""### Are flavored Grey Goose vodkas keto?

Yes. The producer says that the flavored vodkas also have [0 g of carbs and no added sugar](https://www.greygoose.com/faqs.html). Grey Goose Essences have 0 g of carbs too, with 73 calories in 1.5 fl oz, because they are only 30% alcohol.""",
    ),
    Spirit(
        slug="vodka-by-ketel-one",
        updated_at="2024-09-26T08:27:20.18873+00:00",
        rating=3,
        kind="vodka",
        fixed="ketosis",
        name="Plain Ketel One vodka",
        intro="Ketel One is a plain vodka from the Netherlands, at [40% alcohol](https://www.ketelone.com/vodkas/ketel-one-vodka). Our record lists 0 g of carbs, the same as USDA lists for any plain vodka.",
        proofs=(80,),
        extra="""### What about flavored Ketel One?

The producer lists [0 g of carbs and 73 calories in 1.5 fl oz](https://www.ketelone.com/vodkas/ketel-one-botanical-grapefruit-rose) for Ketel One Botanical, which is 30% alcohol. We found no carb figures for Citroen or Oranje. Check the label on canned and premixed drinks.""",
    ),
    Spirit(
        slug="vodka-by-luksusowa",
        updated_at="2024-09-26T08:30:50.354088+00:00",
        rating=4,
        kind="vodka",
        fixed="both",
        name="Luksusowa",
        intro="Luksusowa is a Polish vodka made from potatoes. It has 0 g of carbs, because the starch does not pass into the distilled vodka.",
        proofs=(80,),
        extra="""### Does potato vodka have more carbs than wheat or corn vodka?

No. Plain vodka has 0 g of carbs whether it is made from potatoes, wheat or corn. A [potato](/potatoes) is high in carbs, but the vodka is not.""",
    ),
    Spirit(
        slug="vodka-by-skyy",
        updated_at="2026-12-27T00:09:24.10507+00:00",
        rating=4,
        kind="vodka",
        fixed="both",
        name="Plain Skyy vodka",
        intro="Skyy is a plain vodka from the US. Our record lists 0 g of carbs, the same as USDA lists for any plain vodka. We found no nutrition figures on the producer's site.",
        proofs=(80,),
        extra="""### Are flavored Skyy vodkas keto?

We do not know, because we found no carb figures for them. Some flavored vodkas have added sugar, so check the bottle.""",
    ),
    Spirit(
        slug="vodka-by-smirnoff",
        updated_at="2024-09-26T08:25:17.71156+00:00",
        rating=4,
        kind="vodka",
        fixed="both",
        name="Plain Smirnoff vodka",
        intro="Plain Smirnoff is sold in several strengths. [No. 21 is 40% alcohol](https://www.smirnoff.com/en-us/products/vodkas-and-flavors/smirnoff-no-21-vodka), or 80 proof, and [No. 57 is 50%](https://www.smirnoff.com/en-us/products/vodkas-and-flavors/smirnoff-no-57-vodka), or 100 proof. Plain vodka has 0 g of carbs at both.",
        proofs=(80, 100),
        extra="""### Is Smirnoff Ice the same thing?

No. Smirnoff Ice is a separate ready-to-drink product, so these figures do not apply to it. Check the can or bottle. Flavored Smirnoff vodkas can differ from the plain one too.""",
    ),
    Spirit(
        slug="vodka-by-svedka",
        updated_at="2024-09-26T08:27:55.756805+00:00",
        rating=4,
        kind="vodka",
        fixed="both",
        name="Plain Svedka vodka",
        intro="Svedka is a plain vodka at [40% alcohol](https://svedka.com/), which is 80 proof. Our record lists 0 g of carbs, the same as USDA lists for any plain vodka.",
        proofs=(80,),
        extra="""### What about other Svedka drinks?

The canned [Svedka Vodka Water](https://svedka.com/) lists 0 g of carbs and 90 calories in 12 fl oz. The flavored vodkas are 70 proof. We found no carb figures for them or for the ready-to-serve cocktails, so check the label.""",
    ),
    Spirit(
        slug="whiskey-86-proof",
        updated_at="2026-12-27T00:09:24.335026+00:00",
        rating=4,
        kind="whisky",
        fixed="both",
        name="Plain 86 proof whiskey",
        intro="Whiskey of 86 proof is 43% alcohol, a little stronger than the usual 80 proof. Plain whiskey has almost no carbs.",
        proofs=(80, 86),
        extra="""### Is honey or apple whiskey keto?

Check first, because these are often mixed with a sweet liqueur. Plain whiskey has almost no carbs, but Jack Daniel's lists [5 g in 1.5 fl oz of its honey version and 4 g in the apple one](https://nutrition.brown-forman.com/en-us/jack_daniels).""",
    ),
    Spirit(
        slug="white-rum-by-blue-chair-bay",
        updated_at="2026-12-27T00:20:19.399715+00:00",
        rating=4,
        kind="rum",
        fixed="ketosis",
        name="Blue Chair Bay White Rum",
        intro="Blue Chair Bay White Rum is a plain rum. The producer lists [0 g of carbs and 96 calories in 1.5 fl oz](https://bluechairbayrum.com/faq).",
        proofs=(80,),
        extra="""### Which Blue Chair Bay rums have carbs?

All the flavored ones. These are [the producer's figures](https://bluechairbayrum.com/faq) for 1.5 fl oz:

| Rum | Carbs |
|---|---|
| White | 0 g |
| Spiced | 0.5 g |
| Banana | 6 g |
| Coconut | 7 g |
| Vanilla | 8 g |
| Banana Rum Cream | 8 g |
| Mocha Rum Cream | 8 g |
| Mango Rum Cream | 8.6 g |
| Pineapple Rum Cream | 9 g |
| Coconut Spiced Rum Cream | 9 g |
| Key Lime Rum Cream | 11 g |

For Spiced, Coconut and Banana Rum Cream, the producer lists more sugar than carbs, so the true carbs may be higher.""",
    ),
    Spirit(
        slug="bourbon-whiskey-by-makers-mark",
        updated_at="2026-12-27T00:09:24.291831+00:00",
        rating=4,
        kind="whisky",
        fixed="ketosis",
        name="Maker's Mark",
        intro="Maker's Mark is a bourbon at [90 proof](https://www.makersmark.com/our-bourbon/makers-mark), which is 45% alcohol. Our record lists 0 g of carbs, the same as USDA lists for spirits of this strength.",
        proofs=(90,),
        extra="""### Are the other Maker's Mark bottles different?

Mainly in strength. Maker's Mark 101 is 101 proof, and Cask Strength is stronger than the standard bottle. A stronger shot has more calories and more alcohol. Even a standard 1.5 fl oz shot of Maker's Mark is 1.1 US drinks.""",
    ),
    Spirit(
        slug="kentucky-straight-bourbon-whiskey-by-woodford-reserve",
        updated_at="2026-12-27T00:09:24.309564+00:00",
        rating=3,
        kind="whisky",
        fixed="ketosis",
        name="Woodford Reserve",
        intro="Woodford Reserve is a bourbon at [45.2% alcohol](https://www.woodfordreserve.com/our-whiskey/bourbon/), which is about 90 proof. The producer lists [0 g of carbs and 110 calories in 1.5 fl oz](https://nutrition.brown-forman.com/en-us/woodford_reserve).",
        proofs=(90,),
        extra="",
    ),
    Spirit(
        slug="red-label-scotch-whisky-by-johnnie-walker",
        updated_at="2026-12-27T00:09:24.33868+00:00",
        rating=4,
        kind="whisky",
        fixed="ketosis",
        name="Johnnie Walker Red Label",
        intro="Johnnie Walker Red Label is a blended Scotch whisky at [40% alcohol](https://www.johnniewalker.com/en-us/our-whisky/core-range/johnnie-walker-red-label). Our record lists 0 g of carbs, the same as USDA lists for plain spirits of this strength.",
        proofs=(80,),
        extra="""### Is Red Label different from Black Label for keto?

No. [Black Label](/black-label-scotch-whisky-by-johnnie-walker) is also 40% alcohol, and our record lists 0 g of carbs for both.""",
    ),
    Spirit(
        slug="black-label-scotch-whisky-by-johnnie-walker",
        updated_at="2026-12-27T00:09:24.304882+00:00",
        rating=4,
        kind="whisky",
        fixed="general",
        name="Johnnie Walker Black Label",
        intro="Johnnie Walker Black Label is a blended Scotch whisky at [40% alcohol](https://www.johnniewalker.com/en-us/our-whisky/core-range/johnnie-walker-black-label). Our record lists 0 g of carbs, the same as USDA lists for plain spirits of this strength.",
        proofs=(80,),
        extra="""### Is Black Label different from Red Label for keto?

No. [Red Label](/red-label-scotch-whisky-by-johnnie-walker) is also 40% alcohol, and our record lists 0 g of carbs for both.""",
    ),
    Spirit(
        slug="well-gin-by-cheesecake-factory",
        updated_at="2026-12-27T00:09:24.114646+00:00",
        rating=4,
        kind="gin",
        fixed="general",
        name="Plain well gin",
        intro="Well gin is the house gin at The Cheesecake Factory. Plain gin has 0 g of carbs.",
        proofs=(80,),
        extra="""### How big is the pour?

Our record for The Cheesecake Factory lists 80 calories. At 80 proof, that matches about 1.25 fl oz, a little less than a standard 1.5 fl oz drink. A "well" spirit is the bar's house brand, so the strength can differ.""",
    ),
    Spirit(
        slug="well-scotch-by-cheesecake-factory",
        updated_at="2026-12-27T00:09:24.298908+00:00",
        rating=3,
        kind="whisky",
        fixed="general",
        name="Plain well Scotch",
        intro="Well Scotch is the house Scotch at The Cheesecake Factory. Plain Scotch at 80 proof has 0 g of carbs.",
        proofs=(80,),
        extra="""### How big is the pour?

Our record for The Cheesecake Factory lists 80 calories. At 80 proof, that matches about 1.25 fl oz, a little less than a standard 1.5 fl oz drink. A "well" spirit is the bar's house brand, so the strength can differ.""",
    ),
    Spirit(
        slug="well-tequila-by-cheesecake-factory",
        updated_at="2026-12-27T00:09:24.353021+00:00",
        rating=4,
        kind="tequila",
        fixed="general",
        name="Plain well tequila",
        intro="Well tequila is the house tequila at The Cheesecake Factory. Plain tequila has 0 g of carbs.",
        proofs=(80,),
        extra="""### How big is the pour?

Our record for The Cheesecake Factory lists 80 calories. At 80 proof, that matches about 1.25 fl oz, a little less than a standard 1.5 fl oz drink. A "well" spirit is the bar's house brand, so the strength can differ.""",
    ),
    Spirit(
        slug="whiskey-by-jack-daniels",
        updated_at="2026-12-27T00:09:24.296536+00:00",
        rating=3,
        kind="whisky",
        fixed="ketosis",
        name="Jack Daniel's Old No. 7",
        intro="Jack Daniel's Old No. 7 is a Tennessee whiskey. The producer says that it has [no carbohydrates and no added sugar](https://www.jackdaniels.com/en-us/faqs).",
        proofs=(80,),
        extra="""### Is Jack Daniel's Honey, Fire or Apple keto?

One small drink can fit, but they are not carb-free. They are [blended with a liqueur that contains sugar](https://www.jackdaniels.com/en-us/faqs). These are [the producer's figures](https://nutrition.brown-forman.com/en-us/jack_daniels) for 1.5 fl oz:

| Jack Daniel's | Carbs |
|---|---|
| Old No. 7 | 0 g |
| Tennessee Apple | 4 g |
| Tennessee Blackberry | 4 g |
| Tennessee Honey | 5 g |
| Tennessee Fire | 6 g |

### Is Jack and Coke keto?

Only with a zero-sugar cola. Six fl oz of [regular cola](USDA:174852) adds 19 g of carbs.""",
    ),
]

CORRECTIONS = {
    spirit.slug: {
        "expect": {"updated_at": datetime.fromisoformat(spirit.updated_at), "rating": spirit.rating},
        "short_description": spirit.short_description,
        "full_description": spirit.full_description,
    }
    for spirit in SPIRITS
}


def correct_pages(apps, schema_editor):
    apply_corrections(apps.get_model("core", "Product"), CORRECTIONS, BACKUP_KEY)


def restore_pages(apps, schema_editor):
    restore_corrections(apps.get_model("core", "Product"), CORRECTIONS, BACKUP_KEY)


class Migration(migrations.Migration):
    dependencies = [("core", "0023_add_alcohol_post")]

    operations = [migrations.RunPython(correct_pages, restore_pages)]
