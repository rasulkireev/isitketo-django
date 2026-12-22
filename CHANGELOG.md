# Changelog

## 2026-12-22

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
