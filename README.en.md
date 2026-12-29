# Starter Story Digest — an open Chinese database of 2,346 public business records

> A structured, open-source digest of [Starter Story](https://www.starterstory.com/explore) public data:
> monthly revenue, business model, growth channels, starting cost and a "solo score" for thousands of real
> businesses — searchable, filterable, downloadable (CSV / JSON), with an 8-chapter Chinese playbook.

**Author:** AI酋长Andy (AIPMAndy) · [metaver.vip](https://metaver.vip/) · WeChat `AIPMAndy`

**Online:** <https://aipmandy.github.io/starterstory-digest/>
**Repo:** <https://github.com/AIPMAndy/starterstory-digest>

## What is this

- `data/businesses.csv|json` — 2,346 records from the 4,414 listings shown by Starter Story on the snapshot date (a public sample crawled on 2026-12-17: name, website, description, monthly revenue, revenue source, business model, growth channels, customers, solo score, founding year, team, starting cost).
- `data/explore-cases.csv` — cards from `/explore` (case-study database) with reads, revenue, starting cost, tags.
- `data/stories-detail.csv` — public story pages metadata (founder, company, location, year started, revenue, headcount).
- `docs/01…08` — Chinese methodology: what Starter Story is, data map, what the data says, business models, growth channels, idea selection, 30-day validation, case teardowns.
- `templates/` — case breakdown card, idea scorecard, 30-day validation checklist.
- `index.html` — a dependency-free interactive page (search / filter / sort) over the dataset.

## Important disclaimers

- **Not affiliated** with Starter Story or HubSpot. No endorsement implied.
- Revenue figures are **self-reported by founders (Reported) or estimated by Starter Story (Estimated)** — not independently verified.
- The dataset is a **convenience sample of public pages**, not a random sample; see `docs/02-data-map.md`.
- No original interview text is reproduced here; every record links back to its source page.
- Nothing here is investment, financial or legal advice.

## License

Code: MIT. Documents, data and site: CC BY 4.0 (keep attribution and link back to the source).
See `LICENSE`, `LICENSE-CONTENT.md`.

## Reproduce

```bash
python3 scripts/fetch_data_db.py        # /data listing pages (public rows only)
python3 scripts/fetch_explore_slices.py # /explore filter slices
python3 scripts/fetch_stories.py        # /stories detail pages
python3 scripts/analyze.py              # -> data/*
python3 scripts/build_site.py           # -> index.html
python3 scripts/check.py                # structure + SEO/GEO self-check
```

Please keep crawl pacing gentle (single thread, 1–1.5 s between requests).