# GoldenCollar.si — build notes

Weekly intelligence briefing on the advance of superintelligence (SI) for SI leaders. Built 13 Dec 2026 (Europe/Paris).

- Repo: https://github.com/avaperez34/goldencollar-si (public). GitHub Pages via Actions (`.github/workflows/pages.yml`).
- Live (until the domain is Dan's): https://avaperez34.github.io/goldencollar-si/
- Domain goldencollar.si: NOT registered as of 13 Dec 2026 (register.si RDAP: "not found"). Spaceship lists .si at $11.88/yr ($10.98 first-year promo), renewal $11.98/yr.
- GA4: property "GoldenCollar.si" 569472584 in account 418757102, web stream 16540133109, measurement ID G-4RFBHTPB8M.
  Installed at build time with /workspace/infinitle/work/shared/seo.py install_gtag (notrack-aware; ?notrack=1 or /notrack/ excludes a device).
- Forms: FormSubmit AJAX, same alias as Dan's other sites (seo.CONTACT_FORM_ENDPOINT). The inbox address is never in the HTML.
- Standalone: no Infinitle network links.

## HARD RULE: SI only
Never write the two-letter abbreviation for artificial intelligence, or the spelled-out phrase, anywhere in the site:
text, titles, meta/OG, alt text, slugs, JSON-LD, file names. Say SI, superintelligence, SI labs, SI systems.
build.py fails the build if its case-sensitive check finds the abbreviation as a word, or the phrase in any case.
External source URLs are the only place such letters may appear (lowercase, inside links). Describe sources in SI terms
(e.g. the UK security institute is "the UK government's frontier security institute").

## Layout
- editions/YYYY-wNN.json  one file per weekly briefing (data). build.py renders everything from these.
- src/static/             css, js (gold halo canvas + FormSubmit handler), favicon, icons, og.jpg (copied as-is)
- build.py                -> site/ (home, /weekly/, /weekly/<slug>/, /about/, /membership/, /privacy/, 404, notrack, sitemap, robots, weekly/feed.xml)
- stage.py                site/ -> repo_stage/ (images as *.b64, decoded by the workflow; source/ copied but deleted before publishing)
- shots.py                screenshots into preview/ (local server on :18951) and regenerates src/static/assets/img/og.jpg.
                          `python3 shots.py https://avaperez34.github.io/goldencollar-si/` captures the live site (live-*.png).
- repo_extra/.github/workflows/pages.yml

## Add a weekly edition (routine-ready)
1. Research the week's REAL developments (Mon–Sun). 6–10 items. Every item needs a date and at least one source URL. No invented facts, numbers, quotes or names.
2. Copy editions/2026-w50.json to editions/<YYYY>-w<NN>.json (ISO week, e.g. 2026-w51) and edit:
   - slug ("2026-w51"), week_label ("Week 51 · 2026"), start / end (YYYY-MM-DD), published, coverage_note (optional)
   - title, dek, editor_note
   - tracker: 5 axes {axis, reading, note} (editorial reading, not a measured index)
   - items: {id, section: labs|people|capital|policy, date, milestone: true|false, signal, headline, body, why, sources: [{name, url}]}
     milestone: true puts the item on the home-page Milestone timeline (it accumulates across editions).
   - "number" is computed automatically (oldest = 01).
3. `cd /workspace/goldencollar_si && python3 build.py` (fails if a forbidden term slipped in) then `python3 stage.py`.
4. Push the changed files with the GitHub connector push_files (one call at a time) to avaperez34/goldencollar-si main:
   weekly/<slug>/index.html, weekly/index.html, index.html, weekly/feed.xml, sitemap.xml, source/editions/<slug>.json
   (plus any other page whose output changed: diff repo_stage against the repo, or simply push all text files).
5. The push triggers the Pages workflow. If it fails with "try again later", run workflow_dispatch on pages.yml.

## Switching to goldencollar.si (once registered and owned by Dan)
1. DNS at the registrar: A @ 185.199.108.153, 185.199.109.153, 185.199.110.153, 185.199.111.153;
   AAAA @ 2606:50c0:8000::153, 2606:50c0:8001::153, 2606:50c0:8002::153, 2606:50c0:8003::153; CNAME www -> avaperez34.github.io.
2. In build.py set CUSTOM_DOMAIN = "goldencollar.si" (writes CNAME, switches canonical/OG/sitemap/feed URLs), rebuild, stage, push everything.
3. Repo Settings > Pages: custom domain goldencollar.si, then Enforce HTTPS. Add to Search Console and submit sitemap.xml.
