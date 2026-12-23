# Changelog

## 2026-12-23

- Publish "How Much Fruit Can You Eat on Keto?", with the amount of 25 fruits that has about 5 g of net carbs, from USDA
  FoodData Central. Fruit pages link to it.
- Correct the grapes page: a cup of common seedless grapes has about 26 g of net carbs, not 15 g.
- Correct the plums and figs pages: dried plums and figs are high in carbs even without added sugar, and plums are not
  among the lowest-carb fruits.
- Show the publication date on blog posts, and let wide tables in them scroll sideways on phones.
- Correct the Propel page: the powder packets have less than 1 g of carbs each, so they fit keto. Add the carbs per
  serving and the sweeteners from the labels.
- Correct the Snickers Hi Protein page: the US bar has 3 g of added sugars, not a high amount. Add US and European label
  figures and answer whether the bar fits a low-carb diet.
- Let wide tables on food pages scroll sideways on phones instead of cutting off the last column.
- Fix the structured data on food pages (dates are now ISO 8601) and blog posts (line breaks no longer break the JSON).

## 2026-12-22

- Correct wrong keto answers for tamarind, dragon fruit, sugar-free Halls and three Captain Morgan rums, using USDA
  FoodData Central and DailyMed labels. Each page now states its serving size, source and correction.
- Fix the server error on two blog posts that share a slug with another post. The newest post is shown, each slug is
  listed once in the blog and sitemap, and the blog API rejects a slug that is already used.
- Keep the hourly IndexNow check active when the repository is idle. GitHub had disabled it on 2026-12-07.

## 2026-12-16

- Support Cloudflare R2 media uploads and separate public image URLs while retaining existing storage defaults.

## 2026-10-08

- Add IndexNow ownership verification and automatic post-deployment/hourly public
  sitemap notifications, including observed changes and removals, bounded retry,
  and success-only checkpoints.
- Use full product/blog update timestamps in the sitemap to detect same-day edits.
- Add isolated regression tests and CI for IndexNow transport, route wiring,
  sitemap edits/deletions, batching, and checkpoint recovery.
