# DISCOtech (ecomm-copilot) — Session Handoff

_Last updated: 2026-12-16 (**Session 70** — **Reports: Content Scores table, Ratings & Reviews slide, Priority Fixes
rework + bookend close**, on branch `feature/report-discovery-slides`, **same PR #110 OPEN** (not yet merged), one
commit `0702e44` beyond S69. Pure-Python (reportlab + python-pptx), **no API cost**, **971 tests pass** (+8 over S69's
963), ruff clean, **CI green** on PR #110. Five slide changes, both renderers in parallel: (1) **Content Scores by
Item** reformatted to a rich per-item table — overall score + letter grade (new `report.letter_grade`) and one
color-coded cell per primary dimension carrying the score + a **cheap sub-metric** (title chars / bullet / word count,
mined from the scorer's findings only — never re-scored or invented; `report._item_submetric` + `_item_score_rows`,
fed by `jobs.readiness_items_detail` now carrying per-dim `findings`). (2) **NEW Ratings & Reviews Health slide** as its
own deck section — Avg Star Rating + Total Reviews KPI cards (period deltas when a prior reading exists), a
**reviews-by-item** bar chart colored by each product's rating (green ≥4 / amber ≥3 / red), and a By-Item rating/review
table; new `tracking.ratings_by_item` + `report._ratings` / `_rating_tone`. (3) **Priority Fixes reworked** from
one-row-per-item (`"{dim} scores N/100"`) to **one row per measured content gap**, built from the scorer's own counts
against the app's **real** thresholds — 150-word description (High below the 80-word floor, else Medium), 50-75 char
title (Low), 3-bullet minimum (Medium), **6-image** target (Medium) — with a **color-coded Impact** column and the
scorer's own remedy as the action. **Drops the mockup's invalid "8-image" threshold** (the scorer targets 6+, so 7
images is NOT a gap); emits nothing for a metric the scorer didn't state (`report._priority_fixes(detail_rows)` +
`_desc_word_count` / `_bullet_count` / `_avail_dim`; now fed `detail_rows` instead of `breakdown`). (4) **Closing
slide** now **bookends the cover** ("That's a wrap." + "Search & content readiness, covered." on the same Midnight
field with the DISCOTECH label, accent tick and brand·period·Generated footer) instead of "Questions?". (5)
**Grade-pill centering fix** — the non-embedded Helvetica-Bold renders ~1.26× wider in some PDF viewers (incl. the
user's), so the pill is now sized for that widest case and the label seated on a ~1.13× mid-estimate of its rendered
width, reading centered whether the viewer uses the standard metric or the wider substitute (was clipping / drifting
right). See the **S70** block below. Prior **Session 69** — **Reports: Discovery deck + Content Readiness Scorecard
redesign**, on branch `feature/report-discovery-slides`, **PR #110 OPEN** (not yet merged). Two deck changes beyond main, pure-Python
(reportlab + python-pptx), **no API cost**: (1) the **Product Discovery** section gained per-product breakouts + richer
visuals — per-item 48-slot Average-Search-Rank grids, a Share-of-Digital-Shelf rework mirroring the Search Rank layout,
a new Share-of-Page-1-By-Product card slide, an Organic/Paid Placement-Mix trend chart, and bordered insight cards
(`e1dd777`); (2) the **Content Readiness Scorecard** slide (`_readiness_slide`) was reformatted to the on-screen
Content Scores look per the user's mockup — a blue "PRIMARY CONTENT" section header with a hairline rule, each content
dimension in its own bordered panel with a tone-colored left bracket, and a pill-shaped score bar + large score +
filled grade pill (new `_section_header` / `_grade_pill` in both renderers, new PPTX `_round_rect` + `TRACK` color,
removed the now-unused `_bar`) (`c6ad49d`). **963 tests**, ruff clean; both renderers rendered + visually verified. See
the **S69** block below. Prior **Session 68** — **Reports: add graphs (backlog item #3)**, shipped as **PR #107 MERGED to
main `cbdd275`, CI + Deploy green → LIVE**. The Business Report decks (PDF via reportlab / PPTX via python-pptx, still
pure-Python, no API cost) gain charts and per-item detail: the **Summary** slide now shows Discovery Drivers (Avg Rank
+ Share KPIs, dual-axis trend in PDF) and Conversion Drivers (Content Readiness + a **new Reviews & Ratings** tile with
a red star-rating trend — new `tracking.ratings_score()`, brand-scoped latest-per-item + `as_of`), equal-width panels,
an auto-shrinking KPI caption, brand-name (not category) on cover/close, and ~20% larger body type on What's Inside /
Highlights / Discovery Key Insights / Strategic Recommendations. The **Search Rank** slide was rebuilt to mirror the
on-screen Performance view (Avg Search Rank KPI card + inverted trend chart on top; **Tracked Products** with per-SKU
color-coded avg rank + **Tracked Keywords** tables below — new `report._tracked_rank_detail()` sources per-item
rank/keywords from portfolio tracking). A **new "Average Search Rank Of Brand"** slide follows it: a 48-slot page-1
placement grid with YOUR BRAND marked at the brand's avg rank (nearest whole slot, gold badge) beside a title + brand
image (`meta.brand_image` = first cached mine-brand product image; lettered placeholder when none). Demo: smooth upward
rating drift so the star line moves; a **bundled Tabasco brand image** (`app/demo_assets/tabasco.jpg`) that `seed_demo`
installs into the product-image cache at seed time (`_install_brand_image`). **956 tests** (+13), ruff clean. **Demo
instance (`/home/deploy/apps/ecomm-copilot-demo`) pulled + reseeded** — it's a separate clone the prod auto-deploy never
touches (DEMO.md), so it needed its own `git pull` + restart before reseeding; the Tabasco image was then verified
serving at `/media/ci-product/10294528`. GOTCHA: the brand/report image lookup needs a **digit item_id**
(`ci_images.product_image_path` rejects non-numeric) — the demo's Tabasco uses `10294528`, so the cache path lines up.
See the **S68** block below. Prior **Session 67** — hover-value chart-tooltip parity across the Dashboard summary-card trends,
the Competitive Intelligence multi-brand chart, and the Dashboard opportunity sparklines; **PR #105 MERGED to main
`7d142a9` → LIVE**. Clears backlog item #1. See the **S67** block below. Earlier 2026-12-15:
doc catch-up adding the missing **session 66** block below — S66/#95 shipped to main
`bdb8d42` on 2026-11-10 but was merged without a handoff update, so this header sat at S65 until now). **Session 66
(#95, LIVE on main `bdb8d42`)** — every Performance trend chart (Search Rank / Share of Search / Content Readiness,
brand view AND item drill) now shows one `TREND_PERIODS` window with **Older/Newer pager links** that page back and
forth through history at the selected granularity (wow/mom/qoq/yoy), the visible range labelled between the arrows;
**headlines/KPIs stay on the current period — only the chart series page**, the pager hides when all data fits one
window, and the Content Readiness drill was reworked from ~26 per-scoring-run points to **one point per completed
period** to match the other tabs' 6-point axis. 943 tests pass (+4), ruff clean, CI run 42762006698 + Deploy
42762384842 both green. Prior session 65 (2026-11-11) — **Performance-tab table + card changes across all three tabs**, branched off
main `18d987f` after S64 #91 LIVE. **Code SHIPPED: PR #93 MERGED to main `72b4056`** (squash). Doc note: the S64-docs
**PR #92 was merged from an EARLIER snapshot** (squashed as "session 64", `415e24c`) **before this S65 block was
pushed**, so it landed the S64 block only — this **separate docs PR (`docs/handoff-s65`) re-adds the missing S65
block** on top of main. (1) **Search Rank & Share of Search drills** now end in the brand all-items *Tracked Products* table
scoped to the one drilled item (one row) — Rank → `Avg Rank`, Share → `Total Share · Organic · Paid` — **replacing**
the per-keyword `item_keyword_table` (removed). The products table is extracted into a shared `products_table` Jinja
macro used by the brand view AND both drills (one-row list, non-drillable). The drill tables keep the header "Tracked
Products". (2) **Content Readiness card (All Items)** gains a static *Score by dimension* list = each content
dimension's average across the brand's scored products, mirroring the single-item card (reuses
`jobs.readiness_dimension_averages`, reordered to the table's `_READINESS_DIM_COLS` order via new
`_readiness_dim_averages`; rendered as a non-interactive `.kw-opt.is-static` list). (3) **Readiness trend date labels
thinned** in `performance.js drawTrend` to ≤8 ticks (first + last always kept; a regular tick within one step of the
forced last is dropped) so the one-point-per-scoring-run readiness series (~26 since spring) stops overprinting its
x-labels; short series (the other tabs, ≤8 periods) unaffected — verified 26→7 labels in-browser. (4) **Content Scores
table rows now expand** (click row/caret or *Expand all*) to each dimension's score + **recommendations** — the same
"what to improve" findings the PDP *Product Detail Page Content Scores* screen shows — plus an *Improve images* (Image
Set) / *Improve copy* (Product Copy) deep link per dimension; wired by new `wireReadinessExpand` in `performance.js`
(adds `.perf-js` to collapse; no-JS leaves panels open), reusing the GLOBAL `.pdp-caret` / `.pdp-detail` / `.pdp-recs`
/ `.dim-recs` styles. The detail renders as a second `<tr>` per row (full colspan) — a table needs a real row, not the
PDP's flex `.pdp-cols`. Backed by richer per-dimension detail: `jobs.readiness_items_detail` now ALSO returns a `dims`
map `{key:{label,score,available,recommendations}}` (KEEPS the old `dimensions` scores map for back-compat), + new
`jobs.readiness_item_detail(uid, item_id, as_of=None)` for the single-item drill, both via shared `_result_dim_detail`
helper; `_readiness_scores_row` reshaped to `(name, overall, dims_by_key)` and now carries per-cell recs. **939 tests
pass** (+3: readiness_item_detail recs, card dim-averages, expandable recs), ruff clean, browser-verified all three
tabs on All-Items + drilled-item (demo acct `demo@test.local`, local only). 7 files (jobs.py, routes/pages.py,
insights_performance.html, performance.js, workspace.css, test_jobs.py, test_pages.py). **GOTCHA:** the image-fix tool
endpoint is `pages.imageset_intake` (NOT `pdp_image_set`); copy intake is `pages.pdp_copy`; both are POST-intake
managed-item pickers with **no per-item preselect**, so the Improve links open the tool, not this item (preselect =
small deferred follow-up the user is aware of). On demo-seeded items with no stored `recommendations`, a low-score
dimension still shows "No changes recommended — looks good" (same logic as the PDP screen; real scores populate recs).
**Still open (unchanged from S64):** `landing.html` redesign (deferred — don't touch piecemeal; still advertises the
removed $250 one-time-snapshot card); ruff **0.17.4** patch bump available whenever wanted; the weekly commerce-fact
snapshot builder kept in `_perf_item_detail` for reuse, placement undecided. S64 block (unchanged) is below this S65
block.)_

---

## Next session — planned work (backlog)

_Added 2026-12-15. A to-do list for the next working session; nothing here is started yet._

1. **✅ DONE — Session 67 (PR #105 OPEN).** Chart hover tooltips — parity across all screens
   (cosmetic). Shipped: new shared `app/static/js/charttip.js` adds hover-value tooltips to the
   **Dashboard** summary-card trends (`.ds-chart`), the **Competitive Intelligence** multi-brand
   chart (`competitive.js` → `window.ChartTip.wireLineHover`), and the **Dashboard** opportunity
   sparklines (`.opp-spark`), reusing the existing `.perf-tip` / `.ci-spark-tip` styles. Audit found
   `.trk-spark` + the `_tracking_metric` sparklines are dead (built, not rendered), CI-View
   sparklines already had tips, and **Reports** are static PDF/PPTX decks (that's item #3, not
   hover). See the S67 block below.

2. **Seed more competitive data (Competitive Tracking + Competitive Intelligence).** The demo
   seeder already builds one monitoring group per brand with share-of-search history
   (`_seed_ci_group` / `_seed_ci_run` in `app/seed_demo.py`), plus occasional headline-ad units.
   Goal: a richer competitive story — more groups/keywords/competitors, fuller CI (ad units,
   organic/paid detail), so the Competitive screens read as complete in the demo. **Scope to
   confirm:** is this expanding the demo seeder, or seeding real/other accounts? (Remember the demo
   is now owned by `ricksauls1@gmail.com` with `demo@` as a view-only helper — seed under the owner,
   `--viewer-email demo@...`; see DEMO.md.)

3. **✅ DONE — Session 68 (PR #107 MERGED + LIVE).** Reports — add graphs. The Business Report decks
   (`app/report_pdf.py` / `app/report_pptx.py`) gained trend charts + per-item detail: Summary
   Discovery/Conversion driver panels (incl. new Reviews & Ratings), the Search Rank slide rebuilt
   to the Performance layout, and a new "Average Search Rank Of Brand" placement slide. Pure-Python,
   no API cost. See the **S68** block below.

4. **Landing-page redesign + repositioning (`app/templates/.../landing.html`).** Two goals together:
   (a) refresh the page to reflect the **current** app (it still advertises the **removed** $250
   one-time-snapshot "At A Glance" CI card + a separate Monitoring card — the long-deferred redesign);
   and (b) reposition the pitch toward **agency / account-manager businesses** (which the
   helper-access grant model fits) **rather than self-serve**. Note: open self-signup is currently
   ON (we discussed but deferred locking it down) — an agency-sold model likely means moving away
   from public signup, so revisit the **signup-lockdown** question as part of this.

---

## Session 70 — Reports: Content Scores table, Ratings & Reviews slide, Priority Fixes rework + bookend close (PR #110, OPEN)

**Branch `feature/report-discovery-slides`, PR #110 OPEN (same PR as S69; this repo disallows GitHub auto-merge, so the
user merges manually).** One commit `0702e44` beyond S69. Pure-Python render throughout (reportlab + python-pptx), **no
API cost**. **971 tests pass** (+8 over S69's 963), ruff clean, **CI green** on PR #110. Both renderers consume the one
dict from `report.assemble_business_report`; every change was made in the PDF (`report_pdf.py`) and PPTX
(`report_pptx.py`) renderer in parallel.

**Content Scores by Item → rich per-item table.** Reformatted (per the user's mockup) from a plain list into a table
with, per product: the **overall score + a letter grade** (new `report.letter_grade` — A ≥80 / B ≥60 / C <60, tones
matching `grade()`), then **one color-coded cell per primary dimension** (Title, Key Features, Description, Imagery)
showing the dimension score (tone-colored) + a **cheap sub-metric**. The sub-metric comes ONLY from already-stored data
— the title's char count, or the bullet/word count the scorer wrote verbatim into its `findings` — never a re-score or a
guess; a findings list without a count simply yields no sub-metric (`report._item_submetric`, `_item_score_rows`). This
required `jobs._result_dim_detail` / `readiness_items_detail` to carry each dim's `findings` (previously only
`recommendations`).

**NEW Ratings & Reviews Health slide (own deck section, after Content Readiness).** Two KPI cards — **Avg Star Rating**
+ **Total Reviews** (period-over-period deltas when a completed prior period and a prior reading both exist) — over a
**reviews-by-item bar chart** (each bar colored by that product's star rating: green ≥4.0 / amber ≥3.0 / red below) and
a **By Item** rating/review table. New `tracking.ratings_by_item` (latest-per-item, brand-scoped, most-reviewed first,
unrated items included) + `report._ratings` / `_rating_tone`. PDF draws a bare value-gridded bar chart
(`_reviews_bar_chart`, nice-integer axis, value atop each bar); PPTX uses a **native editable clustered-column chart**
with per-point colors + data labels (blank categories; the adjacent same-order table names the products). Degrades to a
dashes / "No review data captured yet." empty state. **Honest-data note:** the mockup showed a 1★–5★ distribution, but
the app only captures each product's *average* rating + review count (no per-star histogram), so the chart is
reviews-by-item instead.

**Priority Fixes reworked → one row per measured gap.** Was one row per item (`"{dim} scores N/100"`, generic action,
impact = High for copy / Medium for imagery). Now `report._priority_fixes(detail_rows)` (fed `detail_rows`, not
`breakdown`) emits **one row per concrete threshold miss**, grouped by product (worst overall first), each citing the
scorer's own count against the app's **real** thresholds and graded by leverage:
- **Description** words < 150 → "Description only Nw — below 150-word minimum", **High** below the scorer's 80-word
  floor else **Medium** (`_desc_word_count`: parses the findings, reads an empty description as 0 words via the "Add a
  description" rec).
- **Key features** bullets < 3 → "Only N key features — below 3-bullet minimum", **Medium** (`_bullet_count`).
- **Imagery** count < **6** → "Only N images — below the 6-image target", **Medium**. ⚠️ The mockup's "7 images — below
  8-image ideal" was **dropped**: the scorer targets **6+**, so 7 images is NOT a gap — using 8 would misrepresent the
  app.
- **Title** chars outside 50-75 → "Title Nch — exceeds 75-char ideal" / "below 50-char minimum", **Low**.
- Action = the scorer's canonical remedy per dimension (`_FIX_ACTION`). **Impact column is color-coded** (High=red,
  Medium=amber, Low=muted) — PDF via a Paragraph `<font color>` tag, PPTX via a `(text, color, bold)` table cell. A
  dimension that's unavailable or states no count yields no row (`_avail_dim`), so the slide never invents a number.
  `max_rows` bumped to 13.

**Closing slide bookends the cover.** `_close_slide` in both renderers now mirrors `_title_slide` — same Midnight field,
DISCOTECH tracked label, accent tick and brand·period·Generated footer — with **"That's a wrap."** + "Search & content
readiness, covered." replacing **"Questions?"** (user wanted a wrap, not an "Any questions?" slide).

**Grade-pill centering fix (`_grade_pill`, both renderers).** reportlab's Helvetica-Bold isn't embedded, and some PDF
viewers (incl. the user's) render it with a **~1.26× wider** substitute face — which made "Needs Attention" clip past
the stadium cap, and made a naïve `drawCentredString` center the narrow *metric* while the wide glyphs drifted right
(measured +12.5pt). Fix: size the pill for the **widest** case (1.26× metric + pad, so it never clips) but **seat the
label on a ~1.13× mid-estimate** of its rendered width, so it reads centered whether the viewer uses the standard
metric or the wider face (residual ≤4pt either way). PPTX pill widened to match (its text box already centers in
PowerPoint's real-metric rendering). GOTCHA preserved: python-pptx can't measure text, so PPTX pill widths stay
char-count estimates.

**Verification.** 971 tests + ruff clean. Rendered sample decks from fixtures and viewed each new/changed slide as PDF;
**used `qlmanage` (the macOS Quick Look / Preview rendering engine) to confirm the grade pills read centered in the
user's actual viewer**, not just the pymupdf rasterizer; measured text-vs-pill offsets to confirm ≤4pt; dumped PPTX
shape/chart/table geometry (no LibreOffice locally). New tests: `ratings_by_item`, `_rating_tone`, `_ratings` block,
`_priority_fixes` per-metric rows + honest-skip, plus the fixture `_scored` now carries findings.

**Still open (unchanged):** backlog #2 (seed more competitive data) and #4 (landing-page redesign + agency
repositioning + the signup-lockdown question). PR #110 still OPEN (S69 + S70 together); merge is manual.

---

## Session 69 — Reports: Discovery deck + Content Readiness Scorecard redesign (PR #110, OPEN)

**Branch `feature/report-discovery-slides`, PR #110 OPEN (not yet merged; this repo disallows GitHub auto-merge, so the
user merges manually).** Two commits beyond main. Pure-Python render throughout (reportlab + python-pptx), **no API
cost**. **963 tests pass** (+6 over S68's 956, all from the Discovery-deck commit), ruff clean. Both renderers consume
the one dict from `report.assemble_business_report`.

**Product Discovery deck — per-product breakouts + richer visuals (`e1dd777`).**
- **Average Search Rank By Product** — per-item 48-slot placement grids (two per slide) after the brand placement
  slide, each marking the item's avg rank; shared standard header.
- **Share of Digital Shelf** — reworked to mirror the Search Rank layout (Share of Page 1 KPI + trend over Tracked
  Products / Tracked Keywords) via a shared `_rank_like_slide`; drops the old stacked-bar/share table.
- **Share of Page 1 By Product** — new slide of up to five per-product cards (product image, share %, organic/paid
  placement counts).
- **Organic vs. Paid Placement Mix** — adds a stacked Organic/Paid SOV trend chart beneath the two headline cards (new
  `monitoring_placement_mix_trend` gives organic/paid as % of the whole page-1 shelf per period).
- **Discovery Key Insights** — insights now render as bordered accent-bar cards.
- Data plumbing: `portfolio_perf.tracked_items_with_readings` exposes raw slot counts; `report._item_share_detail`
  builds per-item share; tracked products carry `image_path` + placement slot. Files: `app/ci_analysis.py`,
  `app/portfolio_perf.py`, `app/report.py`, `app/report_pdf.py`, `app/report_pptx.py`, `tests/test_report.py` (+6).

**Content Readiness Scorecard redesign (`c6ad49d`).** The scorecard slide (`_readiness_slide` in both renderers) was
reformatted to mirror the on-screen Content Scores layout, from a flat label + bar + text-grade list into:
- **Section header** — "PRIMARY CONTENT" in accent blue (uppercased, letter-spaced) with a 1pt `BORDER` hairline rule
  running to the block's right edge. New `_section_header` in both renderers; the PPTX rule start is a fixed offset
  because python-pptx can't measure rendered text (only the one short "Primary Content" section exists).
- **Per-dimension panels** — each content dimension (Title, Key Features, Description, Imagery) sits in its own rounded,
  bordered `CARD_BG` panel with a **left accent bracket** colored by the grade tone.
- **Row contents** — a pill-shaped score **bar** (tone fill on a new `TRACK` light-gray track, fully rounded ends), a
  large tone-colored **score** number (n/a when unscored), and a filled **grade pill** (new `_grade_pill`). Pill
  horizontal padding is set to clear the stadium corner radius (`pad = h/2 + 5`) so the longest label ("Needs
  Attention") doesn't collide with the rounded cap; the score column reserves width for it.
- Tone-driven colors retained (`_TONE_COLOR` / `_TONE`), so a weak dimension reads amber/red, not green.
- **Removed** the now-unused PDF `_bar` helper (the scorecard was its only caller). **Added** a PPTX `_round_rect`
  helper (rounded-rectangle autoshape; `shp.adjustments[0]` = corner radius, 0.5 = full stadium) + a `TRACK` color in
  both renderers. Files: `app/report_pdf.py`, `app/report_pptx.py` only.

**GOTCHA (PPTX layout).** python-pptx can't measure rendered text, so the grade-pill width and the section-rule start
are character-count estimates / fixed offsets, not measured. If a longer grade label or a second section is ever added,
re-check those two numbers (verified here by dumping the slide's shape geometry, not just that the deck builds).

**Verification.** 963 tests + ruff clean. Rendered a sample deck from the `tests/test_report.py` fixtures (Tabasco
demo: Title 81 Good, Key Features 74 / Description 72 Needs Attention, Imagery 88 Good, overall 78) and viewed the
scorecard PDF page; inspected the PPTX scorecard slide's shape geometry (pills anchor to the panel's inner right edge
12.513in, bars/scores/brackets inside their panels, the "Needs Attention" pill at 1.51in clears the score column).

**Still open (unchanged):** backlog #2 (seed more competitive data) and #4 (landing-page redesign + agency
repositioning + the signup-lockdown question). No LibreOffice locally, so PPTX is verified by geometry, not rasterized.

---

## Session 68 — Reports: charts, Search Rank redesign, brand-placement slide (PR #107, LIVE)

**PR #107 MERGED to main `cbdd275`, CI run 49961271087 + Deploy 49961746088 green → LIVE on production.** Clears
**backlog item #3** ("Reports — add graphs"). Pure-Python render throughout (reportlab + python-pptx), **no API cost**.
**956 tests pass** (+13 over S67's 943 baseline at merge), ruff clean. Both renderers consume the one dict from
`report.assemble_business_report`; every slide degrades gracefully when `meta.has_data` is False.

**Summary slide (`_summary_slide`).** Split into two equal-width panels: **Discovery Drivers** (Avg Rank + Share KPI
tiles; PDF overlays a dual-axis Share/Rank trend, PPTX plots the primary metric as a single native series with the 2nd
KPI in its tile — a shared native axis would squash the mismatched scales) and **Conversion Drivers** (Content
Readiness + a **new Reviews & Ratings** tile with a red star-rating trend). New `tracking.ratings_score(conn, user_id,
brands, as_of=None)` mirrors `jobs.readiness_score` — brand-scoped, latest reading per `portfolio_item_id` from
`portfolio_item_facts.rating`/`review_count`, `as_of` support. KPI caption auto-shrinks to fit its tile; cover / close
/ doc-title use `meta.brand_name` (mine brands joined) not the category; ~20% larger non-heading type on What's Inside,
Highlights, Discovery Key Insights, Strategic Recommendations.

**Search Rank slide (`_rank_slide`, rebuilt to the on-screen Performance layout).** Avg Search Rank KPI card (same CI
figure as Summary, kept consistent) + inverted trend chart across the top; then **Tracked Products** (per-SKU avg rank,
GREEN ≤ `RANK_STRONG_MAX`=10 else AMBER) and **Tracked Keywords** tables. New `report._tracked_rank_detail()` sources
these from **per-item tracking** (`portfolio_rank_readings` / `portfolio_keywords` via `portfolio_perf.
tracked_items_with_readings` + `item_keywords.list_keywords_by_item`) over the trend window — products best-rank-first
(unranked last), keywords the de-duplicated union sorted alphabetically. So SKU ranks give product-level detail under a
brand-level headline rather than summing to it exactly (same split the live Performance screen shows). Replaced the old
brand-vs-competitor avg-rank table + placement grid. New PDF `_slide_table` (caller-set `row_h` so a longer list fits
its panel; tuple cells `(text,color,bold)` + `right_cols`); PPTX `_table` extended for tuple cells + `right_cols` +
`row_h` (native editable tables).

**New "Average Search Rank Of Brand" slide (`_brand_rank_slide`, inserted right after Search Rank in BOTH renderers).**
A 4×12 (48-slot) page-1 placement grid; the brand's avg rank is marked as a blue **YOUR BRAND** cell at the nearest
whole slot (`_brand_placement_marker` = round-half-up via `int(float(value)+0.5)`, clamped 1..48) with a GOLD value
badge, beside a left column of title + subtitle + brand image. Image comes from `meta.brand_image` (new
`report._brand_image()` = first mine-brand product with a cached file, mine-first order); a corrupt/missing image
degrades to a **lettered placeholder** (brand initial). GOTCHA: `ci_images.product_image_path` only accepts a **digit
item_id**.

**Demo (`seed_demo.py`).** Weekly fact rating now drifts smoothly upward (no jitter — jitter read as a jagged line).
New **bundled asset `app/demo_assets/tabasco.jpg`** + `_install_brand_image(spec, item_id)` copies a spec's declared
`brand_image` into the product-image cache at seed time (the demo site has no live scrape to populate it). Only the
Tabasco spec declares one for now; other showcase brands fall back to the placeholder. `media/` is gitignored, so the
asset lives in the repo and the seeder installs it — a force-committed `media/` file would be fragile.

**Ops / deploy (IMPORTANT for the demo).** Prod auto-deploy (`.github/workflows/deploy.yml`) only pulls
`/home/deploy/apps/ecomm-copilot`; **the demo clone `/home/deploy/apps/ecomm-copilot-demo` is NEVER touched by it**
(DEMO.md). To land report/demo changes there you must run the **demo update** (`git pull --ff-only` + pip + restart
both `ecomm-copilot-demo` and `-worker`, DEMO.md:27) **then** the reseed (DEMO.md:33) — reseeding alone runs stale code.
This session that sequence was run and the Tabasco image verified serving at demo.ecomm-copilot.com/media/ci-product/
10294528 (image route is `@login_required`).

**Tests (+13, all in `tests/test_report.py`).** `ratings_score` (brand-scoped latest + as_of + empty), reviews-ratings
card populated, `_tracked_rank_detail` products/keywords (brand-scoped, best-first, deduped union), `_brand_image`
selection, `_brand_placement_marker` rounding/clamping, trend-line chart draw-or-fallback, PPTX rank-axis reversed,
meta brand_name. **Files (8):** `app/report.py`, `app/report_pdf.py`, `app/report_pptx.py`, `app/pdf_export.py`,
`app/tracking.py`, `app/seed_demo.py`, `app/demo_assets/tabasco.jpg` (new), `tests/test_report.py`. **Docs:** this S68
block is a separate docs PR (`docs/handoff-s68`) on top of main.

---

## Session 67 — Hover-value chart-tooltip parity (PR #105, LIVE)

**PR #105 MERGED to main `7d142a9` → LIVE** (branch `feat/chart-tooltip-parity`, off `7debb06`; this repo disallows
GitHub auto-merge, so the user merged manually). Clears **backlog item #1**: every chart surface that lacked
a hover-value tooltip now has one, matching the Performance trend charts (which got theirs in S61 #86). **948 tests
pass** (+5 over S66's 943), ruff clean, all three surfaces browser-verified on locally-seeded data (no console errors).

**What & why.** Dependency-free, **CSP-safe** (external file, no inline handlers), pure enhancement — every chart
renders server-side or via its own drawer and still reads fine with JS off. All new tips reuse the existing `.perf-tip`
(line charts) and `.ci-spark-tip` (sparklines) styles, so **no new tooltip look** is introduced.

**New `app/static/js/charttip.js`** — a shared helper that (1) self-wires the server-rendered Dashboard card trends
(`.ds-chart[data-points]`) and sparkline hit targets (`.ci-spark-hit[data-value]`), and (2) exposes
`window.ChartTip.wireLineHover(host, svg, cfg)` (modelled on `performance.js`'s `wireHover`, generalized to N series)
for JS-drawn line charts.

**Three surfaces fixed.**
- **Dashboard summary-card trends (`.ds-chart`):** `_card_chart()` in `routes/pages.py` now emits a `points` list
  (viewBox coords + period label + value formatted by kind: `#N` rank / `N%` share). The `card_chart` macro renders it
  as `data-points`; charttip.js overlays a guide line + highlight dot + transparent hit rect and shows a date+value
  `.perf-tip` hosted on the `.briefing-card`.
- **Competitive Intelligence multi-brand chart (`competitive.js`):** after drawing, builds a `cfg` (shared x positions,
  per-brand value rows + colour swatches, mine-anchored dot) and calls `window.ChartTip.wireLineHover`. `charttip.js`
  loads **before** `competitive.js` in `insights_competitive.html` so `window.ChartTip` exists when it runs.
- **Dashboard opportunity sparklines (`.opp-spark`):** `_sparkline()` gained an optional `dates` arg and now returns a
  `hits` list (per-point coords + "`<period> · <value>`" label, value-only without dates); the `opp_spark` macro
  renders transparent `.ci-spark-hit` circles with `data-value`, and the `_opportunities()` caller passes
  `lead["trend_dates"]`. charttip.js wires them to a shared `.ci-spark-tip` on `<body>` — identical to the CI-View
  sparklines.

**Audit notes (intentionally untouched).** The `.trk-spark` macro and the `_tracking_metric` sparklines are **built
but not rendered** (the commerce-fact snapshot was pulled from the item drill), so not live surfaces; the CI-View
`.ci-spark` sparklines already had tooltips; `insights_opportunities` has no charts of its own; **Reports** are
generated PDF/PPTX decks (static — that's backlog item #3, "add graphs", not hover).

**Tests (+5).** `test_pages.py`: `_sparkline` hit labels (date·value, value-only, integer formatting) + `_card_chart`
hover points (`#N`/`N%`, 1:1 with the line, `None` under 2 points) + the opp-spark route now asserts `ci-spark-hit` /
`data-value` / `charttip.js`. `test_competitive.py`: asserts `charttip.js` loads **before** `competitive.js`.

**Files (7).** `app/routes/pages.py`, `app/static/js/charttip.js` (new), `app/static/js/competitive.js`,
`app/templates/app/dashboard.html`, `app/templates/app/insights_competitive.html`, `tests/test_pages.py`,
`tests/test_competitive.py`.

**Verification note.** Used a temporary local password on `demo@test.local` (restored afterward) and a fresh
seeded local account `tips-verify@test.local` (`python -m app.seed_demo --create-user --reset`, LOCAL `app.db` only) to
get populated charts for the browser check — the stock demo account had no CI run history locally so nothing rendered.

---

## Session 66 — Performance trend charts page through history in 6-period windows (#95)

**Shipped + LIVE** (PR #95 merged to main `bdb8d42`; CI run 42762006698 + Deploy run 42762384842 both green). Every
Performance-screen trend chart — Search Rank / Share of Search / Content Readiness, brand view AND item drill — now
shows a single `TREND_PERIODS` window and gains **Older / Newer pager links** that shift that window back and forth
through history at the selected granularity (wow / mom / qoq / yoy), with the visible range labelled between the
arrows. **943 tests pass** (+4 over S65's 939), ruff clean.

**How it works.**
- **`ci_analysis.py`:** new `TREND_PAGE_STEP` + `periods_ago()` (maps a date → window index) to bound the pager at the
  true edge of data.
- **`pages.py`:** a shared `_perf_window(off)` threads an `off` (window offset) through every trend builder — brand +
  item rank/share, their Organic/Paid splits, the per-keyword drill series, and brand readiness. **Headlines/KPIs stay
  on the current period; only the chart series page.** The route reads and clamps `off`, derives
  `can_older` / `can_newer` / `window_label` from the active scope's oldest reading, and **hides the pager entirely
  when all data fits one window**.
- **Content Readiness drill:** converted from per-scoring-run (~26 points) to **one point per completed period** (the
  latest run on/before each period's close) via new `_readiness_window_points`, so it now matches the other tabs'
  6-point windowed axis — while its headline KPI still reflects the item's current state. (This supersedes S65's
  readiness label-thinning fix, which existed only to cope with the old ~26-point series.)
- **Links:** every trend-chart link carries `off`; changing brand / item / tab / period **resets to the most-recent
  window**. The pager is **server-rendered and CSP-safe** (`.perf-pager`, no inline handlers).
- **Bounds:** new `earliest_reading_date` / `earliest_readiness_date` helpers back the window clamp.

**Tests (+4):** `periods_ago` mapping (`test_ci_analysis.py`); readiness-drill windowing (≤6 points, headline
unaffected by paging) + route-level pager appearance / clamp / paging (`test_pages.py`).

**Files (8):** `app/ci_analysis.py`, `app/jobs.py`, `app/portfolio_perf.py`, `app/routes/pages.py`,
`app/static/css/workspace.css`, `app/templates/app/insights_performance.html`, `tests/test_ci_analysis.py`,
`tests/test_pages.py`.

**Doc note:** this block was added as a late catch-up on 2026-12-15. The S66 code shipped to main on 2026-11-10
(commit date Nov 9), but PR #95 merged without a corresponding HANDOFF update, so the handoff header sat at S65 until
now.

---

## Session 65 — Performance-tab table + card changes across all three tabs (#93)

**PR #93 MERGED to main `72b4056`** (branched off `18d987f`, squash-merged). Five user-requested changes
across the Performance screen's three tabs (Search Rank / Share of Search / Content Readiness). 939 tests pass (+3),
ruff clean, browser-verified end to end against `demo@test.local` on a local preview.

**1 & 2 — Discovery drills reuse the all-items table (one row).** The per-keyword bottom table on the Search Rank and
Share of Search item drills is replaced by the **same brand all-items *Tracked Products* table scoped to the one
drilled item** (one row): Search Rank → an `Avg Rank` column, Share of Search → `Total Share · Organic · Paid`. The
brand products table was extracted out of the overview block into a shared Jinja macro
`products_table(products, metric_cols, drillable, selected_group_id, tab, period)` in `insights_performance.html`,
called by the brand view (drillable) and by each drill (a one-row list built in `_perf_item_detail`:
`detail.rank_table_row` = `{name, **_rank_cell}`, `detail.share_table_row` = `{name, cells:[share, organic, paid]}`).
The old `item_keyword_table` macro + its two calls are **removed** (the per-keyword data still lives in the KPI card's
selectable list, unchanged). Drill tables keep the "Tracked Products" header.

**3 — Content Readiness card gains a dimension-average breakdown (All Items).** Per the user, the All-Items card now
shows "the average of all dimensions": the overall-average headline is unchanged, and below it a static **Score by
dimension** list (Imagery / Title / Key features / Description) shows each dimension's average across the brand's
scored products. Data from existing `jobs.readiness_dimension_averages`, reshaped by new helper
`_readiness_dim_averages(db, uid, mine_brands)` into `_READINESS_DIM_COLS` order with `_readiness_cell(avg, "/100")`.
Rendered as a non-interactive `.kw-opt.is-static` list (no chart to swap on the brand view), gated on
`readiness_dim_averages` so only the readiness tab shows it.

**4 — Readiness trend date labels thinned.** The readiness trend draws one point per *scoring run* (~26 since spring),
which overprinted its x-axis labels into an unreadable smear (the user's reported bug). `drawTrend` in `performance.js`
now thins x-labels to ≤8 ticks: `labelStep = ceil(n/8)`, draw indices where `i % labelStep == 0` plus the forced last,
and drop a regular tick landing within one step of the last so they never collide. First + last anchor inward
(start/end) as before. Short series (≤8 points: the Rank/Share tabs' period labels) are unchanged. Verified in-browser:
a 26-point series renders 7 evenly-spaced, non-overlapping labels.

**5 — Content Scores table rows expand (PDP-style) with recommendations + links.** Each product row in the Content
Scores table (brand all-items AND the single-item drill) is now expandable — click the row or its caret, or the new
**Expand all** button in the table head. The detail panel lists each content dimension's score + its **recommendations**
(the "what to improve" text), or "No changes recommended — looks good", mirroring the PDP results screen, plus a deep
link to the fixing tool: **Improve images** → `pages.imageset_intake`, **Improve copy** → `pages.pdp_copy` (copy
dimensions). Implementation:
- Template: `readiness_scores_table` macro adds a caret column + a second `<tr class="perf-detail-row">` per row (full
  colspan `4 + dims`) wrapping `.pdp-detail > .pdp-recs` — a real table needs a row, not the PDP's flex `.pdp-cols`.
- JS: new `wireReadinessExpand()` adds `.perf-js` to each `.perf-readiness-dash` (enables the collapsed CSS state),
  toggles each summary row's paired detail row on click/Enter/Space, and drives Expand-all. No-JS leaves all panels
  open (nothing is JS-gated).
- CSS (`workspace.css`): `.perf-tbl-head` flex (Expand-all to the right), `.perf-caret-cell/-head`,
  `.perf-row.is-open .pdp-caret` rotation, `.perf-readiness-dash.perf-js .perf-detail-row:not(.is-open){display:none}`,
  `.perf-improve-link`, `.kw-opt.is-static`. Reuses the GLOBAL `.pdp-caret/.pdp-detail/.pdp-recs/.pdp-rec-*/.dim-recs`
  styles (they were already app-wide, not PDP-scoped).
- Backend (`jobs.py`): shared helper `_result_dim_detail(dims)` → `{key:{label,score,available,recommendations}}`;
  `readiness_items_detail` now also returns a `dims` map per item (KEEPS the old `dimensions` scores map — tests +
  other readers rely on it); new `readiness_item_detail(conn, uid, item_id, as_of=None)` → `{title, overall, dims}`
  for the single-item drill. `_readiness_scores_row(name, overall, dims_by_key)` reshaped to attach per-cell
  `recommendations` + `available` + `label` alongside the existing score/cls.

**GOTCHAS / notes for next session.**
- Image-fix tool endpoint is **`pages.imageset_intake`**, not `pdp_image_set` (that build error cost a test cycle).
  Copy intake is `pages.pdp_copy`. Both are POST-intake managed-item pickers — **no per-item preselect** — so the
  Improve links land on the tool, not this item. Adding preselect is the one explicit deferred follow-up (user OK'd
  deferring it).
- On items whose stored `result_json` has empty `recommendations` (the local demo seed), a weak dimension still reads
  "No changes recommended — looks good" — this is the PDP screen's own logic, not a bug; real scored items carry recs.
- Verification used a **temporary local password** on `demo@test.local` (uid 48), **restored afterward** — no lasting
  change to `app.db`.

**Files (7):** `app/jobs.py`, `app/routes/pages.py`, `app/templates/app/insights_performance.html`,
`app/static/js/performance.js`, `app/static/css/workspace.css`, `tests/test_jobs.py`, `tests/test_pages.py`.

---

## Session 64 — interactive Content Readiness drill + per-item tables + rail reorder (#91)

**Shipped + LIVE** (PR #91 merged to main `18d987f`, Deploy run 42750961815 green). Brought the Performance →
**Content Readiness** tab to parity with the Search Rank / Share of Search tabs, and — at the user's request — made
every single-item drill end in a table listing that item's information, for consistency.

**Interactive item drill (readiness).** The old static per-dimension table is replaced by the same interactive card the
other tabs use: a KPI tile (`data-kw-metric` overall `/100`, `data-kw-delta` run-over-run delta, foot "strong ≥
`_READINESS_TARGET`"=80) beside an overall-readiness trend chart, plus a **Score by dimension** `kw-select` list.
Selecting a dimension swaps the chart + KPI to that dimension's score over time; "All dimensions" resets to overall.
**Key reuse:** `performance.js`'s `wireKeywordSelect` is fully generic (reads `data-kw-drill` / `data-kw-context`
with `{all, keywords:[{id,keyword,cell,metric,delta,legend,series}]}`), so the readiness drill emits its **dimensions**
as that payload and needs **zero new JS**. Readiness moves per **scoring run** (not per tracking period), so deltas
compare the last two runs and each dimension's series skips runs where it wasn't measured. Chart uses the existing
`unit:"score"` path (performance.js already renders "Readiness X/100").

**Content Scores tables (PDP-style).** Brand all-items view: a `perf-readiness-dash` table — `#` · Product · Overall
(big num + bar) · one column per dimension (Imagery · Title · Key features · Description, mini-bar + band-colored
score), worst-first, "—" when a dimension wasn't measured. Dimension order + column set live in
`_READINESS_DIM_COLS` (pages.py), matching the PDP results screen (attributes omitted). Single-item drill renders the
**same table scoped to one item** (its latest run). Both go through one Jinja macro `readiness_scores_table(tbl, title,
subtitle)`. **Gotcha fixed:** the PDP `.pdp-dim-cell` class sets `display:flex`, which collapses a `<td>` out of the
table layout (all dim cells stacked in one column) — so the perf table uses its own `.perf-dim-cell` with the bar/score
stacking via a wrapper, not the cell. CSS added under `.perf-readiness-dash` in `workspace.css` (band colors, column
alignment, overall cell).

**Rank/Share single-item tables.** Both drills now also end in a keyword table (`item_keyword_table` macro) built from
the already-present `detail.keywords` — Search Rank → "Search Rank by keyword" (avg rank cell), Share of Search →
"Share by keyword" (share cell). Plain `.perf-dash` styling (rank isn't 0–100 so no bars). The macro's `attr` arg
("rank"/"share") picks the cell on each row.

**Backend (`jobs.py`).** `readiness_runs(db, uid, item_id)` → every scored run oldest→newest with `{as_of, overall,
dimensions:{key: score|None}}` (unavailable dim → None). `readiness_items_detail(db, uid, brands)` → latest-per-item,
worst-first, each `{item_id, title, overall, dimensions:{key: score|None}}`. `pages._readiness_dim_context(runs)` now
takes the runs list (so the drill + item table share one read); `_readiness_scores_row(name, latest)` shapes a table
row reused by both views.

**Rail (`_rail.html`).** Moved the **Insights** group to sit directly after **Competitive Tracking** (was after
Creative Studio): Dashboard · Portfolio Management · Competitive Tracking · **Insights** · Content Scoring · Product
Copy · Creative Studio · Reports · Contact Us. Nav tests still green (they assert presence/visibility, not order).

**Tests + verification.** +2 jobs tests (`readiness_runs`, `readiness_items_detail`); the two readiness page tests
updated (old static-table assertion → interactive drill + Content Scores table). **936 pass, ruff clean.**
Browser-verified under local dev (set dev passwords + seeded a few historical scored runs on two throwaway local
accounts — app.db is gitignored, so none of that is in the repo): all-items table columns, the live dimension swap
(Imagery → KPI 78/100, −12 pts, chart redraws), the bottom tables on all three drills, and the new rail order.

**Ops.** `unset GITHUB_TOKEN` before `gh` (invalid env token still shadows the good keyring login). Repo auto-merge
off + `gh pr merge` classifier-blocked → **user merged #91 manually**; Deploy runs off main on merge and confirmed
green/LIVE.

---

## Session 63 — ruff BLE001 + E402 enforcement (`ruff.toml`, #90)

Closed the S62 open follow-up. Added a minimal **`ruff.toml`** so the lint surface is pinned — ruff's default rule
set for the pinned 0.17.3 **plus two rules enforced on top**:

```toml
[lint]
extend-select = ["BLE001", "E402"]
```

**BLE001 (blind-except) — zero current findings.** `ruff check . --extend-select BLE001` was already clean: the 20
best-effort swallow sites carry inline `# noqa: BLE001 - <why>`, and the ~14 other `except Exception` sites re-raise
(normalize into `CopyGenError` / `PlanError` / etc.), which BLE001 does not flag. So enabling it is pure
forward-enforcement — a NEW undocumented blind-except that swallows now fails CI. Aligns with the fail-loud /
fail-safe discipline in logging-and-error-handling. (Note: the S62 handoff's "RUF100 stripped ~25 dormant noqas" was
imprecise — 20 `# noqa: BLE001` are present and intact.)

**E402 (import not at top of file) — 17 sites, all legitimate late imports.** worker.py ×15 + wsgi.py ×1 (imports
that MUST follow `load_dotenv()` because the app modules read env at import time) + one test. Handled **per-line**
with inline `# noqa: E402`, deliberately NOT a `[per-file-ignores]` or file-level `# ruff: noqa` blanket — per-line
preserves enforcement (a new misplaced import on a new line is still caught; a per-file ignore would silence future
mistakes in the same file). Two of the 17 were **real fixes, not suppressions**: worker.py's `dataclasses` /
`datetime` / `zoneinfo` have no env dependency so they moved up into the stdlib import group, and
`tests/test_keywords.py`'s one late import moved to the top block.

**Gotcha worth remembering.** A first draft put the literal token `# noqa: E402` inside an *explanatory* comment
above the imports — ruff parsed it as a real directive and RUF100-flagged it as unused. Reword any prose that needs
to mention a noqa token so the token isn't reproduced verbatim.

**Verification (clean CI-matching venv, ruff 0.17.3).** `ruff check .` clean; a stdin negative test
(`… | ruff check --config ruff.toml -` on a blind-except + late import) confirms BLE001 + E402 fire **via the config
file**, not just CLI flags; `pip-audit` clean; **934 tests pass** (unchanged count, so the test-import move lost
nothing). The CVEs a first `pip-audit` showed were drift in the shared local `.venv` (stale/extra packages across
sessions) — gone in a fresh env; this change touches no dependencies.

**State.** Branch `chore/ruff-enforce-ble001-e402`, **PR #90 MERGED** (main `8093982`; code + handoff together).
Lint-only, no runtime change. Repo auto-merge is off and `gh pr merge` is classifier-blocked → merged manually.
Remember to `unset GITHUB_TOKEN` before `gh` (invalid env token shadows the good keyring login).

---

## Session 62 — Dependabot batch triage + ruff 0.17.3 cleanup (#88 + #70/#69/#67/#61/#16)

Cleared the entire Dependabot backlog (6 open dep PRs) — all **merged + deployed**, CI + Deploy green on the final
main (`f6bb0c9`), so every bump is **LIVE** in production. Five were low-risk version bumps; **#88** was the only
one that needed code.

**Triage.** Verified all six locally in one venv (candidate pins layered on current main): **934 tests + pip-audit
clean** with anthropic 2.3 + gunicorn 26 + playwright 1.64.1 + pytest 9.2 all applied together. Notes: anthropic
1 → 2 is two majors, but the app only touches the stable `client.messages.create(...)` surface (injectable for
tests), so it's safe; gunicorn is a vanilla `gunicorn … wsgi:app` invocation (no config file / hooks); #61 is an
action-SHA bump only. **#61 and #16 were on stale bases** (old authlib 1.8.0 CVEs / Sep-era `requirements.txt`) and
needed `@dependabot rebase` to go green + mergeable; the other three merged clean (confirmed via local
`git merge-tree` when GitHub's mergeability showed `unknown`).

**#88 — ruff 0.6.2 → 0.17.3 (`9c0d019`).** 0.17.3 enforces a **much broader default rule set** than 0.6.2:
`ruff check .` went from clean to **121 findings** across I/B/S/UP/SIM/C/RUF/PERF/LOG/G…. The repo has **no ruff
config** — it rides ruff's implicit defaults, which expanded between the two versions (`--select E4,E7,E9,F` is
still clean; the delta is all the newly-default families). Drove `ruff check .` back to green:
- *Mechanical autofixes:* import sorting (I001), `datetime.UTC` (UP017), f-strings (UP032/FLY002), dict literals
  (C408), `next(iter(...))` (RUF015), `_`-prefix for unused unpacks (RUF059).
- *Judgment calls (NOT blind-fixed):* **SIM118** — the `"x" in project.keys()` sites are `sqlite3.Row`, where
  `"x" in row` tests **values**, not column names, so the "simplification" would silently misbehave → kept with
  `# noqa: SIM118` + a why-comment. **B023** — `_tally` (in `_annotate_enhance`) closed over the per-item `counts`
  loop var (called only within the same iteration) → bound explicitly via `counts=counts`. **S110/S112** — the
  best-effort challenge-overlay DOM guards in `ci_scraper._challenge_overlay_present` already carried
  `# noqa: BLE001` → extended the noqa to cover S110/S112 rather than add noisy per-frame logging. **LOG014** — the
  500 errorhandler runs outside an `except`, so `exc_info=True` has no current exception → pass `exc_info=error`.
  **G201** — `logger.exception(...)` in the `seed_demo` rollback handler. **PERF102** — iterate
  `keyword_ids.values()` where the key was unused.
- *Dormant noqa removal:* the RUF100 autofix stripped `# noqa: BLE001` / `# noqa: E402` across ~25 sites — **neither
  rule is in ruff's default set**, so they were never actually enforced (ruff itself labels them "non-enabled").
  Specific intent notes in the app modules were preserved as plain comments; worker.py's uniform
  `except Exception:` loop-guards were left simplified. **Deferred follow-up (user undecided):** a ~3-line
  `[tool.ruff.lint] extend-select = ["BLE001", "E402"]` config would make those directives meaningful again and
  actually enforce blind-except discipline — which matches the global error-handling standards ("do not silently
  swallow exceptions") — and would also pin the lint surface so a future ruff bump can't silently change it.

**Verified:** 934 tests + ruff 0.17.3 + pip-audit all clean locally; CI + Deploy green on every merge and on final
main (`f6bb0c9`).

**Housekeeping.** Stale **#47** (session-35 HANDOFF snapshot) closed. **#68** (Dependabot's own ruff PR) auto-rebased
to propose **0.17.3 → 0.17.4** once #88 landed, then was closed — a ruff **0.17.4** patch bump is available whenever
wanted.

---

## Session 61 — Performance chart polish (#84 stacked trend · #85 per-keyword split · #86 hover tooltips)

Three PRs, all **merged + deployed** (CI + Deploy green on main), closing out the Organic/Paid thread from
sessions 59–60. **No schema change** in any of them — the split columns (`item_sponsored_slots` /
`total_sponsored_slots`) already live **per keyword** on `portfolio_rank_readings`, so everything here is roll-up +
presentation. The trend charts are the dependency-free inline-SVG charts in `app/static/js/performance.js`
(`drawTrend`), CSP-safe (`script-src 'self'`; no inline handlers).

**#84 — stacked Organic/Paid trend (`0b27e53`).** The Share of Search **trend chart** (previously a single
total-share line) now draws a **stacked area** where the split is available: organic (ink `#0b1220`) band on the
bottom, paid (blue `#2e6dff`) band on top, capped by the total line + endpoint dot; the legend switches to two
swatches (Organic/Paid). Applies to the **brand overview** and the item drill's **"All keywords"** view. Server
(`pages.py`): `_discovery_share_split_trend` / `_item_share_split_trend` collect `(organic, paid)` per period —
**only split-bearing periods**, so a pre-split window never invents a mix; `_share_trend_series` emits the stacked
series (`stacked: true` + `organic`/`paid` arrays; `values` = per-period totals so the share domain/axis/label code
is reused) when **≥2** split-bearing periods exist, else falls back to the single total-share line. JS: `drawTrend`
gained a `stacked` branch; `syncLegend` owns the legend (brand charts set it in `drawTrend`; drill charts in
`wireKeywordSelect`, which also syncs it on load since `drawTrend` skips drill-chart legends).

**#85 — per-keyword Organic/Paid in the drill (`2480ec2`).** Selecting a keyword in the Share of Search drill now
**rescopes the whole card** — headline + delta, the **Organic/Paid split block** (sub-metrics, deltas, composition
bar, mix line reading "this keyword's…"), and a **stacked per-keyword trend** — not just the headline. A keyword
still **collecting** its split hides the block and falls back to a single-line chart; "All keywords" restores the
item-level view. **No separate table** — decided with the user; the interactive card replaced the table idea.
Data: new `portfolio_perf.item_keyword_window_split_shares` (`{keyword_id: (organic, paid)}`), same split-scoped SQL
(`_SPLIT_SUMS_SQL` + `_split_shares`) as the item/brand roll-ups. Server: the share keyword-swap context
(`_item_keyword_metric_payload`, share branch) now carries, per view, a `split` (the `_share_split` shape) + a
stacked `series`; `all_split` seeds the default "all keywords" view. Client: a **client-updatable split block** —
new `share_split_live` Jinja macro (data-hooked: `data-kw-split`, `data-split-organic`/`-paid`/`-bar-*`/`-mix`;
always rendered, hidden until a split lands) + `renderSplit` in performance.js, called on select and on load. The
brand view keeps the static `share_split_block` macro.

**#86 — hover tooltips on the trend charts (`45719af`).** Hovering any Performance trend chart snaps a highlight
dot + a vertical guide to the **nearest point** and shows its values in a small tooltip: a **Total/Organic/Paid**
breakdown on the stacked Share of Search chart, `#rank` on Search Rank, `N/100` on Content Readiness. One
implementation (`wireHover` in performance.js) covers all three tabs **and** the per-keyword drill charts (same
`drawTrend`). Mechanics: a transparent hit `<rect>` over the plot (`pointer-events="all"` — a transparent *fill*
wouldn't receive events) drives a nearest-index lookup from the pointer x; the tooltip is **hosted on the chart
card**, not the `.perf-trend` container, so the container's `overflow` can't clip it; it flips below a near-the-top
point and aligns to the card edges so it stays inside. Pure enhancement, re-wired on each redraw (the SVG is
rebuilt). CSS: `.perf-tip*` in `workspace.css`.

**Testing.** #84 added stacked-vs-fallback unit tests + a brand-trend route test; #85 added per-keyword split
roll-up tests (+ its collecting state) and a drill-context test asserting per-keyword `split` + a stacked
per-keyword `series` (934 tests + ruff clean after #85); #86 is JS/CSS only (no Python — the charts have no JS
harness, verified in the browser like the rest of the chart code). All three browser-verified via a harness loading
the real `performance.js`.

**State of the Organic/Paid thread.** Both S60 "deferred follow-ups" are now **DONE** (#84 stacked trend-over-time,
#85 per-keyword split). The live-data timing note still holds: the split accrues forward only, so real (non-demo)
tracked items won't show Organic/Paid on the default **Week** view until ~the week of Nov 9–15 completes (~Nov 16);
the demo account is seeded so it shows now. **Housekeeping:** the old `docs/handoff-s60` local branch is redundant —
its HANDOFF content already matches main (merged as #83, `eee02a2`); safe to delete.

---

## Session 60 — Organic/Paid follow-ups (#81) + demo seeder (#82)

Follow-ups to session 59's Share of Search → Organic/Paid split (#79), both merged + LIVE (main `d0a7aa2`).

**#81 — fit the card + per-item columns.**
- *Card fit:* the Organic/Paid sub-metrics under the Share of Search KPI sat side by side and overflowed the card's
  right edge. They now **stack one per row** with the delta pill aligned right (`.share-split-stats` →
  `flex-direction: column`). Also fixed the mix-line possessive — the caller passes the subject already possessive
  (`this item's` / `your tracked items'`) so singular/plural both read right.
- *Per-item columns:* the **All-items** Share of Search *Tracked Products* table showed one Share column; it now
  shows **Total Share · Organic · Paid**. `portfolio_perf.tracked_items_with_readings` carries `organic_share` /
  `paid_share` per item; the shared products table was generalized — a tab may pass `products_cols` + each row a
  `cells` list for N metric columns, and Rank/Readiness fall back to the single `products_label` + `r.display`/`r.cls`.
  New `_pct_cell` shows a muted "—" for an item still collecting its split (distinct from a measured 0%).
  (One known limit: the 3-column table is built for desktop width; in a very narrow pane the Paid column scrolls off —
  fine for the agency desktop use case.)

**#82 — demo seeder: per-keyword share variation + organic/paid split.** `app/seed_demo.py`'s `_rank_reading` now:
- emits `item_sponsored_slots` / `total_sponsored_slots`, driven by a role-based `_AD_INTENSITY` applied **per day**
  (not an occasional coin flip) so the paid share reads clearly in the composition bar; `sponsored_rank` and the paid
  slot count are kept consistent (sponsored rank iff the item holds a paid slot). Story: winner ~14% paid (earns its
  shelf), leader ~31%, losing ~57% (buys its shelf), opportunity ~25%.
- varies per-keyword share via `_KW_SHARE_FACTORS` (a per-slot multiplier on the item's shelf presence) — previously
  every keyword of an item showed the **same** share (the seeder varied rank, not share). Now keyword shares differ.
- Result: a single `python -m app.seed_demo --email <acct> --reset` produces the full demo story *including*
  Organic/Paid and varied per-keyword shares — no separate backfill.

**Prod demo account.** `demo@ecomm-copilot.com` exists on **production** (not just the demo instance), user_id=10, with
~3,600 seeded readings. Mid-session a one-off backfill (stdlib script, filled only the two NULL split columns, Total
Share untouched, reversible) lit up Organic/Paid before #82 shipped; after #82 deployed, the account was re-seeded
(`seed_demo --reset`) and **verified LIVE** showing per-keyword variation + Organic/Paid. The backfill script lived
in a scratchpad, not the repo. `--reset` only touches that demo account's seeded content and spares real items.

**Timing note for real (non-demo) items.** The split accrues forward only (no raw-SERP backfill). Default views show
the *last completed* period, so real tracked items won't show Organic/Paid on the **Week** view until the week of
Nov 9–15 completes (~Nov 16); Month/Quarter later. The demo account sidesteps this because its history is seeded.

**Aside:** a GitHub Actions platform outage mid-session made #81's merge-CI fail to schedule (empty jobs) until it
recovered; a re-run then passed and deployed. Not a code issue — noted only so a stale red ✗ on an early #81 run
isn't mistaken for a real failure.

---

## Session 59 — Share of Search split into Organic vs Paid (feat/sos-organic-paid-split)

**What it is.** The Performance **Share of Search** tab blended organic and sponsored placements into a single
share number. It now decomposes into **Organic Share** and **Paid Share** (Decomposition definition: each is the
item's slots *of that kind* over **all** page-1 slots, so the two sum to the blended share). This answers the
retail-media question "is my shelf presence earned or bought?" and mirrors the "Paid vs Organic" framing already
on the Competitive Intelligence screen.

**Data pipeline.** `app/item_rank.build_reading` already separated the item's organic vs sponsored positions; it
now also returns `item_sponsored_slots` (the item's own paid placements) and `total_sponsored_slots` (page-wide
ads — a rival's ad counts). No new scrape cost (same SERP fetch). `save_reading` persists both into two new
**nullable** columns on `portfolio_rank_readings`, added to `_SCHEMA` **and** via an additive `_migrate` block
(PRAGMA check → `ALTER TABLE ADD COLUMN`, matching the existing pattern). Nullable on purpose: a `0` DEFAULT would
masquerade as a real "no ads" measurement, so pre-split rows read `NULL` = "split unknown".

**Roll-ups** (`app/portfolio_perf.py`). New `_split_shares()` + shared `_SPLIT_SUMS_SQL`; `organic_share` /
`paid_share` added to `portfolio_rank_summary` (brand) and `item_window_summary` (drill). Crucially the split sums
**only** readings where `item_sponsored_slots IS NOT NULL`, so a window straddling the migration still reports a
correct *blended* total share while organic/paid reflect post-split rows only (they reconcile once the whole
window is post-deploy). Both return `None` until a split-bearing reading lands ("collecting").

**UI** (`insights_performance.html` + `pages.py` `_share_split()` + `workspace.css`). The Share of Search drill
**and** the brand card show Organic/Paid sub-metrics (each with a delta pill), a composition bar reusing the CI
Paid-vs-Organic colours (`.ci-split-bar` / `.ci-org` / `.ci-paid`), and a one-line mix read ("N% of … visibility
is paid"). Rendered by a new `share_split_block()` Jinja macro; guarded on `share_split.available`, so it stays
hidden until the split has data. The existing total-share trend chart + keyword-swap interaction are **untouched**
(the stacked trend-over-time is a deferred follow-up — see below).

**Tests.** 922 passed, ruff clean. New coverage: `build_reading` split counts incl. page-wide sponsored
(`test_item_rank.py`); persistence round-trip; the decomposition roll-up + straddle/collecting cases
(`test_portfolio_perf.py`); and the drill rendering the split block only when data carries the split
(`test_pages.py`).

**Deferred (not in #79).** (1) **Stacked trend-over-time** — the trend chart (`performance.js`) is single-series
and wired to a keyword-swap interaction, so a stacked organic/paid area needs real JS work + per-keyword split
context. (2) **Per-keyword organic/paid** — per-keyword share lives in the compact selectable keyword list, not a
table, so splitting it there needs an interaction rethink.

---

## Session 58 — Share of Search brand card keyword chips (feature/perf-shelf-brand-keywords)

The Share of Search **brand view** (All items) now lists the brand's tracked keywords as chips in the card's
lower half, exactly like the Search Rank brand card (PR #74). The union logic was factored out of `_perf_rank_tab`
into `_tracked_keyword_union(db, uid, tracked)` and used by both `_perf_rank_tab` and `_perf_shelf_tab`; the
template brand-card chip block (`{% if keywords %}` → `.kw-pills`) already rendered it, so no template change was
needed. Merged as PR #77 → main (`06b4493`), LIVE. 917 tests (+1) + ruff clean; browser-verified the chips on the
Share tab brand card. #74/#75/#76 were all merged + LIVE earlier this session (see the header). The Content
Readiness drill is still a static table (its scores aren't keyword trends).

---

## Session 57 — Performance Search Rank: brand keyword chips + tab-scoped item drill (feature/perf-searchrank-tabscope)

**What it is.** Two adjustments to the Performance (Insights) **Search Rank** area, both in
`app/templates/app/insights_performance.html` + `app/routes/pages.py`.

1. **Brand card keyword chips.** The brand-view *Average Search Rank* card (`_perf_rank_tab`) left its lower
   half empty — the metric block is vertically centered in a tall `kpi-tile`. It now lists the brand's tracked
   keywords as chips beneath a hairline divider. Because the brand card averages many items, each with its own
   up-to-5 keywords, there is no single per-item set at this level — the chips are the **deduped union**
   (case-insensitive, first-seen order) across the brand's tracked items. Informational only (no per-keyword
   rank/share here — that lives in the item drill). `_perf_rank_tab` now returns `keywords` as that union (was
   hard-coded `None`); `_perf_shelf_tab` / `_perf_readiness_tab` still return `None`, so chips show on the rank
   tab only. New CSS `.kpi-keywords` / `.kpi-keywords-label` / `.kw-pills` / `.kw-pill` in `workspace.css`.

2. **Tab-scoped item drill.** The item drill (`{% if item %}` branch) used to be **tab-independent** — it showed
   rank KPI/trend, share KPI/trend, the per-keyword table (rank **and** share), content readiness, AND the weekly
   commerce-fact snapshot all at once (it had absorbed the retired "View trends" page). It is now scoped to the
   active tab, matching how the brand view already behaves: **Search Rank** → rank KPI/trend + per-keyword
   **rank** table; **Share of Search** (`tab == 'shelf'`) → share KPI/trend + per-keyword **share** table;
   **Content Readiness** (`tab == 'readiness'`) → the per-dimension score table. The keyword table is one column
   per tab now (was two).

**Weekly commerce snapshot (deliberately dropped from this view).** The Current / trend-metric / Snapshot-history
block (price / availability / rating / reviews / images / video) is **no longer rendered** in the item drill —
the user may reuse it elsewhere but hadn't decided where. Its builder in `_perf_item_detail` (facts, metrics,
latest, has_any, readiness history) is **left fully intact** for that reuse; only the template render was removed.
The `trk_spark` macro import + `.trk-*` CSS are now unused by this template but untouched.

3. **Interactive per-keyword rank in the Search Rank card** (shipped separately as PR #<TBD>, branch
   `feature/perf-rank-keyword-select`, because the first two changes had already merged as PR #74 by the time this
   was built — timing, not a conflict). The rank drill's bottom keyword *table* is **replaced** by a selectable
   keyword list inside the Search Rank KPI card's lower half. Picking a keyword swaps the trend chart AND the KPI
   headline (metric + delta + legend) to that keyword's rank over time; the default **"All keywords"** row shows
   the item average, and clicking the active keyword again resets to it. New data: `portfolio_perf.item_keyword_readings`
   now returns `keyword_id`; new `portfolio_perf.item_keyword_window_ranks` (per-keyword avg rank over a window) is
   the per-period building block; `pages.py:_item_keyword_rank_payload` assembles each keyword's current rank,
   prior-period delta, legend and rank trend series plus an "all" default, built for the rank tab only
   (`_perf_item_detail(..., tab)`). The list is **server-rendered** (keyword + rank) so it still informs without JS;
   `performance.js:wireKeywordSelect` does the CSP-safe swap (keyboard accessible). CSS `.kw-select` / `.kw-opt`.
   Browser-verified select / swap / reset with no console errors.

4. **Same interaction on the Share of Search tab** (added to the same PR #75 branch). The rank-specific payload
   builder was generalized to `_item_keyword_metric_payload(..., metric)` serving both `'rank'` and `'share'`
   (share uses new `portfolio_perf.item_keyword_window_shares`, `_share_cell`, unit `share`, delta in pts; rank is
   unchanged). The drill DOM hooks were made metric-agnostic (`data-kw-drill` / `-metric` / `-delta` / `-legend` /
   `-chart` / `-context`, list value class `.kw-opt-val`), so one `wireKeywordSelect` drives both the Search Rank
   and Share of Search drills. `_perf_item_detail` now builds `rank_keyword_context` on the rank tab and
   `share_keyword_context` on the shelf tab. Both tabs browser-verified (rank #3.0 "No change" / share 50% "+17 pts"
   swaps, legend + chart update, reset) with no console errors. The Content Readiness drill is still a static table.

**Tests.** `tests/test_pages.py`: the old `test_performance_item_drill_shows_commerce_and_keywords` became
`test_performance_item_drill_is_tab_scoped` (asserts rank tab shows the rank card + rank keyword table and NOT
the share card / commerce snapshot; shelf tab shows share + share keyword table and not the rank card — keyed on
markers unique to each card/table, since the tab *labels* always render in the tab bar). Added
`test_performance_rank_brand_card_lists_tracked_keywords` (chips present). `test_performance_readiness_item_drilldown_shows_dimensions`
now drills with `&tab=readiness`. **916 pass, ruff clean.** Browser-verified rank/shelf/readiness drills +
the brand card.

**Open items.** None from this session. Still carried forward: the `landing.html` redesign (deferred — don't
touch piecemeal; still advertises the removed $250 one-time-snapshot card).

---

## Session 56 — Account-manager / helper access model (feature/portfolio-access) — SINCE MERGED (PR #73 → main `ebcabe7`, LIVE 2026-11-04)

**What it is.** An account manager (an `admin` role) owns a portfolio of items (brands) and can grant a helper
(a `user` role) scoped access to a slice of it — the whole portfolio, specific brands, or specific items. The
helper then sees and manages only what they were granted, across Portfolio, Insights, Reports, and the
Dashboard. Branch `feature/portfolio-access` stacks off `main` (`43bc4aa`); **not pushed, not PR'd** (the user
merges manually).

**The locked model (decided with the user).**
- **Admin = account manager / owner; user = helper.** But the deciding factor is *grants, not role*: **a helper
  is a non-admin holding ≥1 grant.** Admins AND plain self-service `user` accounts with no grants are OWNERS of
  their own portfolio and behave exactly as the app always has. (This was a correction mid-build — the first cut
  treated every non-admin as a helper, which would have blanked every existing user account's portfolio,
  including the live demo account. The test suite caught it.)
- **Grant scopes:** `all` / `brand` (case-insensitive) / `item` (one item id), in the new `portfolio_grants`
  table (`owner_user_id, grantee_user_id, scope_type, scope_ref`).
- **Grant = FULL access** on the granted items (toggle tracking, edit keywords) — not view-only. But helpers
  **can't add/import/delete items** (portfolio composition is owner-only) and **can't configure Competitive
  setup** (adding brands/competitors). Report **scheduling is owner-only** too (a schedule is a worker-run
  standing job assembled as the owner); helpers can still generate/download an on-demand report for a granted
  brand.
- **Competitive (CI) is brand-matched:** a helper sees a monitoring group — the Insights → Competitive view and
  the dashboard Competition card — only when the group's own (`type='mine'`) brand matches a granted brand. An
  `all` grant unlocks every group; an **item-only grant unlocks no competitive** (a group is brand-level).

**Architecture.** No `portfolios` table, no data migration — `portfolio_items.user_id` stays the owner and
access is an additive layer. The single place grants turn into filters is **`app/access.py`**:
`resolve_item_scope` → `ItemScope(owner_id, item_ids)`, `resolve_ci_scope` → `CiScope(owner_id, group_ids)`,
`ItemScope.allows(item_id)` (per-item manage gate), `is_helper(conn, viewer)`. Fail-closed throughout; every
brand/item expansion is filtered by `owner_id`, so a stale or forged grant ref can never reach another owner's
data. `item_ids`/`group_ids` of `None` = unrestricted (owner / all-grant); an empty frozenset = nothing in scope.

**Phases (each committed separately on the branch).**
- **Phase 0** (`5e260f8`) — `portfolio_grants` table (auto-created via `_SCHEMA`, no `_migrate`) + `access.py`
  resolvers + unit tests.
- **Phase 1** (`14b1531`) — Portfolio surface scoped (list/add/import/delete/toggle-track/keywords/upload) +
  `tests/test_portfolio_access.py`.
- **Phases 2+3** (`2c5ba6c`) — Insights (Performance/Opportunities/Competitive), Reports, and the Dashboard
  scoped together (they all share the CI monitoring group as the brand selector, so they couldn't be scoped
  apart). Pattern: resolve scope once per request; for an OWNER the scope is unrestricted and behavior is
  byte-for-byte unchanged; for a HELPER the owner is the manager and groups are brand-matched. Shared helpers
  `_accessible_monitoring_groups` / `_pick_monitoring_group`. Report scheduling kept owner-only (no Schedules
  tab for helpers; schedule write routes 403). `tests/test_insights_access.py`.
- **Phase 4** (`8dc3d37`) — **Admin grant-management UI** in User Management (`/admin/users`). `access.py` grew
  the write side: `grant_access` / `revoke_grant` / `list_grants`, all scoped to the acting manager, with every
  brand/item ref validated against that manager's own portfolio (a forged/stale value can't grant foreign data);
  duplicate grants (unique index) and bad scope types raise a user-safe `GrantError`. Routes `admin_grant_add` /
  `admin_grant_revoke` (POST + CSRF + admin-guarded); granting to an admin is refused. `admin_users.html` gained
  a per-user (non-admin only) access panel — current grants with Revoke + an add form whose ref picker follows
  the chosen scope (`admin_users.js`, CSP-safe, degrades without JS); `workspace.css` styles it.
  `tests/test_grant_admin.py` (11 tests).
- **Phase 5** (this commit) — Hid the **Competitive Tracking setup tool** from helpers: the `_rail.html` leaf is
  gated on a new `is_helper` flag now exposed by the `_inject_admin_context` context processor in
  `app/__init__.py`, and `ci_monitoring_home` / `ci_create_monitoring_group` 403 for helpers (the other CI-config
  routes already fail closed — they scope `get_group` to the viewer's own id, and a helper owns no groups).
  `tests/test_helper_nav.py` (5 tests). Logging reviewed — see below. This HANDOFF update.

**Access-decision logging (reviewed Phase 5).** Every allow/deny decision is a breadcrumb and nothing secret is
logged: resolvers log anonymous denies (warning), helper scope resolution with owner + count (info), item-only
"no CI" (info), and the unsupported multi-owner case (warning); the grant write path logs create / duplicate /
revoke with owner-grantee-scope (info) and a revoke that matches nothing (warning — also flags a possible
cross-owner attempt); blocked helper actions (CI setup, CSV import, add/delete) log a warning searchable by
`user_id`. The hot `ItemScope.allows()` predicate is intentionally not logged (per-item, would be noisy — the
calling route logs the outcome). No change was needed.

**Verification.** 915 tests pass (was 899 at the branch point; +16 across the feature's own test files) and ruff
is clean. The full helper flow was browser-verified end to end against a scratch SQLite DB: created a brand grant
through the admin UI, signed in as the helper and confirmed Portfolio (granted brand's items only), Insights
(Performance / Opportunities / Competitive — brand-matched), Reports (granted brand, no Schedules tab), and the
Dashboard (brand count + Competition card) all scope correctly, then revoked the grant and saw the account return
to self-service. Phase 5 re-verified: the helper's rail drops the Competitive Tracking setup leaf (keeping the
read-only Insights → Competitive view) and the setup route returns 403.

**Known follow-up (pre-existing, out of scope).** `app/db.py::_migrate`'s one-time per-item keyword backfill
reads `row["brand"]` on a tuple-factory connection — it would `TypeError` if it ever ran with items present but
`portfolio_keywords` empty. Unreachable in normal use (`portfolio.add_item` always writes keyword rows, so the
table is never empty while items lacking keywords exist), and real DBs already have keyword data so the branch is
skipped. Only a direct-insert seed (as used in dev verification here) can trip it. Worth hardening (set the Row
factory, or fetch columns positionally) but unrelated to this feature.

---

_**S55 goal (user-requested).** A repeatable way to demo the app. Insights/Reporting are time-series and only
read well with weeks of history; Portfolio management demos best live. So: a dedicated demo account holds 4
**showcase** items (seeded history, frozen) that carry the Insights + Reporting story, and 4 **sandbox** items
(real PDPs, no history) for live add/track/edit. Brands come from the user's `test_items.csv` (8 real Walmart
item ids across Tabasco / Ritz / Listerine / Hawaiian Tropic — a multi-brand agency portfolio)._

_**Schema + sweep guard.** New `portfolio_items.demo` column (`_SCHEMA` + `_migrate` add-column, default 0).
Showcase items are `tracked=1, demo=1`: they stay in Insights/Performance (which filter only `tracked=1`) but are
skipped by all three item-tracking sweeps, which now also filter `demo=0` — `item_rank.enqueue_rank_jobs`,
`tracking.enqueue_fact_jobs`, `enqueue_item_tracking.enqueue_weekly_readiness`. So a live scrape never overwrites
or breaks the curated demo history. Competitive demo groups use `monitoring_enabled=0`, which the CI sweep
already skips — no CI schema change needed._

_**`app/seed_demo.py`** (sibling of `enable_tracking.py`): deterministic (fixed RNG seed) + idempotent
(`--reset` wipes only this user's seeded data — showcase by the demo flag, sandbox by exact dedupe keys, CI
groups by name, readiness scores by `batch_id='demo-seed'` — then re-seeds). Per showcase brand it seeds the item
+ 5 keywords, ~`--days` (default 180) of daily `portfolio_rank_readings`, weekly `portfolio_item_facts`, weekly
`scored_items` (role-shaped `overall` + synthesized 5-dimension `result_json`), and a Competitive group (mine +
3 competitors + products + 3 keywords + weekly `ci_runs` → `ci_share_of_search` rollup + raw `ci_search_results`
cards whose *mine* rows carry the tracked `item_id`, so the dashboard Competition card's SKU-count numerator
matches the share-of-search story + late-window `ci_ad_units`). Four narratives: Tabasco=winner (rank 18→4, share
15→40%), Ritz=steady leader, Listerine=losing ground, Hawaiian Tropic=opportunity ("tanning oil" stuck off page
1). Sets `users.default_ci_group_id` to the hero (Tabasco) group. Sandbox items: `demo=0, tracked=0`, 5 keyword
rows, no history. Usage: `python -m app.seed_demo --email <demo> --reset [--days 180]`; the demo user must
pre-exist (admin provision) or pass `--create-user` with `DEMO_ACCOUNT_PASSWORD` set (hashed via werkzeug, never
logged)._

_**Verification.** 5 new tests in `tests/test_seed_demo.py` (868 total, was 863) — migration adds the column, the
three sweeps exclude `demo=1` while keeping real items, seed builds the expected shape, `--reset` is idempotent +
spares real items. ruff clean on the full tree. Browser-verified against a scratch DB (`demo@local.test`, seeded
`--days 60`): dashboard + Performance render the Tabasco winner story (#4.6 ↑, 86/100, 37.3% shelf ↑2.7) and the
Listerine losing story (#12.4 ↓, 64/100, 26.6% ↓1.7). Fixed a Competition-card bug found mid-build: seeded
`ci_search_results` originally had NULL `item_id` → card read 0.0% shelf; now mine cards carry the tracked id so
it matches SoS. Files: `app/db.py`, `app/item_rank.py`, `app/tracking.py`, `app/enqueue_item_tracking.py`,
`app/seed_demo.py` (new), `tests/test_seed_demo.py` (new)._

_**⬛ PENDING ops (not done).** Branch not merged/deployed; no CI/Deploy run yet. After merge + deploy, provision
the demo account (admin UI, or `--create-user` + `DEMO_ACCOUNT_PASSWORD`) and run
`python -m app.seed_demo --email <demo> --reset` on the droplet._

_Last updated: 2026-11-03 (session 54 — **Portfolio upload setup-progress visibility — one commit `b32d555`,
CI + Deploy CONFIRMED green + LIVE. main=`b32d555`.** 863 tests + ruff clean. No dependency changes. This block
brings HANDOFF current through S54, catching up S53 + S54 which the S52 block had not yet covered.)_

_**S54 scope — new Portfolio feature (user-requested), direct-pushed to `main`.** Surface the background setup
work that runs after an item is uploaded, so a processing item no longer looks dead. On upload (CSV import or
single-add) items insert `title_status='queued'` + seeded keywords; the always-on `worker.py` (systemd, polls
5s; `process_portfolio_descriptors_one` is the lowest-priority drain, one item/loop) scrapes the PDP
(`fetch_item_descriptors`) and makes an AI keyword call (`save_descriptors` → `keyword_ai`), moving
`title_status` `queued → fetching → done|error`. The list previously showed none of this — `list_items` did not
even select `title_status`, so a processing item just showed `—`._

_**Approach (reuses the `pdp_results.html` precedent — NO new route).** (1) `portfolio.list_items` now SELECTs
`title_status`. (2) New **Status** column in `portfolio.html` (3rd column, after Item #; empty-filtered
`colspan` 6→7) rendering a per-item pill that REUSES the shared `.status-badge` chip plus a `pf-status-*`
modifier: Queued (grey, dot) / Fetching (accent-blue, pulsing dot) / Ready (green) / Couldn't fetch (red,
tooltip notes the item is still usable — a blocked scrape leaves the seeded defaults, never removes the item).
(3) Progress **banner** (`.pf-setup-banner`, accent wash + spinner) above the Managed Items list while any item
is queued/fetching, counting ONLY in-flight items (`setting_up` / `setup_count` Jinja vars). (4) **Auto-refresh:**
a `head_extra` block emits `<meta name="portfolio-refresh-seconds" content="5">` + a `<noscript>` meta-refresh
ONLY when `setup_count > 0`; a new IIFE in `portfolio.js` reads the meta and reloads every 5s, but PAUSES
(re-arms) while a keyword edit form is open (`[data-pf-kw-form]:not([hidden])`) or the filter search has text,
and stashes `pane.scrollTop` under the SAME `pf-pane-scroll` key the existing scroll-restore block consumes._

_**CSS (`workspace.css`).** `color-mix` avoided (unused elsewhere in the file) → `rgba(46,109,255,.07/.3)` accent
tints matching the file's rgba convention; the shared `imageset-spin` keyframe is reused for the banner spinner,
and a new `pf-status-pulse` keyframe animates the fetching dot; both guarded by `prefers-reduced-motion`. Scope
note: the only post-upload activity is this descriptor/keyword backfill — daily rank tracking runs on the
scheduler, so it is intentionally not part of this indicator._

_**Verification.** 5 new tests in `test_portfolio.py` (now 863 total, was 858) + ruff clean on the full tree.
Browser-checked on a local fresh server (seeded `preview@example.com`, LOCAL app.db): all three pill states +
the banner count + the 5s reload loop (server logs showed GETs every 5s) + no JS console errors. CI
(41762615007) + Deploy (41763000484) CONFIRMED green; live `ecomm-copilot.com/static/css/workspace.css` serves
the new `.pf-setup-banner` / `.pf-status-fetching` rules, landing 200. Files: `app/portfolio.py`,
`app/templates/app/portfolio.html`, `app/static/js/portfolio.js`, `app/static/css/workspace.css`,
`tests/test_portfolio.py`._

_**S53 scope — visual-only cosmetic pass (user-driven), direct-pushed to `main`.** Two commits, both CI + Deploy
CONFIRMED green + LIVE. main after S53 = `9c1da21`. 858 tests + ruff clean. No dependency changes._

_**Commit 1 `6cc3579` — chart labels + dashboard/admin/Reports polish (7 fixes).** (1) Dashboard card trend
charts: wide week x-labels (e.g. "Oct 26–Nov 1") spilled past the card because they were `text-anchor="middle"`
at the right plot edge under `.ds-chart{overflow:visible}` — `_card_chart()` (`routes/pages.py`) now emits an
`anchor` per x_label (first→`start`, last→`end`, else `middle`) and the dashboard.html macro uses
`text-anchor="{{ xl.anchor }}"`. (2) Same end-anchor fix applied to the client-side trend charts (`performance.js`
+ `competitive.js`); `ci_charts.js` draws only y-labels + hover dates, so untouched. (3) Dashboard background:
soft purple→blue radial wash top-right of `body.page-dashboard .pane` (dashboard.css, CSS-only/CSP-safe). (4)
Performance Insights tab order matched to the dashboard card order (Discoverability → Conversion → Competition):
`_PERF_TABS = ("rank","readiness","shelf")` (was `("rank","shelf","readiness")`). (5) Admin User Management +
Messages tables bumped from the dense 9px `.admin-table` base to readable 12.5px via a `table-readable` class.
(6) User Management role `<select>` → premium single-chevron (`.admin-role-select` added to the premium select
rule groups in premium.css)._

_**Commit 2 `9c1da21` — Reports Create-New scope row.** Order now Brand · Period · Apply — the Apply `<button>`
moved OUT of the brand `<form>` to the end of `.report-scope-controls`, still submitting via
`form="report-scope-form"`; Apply height set to 40px (`.report-apply`) to match the Brand select; spacing added
under "Report scope"; field labels uppercased. docs/HANDOFF.md was NOT updated in S53 (it still read S52 until
this S54 catch-up)._

_**S52 scope — visual-only cosmetic pass (user-driven, iterative), direct-pushed to `main`.** Six small changes,
all in CSS (+ two small Jinja edits for labels/one class). No routes/data/JS changes._

_**Commit 1 `81a1bd3` — Dashboard + Insights header controls.** (a) Dashboard cards made flex columns so each card's
"Dig it" deep-link pins to the bottom-left and the three align regardless of content height (`margin-top:auto` +
`align-self:flex-start`, dashboard.css). (b) Dashboard brand `<select>` given a custom chevron (appearance:none + inline
SVG data-URI, inset `right 14px`) because the native arrow hugs the edge and ignores padding. (c) "Brand" / "Period"
field labels added above the dashboard controls (new `.briefing-field` / `.briefing-field-label`, `briefing-controls`
set to `align-items:flex-end` so the unlabeled "Set as default" star aligns on the controls' baseline; dashboard.html +
dashboard.css). (d) Insights Brand/Item dropdowns (Performance, Opportunities, Competitive Intelligence) matched to the
dashboard select style via `body.workspace .perf-controls .ci-select` (premium.css). (e) Competitive Intelligence's
Brand+Period kept inline (one row, parity with Opportunities) via a shared `perf-controls-inline` class = `flex-shrink:0`
on BOTH Opportunities + Competitive `.perf-controls`; its longer title/subtitle otherwise stole header width (the header
is `justify-content:space-between`) and wrapped the cluster to two rows. Performance's wider three-control row is left to
wrap as the intended narrow-width fallback (flex-shrink:0 there risks overflow < ~1200px)._

_**Commit 2 `6311aa1` — Reports screen dropdowns.** The Reports Create-New + Schedules controls reuse `.briefing-select`
and `.briefing-periods`, but on `body.workspace` (not `page-dashboard`) they fell back to the flat native-arrow /
full-width-bar style. (a) Extended the shared premium-select rule to the Reports selects — Create-New Brand + all four
Schedules selects (brand, cadence, day-of-week, day-of-month) — scoped to `.report-create` + `.report-schedule-form`.
(b) Create-New period toggle (`.report-periods`) re-skinned into the dashboard's content-width segmented pill
(`display:flex; width:fit-content`, solid-blue active segment). All premium.css._

_**Verification.** Browser-checked on a local fresh server (demo@test.local, LOCAL app.db) at desktop/narrow/mobile
widths — note `briefing-period`/`report-periods` active (blue) state only shows for brands with completed-period data;
demo brands show the "gathering/disabled" state, so the segmented pills render but no segment is blue locally (blue
confirmed via computed style). CI (41579805891, 41581223542) + Deploy (41580125213, 41581551737) CONFIRMED green; live
`ecomm-copilot.com/static/css/premium.css` serves the new `perf-controls-inline` + `report-periods` rules, dashboard.css
serves `briefing-field-label`, landing 200. No console/CSP errors (the chevron is an inline data-URI, CSP is script-src
only)._

_**S51 scope — DASHBOARD ONLY (user-chosen), visual-only.** Redesigned `/app` to a premium "commerce intelligence" look
(soft shadows, 12–16px radii, `#356DFF` blue / `#8B5CF6` purple palette, in-card trend charts, a polished "Recommended
Actions" panel). Pushed to `main` (solo-dev direct-push workflow)._

_**1) Isolated, reversible CSS architecture.** All new styling lives in a NEW stylesheet
**`app/static/css/dashboard.css`**, every rule scoped under **`body.page-dashboard`**, loaded ONLY on the dashboard via
`dashboard.html`'s `head_extra`. `base.html` gained an additive `{% block body_class %}` hook (dashboard.html sets
`page-dashboard`). The flat global system is UNTOUCHED — `tokens.css` ("no shadows, nothing rounder than 4px") and the
shared 4,272-line `workspace.css` are not modified, so **every other authenticated screen is unchanged / still flat**.
Rolling the premium look app-wide later = drop the `body.page-dashboard` scope prefix / promote these tokens global._

_**2) `dashboard.html` reworked** to the new layout: in-content breadcrumb, "Portfolio Overview" title, icon-headed
summary cards, in-card SVG trend charts, Conversion's gradient readiness bar + Strong/Needs-work/Missing blocks, and the
elevated "Recommended Actions" panel (badges + CTA buttons). All routes/forms/`url_for`/data keys preserved. CSP-safe
(CSP is `script-src 'self'`): no inline styles/scripts — chart axis labels are SVG `<text>`, the progress fill is an SVG
rect `width` attribute (mirrors the existing `opp_meter` pattern), no new JS._

_**3) Read-only data additions (no business-logic / API / schema change).** `pages.py`: new `_card_chart` helper +
wired the Discoverability chart from `_discovery_trend(...,"rank")` and the Competition chart from the shelf-share
`trend` (both endpoints match their card headline, so charts never contradict the metric), plus Conversion's progress +
three buckets. `jobs.readiness_missing_count` computes the "Missing" bucket (brand portfolio products with no score).
Charts return `None` / hide gracefully when history is thin._

_**Deploy status — CONFIRMED green + LIVE 2026-11-02.** CI run 41565653595 SUCCESS 3m6s → chained Deploy 41565983343
SUCCESS; live-verified `ecomm-copilot.com/static/css/dashboard.css` serves 200 with 136 `body.page-dashboard` rules,
landing 200. Browser-verified locally (empty state + a throwaway seed — `Seed Hot Sauce` group, `seed-*` ids on
demo@test.local, LOCAL `app.db` only, never prod — for the populated cards + charts + Recommended Actions; desktop +
mobile; no console/CSP errors)._

_**Deliberate deviations from the mockup (flagged to user, OPEN):** (a) the Competition purple chart needs CI scrape data
(`ci_search_results`) to populate — shows the graceful "gathering" state otherwise; it uses the SAME chart macro as
Discoverability's (verified), so it renders identically once CI data exists. (b) The "AI-Powered Insights" badge was
OMITTED — the dashboard opportunities are rule-based, not LLM-generated (the brief said show it only if truly AI). (c)
The nav rail does NOT collapse on mobile — pre-existing GLOBAL shell behavior in `workspace.css`, out of the
dashboard-only scope; good candidate for a separate app-wide responsive pass alongside rolling the look out._

_**Open items after S51 (carried forward, unchanged):** S44 `python -m app.suggest_keywords` droplet run (regen the 8
tracked items 3→5 keywords); `landing.html` redesign (deferred — don't touch piecemeal; still advertises the removed
$250 snapshot card); rolling the premium design system to the other (still-flat) screens. **Env gotcha carried
forward:** invalid `GITHUB_TOKEN` shadows the keyring `gh` login → `env -u GITHUB_TOKEN gh …`._

_Last updated: 2026-11-03 (session 50 — **UI polish across the managed-item pickers and the workspace tables; three
commits, all CONFIRMED green + LIVE.** No dependency changes. 858 tests + ruff clean. This block brings HANDOFF current
through S50.)_

_**S50 scope — three small, independent front-end changes, pushed to `main` (solo-dev direct-push workflow).**_

_**1) Portfolio search on all three "run" pickers (`4616d31`).** Content Scoring + Product Copy (the multi-select
`portfolio_pick_select` macro) and the Image Set Creator (the single-select `portfolio_pick_select_single`) now carry
the same client-side portfolio search the Competitive Tracking setup already uses: a `[data-filter-search]` box inside a
`[data-portfolio-filter]` wrapper filters the `<option>`s in place by their `data-portfolio-row` haystack
(brand/item #/title/URL), with a "no match" empty state. `portfolio.js` is now loaded on `pdp_scoring.html`,
`pdp_copy.html`, and `pdp_image_set.html` (it wasn't before). The single-select's placeholder carries no
`data-portfolio-row` (never hidden), and the search box has no `form=` association (never submits). Pure progressive
enhancement — JS off = every option visible. Ids/names/multi-select/pre-selection unchanged; no server change. Tests
extended in `test_pdp.py`, `test_copy.py`, `test_imageset_prefill.py` (assert the search markup + `portfolio.js`)._

_**2) Readable workspace table font scale (`ff65877`).** The shared `.admin-table` base is 9px (tuned for dense admin
grids — User Management, admin items/copy/messages). New reusable modifier **`.admin-table.table-readable`** (12.5px
cells / 11px header) lifts the *user-facing* tables onto a readable scale while the admin grids stay compact. Applied to:
Portfolio Management managed-items table (also unifies the row — the data columns now match the Tracking column's
controls, `.pf-switch-label` 12.5px / `.pf-kw-term` 12px, which previously stood out against 9px data), Competitive
Tracking home (`ci_monitoring_home` `.ci-group-table`), the setup screen (`tracking_config` both tables), and the
results view (`_ci_results_sections` 5 tables + `_ci_ads`). CSS + template-class only; no behaviour change._

_**3) Image Set picker shows 8 rows (`25487be`).** The Image Set Creator's managed-item picker was a closed
single-select dropdown (one visible row); now `size="8"` renders it as a multi-row listbox like Scoring/Copy. The
`— Select a managed item —` placeholder was dropped (a sized single-select starts with nothing selected and `required`
still forces a pick). `workspace.css` listbox styling (padded option rows + tighter container) extended from
`select.pf-select[multiple]` to `[size]` so the sized single-select gets the same row treatment. Search still filters._

_**Deploy status — all three CONFIRMED green + LIVE.** First push `2266b2e..ff65877` (commits 1+2): CI run 41556492252
SUCCESS 3m21s → chained Deploy 41556874241 SUCCESS; live-verified landing 200, /app/pdp-scoring + /app/pdp-image-set +
/app/competitive-intel/monitoring all 302, deployed `workspace.css` carries `.table-readable`, `portfolio.js` served
200. Second push adds commit 3 (`25487be`) + this handoff. Browser-verified each screen locally (computed font sizes,
8-row listbox height, filtering, no console errors)._

_**Open items after S50 (unchanged):** S44 `python -m app.suggest_keywords` droplet run (regen the 8 tracked items
3→5 keywords); `landing.html` redesign (deferred — don't touch piecemeal; still advertises the removed $250 snapshot
card). **Env gotcha carried forward:** invalid `GITHUB_TOKEN` shadows the keyring `gh` login → `env -u GITHUB_TOKEN gh …`._

_Last updated: 2026-11-02 (session 49 — **verified S48's deploy, removed the dead `/products/bulk` route, finished the
Phase 2 perf-block cleanup, removed the Portfolio "View performance" link, and renamed the Competitive Tracking
"category" wording to "competitive group".** `/products/bulk` committed + LIVE as `edaf2c9` (handoff `a0ce2e0`); the
Phase 2 cleanup + link removal + terminology rename committed together as `3753e61`, CI + Deploy CONFIRMED green + LIVE
(deployed workspace.css no longer has `.pf-track-view`; landing 200, /app/competitive-intel 302). 858 tests + ruff clean.
No dependency changes. This block brings HANDOFF current through S49.)_

_**1) Verified S48 first (it had been pushed with CI/Deploy unconfirmed).** Both the CI run ("Remove the One-Time
Snapshot CI product") and its chained Deploy are green; live site confirms it — the deleted snapshot routes
(`/snapshot`, `/competitive-intel/snapshot`, `/ci/snapshot`) 404, the surviving monitoring routes
(`/app/competitive-intel`, `/monitoring`, `/app/insights/competitive`) 302 to sign-in, landing is 200._

_**2) Removed the orphaned `/products/bulk` flow (`edaf2c9`).** The S46 setup-screen redesign had already replaced the
multi-item product picker with a single-item portfolio selector (`ci_add_owned_item`) + a separate competitor-URL flow
(`ci_add_competitors`), leaving the bulk route with no template caller or `url_for` reference. Deleted: the
`ci_add_products` route (`/app/competitive-intel/groups/<id>/products/bulk`, `pages.py`), the now-orphaned
`ci_config.add_products` helper (its shared validators — `_require_group`, `pdp.validate_item_url` /
`item_number_from_url`, `MAX_PRODUCTS_PER_GROUP` — are KEPT, still used by `add_product`/`add_owned_item`/
`add_competitor_urls`), and the 5 bulk-specific tests in `test_ci_pages.py` (test count 863→858). Live-verified: a GET on
the removed route now 404s in prod (was 405 while the route existed). Note: `seasonal_add_products` in `pages.py` is an
unrelated seasonal-content function — not touched._

_**3) Phase 2 cleanup + removed the Portfolio "View performance" link.** Investigating the "retire item-page perf
blocks" to-do showed S47 had already done the substance (View-trends page fully retired into the Performance drill,
portfolio link renamed to "View performance" — not "View Keywords"). What remained was dead residue: stale "View
trends" mentions in comments (`workspace.css` `.cell-track` + inline-keywords comments, `portfolio.js` enhancement
comment) and orphaned CSS for the retired tracking page's keyword editor (`.pf-kw-row`, `.pf-kw-row .field-sublabel`,
`.pf-kw-form .wbtn` — no template used those classes). Separately, per the user, the **"View performance" link was
removed** from the Portfolio Management list's Tracking column (`portfolio.html`), and its now-dead `.pf-track-view` rule
deleted. The `{% if it.tracked %}` wrapper stays (the tracking-keyword chips live inside it). No route/data change — the
Performance drill is still reachable via Insights → Performance. 858 tests + ruff clean; browser-checked (link gone, page
renders). NOTE: the remaining "View trends" strings in `insights_performance.html` + `pages.py:3152` are accurate
historical references (they describe what the drill absorbed) and were left. NOT yet committed at this point in S49._

_**4) Renamed "category" → "competitive group" on Competitive Tracking (copy only).** Per the user, a tracked
"category" is now a "competitive group" throughout the Competitive Tracking UI: `ci_monitoring_home.html` (subtitle,
"New tracked competitive group" section, hint, name placeholder, "Tracked competitive groups" table title, the
`Competitive group` table header, empty state), `ci_view.html` empty state, and `tracking_config.html` ("…you sell in
this competitive group"). Matching comments/docstrings in those templates + `pages.py` (`ci_create_monitoring_group`,
`ci_group_config`, `ci_add_owned_item`) updated for consistency. **No internal renames** — the DB `ci_groups` table,
the `name` form field, route/function names, and Flask's flash-category mechanic (`with_categories`) are untouched, so
it's a pure copy change. Unrelated "Category" labels elsewhere (Creative Studio image-set, Contact messages) left as-is.
No test asserted the old copy (the "category" strings in `test_ci_pages.py` are arbitrary description values), so 858
tests still pass; browser-verified the renamed screen. **Follow-up tweak (`d103a85`, also LIVE):** per the user, the
create-form's two placeholders were then set to "Category (e.g. Hot Sauce)" (name field) and "Competitor name / Group
description" (description field) — so the create form itself still says "Category" even though the section/table copy
reads "competitive group"._

_**5) Env gotcha carried forward:** an invalid `GITHUB_TOKEN` is exported in the user's shell and shadows the good
keyring login, so bare `gh` commands return `401 Bad credentials`. Workaround used all session: `unset GITHUB_TOKEN`
before each `gh` call. Cleaning up where it's exported (a shell profile) is an offered, not-yet-done fixup._

_**Open items after S49:** `landing.html` redesign (deferred 2026-11-02 — don't touch piecemeal; still advertises the
removed $250 snapshot card); S44 `python -m app.suggest_keywords` droplet run (regen the 8 tracked items 3→5 keywords)._

_Last updated: 2026-11-02 (session 48 — **One-Time Snapshot product FULLY REMOVED** (the S47 deferred open item).
Direct-pushed to `main` (user's choice); CI → Deploy triggered. 863 tests + ruff clean locally; no dependency changes.
This block brings HANDOFF current through S48.)_

_**S48 scope — full removal of the dormant One-Time Snapshot CI mode.** Snapshot was hidden in S45 but its
routes/templates/analysis/data were kept dormant; this session deletes it outright while leaving Daily Monitoring fully
intact. CI groups had two `ci_groups.mode` values ('snapshot' vs 'monitoring'); only 'monitoring' survives._

_**1) Templates deleted (6):** `ci_snapshot_home`, `ci_snapshot_results`, `ci_view_snapshot`, `admin_ci_snapshots`, the
old shared `ci_group_config`, and its `_ci_help` partial (the last two were snapshot-only once monitoring moved to
`tracking_config.html`)._

_**2) `pages.py`:** removed 9 snapshot routes/helpers — `ci_snapshot_home`, `ci_create_snapshot_group`,
`ci_run_snapshot`, `ci_schedule_from_snapshot`, `ci_snapshot_results`, `ci_snapshot_results_pdf`, `ci_view_snapshot`,
`admin_ci_snapshots`, and the `_snapshot_data` gatherer. `ci_group_config` simplified to monitoring-only (always renders
`tracking_config.html`); `ci_delete_group`, the `_ACTIVITY_*` dicts, `_activity_rows`, `ci_activity`, and `_ci_active_nav`
(inlined + deleted) stripped of their snapshot branch. Monitoring's `enqueue_run(run_type="one_time")` baseline path was
verified still in use and KEPT._

_**3) Logic modules:** `ci_analysis.py` — deleted 8 `snapshot_*` aggregations; kept shared `build_rank_placement_map`
(+ `_nearest_tile`) and every `monitoring_*`/`_*_range` helper. `ci_config.py` — removed `clone_group_as_monitoring`,
`GROUP_MODES`→`("monitoring",)`, `create_group` default mode flipped to 'monitoring'. `ci_jobs.py` — removed
`list_snapshot_activity_for_user`, `list_snapshot_runs`, and the two already-dead `count_snapshot_runs*`. `pdf_export.py`
— removed `build_ci_snapshot_pdf`; `_ci_results_flow`'s `with_trend` flag kept (monitoring passes True)._

_**4) Schema (low-risk, no data migration):** `ci_groups.mode` column KEPT but its DEFAULT flipped `'snapshot'→
'monitoring'` (table def + the `_migrate` add-column), so it's now a vestigial discriminator. The lone dormant
snapshot-mode group in the dev DB simply becomes invisible (never listed by `list_groups(mode="monitoring")`); no
rebuild, no row deletion._

_**5) Shared templates tidied:** `_ci_results_sections`, `_ci_ads`, `ci_activity` (snapshot table dropped),
`_rail` (dead commented snapshot leaf removed), `tracking_config` (stale comment). **`landing.html` LEFT UNTOUCHED** on
purpose — its $250 one-time-snapshot marketing card belongs to the deferred landing redesign, not a piecemeal edit._

_**Tests:** deleted ~22 snapshot-only tests and edited the mixed ones across `test_ci_pages`, `test_ci_analysis`,
`test_ci_config`, `test_ci_jobs`, `test_admin`, `test_pages`. Full suite **863** + ruff clean. Browser-verified:
`/competitive-intel`→Competitive Tracking, deleted `/snapshot` 404s, monitoring home + setup screen + activity page all
render clean, no snapshot remnants._

_**Open items after S48:** S44 `python -m app.suggest_keywords` droplet run; `landing.html` redesign (deferred — don't
touch piecemeal; still advertises the removed snapshot card); the old `/products/bulk` route removal; Phase 2 follow-ups
(retire item-page perf blocks / rename "View trends"→"View Keywords"). Net ~2,000 lines removed across 23 files._

_Last updated: 2026-11-02 (session 47 — **Phase 2 SHIPPED: reorient Insights/Performance around per-item tracked
data.** Direct-pushed to `main` (user's choice); CI → Deploy triggered. 884 tests + ruff clean locally; no dependency
changes. This block brings HANDOFF current through S47.)_

_**S47 scope — the Discovery lane re-sourced onto per-item tracking, end to end.** Agreed data model with the user: a
three-lane spine — **Discovery** (per-item rank + share-of-search, from `portfolio_rank_readings`), **Conversion**
(content readiness, `jobs.*`), **Competition** (CI brand-vs-brand shelf share) — applied across the Dashboard cards,
Opportunities, and the Performance drill. Only **Discovery** was mis-wired (its card + Performance tabs read CI data,
and it had no Opportunities lane); Conversion + Competition already matched and were left untouched._

_**1) New data layer — `app/portfolio_perf.py`.** No portfolio-wide aggregation existed before (every `item_rank`
reader is single-item). New date-window roll-ups over `portfolio_rank_readings` joined to tracked `portfolio_items`:
`portfolio_rank_summary`, `tracked_items_with_readings`, `item_window_summary`, `item_keyword_readings` — all
`user_id`-scoped, tracked-only, parameterized. The **route layer owns period→window mapping**: it feeds
`ci_analysis.period_bounds(period, i)` windows in (mirroring `_readiness_trend`), so the module stays period-agnostic.
Per the user, Discovery tabs follow the **Dashboard-selected period** (`wow/mom/qoq/yoy`) — no separate grain/bucket
picker. Brand scoping (**Assumption A**, approved on plan review): scoped to the selected group's "mine" brands,
falling back to all tracked items._

_**2) Dashboard Discoverability card** (`_performance_briefing`) re-sourced from `ci_analysis.monitoring_avg_rank` to
`portfolio_perf.portfolio_rank_summary`; same card shape, delta framed positive=improved (rank fell). Independent of CI
`has_data`._

_**3) Performance** (`_performance_insights` + tab builders): rank tab + "shelf" tab (**relabeled "Share of Search"**)
now read tracked-item data over the selected period; `_PERF_TAB_LABELS` updated. Period buttons are all live (any
window rolls up); the page still requires a monitoring group (brand selector). Drill key changed from CI item_id string
to **portfolio item pk** (IDOR via `portfolio.get_item`). The per-item drill is now **comprehensive + tab-independent**
(`_perf_item_detail`): rank + share KPIs/trends, per-keyword rank+share table, commerce-fact cards + Current + Snapshot
history, and the content-readiness dimension table — this is what absorbs the retired View-trends page._

_**4) Opportunities** — new **Discovery ("Search") lane** on both the Dashboard briefing (`_opportunities`, a proportion
meter of keywords on page 1) and the Opportunities Insights page (`_opportunities_insights`, a "Search" section listing
items with off-page-1 keywords). New `opp_icon`/`gap_icon` 'discovery' glyph. Content + competitive lanes unchanged._

_**5) View-trends page RETIRED** (user's call: "retire it"). Removed route `portfolio_item_tracking` + helpers
`_search_tracking_context`/`_GRAIN_LABELS` + template `portfolio_item_tracking.html`; `item_rank` import dropped from
`pages.py`. Portfolio list link "View trends" → **"View performance"** (→ the Performance drill `?item=<pk>`);
`portfolio_edit_keywords` now always redirects to the catalog. Daily collection pipelines untouched — only the display
page moved._

_**Tests.** New `tests/test_portfolio_perf.py` (7, data-layer); updated `test_pages.py` (dashboard card, perf tabs/drill
re-sourced via a new `_seed_performance` that seeds portfolio readings; new drill + Discovery-opportunity tests);
removed the retired-page tests from `test_portfolio.py`. Full suite **884** + ruff clean. Browser-verified end to end
(Dashboard #5.5/+1.0, Performance tabs + trend charts, drill with commerce facts + snapshot history, old `/tracking`
404s, Portfolio "View performance" links); no CSP errors._

_**Open items (S47).** (a) `pip-audit` locally flags CVEs in local-venv-only tooling (`filelock`/`joserfc`/`msgpack`/
`werkzeug`) — NOT in pinned `requirements.txt`, so CI pip-audit is unaffected (unchanged deps). (b) Assumption A (brand
scoping of Discovery) is live — flip to brand-agnostic if the user prefers the selector govern only Competition/
Conversion. (c) Still open from before: S44 `python -m app.suggest_keywords` droplet run; full Snapshot removal;
`landing.html` redesign (deferred — don't touch piecemeal); the old `/products/bulk` route removal._

_Last updated: 2026-11-02 (session 46 — **Competitive Tracking SETUP-screen redesign + four follow-up refinements,
shipped as FIVE commits DIRECT-PUSHED to `main` (user's choice each round). `origin/main` = `de56f7c`. Commits
`0c9fc30` + `2a52d2c` + `333f6c4` + `e9bd04d` all have CI + Deploy CONFIRMED green + LIVE; the final `de56f7c` had CI
running at handoff with Deploy set to auto-run on green. 881 tests + ruff clean locally; no dependency changes. NEXT =
Phase 2 (unchanged). This block brings HANDOFF current through S46.**)_

_**S46 scope — the monitoring-group SETUP screen, reached by Create or the row "Edit" button on Competitive Tracking
(`tracking_config.html`, route `ci_group_config`). Five commits:**_

_**1) Setup screen redesign (`0c9fc30`).** Breadcrumb reads "Competitive Tracking - Create New Tracking" while a
category is untouched (no brands/products/keywords AND no runs — `is_new` computed in `ci_group_config`), else the
category name; the H1 now shows the category + the description entered on create. Header gained an **Enable / Disable
Tracking** button (replacing "View in Insights") — new route **`ci_disable_monitoring`** (`set_monitoring(False)`, no
run); Enable reuses `ci_schedule_run` (on + baseline); the Tracking section stays for status + "Run now". **"Your brand
& products"** = a searchable single-item portfolio picker; the user's brand is DERIVED from the picked item
(`ci_config.resolve_mine_brand` / `add_owned_item`, new route **`ci_add_owned_item`**). **Competitors** = up to 5 bare
Walmart URLs, one competitor brand per URL labelled from the slug (`ci_config.add_competitor_urls` / `_slug_label`,
route **`ci_add_competitors`**, cap **`MAX_COMPETITORS_PER_GROUP=5`**); delete uses the brand-delete route to free a
slot._

_**2) Listbox + wording (`2a52d2c`).** Per review, the search box and picker are kept SEPARATE (NOT merged into a
combobox); the `<select>` is a multi-row **listbox** (`size` = min(items+1, 10)) so items stay visible while the search
filters. Buttons: "Add to Tracking"→**"Use The Selected Item"**, "Add Competitors"→**"Use These Competing Items"**;
reuse checkbox "…for this category"→"…for this competitive tracking"._

_**3) Button gating + keyword staging (`333f6c4`).** `tracking_config.js` disables "Use The Selected Item" until an
item is picked and "Use These Competing Items" until ≥1 URL is entered (new `.wbtn:disabled`; JS-off fallback =
enabled). Keyword reuse moved from a SERVER auto-copy to CLIENT staging: ticking the reuse checkbox (no longer
submitted — `name="copy_keywords"` dropped, the copy branch in `ci_add_owned_item` REMOVED) drops the item's keywords
into the Keywords input + removable chips; committed via the keyword form, button "Add Keywords"→**"Use These
Keywords"**. So `ci_add_owned_item` now only adds the product (adds NO keywords)._

_**4) Keyword draft persistence + reorder (`e9bd04d`).** BUG FIX: an uncommitted keyword draft was wiped by ANY
POST+reload on the screen (item add, competitor add, deletes, tracking toggle), not just "Use The Selected Item".
`tracking_config.js` now stashes the Keywords input in **`sessionStorage`** (key `ci-kw-draft:<group_id>`) before such
reloads and restores it on load, clearing it on the keyword-commit submit (`data-kw-form`) — same idea as the
`portfolio.js` scroll-restore. (NB `form.submit()` bypasses the submit event; real button clicks fire it.) Keyword
chips now mirror the input (source of truth); × removes a term. Section order is now **products → keywords →
competitors** (Keywords moved above Competitors); the "Tracking is off" hint was reworded to match._

_**5) Keywords "in use" list + home table (`de56f7c`).** Committed keywords now render BELOW the keyword input under a
"Tracking these keywords:" label (the in-use counterpart to the products/competitors areas) — staged chips stay above
the input. Competitive Tracking home table (`ci_monitoring_home.html`): per-row **"View in Insights" REMOVED** and
**"Set Up" renamed to "Edit"** (rows are now just Edit + Delete)._

_**New/changed surfaces (S46 overall).** New routes: `ci_add_owned_item`, `ci_add_competitors`, `ci_disable_monitoring`.
`ci_config.py`: `resolve_mine_brand`, `add_owned_item`, `add_competitor_urls`, `_slug_label`,
`MAX_COMPETITORS_PER_GROUP`. New file `app/static/js/tracking_config.js`. New CSS `.ci-reuse-panel` / `.ci-check` /
`.wbtn:disabled`. Tests: +10 net in `test_ci_pages.py` (owned-item add + IDOR, competitor URLs + cap + delete,
disable, breadcrumb, gating/staging render asserts); full suite now **881**._

_**Open items / gotchas (S46).** (a) The old **`/products/bulk` route + `ci_config.add_products`** are now UNUSED by
the UI but kept + still tested (removal was offered; user hasn't decided). (b) An invalid **`GITHUB_TOKEN` env var
shadows the keyring `gh` login** → run `env -u GITHUB_TOKEN gh …` to read CI. (c) Local `app.db` was scratched during
in-browser verification (temp portfolio items + group-6 test rows inserted then removed; `preview@example.com`/u3 is
the dev login) — gitignored, not committed. (d) `ci_add_owned_item` still accepts the legacy `copy_keywords` form
field but ignores it._

_**Next session (unchanged) — Phase 2:** reorient Insights/Performance around per-item tracked data (item-primary,
competitive secondary; rework not move), then retire item-page perf blocks / rename "View trends" → "View Keywords".
Other open items: the S44 `python -m app.suggest_keywords` droplet run; the FULL Snapshot removal (routes/templates/
`mode` column + data, deferred in favor of "just hide it"); the `landing.html` snapshot marketing line; and the
**landing-page REDESIGN the user deferred (2026-11-02) — do NOT touch `landing.html` piecemeal.**_

---

_Session 45 (2026-11-02) — **Competitive Tracking UI pass: card grid → compact TABLE, Description now
REQUIRED + its own column, and One-Time Snapshot HIDDEN (product is monitoring-only). All three shipped in ONE commit
DIRECT-PUSHED to `main` (`05ac27c`, user's choice); `origin/main` = `05ac27c`; 872 tests + ruff clean locally, CI
running at push (run 41507416784), Deploy auto-runs on green. This session also CONFIRMED the S44 pending verification:
CI for the S44 code (`fc973a9`) passed + Deploy SUCCEEDED (droplet on the fixed code). STILL PENDING from S44: run the
one-time `python -m app.suggest_keywords` on the droplet (regen the 8 tracked items 3→5). NEXT = Phase 2 (reorient
Insights/Performance around per-item tracked data) — unchanged — see "Next session" below.**)_

_**1) Competitive Tracking home: card grid → compact table (`main` `05ac27c`).** The tracked-categories card grid in
`ci_monitoring_home.html` (`.ci-group-grid`/`.ci-group-card`) is now a compact **table** reusing the Portfolio
managed-items pattern (`.card` > `.table-scroll` > `.admin-table`). Columns: **Category** · **Description** ·
**Status** · **Brands · Products · Keywords** (combined count) · right-aligned **Set Up / View in Insights / Delete**
(`wbtn-sm`; new `.ci-delete-form` keeps the delete form inline). Status is a pill: "Tracking on" = black (new
`.status-tracking`, same look as `.status-scored`), "Not tracking yet" = muted base `.status-badge`. NEW CSS in
`workspace.css` (`.ci-group-table`, `.col-desc`, `.status-tracking`, inline delete form). The sibling **CI Snapshot
home shares the `.ci-group-*` card CSS → LEFT INTACT** (that screen is hidden now anyway; see item 3). App is
light-theme only, so no dark-mode concern._

_**2) Description now REQUIRED + shown as its own column (`main` `05ac27c`).** The "New tracked category" form field
dropped "(optional)", gained HTML `required`, and **`ci_create_monitoring_group` server-enforces** a non-blank
description (flash + redirect back — the server is the real guard, enforced at the route NOT the shared
`ci_config.create_group` model, so the dozens of tests that create groups without a description still pass). The
description renders as its **own column right after Category** (capped width + word-wrap via `.col-desc`), replacing
the earlier muted sub-line. NEW `test_monitoring_create_requires_description`; the 7 existing monitoring create-POST
tests in `test_ci_pages.py` gained a `description`._

_**3) One-Time Snapshot HIDDEN — monitoring-only (`main` `05ac27c`). "Just hide it", NOT full removal (user's
explicit choice).** The rail / dashboard / config-help panel were ALREADY monitoring-only (hidden a prior session —
`_rail.html` shows only "Competitive Tracking"; `_ci_help.html` shows snapshot copy only for `mode != 'monitoring'`
groups). This session closed the last reachable snapshot surfaces: **`ci_snapshot_home`**
(`/app/competitive-intel/snapshot`, the list+create screen) and the **legacy bare `ci_home`**
(`/app/competitive-intel`) now **redirect to `ci_monitoring_home`**. The snapshot routes
(`ci_create_snapshot_group`, `ci_run_snapshot`, `ci_snapshot_results`, `ci_view_snapshot`), their templates, the
`ci_groups.mode` column, and any existing snapshot groups are **kept DORMANT (not deleted) → fully reversible**
(restore the `render_template` in `ci_snapshot_home` to bring it back). **LEFT IN PLACE on purpose** (would be
full-removal, not a hide): admin **`/admin/ci-snapshots`** (admin tooling, not user nav); `landing.html` still has ONE
marketing line mentioning a one-time snapshot. Tests: renamed → `test_old_ci_link_redirects_to_monitoring`, NEW
`test_snapshot_home_hidden_redirects_to_monitoring`, and `test_snapshot_create_and_config` dropped its home-GET-200
assertion (the create ROUTE still works, exercising the dormant path for existing data)._

_**4) Commit + push + verification state.** ONE commit `05ac27c` (table + required Description + snapshot hide),
DIRECT-PUSHED to `main`. `origin/main` = `05ac27c`; CI run 41507416784 was in progress at handoff; Deploy auto-runs
on green (no PR → nothing to bind). **872 tests + ruff clean** locally in the working venv; no dependency changes
(pip-audit unaffected). Verified in-browser (dev server, light theme): table at desktop width, required Description
column, both snapshot URLs redirecting to Competitive Tracking. ⚠️ Local `app.db` was mutated for that verification
(set a password on user `preview@example.com` / u3, varied two of its monitoring groups' states) — NOT committed
(`app.db` is gitignored); harmless dev-DB scratch._

_**Next session (unchanged) — Phase 2:** reorient Insights/Performance around per-item tracked data (item-primary,
competitive secondary) — see the session-44 "Next session" block below. Other open items: the S44
`python -m app.suggest_keywords` droplet run; the `landing.html` snapshot marketing line; and the eventual FULL
Snapshot removal (routes/templates/`mode` column + data migration) that the user deferred in favor of "just hide it"._

_**Prior: session 44 (2026-11-02) — Portfolio AI-keyword feature + an Authlib CVE bump, PUSHED to `main` (`fc973a9`).
[UPDATE from S45: the ⚠️ "CI/Deploy NOT verified" below is now RESOLVED — S45 confirmed CI `fc973a9` green + Deploy
succeeded; the only remaining S44 to-do is the droplet `suggest_keywords` run.] 870 tests pass + ruff clean +
pip-audit clean in a CI-matching clean venv locally. NEXT SESSION = Phase 2 — see "Next session" below.**)_

_**1) Portfolio Managed-Items list: Amazon column hidden + keyword type-labels dropped (`main` `00b6d9c`).** Three
user-requested list/keyword changes. (a) **Amazon column hidden** from the Managed Items table (`portfolio.html`) —
list view only; the `amazon_url` is still stored, imported via CSV, and editable on the Upload tab. Empty-filter
row colspan 7→6. (b) **Keyword type-labels dropped:** read-view chips show ONLY the term (removed the
`pf-kw-tag` Brand/Product/Category tag) so each term gets full chip width; the inline + item-page editors now use
**positional** labels ("Keyword 1…5"). `_KEYWORD_SLOT_LABELS` and the `keyword_labels` template arg were removed
(the rollup table's per-keyword `kind` sub-line is gone too). (c) See item 2 for the keyword-model change that
makes the labels vestigial._

_**2) Tracking keywords 3 → 5, now AI-chosen (`main` `00b6d9c`).** The user asked for OpenAI to pick the keywords.
Tracking grew from **3 fixed-kind** keywords to **5 positional** slots holding **AI-chosen free shopper search
terms**. NEW **`app/keyword_ai.py`** — OpenAI chat-completions over HTTPS with `requests` (dependency-light, like
the gpt-image provider), structured JSON output of up to 5 cleaned/deduped terms, key read from `OPENAI_API_KEY`
and **never logged**. **Worker-only** (external call): hooked into `portfolio.save_descriptors` (the descriptors
backfill) — AI picks 5 terms from the item's stored brand + fetched title/size/category. **Gated by env
`KEYWORD_AI_ENABLED` (DEFAULT ON — the user asked to ship it on) + `KEYWORD_AI_MODEL` (default `gpt-4o-mini`).**
**Fail-safe:** on disabled / missing key / any error it falls back to the mechanical `item_keywords.apply_descriptors`
defaults, so an item is never left keyword-less; a **user-edited** slot (`user_edited=1`) is never overwritten by
AI or the backfill._
_- **`item_keywords.py`:** `SLOTS` is now 5 (1-3 keep the historical `brand`/`brand_product_size`/`category` kinds so
  the mechanical fallback can compose them; 4-5 are generic `search` slots). `kind` is **vestigial** (UI no longer
  labels by kind). NEW `VALID_SLOTS`; NEW `set_ai_keywords()` (writes AI terms into non-edited slots, blanks extra
  slots, ensures missing slot rows exist via INSERT OR IGNORE — so legacy 3-slot items gain slots 4-5);
  `generate_defaults` seeds 5; `set_keywords` accepts 1-5._
_- **`portfolio_edit_keywords` route** reads `kw1`…`kw5` (via `VALID_SLOTS`). **`db.py`:** schema comments updated
  (slot 1..5, kind vestigial); the one-time legacy keyword backfill now seeds 5 slots._
_- **NEW admin command `app/suggest_keywords.py`** — one-off regen of existing items' keywords from their
  **already-stored** brand/title (NO Walmart re-scrape, so no Oxylabs cost). `python -m app.suggest_keywords`
  (tracked items), `--all`, or a `PREFIX`. Gated by `KEYWORD_AI_ENABLED`. **PENDING: run this on the droplet after
  deploy to regenerate the 8 tracked items (3→5 keywords); new items get AI keywords automatically.**_
_- **Verified in-app** (dev server): Amazon column gone, chips label-free (5 slots, 2 seeded + 3 blank), editor shows
  "Keyword 1-5". **Tests:** NEW `tests/test_keyword_ai.py` (faked HTTP session — offline); `test_item_keywords` /
  `test_portfolio` / `test_enable_tracking` updated for 5 slots + the AI write path._

_**3) Authlib 1.8.0 → 1.9.1 — CI `pip-audit` CVE bump (`main` `fc973a9`, SEPARATE commit).** The FIRST deploy of
this session FAILED: push of `00b6d9c` → **CI #384 red on `pip-audit`** (NOT the feature — ruff clean, 870 tests
pass), so **Deploy #306 was correctly SKIPPED** (the gate held; the feature never reached production on that push).
Root cause: **Authlib 1.8.0 accrued 8 published CVEs** (PYSEC-2026-4355..4360 + GHSA-6v38-4h7w-rj9h /
GHSA-c73q-w75p-j82v) since the Oct-20 green build — an unrelated **dependabot PR #383** went red for the same
reason, confirming it's environmental. All 8 fixed in **1.9.1**. Our only Authlib use is
`authlib.integrations.flask_client.OAuth` (Google SSO), unchanged 1.8→1.9; verified with an oauth import smoke
test + clean `pip-audit` + the full 870-test suite in a **clean CI-matching venv**. Same pattern as the S43 pillow
bump and the urllib3 pin. **NOTE: a local `.venv` may show extra stale-version pip-audit findings (certifi/filelock/
joserfc/msgpack/werkzeug) that CI does NOT — CI installs fresh and resolves patched transitive versions. Reproduce
CI in a clean venv, not the working `.venv`.**_

_**4) Commits + push state.** Feature `00b6d9c` + Authlib bump `fc973a9`, both **direct-pushed to `main`** (no PR —
the user chose "push to main and deploy"; local `main` in sync with `origin/main` at `fc973a9`). The push re-triggers
CI (#385) → Deploy on green. **Deploy of the fixed code is NOT confirmed from this session** — verify Actions +
droplet SHA next session._

_**5) Cost impact (see [[project-ecomm-cost-architecture]], updated).** (a) **3→5 keywords** raises the item-tracking
daily-rank Oxylabs volume **~40-67% per tracked item** once `suggest_keywords` regens the 8 (baseline ~24/sweep →
~40/sweep; AI also fills slots that were blank before). (b) **NEW THIRD cost event: AI keyword selection** — an
OpenAI chat call per item at backfill + the one-off regen. Cheap (gpt-4o-mini, a few terms) and low-frequency
(per-add / per-regen, NOT per view), but a real new USE cost beyond the prior TWO events. Neither is metered in-app._

_**6) Investigation (no code): Oxylabs day-to-day request variation explained.** The user asked why daily Oxylabs
request counts swing (near-0 days next to 50-79 days) when they expected a flat line + a weekly PDP bump. **It's a
UTC-vs-Central bucketing artifact, not a bug.** The daily rank sweep runs **once/day at a day-of-week-dependent
Central time** (`ecomm-copilot-track-daily.timer`: Mon/Thu 6a · Tue/Fri 2p · Wed/Sat/Sun **10p** CT). The 10p runs
(Wed/Sat/Sun) execute after **midnight UTC**, so the UTC dashboard counts them the NEXT day → **Wed/Sat UTC read ~0**
and **Mon/Thu UTC read double** (two sweeps). Monday is tallest because the **weekly PDP snapshot** (Mon 5a CT) also
lands then. On-demand scoring/copy/image runs add noise; "successful results" excludes bot-blocked requests. The
user's daily table matched this pattern almost exactly (7-day-apart pairs: 0/8, 56/52, 28/24, 0/8, 32/28, 77/79).
**Fix for clarity: view the Oxylabs dashboard in America/Chicago — it flattens to ~24-28/day + a Monday bump.**_

_**Prior: session 43 (2026-10-20) — TWO Portfolio features SHIPPED + LIVE (PR #55, PR #56) + a pillow CVE bump +
the session-42 pending ops item CLOSED. `main` = `065101f`, pushed + deployed (CI→Deploy green, droplet verified at
`065101f`, web+worker active, pillow 13.0.0 live), 857 tests passing, ruff clean.**_

_**1) Portfolio Management reworked (PR #55, `main` 127c0de, live).** Three user-requested changes: (a) **two
server-rendered tabs** — "Managed Items" (the list + filter, `/app/portfolio`) and "Upload Items" (CSV import +
single-add, **new route `/app/portfolio/upload`**); one `portfolio.html` drives both via a `view` flag, tabs use
the shared `.ws-tabs` style (plain links, CSP-safe, JS-off friendly). Import/add still POST to the existing
handlers — on success → redirect to the list (new item shows, tracked + sorted to top), on validation error →
back to the Upload tab. (b) **Tracked-first sort:** `portfolio.list_items` now `ORDER BY tracked DESC, id DESC`.
(c) **Tracking column left-aligned** via new `.cell-track` class (`.cell-action` stays right-aligned for Remove).
(d) **Scroll position preserved** across an in-list action (track toggle / Remove): `portfolio.js` stashes the
offset on submit and re-applies it on reload, then clears it — targets the real scroll container **`.pane`** (the
shell hides body overflow, so `window.scrollY` is always 0), scoped to the managed-items forms, pure enhancement.
New tests: tab split + tracked-first order._

_**1b) Inline tracking keywords on the Portfolio list (PR #56, `main` 065101f, live).** Each **tracked** item now
shows its 3 keywords as labeled chips (Brand / Brand+product+size / Category) **in the Tracking column, under the
toggle** (the keywords ARE the tracking config), and they're **editable inline**: "Edit keywords" swaps the chips
for inputs + Save/Cancel (toggled by `portfolio.js`, event-delegated, CSP-safe). Save reuses the existing
`portfolio_edit_keywords` route with **`return_to=portfolio`** → redirects back to the list (scroll-restore keeps
the place); Cancel discards. Chips show ONLY while tracking is on. Keywords joined the client-side search haystack
(tracked rows carry `data-keywords`). NEW `item_keywords.list_keywords_by_item` (one grouped query, no N+1);
`portfolio_home` passes keywords for tracked items + slot labels. **"View trends" link left intact on purpose —
it's removed/renamed in Phase 2, not now.** New tests: tracked-only chips + return-to-list redirect._

_**1c) Pillow 12.3.0 → 13.0.0 (PR #56, CVE fix).** The 12.3.0 pin accrued 8 published pillow CVEs that the CI
`pip-audit` gate started failing on (blocking EVERY PR, time-based — appeared mid-session after #55 passed).
13.0.0 fixes them and is a drop-in for our image usage (resolution + imageset compose); 857 tests incl. all image
paths pass, live on droplet. (Werkzeug/certifi are unpinned → CI resolves safe latest, so they weren't flagged; a
local venv may show stale-version findings that CI does not.)_

_**2) ⚠️ Session-42 PENDING OPS ITEM — item-tracking systemd units — now DONE + LIVE.** Discovered the units were
**never installed** on the droplet (not just the rotating daily timer — the weekly timer AND the `track@` template
service they both depend on were all missing), so scheduled item tracking wasn't going to fire at all. Installed
all three via the DO path (the `deploy` user actually has full `(ALL:ALL) ALL` sudo, just password-gated outside
the restart allowlist). **Both timers now `enabled` + `active`:** daily rotates (Mon/Thu 6a · Tue/Fri 2p ·
Wed/Sat/Sun 10p CST) → `track@daily.service`; weekly Mon 5a CST → `track@weekly.service`. Schedule math verified.
(/tmp staging `/tmp/ecomm-track-units/` may still exist from the install; harmless.)_

_**3) ⚠️ STALE-FACT CORRECTION — tracking is LIVE with real cost now (was "0 items tracked, nothing scraping").**
As of this session **8 real items are tracked** (user u2 `ricksauls1@gmail.com`: Tabasco, Ritz ×3, Listerine ×2,
Hawaiian Tropic ×2 — all real numeric Walmart ids). Daily rank/share sweeps are firing (first sweep produced 24
clean readings). **Projected weekly Oxylabs volume ≈ 204 requests:** item-tracking daily 8×3=24/day ≈ 168/wk +
weekly PDP 8/wk + CI monitoring (only 4 active keywords, 1×/day) ≈ 28/wk. **Item tracking is now the DOMINANT
scrape driver (~86%)** — relevant to the deferred cost-visibility feature. (Oxylabs $/request rate still needed
from the user to turn volume → dollars; the app still does NOT meter scrape cost in-app.)_

_**NEXT SESSION — Phase 2 (COMMITTED, agreed with the user this session): reorient Insights/Performance around
per-item tracked data.** The user wants **Insights/Performance to focus on ITEM-TRACKED data primarily, competitive
tracking secondarily** (today it's the reverse). KEY GROUNDWORK ALREADY ESTABLISHED THIS SESSION: the two
"performance" surfaces are **different data** — Insights/Performance (`_performance_insights` → `ci_analysis.*` →
`ci_search_results`/`ci_share_of_search`) is **competitive** (you vs competitors across CI keyword GROUPS);
the Portfolio item "View trends" page (`item_rank.*` → `portfolio_rank_readings` + weekly PDP) is **per-managed-item**
rank/share for ITS OWN 3 keywords — and that per-item data lives **NOWHERE ELSE**. So Phase 2 is a real rework
(the two data models don't map 1:1), NOT a move. Plan: (1) make Insights/Performance lead with per-item tracking
(rank, share-of-search, PDP health across managed items), competitive as a secondary section/tab; (2) ONCE that
hosts the per-item performance, strip the performance blocks from the Portfolio item page and either rename its
link "View Keywords" or retire the page (keywords already live inline on the Portfolio list as of PR #56). Scope
first (layout, which metrics lead, how the two data sets coexist, navigation)._

_**Other open items (unchanged):** (a) the session-41 cost-visibility feature (lens question — operator vs client —
still open; now with live item-tracking cost to surface, [[project-ecomm-cost-architecture]]); (b) week-end cost
reconciliation: count actual `portfolio_rank_jobs` rows vs the ~204/wk projection and the user's Oxylabs invoice
(need the Oxylabs $/request rate from the user)._

_**Prior: session 42 (2026-10-20) — TWO FEATURES SHIPPED + LIVE. `main` = `0a68af9`, everything pushed +
deployed (CI→Deploy green), ~855 tests passing, ruff clean. [NOTE: this block's "0 items tracked / no scrape cost"
is now superseded — see session 43 item 3 above.]**_

_**1) Managed-item dropdowns on the intakes (`main` 7ff918c, live).** Content Scoring, Product Copy, and the Image
Set Creator now select products ONLY from the user's managed portfolio via a dropdown — manual URL entry + CSV upload
were removed (adding items lives solely on Portfolio Management). Scoring/Copy use a native `<select multiple
name="urls">`; Image Set uses a single `<select name="managed_url">` + a "Fetch details" button (formaction →
`imageset_fetch`, which now reads `managed_url` with a `url` fallback). NEW macros `portfolio_pick_select` /
`portfolio_pick_select_single` in `_portfolio_pick.html`; the OLD checkbox/radio macros are UNTOUCHED (still used by
Seasonal + Tracking Config). Opportunities `?url=` deep-links now pre-select the matching managed item. No
server-side portfolio gating added (would break many tests; not a security regression — jobs are user-scoped)._

_**2) Per-item keyword tracking (5 phases, `main` cd85031→0816c95, live; daily scrape GATED OFF by default).** Every
portfolio item is auto-tracked on add against **3 editable keywords** (KW1 brand / KW2 brand+product+size / KW3
category); **DAILY** search rank + share-of-search per keyword, **WEEKLY** full-PDP snapshot, rolled up to
**Weekly/Monthly/Quarterly only (never daily)**. Decisions the user set: dropdown selectors, track-on-add, share =
item's slots ÷ ALL placements, keywords auto-gen best-effort + editable._
_- **NEW modules:** `app/item_keywords.py` (keyword gen/CRUD, user-edit protection), `app/item_rank.py`
  (`portfolio_rank_jobs` queue + pure `build_reading` SERP matcher + calendar-bucket readers), `app/scrape_rotation.py`
  (date-ordinal slot rotation), `app/enable_tracking.py` (admin: enable by brand/title/**item_id** prefix)._
_- **NEW tables (additive, auto-migrated on restart):** `portfolio_keywords`, `portfolio_rank_jobs`,
  `portfolio_rank_readings`. Migration seeds keywords for existing items but does NOT auto-enable tracking._
_- **Cadence change:** `enqueue_item_tracking weekly` = commerce facts (`portfolio_fact_jobs`) **+** content re-score
  (`scored_items`); `daily` = rank/share via `item_rank.enqueue_rank_jobs`, GATED by env **`ITEM_TRACKING_RANK_ENABLED`**
  (default off; **set =1 on the droplet now**). The portfolio title backfill became a **descriptors** backfill
  (`fetch.fetch_item_descriptors` → title + size from idml specs + category; `worker.process_portfolio_descriptors_one`
  + `portfolio.save_descriptors` refine KW2/KW3 without clobbering user edits)._
_- **UI:** Portfolio "Tracking" column is a **sliding toggle switch** (green/on, grey/off; CSP-safe submit button,
  server-rendered knob, keeps `pf-track-on` hook). Per-item tracking page: keyword editor + **Search tracking** card
  (grain toggle + bucket picker + per-keyword avg rank & share-of-search with sparklines) + "collecting data" state;
  the weekly PDP (facts + readiness) block kept below. Calendar buckets: weeks anchored at **Jan 1** (7-day bins,
  final short stub), calendar months, calendar quarters (Q1 Jan–Mar …)._

_**3) Daily scrapes → 1×/day at a rotating time (was 3×/day, `main` efe53f3, live).** CI monitoring: the three slot
timers (7/3/11 CST) still fire, but `enqueue_monitoring` runs only the slot `scrape_rotation` picks for today (the
other two no-op) — ~3× Oxylabs cost cut, time still varies across days. `ci_analysis.next_monitoring_run` + the
Competitive-Tracking config copy updated. Item tracking: `ecomm-copilot-track-daily.timer` now rotates by weekday
(6a/2p/10p CST, offset an hour from CI)._

_**⚠️ PENDING OPS (needs the DigitalOcean ROOT web console — the `deploy` user has only scoped sudo for service
restarts; `ssh droplet-deploy` logs in as `deploy`, key `~/.ssh/deploy_wm_ci`):** the new rotating item-tracking
timer file is NOT yet installed on the droplet. Until it is, daily item scraping runs at the OLD fixed **6 AM**. To
apply (as root): `install -m 644 deploy/ecomm-copilot-track-daily.timer /etc/systemd/system/ecomm-copilot-track-daily.timer
&& systemctl daemon-reload && systemctl restart ecomm-copilot-track-daily.timer`. (The CI rotation is pure code → already
live; no droplet action needed there.) Root password was stale this session — reset via DO → droplet → Access if needed._

_**PROD STATE RIGHT NOW:** `ITEM_TRACKING_RANK_ENABLED=1` is set in the droplet `.env` and the worker is on the new
code, but **0 items are tracked** → nothing is scraping. Flipping an item's toggle ON in the app adds it to the
tracked set and it starts daily capture (6 AM for now). ⚠️ The demo products (user `ricksauls1@gmail.com`, u2) carry
**synthetic item ids** (`DEMO-<brand>-<n>`) with real-looking brand/title, so they'll scrape their keywords but never
match a real Walmart SERP result (rank blank, 0% share) — track items with REAL numeric ids (the ~12 real rows) or
edit the demo items' keywords for meaningful numbers. `python -m app.enable_tracking <PREFIX>` bulk-enables by
brand/title/item_id prefix._

_**Next session ideas:** (a) one-time rotating-timer reinstall via DO root console (above); (b) the still-deferred
session-41 cost-visibility feature (scoping Qs below); (c) possibly surface item-tracking cost now that it's live._

_**Prior: session 41 (2026-10-15):** **COST-ARCHITECTURE INVESTIGATION — no code written, `main` clean at
`91928f2`.** Mapped the app's full cost surface ahead of a planned **"cost visibility for actions to be taken"**
feature. Key finding: the app has exactly **TWO cost events** — (1) the **scheduled Oxylabs scrape** (the dominant
cost, currently UNMETERED/invisible in-app) and (2) **on-demand Creative Studio AI actions** (copygen / imageset /
upscale / bg-removal — already per-unit priced). **Everything else is FREE local computation** over that
once-acquired data._

_**Two buckets (as the user framed it):**_
_- **OPERATE (fixed/infra, operator-borne, not represented in app):** Digital Ocean droplet (web + worker + SQLite
  + all timers), domain ecomm-copilot.com, email infra (not built — future). Google OAuth sign-in = free._
_- **USE (variable/per-activity):** split into **data acquisition** (Oxylabs) + **AI content generation** (Creative
  Studio)._

_**Cost drivers (traced in code):**_
_1. **Oxylabs** (`fetch.py`/`keywords.py`/`ci_scraper.py`) — Web Scraper API (`realtime.oxylabs.io`, the main cost:
   1 request **per keyword × group × day** for daily CI monitoring + per tracked item for item-tracking), Web
   Unblocker (`unblock.oxylabs.io`, fallback), residential proxy (`pr.oxylabs.io` / `WALMART_PROXY_*`). **NOT
   metered or estimated anywhere in-app** — the biggest gap. Cost lever = **keywords × groups × days**._
_2. **AI creative (already priced via `*_PRICE_PER_*` env, shows `est_cost` before running):** copygen = Anthropic
   (`COPYGEN_PRICE_PER_ITEM`, **no default → counts-only** until set); imageset = OpenAI `gpt-image-2` scenes +
   Anthropic planning (`IMAGESET_PRICE_PER_IMAGE` default **$0.04/img**); image upscale/enhance = Claid.ai
   (`api.claid.ai`, `IMAGE_UPSCALE_PRICE_PER_IMAGE` default **$0.04/img**); bg-removal = remove.bg/PhotoRoom. All
   providers default to **`"mock"` (free)** until real keys set._
_3. **Product Image Import** (`app/imgimport/`) — **dual-bucket:** source *page* fetch (Amazon/Walmart PDP) renders
   via the **residential proxy** (`use_proxy=True`) = unmetered, **currently inert** awaiting a proxy endpoint;
   direct image URL = plain bandwidth (SSRF-guarded, 25 MB cap), negligible; upscale/white-bg = Claid, **priced**
   (`est_cost` shown). Browsing the gallery is $0 (hotlinked thumbs, nothing downloaded/upscaled at acquire time)._

_**Confirmed FREE ($0, no API, every page load — rule-based local compute over the DB):** content scoring
(`scoring.py` — deterministic, imports only `logging`+`dataclasses`; the vision/AI pass is **deferred/commented
out**); the dashboard 3 cards (`_performance_briefing`, data from `ci_analysis.*` + `jobs.*`); all 3 **Insights**
screens — Performance / Opportunities / Competitive Intelligence (`_performance_insights` / `_opportunities_insights`
/ `_competitive_insights`, all `ci_analysis.*` + `jobs.*` DB reads, **zero external calls**); **PDF + PPTX reports**
(`report_pdf.py`=reportlab, `report_pptx.py`=python-pptx — pure-Python, no browser/network; charts drawn in-code via
`_sos_chart`/`_rank_placement_grid`). ⚠️ The "provider HTTP (Claid)" docstrings in `worker.py` belong to the
image-fix/imageset jobs, NOT `process_report_one`._

_**Insight text is templated, not AI:** every card headline is 3 fixed strings picked by the SIGN of the delta —
`_delta_pill(delta)` → `(display, "up"/"down"/"flat")`, then `_headline(dir, up, down, flat)`. "Rankings are
improving/slipping/holding", "You're winning more shelf/…", "Content health is improving/…". Magnitude only shows in
the pill (`+2.3 spots`) + narrative, never the headline. "Up" = good even for rank (caller passes `prior − current`).
Relevant to the feature: if these were ever **generated** (nuanced by magnitude / naming the moved keyword), that
introduces a per-view LLM cost on a surface that's currently $0._

_**How "actions to be taken" (recommendations) map to cost:** copy rewrite → copygen; imagery upgrade →
imageset/upscale (both already estimable); **sponsored placement / win-back shelf / page-1 presence → EXTERNAL ad
spend (Walmart Connect)** — lives NOWHERE in the app, no rate basis yet. So three maturity tiers: (a) already
estimated (AI creative), (b) incurred-but-invisible (Oxylabs scrape), (c) not-in-app (recommended ad spend)._

_**OPEN scoping decisions for the feature (user deferred all 4 of my AskUserQuestion options — "No preference" —
leaving the calls to me; STILL to resolve before building):**_
_- **Lens:** operator (my own Oxylabs/DO/AI burn, internal dashboard) **vs.** client pass-through (each brand sees
  THEIR action cost, client-facing ROI)? Changes everything. **← the key open question, re-asked at session end.**_
_- **Oxylabs rate source:** accept a **configurable per-request rate** (mirror the AI `*_PRICE_PER_*` pattern) vs.
  wire in the actual Oxylabs plan + DO invoice numbers (user to provide)._
_- My **leaning design** (not committed): attach **cost + effort** to the recommended actions via an **editable
  rate card with sensible defaults** (zero-setup to see value), and **meter the two real cost events** (scrape +
  AI). Surface TBD (inline on existing recs vs. a dedicated ROI area)._

_**Next session:** answer the lens + rate-source questions, then scope/build. Consider capturing this map as a
standalone `docs/cost-architecture.md` if it'll be referenced often._

_Prior: session 40 — **Business Report feature SHIPPED + LIVE in production. Both PRs merged to
`main` and auto-deployed (CI→Deploy both green): PR A #53 (`main` 2640446, on-demand) + PR B #54 (`main` 065534c,
scheduling). Reports timer installed on the droplet. 816 tests, ruff clean. NEW dep `python-pptx==1.0.2`; NEW
tables `generated_reports` + `report_schedules` (additive, auto-applied on restart); optional env
`REPORT_RETENTION_DAYS` (default 90).**_

_**What shipped:** a **Reports** rail area (workspace with 3 tabs). **Create** = generate one monitoring brand's
performance deck over one completed period as a **PDF** and/or **editable PPTX**, downloaded now (synchronous,
pure-Python). **Schedules** = stand up a **weekly** (→ last completed week) or **monthly** (→ last completed
month) auto-build in either/both formats, with an inline **Edit** button. **History** = every generated report,
re-downloadable; scheduled runs land here with a **"new" badge** on the rail leaf (cleared on viewing History).
Deck mirrors the WM example (`WM Dot Com Update/Walmart Performance Deck`): Title → Agenda → Summary (3 KPI cards)
→ Highlights (Wins/Attention) → [Discovery: Search Rank + placement grid, Share of Shelf + chart, Organic/Paid
mix, Insights] → [Content Readiness: scorecard bars, per-item scores, Priority Fixes] → Action Plan (recs) →
Close. **By design: NO secondary/below-the-fold content and NO ratings/reviews** (app captures neither)._

_**Architecture (all in `main` now):** `app/report.py` `assemble_business_report(conn, uid, group, period)` — one
request/worker-safe data layer (no Flask `g`/`request`/`url_for`) reusing `ci_analysis` monitoring aggregations +
`jobs` readiness (NEW `jobs.readiness_dimension_averages`), deriving rule-based Highlights/Insights/Fixes/Recs.
Renderers: `app/report_pdf.py` (reportlab 16:9 **canvas** deck; reuses `pdf_export._sos_chart` +
`_rank_placement_grid`) and `app/report_pptx.py` (python-pptx, native tables + stacked-bar chart). Persistence:
`app/report_store.py` — files at `MEDIA_DIR/reports/<uid>/<token>.<ext>` (mirrors `seasonal/storage.py`;
path-traversal-safe, IDOR-scoped, survives `git pull`); sync path `save_report`, async queue `enqueue_report`
(queued) → `claim_next_report` (running) → `finish_report`/`fail_report`, `reclaim_orphaned_reports`,
`count_unseen_scheduled`/`mark_scheduled_seen` (badge), `prune_old_reports` (retention). Scheduling:
`app/report_schedules.py` (CRUD + validation + pure due-date math `is_due`/`due_schedules`/`next_run_date`;
`last_run_on` dedupe; weekly=`day_of_week` 0-6, monthly=`day_of_month` 1-28; period derived from cadence).
`app/enqueue_reports.py` (daily: enqueue due × formats + prune) run by `deploy/ecomm-copilot-reports.{timer,
service}` (**6:30 AM CST daily**). `worker.py`: `process_report_one` + main-loop claim (light, ahead of the CI
sweep) + startup reclaim. Routes in `routes/pages.py`: `/app/reports` (tab=create|schedules|history), POST
`/app/reports/generate`, `/download/<id>`, `/<id>/delete`, `/schedules` (create+update via hidden `schedule_id`),
`/schedules/<id>/{toggle,delete}` — all `login_required` + IDOR-gated + allowlist-validated. `__init__.py`
injects `reports_new_count` for the badge. UI: `reports_home.html`, `workspace.css`, `_rail.html`. Tests:
`tests/test_report.py` (+18) + `tests/test_report_schedules.py` (+17)._

_**Decisions (locked with user):** both formats · one brand+period scope · scheduled delivery in-app, NOT email
(app has no mail infra — a future infra task) · two-PR staging. **Deploy note:** auto-deploy (`git pull` + `pip
install` + restart web/worker) covered PR A fully and PR B's code/schema/worker; the reports **timer** was the
one manual step (installed on the droplet this session via `sudo install … /etc/systemd/system/ …` + `systemctl
enable --now`)._

_**Loose ends for next session:**_
_1. **`deploy/DEPLOY.md` doc nit** — the "add to an already-provisioned droplet" block for the reports timer shows
   the two `install` lines WITHOUT `sudo` (they need it as the `deploy` user). Units are already installed on
   prod, so this is cosmetic; offered to patch but not yet done — a 1-line fix for correctness next time._
_2. **Dev `app.db` demo data** (dev only, not prod): user `reporttest@example.com` / `TestPass!234`, CI group
   "Tabasco (report demo)" with seeded monitoring/scores, a **monthly-day-15** report schedule, and a few
   generated reports. Harmless; delete anytime. Seed scripts live in the session scratchpad (gone next session)._
_3. **Merged feature branches** `feature/business-report` + `feature/report-scheduling` still exist on origin —
   safe to delete._
_4. **Possible polish (none critical):** email delivery for scheduled reports (needs transactional-email infra +
   SPF/DKIM, tied to the eventual domain work); per-item placement grids in the deck (currently brand-level only);
   a MoM/QoQ/YoY period picker for scheduled reports (cadence currently fixes weekly→wow, monthly→mom)._
_5. User was doing first real **production** click-through (Create/Schedules/History on ecomm-copilot.com) at
   session end — confirm it all renders live if picking this up._

_Prior: session 39 Phase 2 — **CI search scrapers migrated to the Oxylabs `walmart_search`
parser. Branch `feature/ci-search-scraper-api` (PR open). 781 tests, ruff clean. NO migration, NO new env.**
Follow-on to Phase 1 below (which unblocked the PDP `_load_pdp_data` path but left the CI **search** scrapers on
the blocked browser). This migrates the two DOM-based SERP scrapers — `ci_scraper.py:scrape_keyword_page` and
`keywords.py:mine_competitor_titles` — to Oxylabs' maintained `walmart_search` parser (`parse=true`), schema
confirmed by a LIVE probe: each result nests `general.{title, product_id (numeric), sponsored (bool), url
(/ip/<slug>/<num>), pos}`. **NEW `app/scraper_api.py:fetch_walmart_search(keyword)`** (POSTs `source=walmart_search
parse=true`, returns results sorted by `general.pos`) + **`search_enabled()`** (Scraper-API-specific gate — the
Web Unblocker returns HTML not parsed JSON, so SERP needs the Scraper API). **`ci_scraper`:** NEW
`_cards_from_search_results()` maps results → the SAME `{name,item_id,listing_type,product_url}` cards the pure
`build_result_rows` already consumes (reused unchanged; numeric `product_id` + `/ip/` url line up with the
existing join keys); `scrape_keyword_page` uses the API when `search_enabled()`, else the browser.
**`keywords`:** `mine_competitor_titles` gets the same API branch; the organic/sponsored title filter is now a
shared `_collect_competitor_titles()` + `_serp_rows_from_search_results()` used by both paths. **Restores** CI
rankings / share-of-shelf / paid-vs-organic / branded-keyword sponsored-PRODUCT detection through the unblocked
API. **DEFERRED:** headline/video brand-ad CREATIVES (`ci_ad_units`) aren't in the parsed search and never filled
from the datacenter IP, so the API path returns `ads=[]`; the `_capture_ads`/`build_ad_rows` code stays for the
separate ad-detection effort ([[project-ecomm-ci-ad-detection]]). **Worker `process_ci_run` unchanged**
(build_ad_rows([]) → no ad rows). **Tests:** +10 (fetch_walmart_search sort/gating/errors; `_cards_from_search_results`
mapping + end-to-end into build_result_rows; scrape_keyword_page API routing + empty→FetchBlocked; keyword miner
API path + organic-position counting). **NEXT:** merge PR → auto-deploy → smoke-test a live CI keyword scrape on
the droplet (confirm `ci_search_results` populate with organic/sponsored). **Phase 1 (now MERGED+LIVE) summary
follows.** The prior session-39 Phase 1 summary:_

_Session 39 Phase 1 — **Fetch-path hardening: integrated the Oxylabs managed scraping API to
unblock Walmart. Branch `feature/scraper-api`, PR #51 MERGED to main `9484249` + auto-deployed + VALIDATED live
(Walmart unblocked, commerce keys confirmed, full queue→worker→DB smoke test wrote a correct portfolio_item_facts
row; test state restored). 771 tests, ruff clean. NO migration; NEW env (all optional/gated).** The live check
on the droplet surfaced the core problem: **Walmart now hard-blocks every PDP fetch from the droplet with a
"Robot or human?" press-and-hold captcha — direct AND through the Oxylabs residential proxy** (`pr.oxylabs.io:7777`;
decoded block URL was the Tabasco PDP). It's **automation-fingerprint** detection, not just IP, so a residential
proxy doesn't help; the worker log confirmed the same block hitting live CI sweeps. Because all three pipelines
(PDP **scoring**, item-tracking **daily facts**, CI **image caching**) share `app/fetch.py:_load_pdp_data`, they
were all stalled — and the commerce keys could never be validated because no page loads.
**The user chose to harden the fetch path via a licensed managed scraping product (Web Scraper API primary,
Web Unblocker fallback) — NOT DIY captcha/fingerprint bypass (declined; that's bot-detection evasion + a losing
cat-and-mouse).**
**What shipped (Phase 1, the `_load_pdp_data` path):** NEW `app/scraper_api.py` — `fetch_html(url)` POSTs the
Oxylabs Web Scraper API realtime endpoint (`source=universal, render=html` → rendered HTML), falling back to the
Web Unblocker proxy (`x-oxylabs-render:html`, `verify=False` scoped to that one call + warning suppressed
locally); retry-with-backoff on transient failures only (5xx/429/network, never 4xx); block detection via
captcha-SPECIFIC markers (not `fetch._BLOCK_MARKERS`, which false-positive on full markup); creds read from env
ONLY (never `app.config`, never logged). `fetch.py`: NEW `_next_data_from_html()` parses the same
`__NEXT_DATA__` `initialData.data` dict out of API HTML; `_load_pdp_data` + `render_page_html` return via the
API when `scraper_api.scraper_enabled()`, else fall through to the existing browser UNCHANGED. Because every
fetcher (`fetch_pdp`/`fetch_item_facts`/`fetch_main_image_url`/`fetch_title`/`fetch_all_image_urls`) routes
through `_load_pdp_data`, the one change covers scoring + tracking + CI image cache + Amazon image-import.
**Gated:** `OXYLABS_SCRAPER_USERNAME/PASSWORD` (+ optional `_URL`), `OXYLABS_UNBLOCKER_USERNAME/PASSWORD` (+
optional `_SERVER`). ALL blank → `scraper_enabled()` False → browser path (local dev / CI unaffected, no account
needed). Documented in `.env.example` + `deploy/DEPLOY.md`. **Deliberately NOT wired:** the `parse:true`
`walmart_product` structured-JSON path into `fetch_item_facts` — its Oxylabs field names can't be verified
without live creds and a wrong guess reintroduces the silent-None risk; everything uses HTML + our proven
`_extract_*` instead (one fully unit-tested path; live verification then validates OUR extractors = the original
goal). **Tests:** NEW `test_scraper_api.py` (gating / success / Unblocker fallback / block→FetchBlocked /
all-fail→FetchError) + `test_fetch.py` (`_next_data_from_html`, `_load_pdp_data` API-routing without a browser).
**⚠️ PENDING — needs the user:** live verification + the commerce-key validation are BLOCKED on **Oxylabs Web
Scraper API credentials** (a separate product/auth from the residential proxy). Once set in the droplet `.env` +
`systemctl restart ecomm-copilot ecomm-copilot-worker`: re-run `fetch_item_facts`/`fetch_pdp` on a real item (a
validation script is ready), then flag a `portfolio_items.tracked=1`, `python -m app.enqueue_item_tracking daily`,
run the worker once, confirm a `portfolio_item_facts` row + the `/app/portfolio/<id>/tracking` chart. **Also:**
0/27 portfolio items are flagged tracked. **Phase 2 (deferred):** migrate the DOM-based SERP scrapers
(`keywords.py:mine_competitor_titles`, `ci_scraper.py:scrape_keyword_page`) to the Oxylabs `walmart_search`
source — they parse the rendered DOM (+ ad capture not in `__NEXT_DATA__`), so more work; CI runs tolerate blocks
(run marked `done` if ≥1 keyword succeeds) meanwhile. **Phase 3 (optional):** once stable on the API, drop
Xvfb/headed-Chrome for Walmart. The prior session-38 summary follows._

_Session 38 — **Individual item tracking, build #2b (the trends UI). Branch
`feature/item-tracking-ui`, off `feature/item-tracking` (session 37 / the pipeline). 755 tests, ruff clean. NO
migration, NO new env.** A per-item **tracking detail page** (`/app/portfolio/<id>/tracking`,
`portfolio_item_tracking`, IDOR-gated via `portfolio.get_item`) charts the signals the pipeline captures: a
**Current** KPI row (price / availability / rating / reviews), per-metric **trend cards** (price, rating,
reviews, + **content readiness**) each with a current value, change-since-first, and an inline-SVG sparkline
(reuses `_sparkline`'s 120×28 spec; neutral single color — no up/down tinting, since "good" direction differs per
metric), and a full **snapshot-history table** (newest first). Commerce series come from
`tracking.list_facts`; the readiness trend from NEW `jobs.readiness_history` (all scored runs for one item,
oldest→newest — a full-history companion to `readiness_item`/`readiness_items`). Series drop snapshots where a
field was unread, so a metric Walmart didn't expose shows no line rather than zeros. Empty state when nothing's
accrued yet. **Entry point:** a **"View trends"** link on each tracked row in Portfolio Management (shown only
when `tracked`). NEW helper `_tracking_metric` + `portfolio.get_item`; CSS `.trk-*` section in workspace.css
(CSP-safe, no JS). **Tests:** +4 (readiness_history [test_tracking.py], + 3 page route tests [renders/empty/IDOR]
in test_portfolio.py). **Verified live** (railtest, seeded 4 facts + 2 readiness snapshots → all four trend cards,
deltas, history table; "View trends" link present; no real console errors — the seeded demo data was then cleaned
from the dev DB). **With 2a + 2b, individual item tracking is feature-complete.** Open items: (1) **live-validate
the commerce `__NEXT_DATA__` extractor keys on the droplet** (session 37), (2) merge order — PRs **#48** (session
36 competitive tracking), **#49** (session 37 pipeline), then this UI branch; rebase each onto main as the prior
lands. The prior session-37 summary follows._

_Session 37 — **Individual item tracking, build #1 of 2 (the pipeline). Branch
`feature/item-tracking`, off `main` (independent of the sibling session-36 "Competitive Tracking setup" on
`feature/competitive-tracking-setup` / PR #48). 751 tests, ruff clean. ONE additive migration (portfolio_items
`tracked` + two new tables), NO new env.** Part of a 2-part plan the user approved: (1) individual item tracking,
(2) competitive tracking groups — session 36 did #2, this does #1. **Cadence decided by the user: tracked items
+ keyword data DAILY, content readiness WEEKLY** (keyword data is already daily via the CI sweep, so no new work
there).
**What a tracked item gets:** a user flags a portfolio item (new `portfolio_items.tracked`) and it's watched
over time — cheap **commerce facts DAILY** (price / in-stock / rating / review count, + free content facts:
image count, video, title) and a full **content-readiness re-score WEEKLY** (reuses the existing `scored_items`
queue, so the readiness trend plumbing comes free). Item-level *rank* stays out of this flow — rank needs
keyword scraping, which is the competitive-group's job.
**New extraction** (`app/fetch.py`): `_extract_price` / `_extract_rating` / `_extract_review_count` /
`_extract_in_stock` (defensive, multi-path reads of the `__NEXT_DATA__` product node — ⚠️ the exact Walmart keys
[`priceInfo.currentPrice.price/priceString`, `averageRating`/`rating.averageRating`, `numberOfReviews`,
`availabilityStatus`/`canAddToCart`] are the documented ones but were NOT live-validated from this box — confirm
against a real droplet fetch and adjust if a field comes back all-None) + `fetch_item_facts()`, a lean cousin of
`fetch_pdp` that loads the PDP once and skips the slow image-byte downloads (cheap enough for a daily run).
**Storage** (`app/db.py`): `portfolio_items.tracked` (migration + `_SCHEMA`); new `portfolio_fact_jobs` (daily
queue: queued→fetching→done|error) + `portfolio_item_facts` (dated snapshots the trend UI will read). **Store**
`app/tracking.py` (set_tracked [IDOR-scoped], list/count_tracked, enqueue_fact_jobs [skip active/urlless],
claim/save/mark_failed, reclaim_orphaned_fact_jobs, user-scoped list_facts/latest_facts). **Enqueuer**
`app/enqueue_item_tracking.py <daily|weekly>` (daily → facts jobs; weekly → `jobs.enqueue_items` re-score,
one batch per user). **Worker** `worker.py`: `process_fact_one` + a facts drain (grouped with browser work, one
per loop, paced) + startup orphan reclaim. **Timers** `deploy/ecomm-copilot-track@.service` +
`-track-daily.timer` (6AM CST) + `-track-weekly.timer` (Mon 5AM CST); wired into `setup-droplet.sh` + DEPLOY.md
(install manually on the droplet like the CI timers — a git-pull deploy doesn't run setup-droplet.sh).
**UI:** a **Track** toggle per item on Portfolio Management (`portfolio_toggle_track` route, IDOR-scoped;
`list_items` now selects `tracked`); subtitle explains it. **Tests:** `test_tracking.py` (7) + commerce-extractor
tests in `test_fetch.py` (5) + Track-toggle route tests in `test_portfolio.py` (2). **Verified live** (railtest):
migration applied on restart, Portfolio Track column renders + toggles on/off.
**Separate same-session rail change** (on PR #48, not this branch): Portfolio Management + Competitive Tracking
moved directly below Dashboard.
**NEXT = build #2b — the trends UI** (a per-item tracking page charting price / rating / reviews / readiness over
time; history needs to accrue first, which is why pipeline shipped before UI). Also: live-validate the commerce
extractor keys on the droplet. The prior session-36 summary follows._
_Session 36 — (session 36 — **Competitive Tracking setup — revived + redesigned the hidden
monitoring-group config into a first-class, rail-visible feature, with portfolio-backed product entry. On
branch `feature/competitive-tracking-setup` (PR open). 744 tests, ruff clean. NO migration, NO new env.**
The monitoring-group model (brands mine/competitor + products + keywords + the 3×/day sweep that feeds
Insights) already existed, but its entry points had been HIDDEN from the rail since the Insights rework — so
users had the reports with no way to configure what's tracked. This session surfaces + modernizes the setup
side (build #1 of 2; build #2 = individual item tracking on Portfolio, deferred).
**Rail:** NEW standalone leaf **"Competitive Tracking"** (`_rail.html`) directly below Portfolio Management,
with a NEW crosshair/scope `rail_icon` for slug `competitive-tracking` (distinct from Insights' binoculars /
Opportunities' bullseye). active_nav for the monitoring home + config is now `competitive-tracking`
(`_ci_active_nav` monitoring branch + `ci_monitoring_home`).
**Home** (`ci_monitoring_home.html` redesigned in place, same route): "Competitive Tracking" / "tracked
category" wording; New-category create; per-category cards showing tracking on/off, counts, and **Set Up** /
**View in Insights** (→ `insights_competitive?group_id=`) / Delete.
**Setup** — NEW `tracking_config.html`, rendered by `ci_group_config` for **monitoring groups only**
(snapshot groups still use the untouched shared `ci_group_config.html`). Monitoring-only, reorganized into:
Tracking control (reuses `ci_schedule_run`) → **Your brand & products** (mine-brand chips + products table +
the **portfolio picker** `_portfolio_pick.html` checkboxes + a manual-URL field) → **Competitors** (brand
chips + manual-URL products) → **Keywords**. Flat brand/product lists are split by side via Jinja
selectattr/rejectattr; the portfolio picker only appears once a mine brand exists (products must attach to a
brand). Reuses `portfolio.js` (filter) + `ci_config.js` (delete-confirm + the `#ci-run-status` poller);
CSP-safe (no inline `on*`).
**Backend** (`ci_config.py`): NEW `add_products()` bulk add — validates each URL, de-dupes by
`walmart_item_id` against what's already tracked AND within the submission (ci_products has NO DB uniqueness
constraint, so de-dupe is enforced in code), stops at the 500-per-group cap, and returns an
added/skipped/invalid summary; plus `_item_tracked()`. `add_product()` (single) now also rejects a duplicate
item. **Route** NEW `ci_add_products` (`POST /app/competitive-intel/groups/<id>/products/bulk`, IDOR-gated)
unions the picker's `urls[]` with the manual `url` and flashes the per-category summary; `ci_group_config`
now passes `portfolio_items` for monitoring groups.
**Wording:** the user-facing "Daily Monitoring" *setup* links on the dashboard, all three Insights empty
states, and `ci_view` now read "Competitive Tracking" / "tracked brand" (internal/admin/PDF "Daily
Monitoring" strings left alone on purpose).
**Verified live** (`railtest@localhost.test`, seeded groups 24/25): rail leaf + icon, home, the full setup
screen, the portfolio picker rendering a real managed item, and an end-to-end "Added 1 product" through the
picker (test rows then cleaned out of the dev DB) — no console/CSP errors; mobile checked.
**Tests:** +6 in `test_ci_pages.py` (bulk add/dedupe, manual-union, brand-required, invalid-URL, IDOR,
setup-render); updated the monitoring-config + empty-state assertions in
`test_ci_pages`/`test_pages`/`test_competitive`.
**Next: merge the PR (CI → auto-deploy); then build #2 — individual item tracking on Portfolio** (a Track
toggle + a scheduled PDP re-fetch/re-score → per-item content-readiness trend; needs a cadence/cost decision
since re-scoring runs an LLM per item). The prior session-35 summary follows._

_Session 35 — (session 35 — **Competitive Intelligence Insights screen — a NEW third Insights
leaf, tabbed, reporting the competitor field.** On branch `feature/insights-competitive` (PR open).
**738 tests, ruff clean. NO migration, NO new env.** Five of the user's six requested CI capabilities shipped
on ONE tabbed screen under Insights (the 6th, competitive content gaps, was DEFERRED — no competitor-content
data exists; scoring only runs on the user's own products). **Four tabs** (`_CI_TABS`): **Rankings** (top-5
competitor leaderboard by avg page-1 rank + your ordinal-in-field KPI + a multi-brand rank trend) · **Share
of Shelf** (top-5 by brand-level shelf share, inline bars, + share trend) · **Paid vs Organic** (per-brand
organic/sponsored split bars + your mix KPI + a plain-language "read") · **Branded Keyword Ads** (which
competitors run sponsored placements on keywords containing your brand name — exposed/defended/clear per
term — plus a DORMANT headline/video-creative box that fills from `ci_ad_units` once the residential proxy
lands; empty today). **Big finding: the analytics backbone already existed** — `ci_analysis.monitoring_avg_rank`
and `monitoring_brand_share_of_shelf` already return EVERY brand (mine + competitor) with per-brand
organic/sponsored counts, deltas and trends, so 1/2/3/5 were mostly surfacing. **NEW in `ci_analysis.py`:**
`_aligned_brand_trend` + `competitive_rank_trend`/`competitive_share_trend` (multi-brand trend aligned to one
period axis, None = gap), `competitive_paid_organic` (per-brand within-brand mix), `branded_keywords`
(keywords containing a mine-brand name, case-insensitive substring), `competitive_branded_keyword_ads`
(exposed/defended/clear per branded term). **Route** `insights_competitive` (`/app/insights/competitive`) +
`_competitive_insights` + `_ci_rank_tab`/`_ci_shelf_tab`/`_ci_paid_tab`/`_ci_ads_tab` + `_CI_*` constants in
`pages.py`, mirroring `_performance_insights`'s brand(group)/period scaffolding (no item drill). `?tab=` +
`?period=` deep-linkable. **Template** `insights_competitive.html` (reuses `.perf-top`/`.kpi-tile`/`.tbl-card`/
`.perf-dash`); **CSS** a "Competitive Intelligence Insights" section in `workspace.css` (ci-* split bars,
share bars, exposed/defended status, dormant-creatives box) + a `.perf-go[hidden]{display:none}` fix (the
no-JS "Go" button's `.wbtn` display was overriding the UA `[hidden]` rule — affected the Performance page too,
now fixed for both). **JS** NEW `app/static/js/competitive.js` (dependency-free multi-line SVG trend renderer,
rank-axis inverted, None-gaps break the line, mine line near-black on top; CSP-safe brand-select auto-submit).
**Rail:** NEW leaf "Competitive Intelligence" under Insights (`_rail.html` `reporting_items`) + a **binoculars**
`rail_icon` for slug `insights-competitive` (Performance=line, Opportunities=target, Competitive=binoculars).
**Verified live** (dev-seeded `railtest@localhost.test` group 25 `[CI-DEMO]`, Tabasco + 4 hot-sauce
competitors, 6 weeks of backdated data): all four tabs, multi-line trends, split bars, exposed/defended/clear
statuses, Go-button hides, mobile stacks, NO console/CSP errors. **Next: merge the PR** (CI → auto-deploy);
remaining CI idea is the deferred content-gaps capability (needs a new competitor-PDP fetch+score pipeline).
Also still-open cleanup from session-start: stale open PRs (#38 docs, dependabot #24/#23/#22/#16/#13) + stale
local feature branches. The prior session-34 summary follows._

_Session 34 — **Performance: added the 3rd tab, Content Readiness** (PR #45, MERGED).
722 tests, ruff clean, NO migration, NO new env. The Performance screen now mirrors
all three dashboard pillars: Search Rank, Share of Digital Shelf, **Content Readiness**. **Brand view:** KPI
`NN/100` + delta + a readiness **trend** chart + an **all-scored-products** table (worst-first, drillable) —
the trend and full table are the new value (nothing else had them; the dashboard only shows the current number
and Opportunities shows only the gapped items). **Item drill:** the product's overall + a **Dimension Scores**
breakdown (imagery/title/key_features/description, green/red vs the target) + its per-item readiness trend.
Unlike the other two tabs, readiness reads **`scored_items`** (`jobs.readiness_score`/`readiness_items`/new
`readiness_item`), not CI data; it borrows the period for delta/trend like the dashboard Conversion card, and
the whole Performance screen is still gated on a completed CI period (`has_data`). NEW jobs fns:
`readiness_items` (all scored products, worst-first) + `readiness_item` (one product's dims, with `as_of` for
the trend). Route: `_perf_readiness_tab` + `_READINESS_TARGET` (= `jobs.READINESS_STRONG_MIN`, 80) + green/red
via `_readiness_cell`; `_PERF_TABS` gained `"readiness"`. `performance.js` gained a **`score`** chart unit
(fixed 0–100 axis, higher better). Template branches: brand view drops the keyword table when `keywords is
none` (readiness → products full-width); item view shows the dimension table when `item_dims is defined`.
**Dashboard Conversion card "Dig it" now opens `?tab=readiness`** (all three cards → their Performance tabs).
Verified live (dev-seeded `railtest@localhost.test` group 24, incl. backdated score history for the trend).
**With this, the Insights area is complete** (Performance 3 tabs + Opportunities). PR #45 merged to `main`; the
Opportunities PR **#44** (which also carries the new **rail icons** for the two Insights children — Performance =
line chart, Opportunities = target) was rebased onto it and is merging. The prior session-33 summary follows._

_Session 33 — (session 33 — **Insights: Opportunities screen built — a worklist of where the
selected brand can improve, grouped by fix type (Images, Copy, Competitive). On branch
`feature/insights-opportunities` (PR open), 723 tests, ruff clean, NO migration, NO new env.**
Both Insights leaves are now REAL views (Performance from session 32, Opportunities now) — the old
`insights_placeholder` route + template are DELETED. **New view `insights_opportunities`
(`/app/insights/opportunities`)**, brand/period selection mirroring the dashboard briefing. **Three gap
groups, all brand-scoped:** **Images** + **Copy** come from `jobs.readiness_breakdown` (now ENRICHED to
carry the weak-dimension scores per product — additive, existing tests unaffected); **Competitive** = keywords
a competitor leads, via NEW `ci_analysis.monitoring_keyword_leaders` (per-keyword leader + mine/leader share +
gap; companion to the counts-only `monitoring_keyword_leadership`). Each row deep-links into the fix
workflow **prefilled with the product** via a new `?url=` param honored by the intakes (`_prefill_url_or_prefix`
validates it's a real Walmart item URL; wired into `pdp_copy` + `imageset_intake` GET, overriding the autofill
prefix). Images→`imageset_intake`, Copy→`pdp_copy`, Competitive→Performance shelf tab. **Design locked via a
styled HTML preview artifact** (grouped-by-fix, green/red only — no amber, worst-first ordering). **Template**
`insights_opportunities.html` + CSS section in `workspace.css` (classes namespaced **`oi-*`** to avoid
colliding with the dashboard's `opp-*` teaser list); **reuses `performance.js`** for the CSP-safe brand-select
auto-submit (chart/drill parts no-op). **Dashboard**: the capped top-5 Opportunities teaser now has a
**"See all →"** link to the full page (`.opp-eyebrow-row`/`.opp-seeall`). **Empty states:** per-section
"no gaps" + a whole-page "all caught up"; competitive section only shows with a completed period. **Verified
live** (dev-seeded `railtest@localhost.test`, group 24): all three sections, per-item fix links, and the copy
intake prefilled from a `?url=` deep-link; no console/CSP errors. **DEFERRED still: the 3rd "Content Readiness"
Performance tab.** **Next: merge PR; the two Insights pages are done.** The prior session-32 summary follows._

_Session 32 — (session 32 — **Insights: Performance screen built — two tabs (Search Rank,
Share of Digital Shelf) over one monitoring brand + period, with item-level drill-down. On branch
`feature/insights-performance` (PR open), 717 tests, ruff clean, NO migration, NO new env.**
First, the two Insights rail leaves were **renamed** per the user: `performance` ("Performance") +
`opportunities` ("Opportunities") replace the old "Discoverability & Conversion" / "Competitive
Intelligence" stubs. **Opportunities stays an in-design stub**; **Performance is now a real view**
(`insights_performance`, `/app/insights/performance`). **Design was locked via a styled HTML preview
artifact** the user iterated on (near-black trend line per `ci_charts.js`, green/red only — no amber,
Brand→Item rescope-in-place). **Feasibility win:** item-level rank/share needed NO re-scrape — every
page-1 result already carries `ci_search_results.item_id`, matched to tracked `ci_products`. **New
analytics** (`app/ci_analysis.py`, all GROUP BY item_id, mine-brand + active only, LEFT-JOIN so absent
items still show): `mine_items`, `mine_avg_rank` (rank headline), `monitoring_item_avg_rank`,
`monitoring_item_shelf_share` (per-SKU tables + drilled KPI/trend), `item_rank_by_keyword`,
`item_share_by_keyword` (drilled keyword table). Brand-view keyword tables reuse existing
`monitoring_rank_by_keyword` / `monitoring_share_by_keyword` (mine rows). **Route** `_performance_insights`
mirrors the dashboard briefing's brand/period selection (`?group_id=` → saved default → newest; validated
`?period=`); `?tab=rank|shelf` + `?item=` are server-rendered, deep-linkable, IDOR/allow-list-guarded (a
forged item or unowned group falls back, never leaks). **green/red rule:** green = on page 1 / holds slots,
red = not ranked / 0 slots (absent). **Template** `insights_performance.html` + a Performance CSS section in
`workspace.css` (reuses `.ws-tabs`, `.ci-select`, `.ci-periods`, tokens — light-only). **Trend chart** is a
new dependency-free SVG renderer in **`app/static/js/performance.js`** (near-black line, area fill, rank
y-axis inverted + "lower is better"); the same file auto-submits Brand/Item selects (CSP-safe, external —
NO inline `on*`; Go button = no-JS fallback) and makes Tracked-Product rows drill on click. **Dashboard
"Dig it" deep-links re-pointed:** Discoverability card → Performance `?tab=rank`, Competition → `?tab=shelf`
(folds the orphaned `ci_view` in; `ci_view` route still exists, still reached by the competitive
Opportunity). **Verified live** (seeded dev data under `railtest@localhost.test`, group 24): both tabs,
item drill on both tabs, charts, no console/CSP errors. **DEFERRED: a 3rd "Content Readiness" tab** (the
dashboard's Conversion pillar) — tab bar shows only the two for now. **Next: design + build the Opportunities
Insights page** (still a stub), and/or the Content Readiness tab. The prior session-31 summary follows._

_Session 31 — (session 31 — **Dashboard: Opportunities list, Insights rail rework, CSP
selector fix, header redesign — ALL SHIPPED + LIVE across 3 PRs (#40, #41, #42), `main` at `133fe66`.**
No migration, no new env. Also seeded **3 months of tagged demo data** onto prod (see below).
**(1) Opportunities list (#40):** a ranked, deep-linked action list below the three cards, scoped to the
selected brand, built in `_opportunities()` (`pages.py`), added to `_performance_briefing`'s return. Two
sources: **content gaps** from scoring — split into an **image** gap (imagery < 80 → *Create image sets* →
`imageset_intake`) and a **copy** gap (title/key_features/description < 80 → *Open Product Copy* → `pdp_copy`),
via new **`jobs.readiness_breakdown()`** (latest-per-item, parses `result_json` dimensions;
`IMAGE_DIMENSIONS`/`COPY_DIMENSIONS`); and a **competitive** gap — keywords a competitor leads (reuses the
previously-reserved `ci_analysis.monitoring_keyword_leadership`'s `competitor_lead_count` → *See the gaps* →
`ci_view`). Ranked by affected-unit count, capped `OPPORTUNITIES_LIMIT=5`; empty → "all caught up". **Row
indicators (user chose a MIX):** content rows = **proportion meter** (`opp_meter`); competitive row = **trend
sparkline** (`opp_spark` + `_sparkline()`, lead-rate over `TREND_PERIODS`, **direction-colored** green-up/
red-down/grey-flat — by *trend*, not current level). All inline SVG, no JS. **(2) Insights rail rework (#40):**
two NEW leaves — **"Discoverability & Conversion"** + **"Competitive Intelligence"** → in-design stub
(`pages.insights_placeholder`, `/app/insights/<section>`, allow-list → 404 on unknown slug;
`insights_placeholder.html`). The 3 prior Insights leaves (One-Time Snapshot, Daily Monitoring, View All CI
Activity) are **HIDDEN** (commented in `_rail.html`) — routes still live, cards' "Dig it" still reach `ci_view`.
**(3) CSP brand-selector fix (#41) — was a LIVE BUG:** the selector used an inline
`onchange="this.form.submit()"`, blocked by the app's CSP (`script-src 'self'`), so **brand switching did
nothing in prod** (stuck on the default brand). Fixed with an external file **`app/static/js/briefing.js`**
(loaded via the `scripts` block) + a no-JS **"Go"** submit button fallback. ⚠️ **LESSON: no inline `on*`
handlers anywhere — CSP blocks them; use an external JS file.** (`style-src` DOES allow `unsafe-inline`, so
inline styles are fine; inline scripts/handlers are not.) **(4) Header redesign (#42):** filled the empty
top/right — the **brand selector + period toggle moved UP into the Portfolio header** (`dash-header`), and the
old stacked "Your Summary / {brand}" block collapsed to a slim **brand · period** context line
(`.briefing-context`) above the cards, shifting everything up. (A portfolio-wide stat strip was prototyped and
then **removed per user feedback** — only the header/layout change remains.) **703 tests, ruff clean.**
**Next: design the two Insights section pages** (replace the stubs); consider a per-product drill-down from the
opportunity rows (`readiness_breakdown` already returns `image_items`/`copy_items`). The prior session-30
summary follows._

_Session 30 — (session 30 — **Dashboard redesign, Phase 1: the three performance cards**.
Committed on `feature/dashboard-performance-cards`, deploying to production via PR → `main` (CI → auto-deploy).
**694 tests, ruff clean. One additive migration (`users.default_ci_group_id`), no new env.** The dashboard
is now a **per-brand performance briefing**: a simplified **Portfolio** header (brand + product counts only —
the per-user email/agency name and the signup date were dropped) over three cards scoped to one **monitoring
CI group** — **Discoverability = Search Ranking** (tracked SKUs' avg page-1 position, `ci_analysis.monitoring_avg_rank`),
**Conversion = Content Readiness** (avg of each product's latest score /100, new `jobs.readiness_score`),
**Competition = page-1 shelf share** (tracked SKUs' slots ÷ ALL page-1 slots, new
`ci_analysis.monitoring_tracked_shelf_share` — numerator excludes unauthorized third-party listings and
competitors). An always-on **brand selector** switches brand (CI group) with a **savable default** (new
`users.default_ci_group_id`; `POST /app/dashboard/default-brand`, IDOR-guarded) loaded when no `?group_id`;
period reuses the calendar **WoW/MoM/QoQ/YoY** engine (7/30/90-day rolling deferred). Card deep-links renamed
**"Dig it →"**. Everything below the cards (KPI row, 5 activity tables, seasonal nudges, `dashboard.js`) was
**removed from the dashboard** for the upcoming Opportunities build — the View All activity routes still work
but are now **unlinked** (nav gap to revisit). `ci_analysis.monitoring_keyword_leadership` (Keyword Lead Rate)
is **built + tested but intentionally not surfaced**, reserved for the competitive-gaps opportunity.
**Next: the Opportunities area below the cards** — see the session-30 START HERE block. The prior session-29
summary follows._

_Session 29 — (session 29 — **Portfolio Management + managed-items pickers everywhere**.
**✅ ALL SHIPPED + DEPLOYED** across 4 PRs (**#34, #35, #36, #37** squash-merged, CI→deploy green);
`main` at `928fd22`. **686 tests, ruff clean. Two additive migrations, no new env.**
**(1) Portfolio Management (new feature, #34):** a per-user catalog of managed products, new rail
leaf **"Portfolio Management"** below Insights. CSV import / single-add / delete, deduped per user on
the Walmart item # (new `portfolio_items` table, UNIQUE `(user_id, dedupe_key)` = skip-on-duplicate).
New `app/portfolio.py` store, `app/static/js/portfolio.js`, `_portfolio_pick.html` macro. Dashboard
"Products managed"/brands now UNION the portfolio. Plus a **"Download a template"** link on all 5 CSV
upload screens (Scoring, Copy, Acquire Images, Seasonal, Portfolio) via `_csv_template_response`.
**(2) Managed-items pickers on the intakes:** a **"Choose from your managed items"** pick-list ahead
of manual entry — **multi-select checkboxes on Content Scoring, Product Copy, and Seasonal** (#34/#37;
checkboxes post as `urls`, so `collect_items` / the seasonal route `getlist("urls")`-join handle
them), and **single-select radios on the Image Set Creator** (#36, required — the set is for one
product; radios submit via `form=`, selecting auto-fills the prefill URL, stored as `source_url`).
**(3) Unified search + product titles (#36):** one search box (brand / item # / **title** / URL)
replaced the brand dropdown on every picker + the Portfolio screen. Titles aren't in the CSV, so new
`portfolio_items.title` + `title_status` columns (**migrated**; ALTER default enqueues existing rows)
+ a low-priority **worker backfill** (`fetch.fetch_title`; blocked/failed → `title_status='error'`,
terminal). **(4) Brand rule (evolved #34→#35→#36):** Brand is required only where the USER is the
source — **Portfolio add + CSV import**. It is NOT asked for where a fetch/managed-item supplies it:
the **Product Copy brand field was removed** (worker fills from the PDP, #35) and **Image Set brand is
optional** (#36). **(5) Fix (#35):** pick-list rows weren't hiding when filtered —
`.pf-pick-row { display:flex }` overrode `[hidden]`; added `.pf-pick-row[hidden] { display:none }`.
See the START HERE block.
Session 28 — **Seasonal seasons + auto-dates, History-tab
renames, rail cleanup**: added 7 seasons to Seasonal (New Year's, Valentine's Day, Memorial
Day, Father's Day, 4th of July, Labor Day, Thanksgiving) with **auto-defaulted launch /
expiration / reminder dates** (holiday −30d / +1d / 3 business days before launch; floating
holidays computed; summer & back-to-school use representative dates; custom blank). Each tool's
**History tab is now named** for what it produces (Copy Created, Images Acquired, Image Sets
Created, Content Scored, Seasonal Campaigns Created). Seasonal's inline **"Your campaigns" list
was removed** and **History now lists ALL campaigns (drafts included)**. **Copy Studio collapsed
to a single "Product Copy" rail leaf** and **sub-menu icons** were added (Creative Studio + Admin;
**Insights left icon-free** — still WIP). "Your campaigns" / history campaign lists are now a
sortable/searchable `dash-table` (`campaign_table` macro). **3 PRs shipped + live** (#31, #32,
#33), `main` at `114b96b`, **654 tests, ruff clean, no migration, no new env**. Session 27 —
**Nav redesign** (menu cleanup): flatter rail,
feature-named labels, and each content tool is now a workspace with a **Create New / History**
tab (the five "View … History" rail twins removed). **Shipped + live** (PR #30). Session 26 —
**Seasonal Content Campaigns** (new Creative
Content Studio feature), **shipped + live**: create a campaign (season/theme + planning dates),
add products by Walmart/Amazon URL, and the pipeline composites **each product's MAIN image**
onto a fresh **AI-generated seasonal backdrop**, automatically (no image-picking step). Create-
and-download only (no publish), like PDP Image Set. 5 PRs merged + deployed (#25 feature, #26
Retry, #27 grounding/relight, #28 AI-edit mode, #29 composite-default + flat-surface). **Render
mode = composite** (label pixel-exact); AI-edit garbles labels, so it's opt-in only. **Still to
judge: the flat-surface composite output quality (blocked on the user's PhotoRoom account).** See
the START HERE block. Session 25 — **Admin-provisioned accounts**: admins can now
**create** users from User Management (email + role + a temporary password); the account is
flagged `must_change_password`, so at first sign-in a **forced change-password gate**
(`before_request`) blocks the app until they set their own password. Public self-service signup
is unchanged (kept intentionally for a future pay-as-you-go tier alongside admin-managed
enterprise accounts). Earlier this session — **Admin Compose message**: admins can now *start*
conversations, not just reply. A **Compose** button on the Messages inbox opens a screen with a
recipient checklist (Select all + live count) and a subject/body; sending **fans out to one
private thread per recipient** (announcement category, admin-authored opening message, unread
for the recipient). One recipient drops into the new thread; several land back in the inbox with
a count flash. Each recipient's replies stay private to their own thread. **Follow-up:**
**Contact Us** is now **hidden from the rail for admins** (they use the Messages inbox); the
unread indicator (red count badge) **moved onto the Admin → Messages** rail item. Session 24 —
**Admin nav simplified**: removed the System Activity
and consolidated User Activity screens; the Admin rail is now **User Management + Messages**
(Messages points at the existing `/admin/messages` inbox); also vertically centered the
signed-in user's avatar chip against their email in the rail. Session 23 — **User Management +
roles**: replaced the email-only
admin model with a DB `role` column (admin|user), a User Management screen to manage it, and
ADMIN_EMAILS kept as break-glass (grants admin at startup + signup). Session 22 —
**View Acquired Images History**: a dedicated history
screen for Acquire Product Images runs (separate from the image-set history), under Creative
Content Studio. Session 21 — **Acquire Product Images**: Amazon verified working
live; added **product-based download filenames** (title slug + ASIN/Walmart item #, ZIP foldered
per product) and **upscale-on-download** (resize to the 2000px target when below spec, via Claid).
Session 20 — reworked **Acquire Product Images From An Existing Site** (renamed from "Import
Product Images"): **Amazon product pages now supported** via the **already-live Oxylabs**
residential proxy (acquire-only), and a **no-pre-download gallery** that hotlinks thumbnails +
fetches full-res only on Download. Session 19 — built
Import Product Images (acquire by URL/CSV, per-image selection). Session 18 — wired the **View
Creative Content Creation History**
screen (image-set runs) + added a **search box to every History screen** (brand / product /
item/SKU, incl. hidden fields). Session 17 — **shape-adaptive image set** (Phase 1) + a full
wide-product polish round from live testing: wide products get a **product-on-top band** layout
(picked from real dimensions), size-comparison **gated by size class** + anchored on the longest
dimension, **PhotoRoom** background removal (reflection/glare fix), **alpha-trim** so the product
fills its box, and an **AI "straighten"** that de-angles the product for feature callouts; gpt-image
quality set to **medium**. Droplet now on gpt-image-1 + PhotoRoom. Session 16 — callout layout/halos/
blur, per-card Regenerate, Lifestyle logo. Session 15 — all 4 image types generate. Session 13 —
built PDP Image Set.)_

> ## ⭐ Next session — START HERE (session 33 — Opportunities Insights screen, 2026-10-14)
>
> **Built the Opportunities Insights screen on branch `feature/insights-opportunities` (PR open).**
> **723 tests, ruff clean. NO migration, NO new env.** Both Insights leaves are now real views; the old
> `insights_placeholder` route/template/test are gone.
>
> ### What shipped (on the branch)
> - **Route** `insights_opportunities` + `_opportunities_insights` (`pages.py`). Brand/period selection copied
>   from the dashboard briefing. A worklist grouped into **Images · Copy · Competitive**, each listing the
>   actual affected products/keywords with a per-item fix link.
> - **Data:** `jobs.readiness_breakdown` ENRICHED — `image_items` now carry `{item_id, title, score}` and
>   `copy_items` carry `{item_id, title, weak:[{label, score}]}` (worst-first). The counts are unchanged, so
>   the dashboard teaser (`_opportunities`) is unaffected. NEW `ci_analysis.monitoring_keyword_leaders` returns
>   the competitor-led keywords with `{keyword, leader_name, leader_share, mine_share, gap}`.
> - **Prefill:** NEW `_prefill_url_or_prefix()` — a `?url=<walmart item url>` deep-link prefills the first URL
>   field of `pdp_copy` / `imageset_intake` (validated via `pdp.item_number_from_url`; a forged url falls back
>   to the bare prefix). Images→imageset, Copy→pdp_copy, Competitive→Performance shelf tab.
> - **Template** `insights_opportunities.html` (classes namespaced **`oi-*`** — the dashboard already owns
>   `.opp-list/.opp-row/.opp-cta/.opp-empty`); **CSS** an Opportunities section in `workspace.css`;
>   **reuses `performance.js`** for the CSP-safe brand auto-submit (its chart/drill code no-ops here).
> - **Dashboard**: the capped Opportunities teaser gained a **"See all →"** link to the full page.
> - Design locked via a styled HTML preview artifact (grouped-by-fix, green/red only, worst-first).
>
> ### To finish / next
> - **Merge the PR** (CI → auto-deploy). Dev seeded under `railtest@localhost.test` (group 24): a monitoring
>   brand + results + `ci_share_of_search` + 5 `scored_items` with image/copy gaps — local dev data, harmless.
> - **The two Insights pages are DONE** (Performance + Opportunities). Remaining Insights idea: the deferred
>   **3rd "Content Readiness" Performance tab** (dashboard's Conversion pillar; `jobs.readiness_score`/
>   `readiness_breakdown` exist).
> - Possible polish: show a one-line "why" on image/copy rows (needs surfacing a finding from the score
>   result_json — intentionally left out of this first build to keep it lean).
>
> ---
>
> ## ⭐ Next session — START HERE (session 32 — Performance Insights screen, 2026-10-14)
>
> **Built the Performance Insights screen on branch `feature/insights-performance` (PR open).**
> **717 tests, ruff clean. NO migration, NO new env.** The top preamble is the authoritative summary; this
> adds the where-to-continue detail.
>
> ### What shipped (on the branch)
> - **Rail rename:** the two Insights leaves are now **Performance** + **Opportunities** (`_rail.html`).
>   Opportunities still routes to the in-design stub (`insights_placeholder`, allow-list now just
>   `{"opportunities"}`); **Performance is a real view** (`insights_performance`).
> - **Item-level analytics** (`app/ci_analysis.py`, new section at the end): `mine_items`, `mine_avg_rank`,
>   `monitoring_item_avg_rank`, `monitoring_item_shelf_share`, `item_rank_by_keyword`, `item_share_by_keyword`.
>   All GROUP BY `ci_search_results.item_id`, scope to the group's **active 'mine'** products, LEFT-JOIN from
>   `ci_products` so a tracked SKU with no page-1 slot still appears (rank `None` / share `0`). **No new data
>   needed** — `item_id` was already on every result row.
> - **Route** `_performance_insights` + `_perf_rank_tab` / `_perf_shelf_tab` + helpers (`_rank_cell`,
>   `_share_cell`, `_perf_delta`, `_perf_trend`) in `pages.py`. Brand/period selection copied from
>   `_performance_briefing`. `?tab=rank|shelf` + `?item=` (validated; forged → all-items; unowned group →
>   fallback). Only the active tab's data is built (tabs are full page loads).
> - **Template** `app/templates/app/insights_performance.html`; **CSS** a "Performance Insights" section
>   appended to `workspace.css`; **JS** `app/static/js/performance.js` (trend renderer + CSP-safe control
>   auto-submit + row-click drill). ⚠️ **CSP rule still in force: no inline `on*` — external JS only.**
> - **Dashboard "Dig it" deep-links re-pointed** to Performance (Discoverability→`?tab=rank`,
>   Competition→`?tab=shelf`). `ci_view` still exists (unlinked from rail, still hit by the competitive
>   Opportunity row).
> - **green/red rule (locked with user):** green = ranks on page 1 / holds slots; red = not ranked / 0 slots.
>   **No amber token.** Trend line is near-black (the `ci_charts.js` "mine" convention), NOT blue.
>
> ### To finish / next
> - **Merge the PR** (CI → auto-deploy to prod). Dev was seeded under `railtest@localhost.test` (group 24)
>   for the live check — that's local dev data, harmless to leave or delete.
> - **Design + build the Opportunities Insights page** (still the stub) — the other renamed leaf.
> - **The deferred 3rd tab: "Content Readiness"** (the dashboard's Conversion pillar) — the tab bar shows
>   only Search Rank + Share of Digital Shelf today. `jobs.readiness_score` / `readiness_breakdown` already exist.
> - A **styled HTML preview artifact** drove the design this session (near-black line, green/red, Brand→Item
>   rescope) — reuse that approach for the Opportunities page.
>
> ---
>
> ## ⭐ Next session — START HERE (session 31 — Opportunities list, Insights rail, CSP fix, header, 2026-10-12)
>
> **Four dashboard changes, ALL SHIPPED + LIVE across 3 PRs (#40, #41, #42), `main` at `133fe66`.**
> **703 tests, ruff clean. No migration, no new env.** The top preamble is the authoritative summary; this
> adds build detail. Order built: Opportunities + Insights rail (#40), then the CSP selector fix (#41), then
> the header redesign (#42), plus a prod demo-data seed.
>
> ### Opportunities list (below the three cards)
> `_opportunities(db, uid, gid, period, mine_brands, has_data)` in `pages.py` returns a ranked list added to
> `_performance_briefing`'s dict as `opportunities`. `dashboard.html` renders it below `.briefing-cards`.
> Each row is a **whole-row link** into the workflow that closes the gap: icon · title + detail · indicator ·
> CTA. Ranked by `impact` (affected-unit count), capped at `OPPORTUNITIES_LIMIT = 5`. No gaps → an
> "all caught up" note (not an empty void).
>
> **Sources (both scoped to the selected brand):**
> - **Content gaps** — `jobs.readiness_breakdown(db, uid, brands)`: latest score per product, parses
>   `result_json` `dimensions`, buckets a weak dimension (< `READINESS_STRONG_MIN` = 80, and `available`) as
>   an **image** gap (`IMAGE_DIMENSIONS` = {imagery}) or a **copy** gap (`COPY_DIMENSIONS` = {title,
>   key_features, description}). Returns `{scored_count, image_gap_count, copy_gap_count, image_items,
>   copy_items}` (the `*_items` are `{item_id, title}`, capped at `_OPP_ITEMS_CAP`, for a future drill-down).
>   → "Improve images on N products" (`imageset_intake`) / "Strengthen copy on N products" (`pdp_copy`).
> - **Competitive gap** — `ci_analysis.monitoring_keyword_leadership(...)["competitor_lead_count"]` (the
>   otherwise-reserved metric, now used): keywords whose top page-1 shelf share is a competitor's.
>   → "Win back N keywords" (`ci_view`).
>
> ### Row indicators (the user chose a mix)
> - **Content rows → proportion meter** (`opp_meter` macro): a scaled SVG bar, fill = share already strong
>   (`scored − gap` / `scored`), caption like "3/6 strong". `.opp-bar-fill` = `--signal-green`.
> - **Competitive row → trend sparkline** (`opp_spark` macro + `_sparkline()`): the lead-rate series over the
>   last `TREND_PERIODS`, auto-scaled to its own min/max. **`dir` colors the stroke by TREND direction**
>   (green up / red down / grey flat or single-point) — note this colors by *movement*, not current level, so
>   a row can read "5/6 strong" with a red line if it dipped. Single-point → just the end dot; empty series →
>   caption alone. `_SPARK_W/H/PAD` constants; coords precomputed in Python so the template stays logic-light.
> - Both are inline SVG (no JS, CSP `style-src`-safe — no inline styles). Narrow viewport (≤760px): CTA hides,
>   indicator drops below the text (grid-areas).
>
> ### Insights rail rework (`_rail.html`)
> Two NEW leaves under the Insights group: **"Discoverability & Conversion"** and **"Competitive
> Intelligence"**, both → `pages.insights_placeholder(section)` (`/app/insights/<section>`). The route's
> `_INSIGHTS_PLACEHOLDERS` allow-list (`disco-conv`, `competitive`) is the only valid input — unknown slug
> 404s; it renders `insights_placeholder.html` (an "In design" stub) with `active_nav="insights-<section>"`.
> The three prior leaves (One-Time Snapshot, Daily Monitoring, View All CI Activity) are **HIDDEN** — commented
> out in `_rail.html`, trivially restorable. Their **routes still exist** (the dashboard cards' "Dig it" links
> still reach `ci_view`; `ci_activity`/`activity_all` remain tested) — just unlinked from the rail.
>
> ### CSP brand-selector fix (#41) — this was a live production bug
> The brand `<select>` used an inline `onchange="this.form.submit()"`. The app's CSP is `script-src 'self'`
> (no `unsafe-inline`; set in `app/__init__.py`'s `after_request`), so the inline handler was **blocked in
> prod** — the dropdown silently did nothing and the dashboard was stuck on the default brand. Fixed by moving
> the auto-submit to an external file **`app/static/js/briefing.js`** (loaded via dashboard.html's
> `{% block scripts %}`) plus a no-JS **"Go"** submit button (`.briefing-go`) as a fallback — progressive
> enhancement, works with or without JS. ⚠️ **RULE: never use inline `on*` handlers anywhere in this app —
> CSP blocks them. Put JS in an external `static/js/*.js` file.** (Inline *styles* are fine — `style-src`
> allows `unsafe-inline` — which is why the Opportunity SVGs' approach was OK.) Regression test
> `test_dashboard_brand_selector_is_csp_safe` asserts no inline `onchange` + the external script + the fallback.
>
> ### Header redesign (#42)
> Filled the empty top/right of the dashboard and shifted content up. The brand selector + period toggle moved
> UP into the Portfolio header (`.dash-header`, a flex row: title left, controls right). The old stacked
> `<h2 class="briefing-brand">` "Your Summary" block became a slim **brand · period** line
> (`.briefing-context`) above the cards. A portfolio-wide **stat strip was prototyped then REMOVED per user
> feedback** — so `_portfolio_summary()` and `jobs.portfolio_readiness()` were added and then deleted; only the
> header/layout change remains. `portfolio` passed to the template is back to just `{brands, products}`.
>
> ### Prod demo data (tagged, wipeable)
> Seeded ~3 months of history for **5 brands (Tabasco, Listerine, Off, Ritz, Hellmann's)** onto **prod under
> `ricksauls1@gmail.com`** so the dashboard shows multiple brands + full trends (the user's real account only
> had one monitoring brand). Mixed trends (improving/declining/flat), 3 opportunities each, WoW/MoM/QoQ periods.
> **Everything is tagged for safe removal:** CI groups prefixed `[DEMO] `, `scored_items.batch_id='DEMO_SEED'`,
> `portfolio_items.dedupe_key LIKE 'demoseed-%'`. The seed script `seed_demo.py` (kept in this session's
> scratchpad, removed from the droplet) is idempotent and has a `--wipe` mode that deletes ONLY the tagged demo
> rows — the real `Tabasco Original Hot Sauce` group and all real data are untouched. **A prod DB backup was
> taken first: `app.db.bak-20261012-193106` on the droplet.** To wipe later: re-copy the script and run it with
> `--wipe`. NOTE: the dropdown shows **two "Tabasco"** entries (real + `[DEMO] Tabasco`) — both have a Tabasco
> mine brand. Droplet venv is `venv/` (not `.venv/`); DB at `/home/deploy/apps/ecomm-copilot/app.db`.
>
> ### Verified
> Full suite green (703), ruff clean. Each change driven live in a throwaway-seeded `/app`: the three cards,
> content meters + competitive sparkline, reworked Insights menu, the "In design" stub, **brand switching under
> enforced CSP** (navigates on change, no console errors), and the merged header (controls top-right, cards
> shifted up).
>
> ### Next session
> - **Design the two Insights section pages** (replace the stubs): Discoverability & Conversion, and
>   Competitive Intelligence. Decide whether the old snapshot/monitoring/activity screens fold into these.
> - Consider a **per-product drill-down** from the opportunity rows (`readiness_breakdown` already returns
>   `image_items`/`copy_items`).
> - Still open from session 30: whether to re-link the orphaned `activity_all` "View All" screens anywhere.
>
> ## ⭐ Next session — START HERE (session 30 — Dashboard redesign Phase 1, 2026-10-12)
>
> **Dashboard redesign, Phase 1 — the three performance cards + header/selector cleanup.** The top
> preamble is the authoritative summary; this adds the build detail. **694 tests, ruff clean. One
> additive migration (`users.default_ci_group_id`), no new env.**
>
> ### What the dashboard is now
> `GET /app` (`pages.dashboard`) renders a **per-brand performance briefing** and nothing else: a plain
> **Portfolio** header (`{N} brand(s) · {N} products`, from `jobs.count_managed_brands` /
> `count_managed_products`) + three cards, all scoped to ONE **monitoring CI group** = "the brand".
> `_performance_briefing(db, uid)` (in `pages.py`) builds everything; `dashboard.html` is presentation-only.
>
> ### The three cards (metric · source)
> - **Discoverability = Search Ranking** — tracked SKUs' avg page-1 position (`#1.5`), delta in "spots"
>   (positive = moved up). `ci_analysis.monitoring_avg_rank`, `type=="mine"` rows.
> - **Conversion = Content Readiness** — avg of each product's LATEST score /100 over the group's mine-brand
>   names. New `jobs.readiness_score(conn, user_id, brands, as_of=None)` (window-function latest-per-item;
>   `as_of` gives the prior-period value for the delta; `needs_attention` = latest `< 80`).
> - **Competition = page-1 shelf share** — tracked SKUs' slots ÷ ALL page-1 slots (`20.0%`). New
>   `ci_analysis.monitoring_tracked_shelf_share` (+ `_tracked_shelf_share_range`): numerator joins
>   `ci_products`→`ci_brands type='mine'`, so **unauthorized third-party listings of the brand and all
>   competitors are excluded from the numerator**; denominator = every `ci_search_results` card.
>
> ### Brand selection + default
> Precedence: `?group_id=` → saved default (`users.default_ci_group_id`) → newest monitoring group. The
> selector is always shown (`briefing.groups`), labeled by each group's mine brand(s). **Set-as-default:**
> `POST /app/dashboard/default-brand` (`pages.set_default_brand`, ownership/mode-checked → 404 on a foreign
> id) → `users.set_default_ci_group`. Period: `available_periods` + `?period=`, calendar WoW/MoM/QoQ/YoY
> (reused; 7/30/90-day rolling deferred). Card links say **"Dig it →"** (Discoverability/Competition →
> `ci_view`; Conversion → `activity_all?kind=scored`).
>
> ### Removed from the dashboard (not deleted)
> KPI row, the 5 "this month" activity tables, seasonal reminders, and the `dashboard.js` include are gone
> from `dashboard.html` for the Opportunities rebuild. The **View All routes still exist** (`activity_all`,
> `ci_activity`) and are tested directly — **but nothing in the UI links to them right now** (nav gap).
>
> ### Reserved, not surfaced
> `ci_analysis.monitoring_keyword_leadership` + `_keyword_leadership_range` (Keyword Lead Rate: % of tracked
> keywords the brand leads, with delta/trend) are **built + unit-tested** but no longer on a card — kept for
> the **"close competitive gaps on N keywords" opportunity**.
>
> ### Verified
> Full suite green (694). Also driven live in a throwaway-seeded preview of `/app`: the three cards, the brand
> selector, Set-as-default → "★ Default", and the period toggle all render/behave; the metric math reconciles
> (rank `#1.5`, readiness `81/100`, shelf `20.0% +5pts`). The migration auto-applies on service restart.
>
> ### Next session — Opportunities
> Build the **prioritized Opportunities list below the cards**: aggregate per-product scoring findings (image
> vs. copy issues) + competitive gaps (via the reserved `monitoring_keyword_leadership`) into a few ranked,
> deep-linked actions ("Improve images for N products" → image workflow, etc.). Also decide whether to
> re-link the View All activity screens somewhere.
>
> ## ⭐ Next session — START HERE (session 29 — Portfolio Management, 2026-10-12)
>
> **✅ SHIPPED + DEPLOYED — `main` at `928fd22`.** This block narrates the FIRST slice (Portfolio
> Management, PR #34); the work then continued across **#35, #36, #37**, all merged + live. **The
> preamble at the very top of this file is the authoritative, up-to-date session-29 summary — read
> that first.** **686 tests, `ruff` clean. Two additive migrations** (the `portfolio_items` table in
> #34; `title` + `title_status` columns in #36, added in `_migrate` because `_SCHEMA` can't reference
> a not-yet-added column — the `title_status` claim index lives in `_migrate`, like
> `idx_image_jobs_claim`). **No new env vars.**
>
> ⚠️ **Two things below are now SUPERSEDED (see the top preamble for the final state):** (a) "Brand
> required everywhere" — later refined: Brand is required only on **Portfolio add + CSV import**; the
> **Product Copy brand field was removed** and **Image Set brand is optional** (a fetch/managed-item
> supplies it). (b) The brand **dropdown** on the pickers was replaced by a single **unified search**
> (brand / item # / title / URL) in #36.
>
> ### What was built — Portfolio Management (new feature)
> A per-user, durable catalog of managed products that feeds the Content Scoring / Product Copy
> intakes as the **first** item-selection method, ahead of manual URL entry and CSV upload.
> - **New nav leaf "Portfolio Management"** (`app/templates/app/_rail.html`) directly **below
>   Insights** — a standalone `rail-leaf` (single workspace, matching the Content Scoring / Product
>   Copy convention), new briefcase `portfolio` icon, `active_nav="portfolio"`.
> - **DB (`app/db.py`):** `portfolio_items` table — `user_id, brand, walmart_url, item_id,
>   amazon_url, dedupe_key, created_at, updated_at`. **UNIQUE index on `(user_id, dedupe_key)`**
>   enforces "skip items already in the portfolio" at the DB (`INSERT OR IGNORE` counts the new
>   rows). `dedupe_key` = Walmart item number when the URL has one, else the lowercased URL.
> - **Store module (`app/portfolio.py`):** `parse_csv` (header-named columns, case/space-lenient;
>   **content-based header detection** — a first row containing any valid URL is treated as data,
>   not a header, so positional CSVs and header'd CSVs both work; returns `(rows, invalid_count)`),
>   `import_rows` (skip-dupes, returns `{added, skipped}`), `add_item`, `delete_item` (owner-scoped,
>   IDOR guard), `list_items`, `distinct_brands`. Reuses `app.pdp` for URL/brand validation + item
>   parsing.
> - **Routes (`app/routes/pages.py`):** `GET /app/portfolio` (home), `POST /app/portfolio/import`
>   (CSV, flashes added/skipped/invalid summary), `POST /app/portfolio/add` (single item),
>   `POST /app/portfolio/delete/<id>`, `GET /app/portfolio/template.csv` (downloadable template w/
>   the 3 headers + one example row). Helper `_portfolio_pick_context()` feeds the pick-list to the
>   scoring/copy GET + error renders.
> - **Scoring + Copy intakes** now have **Step 1 "Choose from your managed items"** (filterable
>   checkbox list) → *or* → Step 2 manual URLs → *or* → Step 3 CSV. The pick-list is a shared macro
>   **`app/templates/app/_portfolio_pick.html`**; checkboxes post as `name="urls"` so the existing
>   `pdp.collect_items` handles them with **zero** changes to the scoring/copy POST logic.
> - **Client-side filter (`app/static/js/portfolio.js`):** generic filter over any
>   `[data-portfolio-filter]` container (brand `<select>` exact-match + free-text search over item #
>   / URL), used by **both** the portfolio table and the scoring/copy pick-lists. CSP-safe external
>   file; pure progressive enhancement.
> - **Dashboard KPIs (`app/jobs.py`):** `count_managed_products` + `count_managed_brands` now
>   **UNION in `portfolio_items`** — "Products managed" / the brands subtitle now include portfolio
>   items (deduped by item id / brand). *(Decision confirmed with the user this session.)*
> - **CSS:** `.pf-*` block appended to `workspace.css`. **Tests:** `tests/test_portfolio.py` (13) +
>   1 added to `test_jobs`-style coverage; parse/import/dedupe/add/delete/routes/template all green.
> - **Verified live in the preview browser:** add-item, filter (count narrows), pick-list renders on
>   both intakes, and a checked portfolio item submitted → landed on the scoring results page as a
>   queued item. Test rows were cleaned out of the dev `app.db` afterward.
>
> ### Brand is now REQUIRED everywhere it's entered (same session, user request)
> "Brand should not be optional anywhere." Every brand-entry field is now required, with
> **server-side enforcement** at each boundary (not only the browser's `required`):
> - **Product Copy intake** (`pdp_copy.html` + `pdp_copy()`): label "(required)", `required` attr,
>   value re-populated on error; POST rejects a blank brand with "Enter a brand for these products."
>   (400). *(Note: the worker's COALESCE "fill brand from PDP where blank" still exists as a
>   defensive fallback but the intake no longer allows blank.)*
> - **Portfolio single-add** (`portfolio.html` + `portfolio.add_item`): required; `add_item` returns
>   `(False, "Enter a brand for this item.")` when blank (checked before the URL).
> - **Portfolio CSV import** (`portfolio.parse_csv`): a row missing a brand is counted **invalid**
>   (dropped), same as a missing URL; import flash + empty-file message updated accordingly.
> - **Image Set Creator** (`pdp_image_set.html` + `imageset_intake`): Brand required; the
>   name/category check is now "Product name, brand, and category are required."
> - New `.field-required` CSS (accent-tinted "(required)" tag, counterpart to `.field-optional`).
> - **NOT touched:** CI group "Brand name" fields were already `required` (different concept —
>   tracked competitor brands). The `portfolio_items.brand` / `scored_items.brand` /
>   `copy_items.brand` DB columns stay nullable (legacy rows + defensive); enforcement is at the
>   entry boundary.
> - Tests: `test_copy.py` intake POSTs gained a brand; `test_imageset_prefill.py` POST gained a
>   brand; new `test_portfolio` cases (CSV requires brand, add_item rejects blank, copy intake 400).
>   **669 tests, ruff clean.**
>
> ### CSV template downloads on every upload screen (same session, user request)
> "For any screen that has the ability to accept a csv upload, let's provide the ability to download
> a template." Added a **"Download a template"** link under the CSV drop zone on **all five** upload
> screens, each serving a correctly-shaped starter CSV:
> - Shared helper `_csv_template_response(filename, header, rows)` in `pages.py` (portfolio_template
>   refactored onto it). All URL-upload screens parse via `pdp.urls_from_csv` (any cell with an
>   http(s) URL; header ignored), so each template is a one-column URL file with matching examples.
> - Routes: `pdp_scoring_template` (`/app/pdp-scoring/template.csv`), `pdp_copy_template`,
>   `import_images_template` (`/app/import-images/template.csv`), `seasonal_template`
>   (`/app/seasonal/template.csv`); plus the existing `portfolio_template`. All `@login_required`.
> - Links added under `#csv-filename` in `pdp_scoring.html`, `pdp_copy.html`, `import_images.html`,
>   `seasonal_campaign.html` (portfolio already had one). New `.csv-template-line` CSS.
> - Headers: Scoring/Copy = "Walmart Item URL"; Acquire Images = "Product or Image URL" (Walmart
>   product + direct image example); Seasonal = "Product URL" (Walmart + Amazon examples); Portfolio
>   = the 3-column Brand/Walmart/Amazon file.
> - Tests: `tests/test_csv_templates.py` (parametrized over all 5 routes — content-type, filename,
>   header, example URL, and login-required). **679 tests, ruff clean.**
>
> ### Follow-ups / not done
> - Not committed/pushed/deployed (see warning above).
> - Pick-list has no "select all visible" affordance yet (filter + individual checkboxes only).
> - Portfolio items carry no product **title** (CSV has only brand + URLs); "Item" filtering is by
>   item number / URL. Could enrich titles from `scored_items`/`copy_items` later.
> - The session-26 open item is STILL open (flat-surface composite quality, blocked on PhotoRoom).
>
> _(The session-28 Seasonal block follows.)_

> ## ⭐ Next session — START HERE (session 28 — Seasonal dates + nav polish, 2026-10-12)
>
> **✅ ALL SHIPPED + DEPLOYED to production.** `main` at `114b96b`; CI + Deploy green on each
> commit; verified live (ecomm-copilot.com 200; `/app` 302→/signin; served `workspace.css` has the
> new `.dash-cols-campaign`, `.nav-sub-ico`, `.rail-children-iconed` rules; `seasonal_home.js`
> served). **654 tests, `ruff` clean. No migration, no new env.** 3 PRs, squash-merged:
> **#31** Seasonal seasons + auto-dates + campaign tables · **#32** named History tabs + Seasonal
> single list + Copy→leaf + sub-icons · **#33** rail leaf "Copy Studio" → "Product Copy".
>
> ### What shipped
> - **Seasonal seasons + auto-dates (`app/seasonal/themes.py`):** `THEMES` now has 12 presets +
>   custom (added New Year's, Valentine's Day, Memorial Day, Father's Day, 4th of July, Labor Day,
>   Thanksgiving), ordered by calendar. New **pure** date helpers `default_dates(slug, today=None)`
>   / `theme_defaults()`: launch = next-upcoming holiday − 30d, expiration = holiday + 1d, reminder
>   = 3 **business** days before launch. Floating holidays (`_nth_weekday` / `_last_weekday`)
>   computed; summer (Jun 21) & back-to-school (Aug 15) are representative stand-ins; custom → blank.
>   Python is the single source of truth; the form applies it via **`static/js/seasonal_home.js`**
>   from a `theme_defaults` JSON blob, on load + on season change (fields stay editable). Dropdown
>   pre-selects `DEFAULT_THEME`.
> - **Campaign tables:** new `campaign_table` macro (`app/templates/app/_dash_tables.html`) +
>   `.dash-cols-campaign` grid — sortable/searchable, matching the other History tables.
> - **History-tab renames:** `workspace_tabs` already had a `history_label`; set per workspace on
>   **both** the Create-New view and the History view, kept in sync by `_ACTIVITY_HISTORY_LABEL`
>   (`pages.py`). A test guards the two from drifting.
> - **Seasonal = one campaign list:** removed the inline "Your campaigns" list from Create-New;
>   `seasonal_history` dropped `ready_only`, so History lists **all** campaigns (drafts included,
>   Draft/Ready pill). Create view no longer queries/loads the list.
> - **Rail (`app/templates/app/_rail.html`):** Copy Studio had a single child, so it's now a
>   standalone **"Product Copy"** leaf (links to `pdp_copy`, like Content Scoring). Added slug-keyed
>   outline icons to sub-menu items — Creative Studio (import / image-set / seasonal) + Admin
>   (users / messages) — via new `rail_icon` branches + a **`child_icons`** flag on `rail_group`.
>   **Insights children intentionally icon-free** (per the user, Insights is still being worked
>   through).
>
> ### Deliberately NOT touched / easy follow-ups
> - **Insights sub-menu icons** — left off on purpose; add them when the Insights rework settles.
> - **The session-26 open item is STILL open:** judge the **flat-surface composite output quality**
>   (blocked on the user's PhotoRoom account) — see the session-26 START HERE block below.
>
> _(The session-27 Nav-redesign block follows.)_

> ## ⭐ Next session — START HERE (session 27 — Nav redesign, 2026-10-12)
>
> **✅ SHIPPED + DEPLOYED to production.** `main` at `1d66e1a` (PR #30, squash-merged); CI +
> Deploy both green; verified live (ecomm-copilot.com 200; served `workspace.css` has the new
> `.ws-tabs` rules and no old tree-line CSS). **644 tests, `ruff` clean. No migration, no new env.**
>
> ### What shipped — menu cleanup (navigation vs. actions)
> The rail had grown to 4 collapsible groups + 11 sub-items, with a "View … History" twin
> shadowing every tool. The redesign **separates navigation from actions**: the rail routes to a
> workspace; inside it, a tab bar switches **Create New / History**.
> - **Rail (`app/templates/app/_rail.html`):** Dashboard · **Content Scoring** (standalone leaf,
>   single workspace) · **Copy Studio** → Product Copy · **Creative Studio** → Product Image
>   Import / Product Image Set Creator / Seasonal Campaigns · **Insights** (CI — unchanged) ·
>   Contact Us · Admin. Labels now **name the feature, not the action**; the **tree-connector
>   lines are gone** (flat indent). All five history sub-items removed.
> - **Workspace tabs (`app/templates/app/_workspace_tabs.html`):** a reusable `workspace_tabs`
>   macro (Create New / History) included on each tool's create template + its history template.
>   A history page keeps its **workspace** rail item highlighted (`_ACTIVITY_ACTIVE_NAV` now maps
>   each content kind to the tool slug; seasonal history uses `_SEASONAL_NAV`); breadcrumbs use
>   the `<workspace> · History` form. The active tab gets a 2px `--accent` (Electric Blue) underline.
> - **Routes (`app/routes/pages.py`):** `activity_all` passes a `workspace` tab context for the
>   four content kinds (`_activity_workspace`); **CI kinds get none**, so no tab bar on CI history.
>   **Removed** the orphaned combined roll-up `content_activity` route + `content_activity.html`
>   (it was unlinked from the rail; the per-tool History tab replaces it).
> - **Label renames (requested mid-session):** PDP Copy Creator → **Product Copy**; Image Import →
>   **Product Image Import**; PDP Image Creator → **Product Image Set Creator** (rail + breadcrumbs).
> - **Tests:** replaced the two `content_activity` tests with rail-structure / route-gone-404 /
>   workspace-tab assertions (`tests/test_pages.py`). Verified live in the preview end-to-end (rail,
>   tab switching with the rail staying on the workspace, seasonal's own history route, CI untouched,
>   no console errors).
>
> ### Deliberately NOT touched / easy follow-ups
> - **Insights / Competitive Intelligence stays as-is** (user is still reworking it) — give CI the
>   same workspace-tab treatment later.
> - **Page `<h1>` headings keep their long form** (e.g. "Score Product Detail Page(s)", "Acquire
>   Product Images From An Existing Site") — this was a *menu* cleanup; shorten the headings to
>   match the new rail labels if wanted.
> - **Pre-production watch-item still open** (`docs/roadmap.md`): Acquire ZIP → worker job.
>
> _(The session-26 Seasonal block follows.)_

> ## ⭐ Next session — START HERE (session 26 — Seasonal Content Campaigns, 2026-10-12)
>
> **✅ SHIPPED + LIVE in production.** `main` at `8644e6b`; 643 tests, `ruff` clean. **5 PRs
> this session, all merged + auto-deployed** (CI → Deploy pipeline, each verified GREEN on its
> own commit): **#25** feature, **#26** Retry button, **#27** grounding/relight, **#28** AI-edit
> render mode, **#29** composite-default + flat-surface backdrop. Additive schema (4 tables, no
> `_migrate`), **no new env vars required**.
>
> ### ⭐⭐ TOMORROW — the one open thing: judge the flat-surface composite output
> The feature works end-to-end, but **the current image quality hasn't been judged yet** — the
> user hit a **PhotoRoom account issue** mid-test (the cutout provider) before regenerating. To
> test WITHOUT PhotoRoom: set **`IMAGESET_BG_PROVIDER=mock`** in the droplet `.env`
> (`/home/deploy/apps/ecomm-copilot/.env`; currently `photoroom`) and
> `sudo systemctl restart ecomm-copilot-worker`. The **mock** cutout is a free offline
> white-background flood-fill — good for white-bg product mains (OFF! etc.). ⚠️ Shared setting
> (the PDP Image Set tool uses it too); flip back to `photoroom` once the account is fixed.
> **Then regenerate the OFF! can + a different-shaped product** and judge:
> (a) does the product sit cleanly on the flat surface (no slab-edge overhang / float)?
> (b) is the label crisp + correct? (composite → it must be, pixel-exact.)
> (c) does the simpler-surface aesthetic work, or tune it?
> **Tuning levers** (all in `app/seasonal/generate.py`): `_RELIGHT_STRENGTH` (0.35),
> `_CONTACT_AO` (0.7), `_PLACEMENT["shadow_strength"]` (0.78); and the backdrop prompt in
> `themes.build_seasonal_prompt`.
>
> ### The render-mode saga (important context)
> Core tension discovered live: **label fidelity vs. placement realism.**
> - **Composite** (cut product out → generate *empty* backdrop → paste at a fixed ground line):
>   label **pixel-exact**, but placement mismatched whatever surface the model drew (product hung
>   over a generated stone-slab edge) — and that varied per shape/backdrop, i.e. not tunable
>   one-by-one.
> - **AI-edit** (send the real product image to the image model's **edit** endpoint, model places
>   it in a scene it builds around it): placement is great + scalable, BUT it regenerates pixels
>   and **GARBLES the label text** — confirmed on the real OFF! SKU. Dealbreaker for retail.
> - **Resolution (current state):** composite is the **default** again, and the placement problem
>   is fixed **at the prompt** — `build_seasonal_prompt` now forces ONE continuous flat full-width
>   surface with all decor in the blurred background and **no slab/board/pedestal/pumpkin** under
>   the product. Plus a relight + ambient-occlusion contact (#27) so it reads grounded, not pasted.
>   This is label-safe AND scalable; tradeoff = simpler/cleaner surfaces (decor behind, not staged
>   around the product). **AI-edit stays available** behind `SEASONAL_RENDER_MODE=edit`
>   (`generate._render_mode()`; default `composite`, junk falls back to composite) for any future
>   low-label-risk use.
>
> ### Architecture (all live)
> - **`app/seasonal/`**: `themes` (6 themes + custom; `build_seasonal_prompt` composite backdrop,
>   `build_seasonal_edit_prompt` edit), `storage` (path-traversal guarded), `store` (IDOR-scoped
>   CRUD + acquire queue + status rollups + `dashboard_reminders` + `requeue_product` for Retry),
>   `jobs` (generate queue), `generate` (`process_product` = acquire; `process_image` dispatches
>   `_render_edit` / `_render_composite` by `_render_mode()`).
> - **Schema** (4 tables in `db.py` `_SCHEMA`): `seasonal_campaigns`, `seasonal_products` (acquire
>   queue), `seasonal_images` (**one per product** — main image + generated output), `seasonal_jobs`
>   (generate queue). Bytes on disk under `MEDIA_DIR/seasonal/`.
> - **worker.py**: acquire + generate drains + startup orphan-reclaim.
> - **Routes/UI** (`pages.py`): `/app/seasonal` home, `/app/seasonal/<id>` detail (add products →
>   auto-seasonalize each main image; **Retry** on a failed product; regenerate/discard; per-image
>   + ZIP download; edit dates; delete), `/app/seasonal/history`, `/status` poller, same-origin
>   image serving. Templates `seasonal_home/campaign/history.html` + `static/js/seasonal_campaign.js`.
>   Two rail items under Creative Content Studio. **Dashboard** "launching/expiring/overdue" widget.
> - **compose.py** (additive, image-set paths unchanged): `sample_scene_light`, `relight_cutout`,
>   `contact_ao_layer` + `contact_ao` param on `composite_product_on_scene`.
>
> ### Watch / next-ups
> - **Walmart acquire intermittently bot-blocked** even through the Oxylabs proxy (**Amazon works
>   reliably**). Same shared proxied scraper (`fetch.fetch_all_image_urls`) the Acquire tool uses —
>   not seasonal-specific. The **Retry** button (#26) re-queues a failed product in place (proxy IP
>   rotation often clears it). Persistent blocking = proxy-side (endpoint/quota) — needs droplet SSH
>   to diagnose (not done). Workaround: paste the main product IMAGE URL directly (no scrape).
> - **Main-image-only** (user decision): only `refs[0]` is seasonalized; no "pick a different source
>   image" override (regenerate re-rolls the backdrop, not the source). Later lift if wanted.
> - The composite mock cutout only handles **near-white** backgrounds well; a busy-background main
>   won't cut cleanly under `mock` (PhotoRoom handles those — hence flip back when the account's up).
> - On-disk artifacts under `MEDIA_DIR/seasonal/<id>/` are **not** swept on campaign delete (DB rows
>   cascade; files linger). No "download selected subset" ZIP UI yet (route supports it).
>
> _(The session-25 Admin-provisioned-accounts block follows.)_

> ## ⭐ Next session — START HERE (session 25c — Admin-provisioned accounts, 2026-10-11)
>
> **Staged locally — NOT yet committed/pushed.** 597 tests, `ruff` clean. **One new migration:
> `users.must_change_password`** (additive, auto-ALTER on web+worker restart; existing rows
> default 0). **No new `.env`.** Verified live end-to-end in the preview (seeded + cleaned up).
>
> ### What shipped — admins can create users (with a temp password + forced reset)
> The user chose: **admin sets an initial password**, the account is **forced to change it at
> first sign-in**, and **public self-service signup stays on** (future pay-as-you-go tier
> alongside admin-managed enterprise accounts).
> - **`users.must_change_password`** column (`db.py` `_SCHEMA` + additive `_migrate` ALTER). 0 for
>   self-service/SSO; 1 for admin-provisioned until they reset.
> - **`users.admin_create_user(email, password, role, *, must_change_password=True)`** — admin
>   path (distinct from self-service `create_local_user`): admin picks role, sets a temp password,
>   flag defaults on. **`users.set_password(user_id, password)`** — hashes + clears the flag; used
>   by the change-password flow. `list_users` now also selects `must_change_password`.
> - **Forced-change gate** (`security.require_password_change`, registered as a `before_request`
>   after `load_current_user`): when the signed-in user has the flag set, every request outside
>   `_PW_CHANGE_ALLOWED_ENDPOINTS` (`pages.change_password`, `auth.signout`, `static`) redirects to
>   the change-password page — so the admin's temp password can only ever be *changed*, never used
>   to roam. Extracted `security.validate_password` (shared by signup / provisioning / change).
> - **Routes** (`pages.py`): `POST /admin/users` (`admin_add_user`, admin-guarded; validates
>   email+password+role, flashes dup/weak/bad-role) and `GET|POST /account/password`
>   (`change_password`, login-required; `forced` tailors the copy; mismatch is rejected).
> - **UI**: "Add a user" form card on `admin_users.html` (email + role select + temp password +
>   flash block) and a **"Password pending"** pill on provisioned rows that haven't reset yet; new
>   `change_password.html`; `.pending-pill` style in `workspace.css`.
> - **Tests (+13 → 597)**: `tests/test_user_provisioning.py` — provisioning (role, flag, pending
>   pill), dup/weak/bad-role rejection, non-admin 403, the forced-change redirect, flag-clears +
>   **temp password invalidated** after reset, mismatch keeps the flag, forced user can still sign
>   out, change-password needs login, and regressions that self-service accounts are **not** gated.
> - **Verified live**: provisioned `qa-newhire` (role USER, "Password pending" pill, flash); signed
>   in with the temp password → bounced to "Set your password"; set a new one → landed on the
>   Dashboard (gate released; DB flag 0); no console errors.
>
> ### To deploy
> **Not pushed yet** — review the diff, commit code + docs, push to `main` (CI → auto-deploy). The
> `must_change_password` ALTER runs automatically on web + worker restart. Existing users
> (including the two real admins) default to 0, so no one is unexpectedly gated.
>
> ### Watch / next-ups
> - **No email is sent** — the admin shares the temp password out-of-band. A set-password **invite
>   link** (token flow, no admin-known password) was offered and deferred; it's the natural next
>   step if you want admins to never see the password.
> - No password-complexity rule beyond the 8-char minimum (shared `validate_password`); add a
>   strength check there if desired. No rate-limit on the change-password POST.
> - `/account/password` has no rail nav entry (reached via the forced gate, or directly) — add a
>   link under the account chip if you want self-service password change discoverable.
>
> _(The session-25 Compose + Contact-Us blocks follow.)_

> ## ⭐ Next session — START HERE (session 25, 2026-10-11)
>
> **Staged locally — NOT yet committed/pushed.** 583 tests, `ruff` clean. **No migration, no
> new `.env`.** Verified live in the browser preview (seeded + cleaned up test data).
>
> ### What shipped this session — Admin Compose (admins start conversations)
> The inbox previously only let admins **reply**; there was no way to **initiate** a message.
> Added a **Compose** flow. The user chose: **private per-recipient fan-out** (not a shared group
> thread) and a **pick-from-list + Select-all** recipient picker.
> - **`messages.broadcast_from_admin(conn, recipient_ids, admin_id, subject, body)`**
>   (`app/messages.py`): de-dupes recipients, validates subject/body + that every recipient
>   exists, then creates **one thread per recipient in a single transaction** — each with the
>   admin's message as the opening message (so it lands **read for admin / unread for recipient**,
>   lighting their badge). Returns the new thread ids. Mirrors `create_thread` but admin-side.
> - **New category `announcement`** (`CATEGORY_ANNOUNCEMENT`): stamped on admin-initiated threads.
>   Kept **out of** the user-facing `CATEGORIES` allowlist (display-only, never user-selectable);
>   added to `_CATEGORY_LABELS` for the badge.
> - **Routes** (`app/routes/pages.py`): `GET /admin/messages/new` (compose screen, `admin_required`,
>   passes `recipients=users.list_users()`) + `POST /admin/messages/new` (`admin_message_send`):
>   parses `recipient_ids` checkboxes (skips non-numeric), calls `broadcast_from_admin`. **1
>   recipient → redirect into the new thread**; **several → redirect to the inbox** with a
>   "Message sent to N recipients." flash (category `ok`). `MessageError` reflashes the compose form.
> - **UI**: new `admin_message_new.html` (recipient checklist with role badges, Select-all,
>   subject + body); **Compose** button + flash block added to `admin_messages.html`; recipient-list
>   CSS in `workspace.css`. **`static/js/admin_compose.js`** = Select-all master toggle
>   (incl. indeterminate state) + live "N recipients selected" count — **external file** because
>   CSP is `script-src 'self'` (no inline scripts); the form works without JS.
> - **Tests** (+13 → 583): unit (`test_messages.py`) cover fan-out, single recipient, de-dupe,
>   private-reply isolation, validation (empty/unknown recipient is all-or-nothing); page-layer
>   (`test_messages_pages.py`) cover the compose screen, admin-only guard, single vs multi send,
>   and empty-recipient reflash.
> - **Verified live** (preview): Compose button → screen; Select-all indeterminate + count update
>   (no console errors); broadcast to 2 → 2 ANNOUNCEMENT threads + count flash; single send →
>   dropped into the new thread with the admin's right-aligned "DISCOtech team" opening bubble;
>   DB confirmed each recipient's thread is unread-for-recipient with an admin first message.
>   Seeded test threads + the temp admin account were deleted afterward (`app.db` is gitignored).
>
> ### Follow-up (same session) — Contact Us hidden for admins + unread badge placement
> Admins have the Messages inbox, so the user-side **Contact Us** rail item is now hidden for them
> (`{% if not is_admin %}` in `_rail.html`). The unread indicator didn't disappear — the red count
> badge **rides on the Admin rail**: `rail_group` grew an optional `badges` map (slug → count) for
> the **Messages sub-item** and a group-level `badge` for the **"Admin" header itself**.
> `.nav-sub-item` is now a flex row (label + right-aligned badge) with a sub-item `.nav-count`
> alert style in `workspace.css`. Regular users are unchanged (Contact Us still shows, with its
> own badge).
>
> **Bug fix (user-reported):** the first pass put the badge only on the **Messages sub-item**,
> which is **hidden while the Admin group is collapsed** — the default on every page except
> `/admin/*` — so admins saw no at-a-glance indicator. Fixed by also rendering the count on the
> **collapsed "Admin" group header** (`rail-group-badge`); CSS hides the header badge once the
> group is `[open]` so the sub-item badge takes over and it's never shown twice. (The topbar
> "N new messages" indicator was always there too, but the rail badge is the expected signal.)
> Note: **template auto-reload is off in the dev server** — restart the preview (`preview_stop` +
> `preview_start`) after editing a template, or edits won't show.
>
> Tests: `test_admin_nav_visibility` asserts `/app/contact` is absent for admins / present for
> users; `test_admin_messages_nav_shows_unread_badge` asserts the alert badge **and** the
> `rail-group-badge` header badge appear only when the inbox has unread. **584 tests, `ruff`
> clean.** Verified live (admin: no Contact Us; collapsed → red "1" on the "Admin" header;
> expanded → "1" on Messages, header badge hidden; topbar "1 new message"; user: Contact Us
> present, no Admin group).
>
> ### To deploy
> The **first commit (Compose) is already pushed** to `main`. The **Contact-Us-hidden follow-up is
> staged locally, not yet committed/pushed** — review the diff, then commit the code + this docs
> update and push (CI → auto-deploy). No migration, no new env. On the droplet the two real admins
> (`ricksauls@cox.net`, `ricksauls1@gmail.com`) already have the `admin` role, so Compose shows up
> for them on deploy.
>
> ### Watch / next-ups
> - **Recipient list is unbounded** — it renders every user in one scrollable box. Fine at current
>   scale; add search/pagination (the list already has a `max-height` scroll) when the user count grows.
> - Thought about but **not built** (easy follow-ups): filter recipients by role, a "sent/announcements"
>   view for the admin's own outgoing broadcasts, scheduled/queued sends.
> - Pre-production watch-item still open (`docs/roadmap.md`): Acquire ZIP → worker job.
>
> _(Session 24's block follows.)_

> ## ⭐ Next session — START HERE (session 24, 2026-10-11)
>
> **Shipped + pushed: `main` at `1d1bb11` (code) + this docs commit; CI → auto-deploy.**
> 570 tests, `ruff` clean. **No migration, no new `.env`.**
>
> ### What shipped this session — Admin nav simplified
> The Admin rail is now just **User Management + Messages**.
> - **Removed "System Activity"** (placeholder): route `admin_system_activity`, template
>   `admin_system_activity.html`, rail item. `/admin/system-activity` now 404s.
> - **Removed the consolidated "User Activity"** screen (`/admin/activity`,
>   `admin_activity` route + `admin_activity.html`) — it duplicated the Messages inbox plus
>   Users/Items/Copy/Image-Sets/CI sections. `/admin/activity` now 404s. The rail **Messages**
>   item points at the **existing `/admin/messages` inbox** (`admin_messages`, with reply +
>   open/close actions and the per-thread view) — the one screen, also reached from the topbar
>   bell. **Non-admins keep the bell** for their own Contact Us thread (unchanged).
> - Dropped the now-dead `.activity-section` CSS; refreshed a stale nav comment in `__init__.py`.
> - **Rail polish:** the signed-in user's avatar chip is now vertically centered against the
>   email (`.user-block { align-items: center }`) so they stay aligned when a long address
>   wraps to two lines.
> - **Tests:** `/admin/activity` + `/admin/system-activity` assert 404; Messages is in the
>   admin nav and admin-guarded (`test_admin.py` + existing `test_messages_pages.py`); the old
>   consolidated-view / system-activity tests were removed.
> - Verified live (preview): Admin rail shows only User Management + Messages; Messages opens
>   the inbox; both removed routes 404; avatar chip centered against the wrapped email.
>
> ### Commits this session
> `1d1bb11` Admin nav Messages-only + rail avatar centering · + this docs commit.
> **Pushed to `main`.**
>
> _(Session 23's block follows.)_

> ## ⭐ Next session — START HERE (session 23, 2026-10-11)
>
> **Shipped + pushed: `main` at `56e2d80` (code) + this docs commit; CI → auto-deploy.**
> 571 tests, `ruff` clean. **One new migration: `users.role`** (additive, auto-ALTER on
> web+worker restart). **No new `.env`** — reuses the existing `ADMIN_EMAILS`.
>
> ### ⚠️ Deploy behavior (auth change — read before/after deploy)
> On restart the migration adds `users.role` (all existing users default to `'user'`), then
> the **startup bootstrap** (`users.apply_admin_allowlist`, called from `db.init_db`) reads the
> droplet's existing `ADMIN_EMAILS` (`ricksauls@cox.net`, `ricksauls1@gmail.com`) and
> **re-promotes those two accounts to admin** — so admin access survives the deploy with **no
> manual step**. If somehow locked out: add your email to `ADMIN_EMAILS` + restart (break-glass).
>
> ### What shipped this session — User Management + DB-backed roles
> Replaced the **email-only** admin model (`is_admin` used to check `ADMIN_EMAILS` live) with a
> **DB `role` column** managed from a new **User Management** screen. The user chose: roles are
> **Admin** / **User**; `ADMIN_EMAILS` stays as **break-glass** that grants admin **at startup
> and at signup** (NOT a live check — so a UI demotion sticks); scope is **roles + delete only**
> (no suspend / no signup-approval gate — both offered, both deferred).
> - **`db.py`**: `users.role TEXT NOT NULL DEFAULT 'user' CHECK (role IN ('user','admin'))` in
>   `_SCHEMA` + an additive `_migrate` ALTER (verified on a populated table: existing rows →
>   'user', CHECK enforced). `init_db` now calls `users.apply_admin_allowlist(conn, ADMIN_EMAILS)`
>   after `ensure_schema` (local import avoids a db<->users cycle).
> - **`users.py`**: `ROLE_ADMIN`/`ROLE_USER`/`VALID_ROLES`; `_role_for_new_email` so
>   `create_local_user` + `get_or_create_sso_user` set role from the allowlist **at creation**;
>   `set_role` (validates against VALID_ROLES), `count_admins`, `apply_admin_allowlist(conn,emails)`
>   (idempotent, raw conn), and `list_users` now carries `role`.
> - **`security.py`**: `is_admin(user)` reads `user["role"] == ROLE_ADMIN` (DB, server-side only).
> - **`routes/pages.py`**: `/admin/users` is now **User Management** (passes `admin_count`); new
>   **`POST /admin/users/<id>/role`** with a **last-admin lockout guard** (can't demote the last
>   admin); `admin_delete_user` gained the same last-admin guard alongside the existing
>   self-delete block. All POST + CSRF + `admin_required`, and every role change is audit-logged.
> - **UI**: `admin_users.html` = Role badge column + Make Admin / Make User + "Last admin" guard
>   text; rail Admin section gains **User Management** (`_rail.html`); `role-badge` + `btn-role`
>   styles in `workspace.css`.
> - **Verified live** (preview): promote flips USER→ADMIN, subtitle "1 admin"→"2 admins", the
>   sole-admin row shows "Last admin" (no demote/delete) and releases to "Make User" once a 2nd
>   admin exists; self-row never shows Delete. Then cleaned up the preview accounts.
>
> ### Watch / next-ups
> - **Deferred (offered, not built):** enable/disable (suspend) accounts via an `is_active`
>   column + login block; a **signup-approval gate** (new signups land 'pending' — fits the
>   "Request access" signup copy). Either is an easy follow-up.
> - The last-admin **delete** guard is defensive/near-unreachable (deleting a non-self admin
>   implies ≥2 admins; self-delete is already blocked) — kept for defense in depth.
> - Pre-production watch-item still open (`docs/roadmap.md`): Acquire ZIP → worker job.
>
> ### Commits this session
> `56e2d80` User Management + DB-backed roles · + this docs commit. **Pushed to `main`.**
>
> _(Session 22's block follows.)_

> ## ⭐ Next session — START HERE (session 22, 2026-10-11)
>
> **Shipped + pushed: `main` at `7df1d15` (code) + this docs commit; CI → auto-deploy.**
> 562 tests, `ruff` clean. **No migration, no new `.env`.**
>
> **Counter note:** this is the user's chat-session title **22**, and the HANDOFF
> counter is now realigned to it (sessions 20 + 21 were both done on the same day, so
> the doc had run one ahead of the chat titles). Go by the user's session title from here.
>
> ### What shipped this session — View Acquired Images History
> A dedicated history for **Acquire Product Images** runs, **separate** from the image-set
> "View Creative Content Creation History" (the user chose two separate histories over one
> combined screen). New rail item **"View Acquired Images History"** under Creative Content
> Studio, paired right under the Acquire tool.
> - **`store.list_acquire_activity`** (`app/imgimport/store.py`): one-query summaries of
>   **finished** acquire runs (`status = ready`, which `recompute_run_status` sets only when
>   the run produced ≥1 ready asset — so abandoned/failed runs are excluded, mirroring the
>   other histories' committed-run filter). Each row carries image count, product count,
>   distinct source types, the first ready asset's thumbnail (full-res fallback), and the
>   product labels joined on `||`. IDOR-scoped, bounded by `limit`.
> - **`_acquire_activity_view` + `acquired` kind** (`app/routes/pages.py`): registered in
>   `_ACTIVITY_META` (layout `acquired`), `_ACTIVITY_ACTIVE_NAV`, `_ACTIVITY_BREADCRUMB`, and
>   `_activity_rows` (result_url → the run's gallery `import_images_run`). Product cell shows
>   the first label + a muted **"+N more"** line (survives the column's ellipsis truncation);
>   source names de-duped + humanized (`_ACQUIRE_SOURCE_LABELS`). The `activity_all` response
>   **relaxes img-src CSP** (`_IMPORT_GALLERY_CSP`) for `kind == "acquired"` only, so the
>   **hotlinked CDN thumbnails** load — same model as the gallery (no bytes stored).
> - **`acquired_table` macro** (`_dash_tables.html`) reuses the 5-column product grid
>   (`dash-cols-product has-score`) — image count fills the right-aligned numeric slot, so
>   **no new CSS**. `activity_all.html` gained an `acquired` layout branch.
> - **Verified live** in the browser preview (seeded a run, then cleaned it up): empty state,
>   populated row (Source "Walmart, Amazon", "+1 more", count 3), row-click → gallery, CSP
>   relaxed (thumbnails fetched, no app/JS errors). Columns are Image · Date · Source ·
>   Product · Images (no Brand/Score — acquire runs have neither).
>
> ### Watch / next-ups
> - **Scope kept tight:** NOT added to the Dashboard month-scoped tables or the "View All
>   Content Activity" roll-up — easy follow-ups (`list_acquire_activity` takes `since`, so a
>   dashboard table is mostly a template + card away).
> - Thumbnails hotlink external CDN URLs (no bytes stored); a rotted URL falls back to the
>   placeholder tile. If that becomes common, cache a thumbnail at acquire time.
> - **Pre-production watch-item** (see `docs/roadmap.md`): move the Acquire ZIP download +
>   upscale to a background worker job before real users — currently synchronous in the web
>   request.
>
> ### Commits this session
> `7df1d15` View Acquired Images History · + this docs commit. (Earlier today, by the user:
> `docs: pre-production roadmap` seeding `docs/roadmap.md`.) **Pushed to `main`.**
>
> _(Session 21's block follows.)_

> ## ⭐ Next session — START HERE (session 21, 2026-10-11)
>
> **Shipped + pushed: `main` at `d57cfbf` (code) + this docs commit; CI → auto-deploy.**
> 558 tests, `ruff` clean. **No migration, no new `.env`.**
>
> **✅ Amazon verified working live** this session: the user acquired images from a real
> Amazon product-page URL (`https://www.amazon.com/dp/B07NV281TK`) — thumbnails filled the
> gallery, selection + download worked. So the extractor's selectors are good against at least
> one real PDP; keep an eye out for product pages whose layout differs (fallback chain is
> `colorImages` `"hiRes"` → `"large"` → largest `data-a-dynamic-image`).
>
> ### What shipped this session (on top of session 20's rework)
> - **Product-based download filenames** (`app/routes/pages.py`): per image
>   `<title-slug>-<product-id>-<n>.<ext>` — product-id is the Amazon ASIN (`_import_product_id`
>   parses `/dp/<ASIN>`) or the Walmart item number; `image-<n>` fallback. The **ZIP** foldered
>   per product (`<product>/…-<n>.<ext>`, numbered per product via `store.get_item` +
>   `store.asset_index_in_item`); the ZIP file named for the product when it's all one, else
>   `acquired-images-<N>-products.zip`.
> - **Upscale-on-download** (`pages._maybe_upscale`): after fetching the full-res file, if its
>   longest edge < `image_enhance.target_px()` (2000) and Claid is configured, it's upscaled
>   (Claid, ~$0.04/img); else served native. Best-effort (falls back to native on failure).
>   Applies to single downloads + the ZIP. (v1 had deferred upscaling; this re-adds it at the
>   point we first know the real size — the gallery still hotlinks thumbnails, no pre-download.)
>
> ### Watch / next-ups
> - **ZIP of many small images** now fetches + upscales each **synchronously** in the web
>   request — fine for typical selections, but a large one could be slow / approach the gunicorn
>   timeout and run up Claid spend. Move the ZIP to a worker job if it gets heavy.
> - Optional: a cost-preflight/among-options hint before a big upscaling download; a
>   "View Creative Content Creation History"-style history for acquire runs (not built).
>
> ### Commits this session
> `d57cfbf` product-based download names + upscale-on-download · + this docs commit. (Earlier
> today: session 20 `fd62639` the acquire-only-proxy/Amazon/no-pre-download rework.)
> **Pushed to `main`.**
>
> _(Session 20's block follows — the acquire-only proxy, Amazon support, and no-pre-download
> model it describes are all still current.)_

> ## ⭐ Next session — START HERE (session 20, 2026-10-11)
>
> **Shipped + pushed: `main` at `fd62639` (code) + a docs commit; CI → auto-deploy.**
> 554 tests, `ruff` clean. **One new DB migration: `import_assets.thumb_url`** (additive;
> auto-ALTER on web+worker restart). **No new `.env`** — the Oxylabs proxy env is already
> on the droplet (see below).
>
> ### ⭐ Needs a live eyeball on the droplet (the one thing I could NOT verify)
> **Amazon product-page extraction is unverified live.** I can't reach the proxy or a real
> Amazon page from the dev sandbox, so `app/imgimport/amazon.py`'s parser is written to
> Amazon's known HTML (`colorImages` `"hiRes"` → `"large"` → largest `data-a-dynamic-image`)
> and unit-tested with fixtures, but a real render may need selector tuning. **Test with an
> Amazon _product-page_ URL** (`https://www.amazon.com/dp/<ASIN>` or `/gp/product/<ASIN>`) on
> the live site. If no images come back: capture the rendered HTML on the droplet and adjust
> the regexes in `extract_amazon_images`. A residential IP can still draw a CAPTCHA
> intermittently → surfaces as a clean "Amazon blocked the request" item error (expected;
> retry). Do NOT build CAPTCHA-solving.
>
> ### What shipped this session — reworked "Acquire Product Images From An Existing Site"
> (Renamed from "Import Product Images" and moved to the top of Creative Content Studio;
> internal route/table/module names unchanged — still `/app/import-images`, `import_*`,
> `app/imgimport/`.)
>
> **Acquire-only residential proxy — Oxylabs was ALREADY live.** The droplet `.env` already
> has `WALMART_PROXY_SERVER=http://pr.oxylabs.io:7777` (+ user/pass), used by `ci_scraper`.
> The reader is now shared: **`app/proxy.py` `proxy_from_env()`** (ci_scraper delegates).
> `fetch._load_pdp_data` gained `use_proxy`; new **`fetch.render_page_html`** for non-Walmart
> pages. Import routes its Walmart + Amazon **page fetches** through the proxy
> (`use_proxy=True`); **scoring / image-set stay direct**, and **image-CDN downloads stay
> direct** — so the per-GB proxy cost is scoped to acquisition page loads only. A
> bot-detection block now surfaces as a clean message (not a raw "Unexpected error").
>
> **Amazon product pages now supported** (`app/imgimport/amazon.py`): `fetch_amazon_images`
> renders the PDP via the proxy; `extract_amazon_images(html)` is a pure, unit-tested parser.
>
> **No-pre-download model (v1):** acquire only **resolves image URLs** (full-res + thumb) and
> stores URLs — **no bytes, no files**. The gallery **hotlinks the thumbnail URLs** (new
> `thumb_url` column; a **per-page CSP** relaxes `img-src` to `https:` on the gallery only —
> `pages._IMPORT_GALLERY_CSP`, and `__init__` now `setdefault`s the global CSP so a view can
> scope its own). Full-res is fetched **on demand at Download** (per-image + selected ZIP) via
> `sources.download_image` (SSRF-safe). **No upscaling in v1** (deferred). Deleted the unused
> `imgimport/storage.py`.
>
> ### Knobs / notes
> `sources.MAX_IMAGES_PER_ITEM` (15) · `amazon._THUMB_TOKEN` (`._AC_SX300_`) · the ZIP fetches
> selected full-res **synchronously** in the web request — fine for small selections, but a
> very large multi-image ZIP could approach the gunicorn timeout (move to a worker job if it
> becomes a problem). Upscaling (Claid, `image_enhance`) is wired in the app but no longer used
> by Import — re-add at download-time as the next enhancement if wanted.
>
> ### Commits this session
> `fd62639` rework (rename + acquire-only proxy + Amazon + no-pre-download) · + this docs
> commit. **Pushed to `main`.**
>
> _(Session 19's block follows — note it describes the superseded download-everything Phase 1;
> this session replaced that acquire/gallery/download internals.)_

> ## ⭐ Next session — START HERE (session 19, 2026-10-11)
>
> **Shipped + pushed: `main` at `30d0cf1` (code) + a docs commit; CI → auto-deploy.**
> 542 tests, `ruff` clean. **One new DB migration: 3 tables** (`import_runs` /
> `import_items` / `import_assets`) — additive, auto-created by `ensure_schema` on
> web+worker restart (CREATE TABLE IF NOT EXISTS; no column ALTERs). **No new `.env`**
> — upscaling reuses the live `IMAGE_UPSCALE_API_KEY` (Claid), degrading to native res
> if unset.
>
> ### What shipped — Import Product Images (Creative Content Studio, Phase 1)
> A new menu item under Creative Content Studio that acquires product images that
> already exist on other sites. Flow: **intake (paste URLs or CSV) → (worker) resolve +
> download + upscale-if-needed → gallery with per-image selection → ZIP**. New package
> **`app/imgimport/`** (`storage`, `sources`, `store`, `acquire`); routes in
> `pages.py` (search `import-images`); templates `app/templates/app/import_images*.html`;
> `app/static/js/import_gallery.js`; 3 tables in `db.py`. The **item status doubles as
> the worker queue** (`queued→processing→done|error`) — no jobs table (like the
> image-set fetch/plan steps).
>
> - **Sources (source-pluggable in `sources.py`):** `walmart` (reuse the scraper via the
>   new `fetch.fetch_all_image_urls` — whole gallery + title; browser work, worker-only),
>   `image` (direct/Amazon image URLs; Amazon `._AC_SL1500_.` size tokens stripped to
>   original max-res), `amazon_pdp` (**rejected** with a clear message — Phase 2 needs
>   the proxy), `unknown` (tried as a direct image).
> - **Acquire policy (`acquire.py`):** native max-res first (free); **upscale only when
>   the native longest edge < `image_enhance.target_px()` (2000)** and Claid is
>   configured. Per-image failures are isolated (one bad image fails only its asset).
> - **Security:** downloads are **SSRF-guarded** (http/https + host must resolve to
>   public IPs only — blocks private/loopback/link-local incl. 169.254.169.254),
>   25 MB-capped, and verified as a real image with Pillow (not Content-Type). All reads
>   IDOR-scoped.
> - **Selection (the user's add-on):** per-image checkboxes (default all) +
>   "Download Selected (N)" + Select-all/Clear toggle. The ZIP is a **GET form**
>   (`?scope=selected&ids=…`) so it works with JS off; a bare `/download.zip` still
>   bundles all. **No "kept" DB column** — client-side selection by the user's choice.
> - **Worker:** `process_import_one` + one-item-per-loop claim (grouped with the browser
>   work) + `import_store.reclaim_orphaned_items` on startup.
>
> ### Phase 2 (NOT built) — needs a residential proxy
> Amazon **product-page** extraction is deliberately out: it can't work reliably from
> the droplet's datacenter IP. It's wired to reject cleanly today. The residential-proxy
> plumbing already in the repo (shipped inert for CI ad-detection) is the shared hook —
> picking one endpoint unblocks both. The `ImageSource` split keeps the Amazon-PDP impl
> isolated when it lands.
>
> ### Knobs
> `sources.MAX_IMAGE_BYTES` (25 MB) · `sources.MAX_IMAGES_PER_ITEM` (15) ·
> `image_enhance` target/price/key (shared with image-fix) · the `scope=selected` ZIP
> contract.
>
> ### Commits this session
> `30d0cf1` Import Product Images (code) · + this docs commit. **Pushed to `main`.**
>
> _(Session 18's "start here" block follows below — still accurate for the history
> screens + the shared history search.)_

> ## ⭐ Next session — START HERE (session 18, 2026-10-11)
>
> **Committed to `main` at `d7277a8` (one code commit) + a docs commit — but NOT pushed, so
> NOT deployed.** 504 tests passing, `ruff` clean. No migrations. **To ship: `git push`** (CI →
> auto-deploy restarts both services; a restart orphans any in-flight CI scrape → check for an
> active run first, see the deploy caution below). The user asked to commit + update this doc;
> pushing was left to them.
>
> ### What shipped this session (local on main)
> **1. "View Creative Content Creation History" is wired (the long-open carryover).** The nav
> link, breadcrumb, `activity_all` route + `activity_all.html` already existed; only the data
> lister was a stub (`_activity_rows` "images" branch returned `[]`). Now:
> - `store.list_creative_activity` / `store.count_creative_runs` list a user's image-set runs —
>   projects approved past the cutout gate (**`cutout_approved_at IS NOT NULL`**). That's the
>   reliable "a run happened" signal: project **status never moves to `ready`** (after
>   `generating` the gallery computes done/pending **per-asset**), and **`batch_id` is declared
>   but never populated**, so neither can be used. The approval time is the run date + the
>   `since` (month) filter key.
> - `pages._imageset_activity_view` shapes the rows; each links to its **gallery**
>   (`imageset_gallery`). Thumbnail = the project's own product photo via
>   `imageset_original_image` (the item-id product-image cache the scored/copy rows thumbnail
>   from is **not** populated for image-set projects), placeholder when absent.
> - Dashboard **KPI "images created"** + the monthly "Image Sets" table now show real counts
>   (both were hardcoded `0`).
>
> **2. Search box on every History screen (new reusable component).** Scoring, copy, creative,
> the combined Content Activity, and the CI (Insights) activity screens.
> - **Server-side:** each row/run carries a lowercased `search` blob (`pages._search_blob`) that
>   includes fields that **aren't visible columns** — the **item/SKU number**, and for grouped
>   scoring runs **every item in the run**, not just the three shown. Added to all four shapers
>   (`_product_activity_view`, `_imageset_activity_view`, `_ci_activity_view`, `_scored_runs`).
> - **Macros** (`_dash_tables.html`): a `searchable` flag on `product_table` / `scored_runs_table`
>   / `ci_table` renders a filter box (**outside** the `<summary>` so typing never toggles the
>   `<details>`) + per-row `data-search` + a "No matches" line.
> - **JS** (`dashboard.js`, `initSearch`): substring-filters rows against `data-search` (falls
>   back to row text), shows an **"N of M"** count, and **lifts the 10-row cap while a query is
>   active** (so matches past row 10 show on the capped combined/CI screens). Progressive
>   enhancement — inert with JS off (server still sends every row, newest-first).
> - **Scope note:** search is **client-side over the loaded rows** (listers cap at **500**,
>   newest-first). Ample today; if a user ever exceeds 500 history rows we'd want **server-side
>   search/pagination** — a larger change, deliberately not done now.
> - Browser-verified on the scoring history: filter by brand ("tabasco" → 1 of 2), by **hidden
>   SKU** ("20857722" → finds the run), and the "No matches" state (0 of 2).
>
> ### Tunable knobs / where to change things
> `store.list_creative_activity` approval-gate (swap to an assets-ready subquery if you want
> **only fully-finished** sets in history) · `_search_blob` fields (what's searchable) ·
> `dashboard.js` `MAX_VISIBLE_ROWS` (10) · the `searchable=` flag per screen in the four
> `activity_*`/`content_activity`/`ci_activity` templates.
>
> ### Commits this session
> `d7277a8` Creative Content history screen + searchable history tables (code) · + this docs
> commit. **Both local on `main`, not pushed.**
>
> _(Session 17's "start here" block follows below — still accurate for the shape-adaptive image
> set, PhotoRoom, the AI straighten, and the live droplet `.env` flags.)_

> ## ⭐ Next session — START HERE (session 17, 2026-10-08)
>
> **Everything shipped + deployed; `main` at `cc54fc6`, CI + Deploy green, 500 tests passing,
> `ruff` clean. No migrations this session.** Session 17 landed **Phase 1** of the shape-adaptive
> image set (from the product-type design direction) plus a long, live-tested polish round on the
> **wide-product (keyboard)** path, **PhotoRoom** background removal, an **AI product straighten**,
> and the **medium** gpt-image quality setting.
>
> ### ⚠️ Live droplet `.env` changes this session (manually maintained — verify before debugging)
> The user set these on the droplet `.env` (`/home/deploy/apps/ecomm-copilot`, hand-maintained, not
> written by deploy); confirm with `grep -nE '^IMAGESET_|^OPENAI_IMAGE|^BACKGROUND_REMOVAL' .env`:
> - **`IMAGESET_BG_PROVIDER=photoroom`** + **`BACKGROUND_REMOVAL_API_KEY=<PhotoRoom key>`** — PhotoRoom
>   cutouts (reflection/glare removed). A `sandbox_`-prefixed key = free watermarked test calls.
> - **`OPENAI_IMAGE_MODEL=gpt-image-1`** (was gpt-image-2) — needed for the straighten's
>   `background=transparent`, and now generates ALL AI images. gpt-image-1 may require **OpenAI org
>   verification**; a 403/"must be verified" in the worker log = account verification, not the key
>   (keys aren't model-specific). An `.env` change needs **both** services restarted.
> - **`IMAGESET_IMAGE_QUALITY`** is NOT set → defaults to **medium** (the user's choice). Set it to
>   low/high/auto to change.
>
> ### ⭐ Needs a live eyeball (judge on REAL renders)
> - **AI straighten** (`IMAGESET_STRAIGHTEN_PRODUCT`, default **on**): feature-callout products are
>   re-rendered front-facing/de-angled via `edit_image(background=transparent)`. It **re-renders the
>   product**, so confirm it preserves details (key legends, proportions, colors) and doesn't distort.
>   If a product comes out wrong: tighten `prompts.build_straighten_prompt`, or set
>   `IMAGESET_STRAIGHTEN_PRODUCT=0` for the pixel-faithful raw cutout. Worker log shows
>   `Straightened product … size=…` on success or a warning on fallback.
> - **Wide-product sizing**: the keyboard now fills ~75-80% width in the band. Check other wide/
>   angled products land well; the product band height is `0.42` in `_feature_callout_regions`
>   (one-line tune). The `Feature-callout layout … aspect=… -> …` log shows the decision.
> - **Medium quality** across all AI images — confirm it reads well (vs the old gpt-image-2 "auto").
>
> ### What shipped this session (all on main)
> **Phase 1 — shape-adaptive (`8075535`):**
> - **Feature-callout layout from product shape**: wide → **product-center band** (product on top,
>   rows below), tall/square → side column. `plan._resolve_layout(aspect=…)` + `_WIDE_ASPECT=1.25`.
>   Aspect is from **real dimensions** (`generate._display_aspect`: width/height), NOT the cutout
>   bbox — an angled shot's tight bbox is near-square and under-reports wideness (`8b36972`).
> - **Size-comparison gated by size class**: `reference_objects.is_comparable_size` routes products
>   whose longest dimension > `MAX_COMPARISON_INCHES` (30 in) to the measurement diagram (a couch
>   isn't compared to a ruler); `_INCHES_PER_UNIT` gained ft/feet/meter (a "7 ft" was read as 7 in).
> - Size-comparison now anchors reference objects on the **longest** dimension, not height
>   (`reference_objects.longest_dimension`) — a 16" keyboard compares to a ruler, not a golf ball
>   (`d2a04c0`).
>
> **Wide-callout polish (live-tested on the keyboard):**
> - Row halos get a **halo-clearance floor** so they don't merge into one blob, and the block is
>   **horizontally centered** in the band (`94e8b75`). Halo opacity **150→200** + a gap between the
>   product band and the first row so a reflection doesn't bleed into the top callout (`9d2004f`).
> - Product band enlarged (**0.32→0.42**) so a wide product renders large, not tiny (`02b5784`).
> - **Alpha-trim fix** (the big one for "product too small"): `_trim_to_opaque` + new
>   `compose.trim_to_content` bound on the **alpha channel**, not a plain RGBA `getbbox()` — PhotoRoom
>   returns the subject at full image size with a transparent-but-RGB border that `getbbox()` kept,
>   so the padded cutout got shrunk. `process_asset` trims at render time (fixes existing cutouts on
>   regenerate). Band product fills its box tightly (fill `0.99`) (`a223a32`).
>
> **PhotoRoom provider (`379170d`):** `PhotoRoomProvider` (POST `sdk.photoroom.com/v1/segment`,
> `x-api-key`, `image_file` + `format=png`), selected by `IMAGESET_BG_PROVIDER=photoroom`, reuses
> `BACKGROUND_REMOVAL_API_KEY`. `config.removebg_api_key` → generalized `background_removal_api_key`
> (old name kept as alias).
>
> **AI straighten (`e244c62`):** `generate._straighten_cutout` AI-edits the cutout to a front-facing
> transparent product (`prompts.build_straighten_prompt`), trims, composites. `edit_image` gained a
> `background` param (OpenAI sends it only when transparent; mock returns the product on
> transparency). **Fail-safe** → raw cutout on any error. Feature-callout only (NOT lifestyle). Adds
> ~$0.04/feature image. Gated by `IMAGESET_STRAIGHTEN_PRODUCT` (default on).
>
> **Quality (`cc54fc6`):** every generate/edit sends `quality` from `config.image_quality()`
> (`IMAGESET_IMAGE_QUALITY`, default **medium**; was unset → gpt-image "auto").
>
> ### Tunable knobs added this session
> `plan._WIDE_ASPECT` (1.25) · `reference_objects.MAX_COMPARISON_INCHES` (30) · product band `0.42`
> + fill `0.99` + `min_gap`/halo opacity in `templates` · `IMAGESET_STRAIGHTEN_PRODUCT` ·
> `IMAGESET_IMAGE_QUALITY`.
>
> ### Still open (carryover + new)
> - **2 callouts per image for wide products (capacity / P3)** — the user's own idea for when 3
>   callouts + a big product don't both fit. Not needed for the keyboard (3 fit after the fixes), but
>   it's the right lever for products with long 2-line benefits. Doing it well means distributing
>   features across the 2 callout variations so none are dropped (plan-level). Part of the
>   product-type design direction below.
> - **Feature-icon assignment build** (top carryover from session 15): populate `imageset_features.icon`
>   at feature-generation time; `_features_for_asset` prefer it over `iconlib.infer_icon`.
> - **Product-in-use duplicate-can check**; **no cost-preflight modal** (now ~$0.08+/feature image
>   with straighten); **"View Creative Content Creation History"** not wired to image-set runs.
> - **Lifestyle straighten** (optional) — deliberately left off (a straightened product grounded on a
>   scene with a shadow can look off); easy to extend if wanted.
> - **Product-type / shape-adaptive recipes — P2/P3** (design notes still in the session-16 block
>   below): per-product profile replacing the fixed `REQUIRED_COMPOSITION`; the wide "band" template
>   with horizontal chips (centered feature text was built + reverted — it belongs there).
>
> ### Commits this session (all on main)
> `8075535` Phase 1 (shape layout + size-class gate) · `d2a04c0` wide cram fix + longest-dim anchor ·
> `94e8b75` halo separation + center band · `9d2004f` top-row readable over reflection · `379170d`
> PhotoRoom provider · `8b36972` layout from dimensions not cutout · `02b5784` taller product band ·
> `a223a32` alpha-trim (product fills box) · `e244c62` AI straighten · `cc54fc6` medium quality (HEAD).
> (plus this docs commit.)
>
> _(Session 16's "start here" block follows below — still accurate for the per-card Regenerate gallery,
> the Lifestyle logo, and the product-type design direction notes.)_

> ## Next session — START HERE (session 16, 2026-10-08)
>
> **Everything shipped + deployed; `main` at `4f58567`, CI + Deploy green, 477 tests passing,
> `ruff` clean.** Session 16 was a polish pass on the image-set feature: feature-callout rendering
> fixes, a gallery UX change (per-card Regenerate, Discard/Keep removed), and a brand logo on
> Lifestyle images. **No migrations** — `logo_path` and `kept` columns already existed (`kept` is
> now inert).
>
> ### ⭐ Needs a live eyeball (judge on REAL renders — the offline previews used stand-in art/scenes
> that exaggerate detail)
> - **Brand logo on Lifestyle** — upload a logo on intake (step 5), generate, confirm the **top-left**
>   placement + size reads well. If it's too big/small, tune the size fraction in
>   `compose.composite_logo` (`max_width_fraction` / `max_height_fraction`). Transparent PNG is
>   recommended; a JPG with a white bg will show a white box.
> - **Feature-callout fixes on real AI backdrops:** (a) **side-by-side layout** (never centered; the
>   two callouts mirror — v1 product-right, v2 product-left), (b) **larger text halos** cover all the
>   text, (c) **backdrop blur = 6** (sharper than before) looks right on a real photo.
> - **Gallery buttons** — Download + Regenerate now render as **bordered buttons** (`wbtn-secondary`).
>   If a different style was wanted (e.g. Regenerate filled/primary), it's a one-class swap.
>
> ### What shipped this session (all on main)
> - **Feature-callout layout: always side-by-side** (`plan._resolve_layout` + `_SIDE_ONLY_ASSET_TYPES`).
>   A FEATURE_CALLOUT can no longer be `product-center` (that stacked the product over the rows — the
>   format the user rejected). Center is redirected to a side layout, alternating by variation (v1
>   right / v2 left). Enforced at plan time (Claude path + mock plan) **and** at render time in
>   `_gen_feature_callout` (so an asset planned before the rule regenerates correctly — no migration).
>   Planner prompt updated to say callouts must be a side layout.
> - **Feature-callout text halos enlarged** (`templates.create_feature_callout`): the soft white
>   legibility clouds behind each row went 44x/30y → **72x/48y** padding (`halo_pad_x` / `halo_pad_y`).
> - **Feature-callout backdrop blur reduced** 11 → **6** (`templates._BACKDROP_BLUR`).
> - **Gallery: per-card Regenerate; Discard/Keep removed.** Each finished/failed card has its own
>   **Regenerate button** (posts to the existing `imageset_regenerate_asset`); several images can
>   regenerate at once — independent jobs drained **up to 3 at a time** (`SCORING_CONCURRENCY`, and
>   only while scoring/copy/image-fix are idle). Removed the batch-select bar, the "Select" checkbox,
>   the batch JS, and the routes `imageset_regenerate_batch` / `imageset_keep_batch` /
>   `imageset_keep_asset` + `store.set_asset_kept`. The ZIP now bundles **every** finished image (no
>   kept filter). `imageset_assets.kept` is left in place but **inert** (removing a SQLite column =
>   table rebuild, skipped).
> - **Brand logo on Lifestyle (top-left only).** Optional logo upload on intake (step 5, `name="logo"`),
>   validated via `_validate_upload(label=…)`, stored via `store.set_logo`. `process_asset` feeds the
>   logo **only to LIFESTYLE** — product-in-use (which can composite top-right) is intentionally not
>   fed it. The compositing (`_gen_lifestyle` → `compose.composite_logo(corner="top-left")`) already
>   existed but was never fed (nothing set `logo_path`). **Auto-source from the Walmart fetch is NOT
>   available** — the fetch gets the brand *name*, not a logo image — so upload is the source + override
>   for now.
> - **Gallery card: removed the per-image title/description** (e.g. "Forest Trail Camp Setup"); the
>   type label stays. Download + Regenerate restyled ghost → **secondary bordered buttons** (dead
>   `.imageset-title` CSS removed).
>
> ### Still open (carryover — unchanged unless noted)
> - **Feature-icon assignment build** (top carryover from session 15): assign each feature's `icon` at
>   feature-generation time (the `imageset_features.icon` column exists, unpopulated) and have
>   `_features_for_asset` prefer it over the `iconlib.infer_icon` heuristic (which mis-picks, e.g.
>   "Active Formula" → leaf).
> - **Product-in-use duplicate-can check** — re-generate, confirm the "two cans" issue is gone (prompt
>   strengthened session 15, not yet judged live).
> - **No cost-preflight confirm modal** before Approve generates (~$0.28 for a full set).
> - **"View Creative Content Creation History"** still not wired to list image-set runs.
> - Size-comparison **scale-to-fill** (optional); cutouts use the **mock chroma-key** (add remove.bg
>   for busy photos).
> - **NEW — brand-logo auto-source** (optional): a brand-name→logo lookup (Brandfetch/Clearbit-style)
>   to pre-fill the logo field; upload stays the override.
> - **NEW — product-type / shape-adaptive image recipes** (bigger next direction; design notes below).
>
> ### Next-up design direction — product-type / shape-adaptive recipes (discussed, NOT built)
> The pipeline assumes a **tall** product and a **fixed** composition (`plan.REQUIRED_COMPOSITION` =
> 2 lifestyle / 2 feature / 2 product-in-use / 1 size-comparison). It won't generalize to other
> shapes/sizes. Plan to adapt on two auto-detectable axes:
> - **Shape (aspect ratio, from the cutout bbox):** tall → today's side-column callout; square → L /
>   split; **wide → product as a horizontal hero + a feature "band"** (badge-on-top "chips" in a strip
>   above/below). Fewer features fit per wide image, so number of feature images =
>   `ceil(total_features / capacity)`, capacity keyed off shape — this is what makes "add more feature
>   images" fall out naturally.
> - **Size class (category lookup + dimensions, manual override in intake):** gates the scale asset —
>   everyday-object **size-comparison only for small/tabletop**; for large/oversized (couch, swingset)
>   swap to a **dimensioned diagram** (`_gen_size_comparison_diagram` already exists) or an in-room
>   lifestyle; no object comparison.
>
> The **wide "band" callout template** is the main new build: new branch in
> `_feature_callout_regions` + a horizontal chip layouter; reuses `_badge_image`, `fit_cutout`,
> `font`/`wrap_text`, the halo, and centered text. (Centered feature text was built + previewed this
> session then **reverted** — it belongs to the band template, not the tall layout.) Then replace the
> fixed `REQUIRED_COMPOSITION` with a per-product **profile** (small CPG / wide electronics / large
> furniture / oversized) that sets asset mix + counts. **Phasing:** P1 (cheap) auto-detect aspect →
> pick callout layout + gate size-comparison; P2 profile + variable composition; P3 wide/square
> templates + intake UI to add/remove feature images.
>
> ### Commits this session (all on main)
> `99372a5` feature-callouts always side-by-side (never centered) · `5f87bfe` enlarge callout text
> halos (44/30→72/48) · `d615c2c` reduce callout backdrop blur 11→6 · `3402619` gallery per-card
> Regenerate + remove Discard/Keep · `4f58567` brand logo on Lifestyle (top-left) + gallery card
> tweaks (HEAD). (plus this docs commit.)
>
> _(Session 15's "start here" block follows below — still accurate for the image-set architecture,
> the 4 generators, the per-variation picker, and the prod `.env` flags.)_

> ## Next session — START HERE (session 15, 2026-10-08)
>
> **Everything shipped + deployed; `main` at `9dd0b24`, CI + Deploy green, 469 tests passing,
> `ruff` clean.** The `selected_types` and `kept` migrations are additive (auto-apply on
> web+worker restart); `selected_types` confirmed live. `kept` almost certainly applied (the
> worker was restarted this session), but **verify once** with the PRAGMA check on
> `imageset_assets` (same one-liner pattern as before).
>
> ### ⭐ Needs a live eyeball first (start here)
> Three new things shipped that the user had **not yet judged live** when we wrapped:
> - **Product-in-use** — the first render showed TWO cans (one per hand) and a hard-to-see
>   product. The prompt was strengthened (`prompts.build_product_in_use_prompt`: exactly ONE
>   unit, held in one hand, prominent, front label visible, optional spray mist). **Re-generate
>   and confirm** the duplicate-can issue is gone. If it persists, the next lever is generation
>   params/model, not the prompt.
> - **Feature-callout v2** — now matches the user's reference (icon badges + blurred backdrop +
>   halos). Icons were initially too **bold**; re-rasterized thin (stroke-width 0.6). Confirm the
>   real OpenAI backdrop reads well behind the halos and the product.
> - **Batch select → Regenerate / Discard / Keep** — confirm the gallery controls behave: tick
>   the "Select" checkboxes, then the header buttons act on the set (regenerate re-runs them;
>   discard removes them from the ZIP; keep re-includes). The stuck-"Generating…" spinner from
>   worker-restart-orphaned jobs is fixed — such assets now show **Failed** with a Retry.
>
> ### ⚠️ Known follow-up the user flagged
> - **Icon selection is heuristic** (`iconlib.infer_icon`, ported from the source's title/type
>   rules). It can mis-pick (e.g. "Active Formula" → `leaf` because "formula" matches before
>   "drop"; the reference used a droplet). The user wants tighter control — the clean fix is to
>   have the **feature-generation step assign each feature's `icon`** (the `imageset_features.icon`
>   column already exists but isn't populated) and have `_features_for_asset` prefer it over
>   inference. Good next task.
>
> ### Still open (carryover — lower priority)
> - **No cost-preflight confirm modal** before Approve generates — now more relevant since a full
>   7-image set is almost all AI (~$0.28). The per-variation picker + keep/discard mitigate it.
> - **"View Creative Content Creation History"** still isn't wired to list image-set runs.
> - **Size-comparison scale-to-fill** (optional): the source scales items up to fill between the
>   bars; we only center. Add in `render_size_comparison_bars` if items look small.
> - Cutouts use the **mock chroma-key** (fine for white-bg Walmart mains); add a `remove.bg` key
>   for busy photos (`IMAGESET_BG_PROVIDER=removebg` + `BACKGROUND_REMOVAL_API_KEY`).
> - **Feature-callout icons: follow-up build** is the top-of-list item (assign `icon` at
>   feature-generation time; see the "Known follow-up" above).
>
> ### What shipped this session (all on main)
> - **FEATURE_CALLOUT generator** (`generate._gen_feature_callout` + `templates.create_feature_callout`):
>   blurred AI backdrop (`build_backdrop_prompt`) + product cutout + rows of **layered icon badge
>   → bold uppercase headline (brand primary) → gold divider → benefit**, each over a soft blurred
>   white halo. Icons: **19 source SVGs pre-rasterized to white PNGs** in `app/imageset/icons/`
>   (no runtime SVG dep — rasterized once with `resvg_py`), composited via `templates._badge_image`;
>   `iconlib.infer_icon`/`load_icon`. **Now an AI asset (~$0.04 backdrop).**
> - **PRODUCT_IN_USE generator** (`generate._gen_product_in_use`): AI image-edit of the ORIGINAL
>   product photo (`build_product_in_use_prompt`) → cover + optional logo. ~$0.04.
> - **INFOGRAPHIC removed** (plan `ASSET_TYPES`/`REQUIRED_COMPOSITION`, prompts, validation now
>   keys off `sum(REQUIRED_COMPOSITION.values())`). Plans are **7 assets**.
> - **Per-variation picker**: cutout screen lists Lifestyle 1/2, Feature 1/2, Product In Use 1/2,
>   Size Comparison (keys `"TYPE:VARIATION"`; `asset_type_choices`); enqueue filters per variation
>   (bare `"TYPE"` still accepted). Messaging now **"~1 minute per image"**.
> - **Regenerate + Keep/Discard (curation)**: new `imageset_assets.kept` column (additive
>   migration); `store.set_asset_kept` / `reset_asset_for_regeneration`; discarded images dim +
>   are excluded from the ZIP (`imageset_download_zip` filters `kept`). The gallery uses a
>   **batch model**: each finished/failed card has a "Select" checkbox bound (`form=`) to one
>   header form; header buttons **Regenerate / Discard / Keep selected** act on the ticked set via
>   `formaction` (+ `keep=0/1`), JS shows the count (`imageset_gallery.js`). Routes
>   `imageset_regenerate_batch` / `imageset_keep_batch`; single-asset `imageset_regenerate_asset` /
>   `imageset_keep_asset` routes remain (API + tests).
> - **Stuck-spinner fix**: a worker restart mid-generation (e.g. this session's `kept`-migration
>   restart) left assets showing "Generating…" forever. `jobs.reclaim_orphaned_jobs` now also marks
>   the orphaned **assets** `failed` (not just the jobs), and the gallery view treats a job in
>   `error` as a failed card — so such assets surface a Retry instead of a spinner.
>
> ### Commits this session (all on main)
> `c596dd5` feature-callout + product-in-use generators, per-variation picker, drop infographic ·
> `45f2676` retry/keep controls, feature-callout v2 (icons + backdrop), PIU prompt fix ·
> `9dd0b24` batch select (regenerate/discard/keep) + stuck-spinner fix (HEAD). (plus docs commits.)
> (Earlier same-day: session-14 work through `8bccd7c` + docs `c92323f`.)
>
> _(Session 14's "start here" block follows below — still accurate for the size-comparison,
> intake UX, Inter fonts, and the general Image Set architecture.)_

> ## Next session — START HERE (session 14, 2026-10-08)
>
> **Everything below shipped + deployed; `main` at `8bccd7c`, CI + Deploy green, 462
> tests passing, `ruff` clean. The `selected_types` migration is confirmed live on the
> droplet.** Session 14 was a UX + controls pass on the Image Set flow built in session 13,
> plus a rebuild + polish of the size-comparison asset.
>
> ### ⭐ Where things stand on the size-comparison (session 15, start here)
> The AI size-comparison was **judged live against the user's OFF! reference and looks good** —
> real product + TV remote + "The Alchemist" paperback at believable scale, green auto-detected
> bars, crisp Inter-Bold text, items centered in the whitespace. **One optional follow-up the
> user is weighing:** the source app also **scales the items up to fill most of the space
> between the bars** (not just centers them). We only center. If items look small on a given
> render, add scale-to-fill in `templates.render_size_comparison_bars` (compute content bbox →
> scale the band region up so content ≈ fills it, then center). Otherwise the asset is done.
>
> ### What shipped this session
> - **AI scale-comparison (SIZE_COMPARISON rebuilt to match the source app).** Was a
>   programmatic measurement diagram; now ports the source app's approach: pick the 1–2
>   everyday objects closest in real size (`app/imageset/reference_objects.py` — e.g. TV
>   remote + paperback book for a 7″ product), send the cutout to `edit_image` with
>   `prompts.build_size_comparison_prompt` (model places the objects at true relative scale on
>   white, draws no text), then composite a branded header bar (headline) + footer bar
>   (dimensions + "shown next to … for scale" caption) via
>   `templates.render_size_comparison_bars`. `_gen_size_comparison` in `generate.py` drives it;
>   **a product with no dimensions falls back to the old programmatic diagram**
>   (`_gen_size_comparison_diagram`) — no AI spend, no bad scale anchor. ⚠️ **This moved
>   SIZE_COMPARISON from free → ~$0.04/AI image** (gated by the type picker).
>   - **Vertical centering:** the model places items high, leaving uneven whitespace.
>     `templates._recenter_vertically` finds the content's vertical extent on the white field
>     (thresholded to ignore faint shadow/anti-alias) and shifts the scene so it centers in the
>     band between the bars. No-ops if the background isn't clean white.
>   - **Crisp bar text (Inter):** text was drawn with Pillow's default font + **stroke-faked
>     bold**, which smeared glyphs together and looked blurry. Now **real Inter is bundled as
>     TTF** in `app/imageset/fonts/` (the app's own brand font, same as the source app;
>     converted from the `static/fonts` woff2). `compose.font(size, bold=)` loads real
>     Regular/Bold faces (cached, falls back to `load_default` if missing); `draw_text_centered`
>     uses true bold, no stroke. Bar sizes match the source (title 76 / facts 72 / caption 44).
>     **"×" is restored** in the dimensions line (Inter has the glyph — the old default font did
>     not, which is why it had been swapped to "x"). A glyph-ink test guards against regressing.
>   - **Brand colors (auto-detect + user override):** `compose.detect_dominant_color` samples
>     the product's dominant hue (ignores transparent/greyscale/near-white);
>     `generate.resolve_brand_palette` = user colors win → else detected → else default. Intake
>     form gained **Primary/Secondary/Accent** fields (`pdp_image_set.html`), each with a **live
>     color swatch** (native color input, two-way synced via `imageset_intake.js`) next to its
>     hex code; primary pre-filled with the detected color (`_detect_project_brand_color` in
>     `pages.py`). Invalid hex dropped server-side; blank = auto-detect.
> - **Intake polish** — **section spacing** (`.form-section + .form-section { margin-top:34px }`)
>   so numbered step badges don't cram against the previous section; **removed the "+ Add Another
>   Feature" button** (features are generated, not hand-authored — the per-row "×" remove still
>   works). These touch `pdp_image_set.html`, `workspace.css`, `imageset_intake.js`.
> - **Intake checkerboard fix** — the intake photo preview used the `.cutout-frame`
>   checkerboard, which wrongly implied the background was already removed (the user
>   flagged this: "I click the button and the next screen shows the exact same thing").
>   Now a plain `.photo-frame` (new CSS class). Button relabeled **"Remove Background &
>   Continue" → "Continue to Cutout Review"**; the cutout-review subtitle was reworded so
>   an already-clean source doesn't read as a failure.
> - **Image-type picker on the cutout screen** (`pdp_image_set_cutout.html`) — checkboxes
>   to choose which asset types to generate. **All 5 types shown**; the 2 implemented
>   (LIFESTYLE, SIZE_COMPARISON) are checked by default, the other 3 tagged "not ready yet"
>   but still selectable (per the user's call — they'll skip the unbuilt ones while
>   testing). Selection is persisted in a **new `imageset_projects.selected_types` column**
>   (JSON array; additive migration in `db.py`), set in `imageset_approve`
>   (`store.set_selected_types`), and enforced in `generate.enqueue_project_assets`
>   (`_selected_types` + the `only_implemented` filter) — so a user generates (and pays
>   for) **only the types they tick**. This is also the cost guard the handoff asked for.
>   The picker metadata is `generate.asset_type_choices()` (keys kept in sync with
>   `plan.ASSET_TYPES`, guarded by a test).
> - **"~30 seconds per image" messaging** on the gallery's planning/generating states
>   (`pdp_image_set_gallery.html`).
> - **File-naming convention** — downloads + ZIP now use the **Walmart item number**
>   (parsed from `source_url` via `pdp.item_number_from_url`; fallback `proj<id>` for
>   manually-uploaded products) **+ image type**: single asset = `product-<item>-<type>-<n>.png`,
>   ZIP foldered as `product-<item>/` and named `product-<item>-image-set.zip`. Helpers
>   `_imageset_product_id` / `_imageset_asset_filename` in `pages.py`.
>
> ### ⚠️ Still open (carried forward from session 13 — unchanged)
> - **The big next piece: the FEATURE-CALLOUT image generator** (headline → separator line
>   → benefit layout; OFF! Deep Woods reference image was shared in the session-13 chat).
>   With the type picker now in place, once its generator lands in `generate.py` just add
>   `"FEATURE_CALLOUT"` to `IMPLEMENTED_TYPES` and it auto-checks in the picker. Then
>   product-in-use + infographic (same pattern for each).
> - **Re-enable `IMAGESET_PLAN_PROVIDER=claude`** if it ever gets toggled off during
>   debugging (it was confirmed on this session). Verify a flag is actually in the droplet
>   `.env` with `grep -nE '^IMAGESET_' .env`; the `.env` is **manually maintained** (not
>   written by deploy). If real generation returns "Failed" with a model-not-found error,
>   set `OPENAI_IMAGE_MODEL` to the account's valid id (likely `gpt-image-1`) + restart.
> - **No cost-preflight confirm modal** before real image spend — the type picker now
>   limits *what* generates, but Approve still generates immediately. A confirm modal
>   (like the image-fix one) is still worth adding before heavy use.
> - **"View Creative Content Creation History" still isn't wired** to list image-set runs.
> - Cutouts still use the **mock chroma-key** (fine for white-bg Walmart mains); add a
>   `remove.bg` key for busy photos (`IMAGESET_BG_PROVIDER=removebg` + `BACKGROUND_REMOVAL_API_KEY`).
>
> ### Commits this session (all on main)
> `d566a7b` type picker + intake UX + product-id naming · `b0297a6` AI scale-comparison
> (reference objects + brand bars) · `6f0c8f8` color swatches + section spacing + drop
> "Add Another Feature" · `3552829` size-comparison vertical centering · `8bccd7c` crisp
> Inter-Bold bar text (fixes blur/run-together) + restore "×" (HEAD). (plus `dd8c058`/this
> commit = docs).
>
> _(Session 13's "start here" block follows below — still accurate for the Image Set
> architecture: async worker planning/generation, pluggable mock-by-default providers, the
> Pillow compositing engine, and the prod `.env` flags.)_

> ## Next session — START HERE (session 13, 2026-10-08)
>
> **Everything below shipped + deployed; `main` at `5639e49`, CI+Deploy green, 444
> tests passing, `ruff` clean.** Session 13 built a whole new feature end-to-end:
> **PDP Image Set Creation** (the nav placeholder is now live), ported from the
> `marketplace-creative-studio` Next.js app into native Python/Flask.
>
> ### What the feature does
> From one product (facts + a photo) it generates a set of marketplace creative
> assets. Flow: **intake → background removal → cutout-approval gate → (worker)
> plan → (worker) generate → gallery → ZIP**. All of it is in **`app/imageset/`**
> (a package) + routes in `app/routes/pages.py` (search `pdp-image-set`) +
> templates `app/templates/app/pdp_image_set*.html` + JS `app/static/js/imageset_*.js`
> + 4 SQLite tables in `app/db.py` (`imageset_projects/features/assets/jobs`).
>
> ### Key architecture (mirrors scoring/copy)
> - **Everything slow runs on the worker** (`worker.py`): the Walmart **fetch**
>   (headed Chrome), the **plan** (Claude), and **asset generation** (OpenAI +
>   Pillow compositing) — all async via status/job queues with orphan-reclaim on
>   startup. The web request never makes a slow call (learned the hard way: a
>   synchronous Claude plan timed out gunicorn → 500; now it's `plan_queued` →
>   worker). Generation runs **3-at-a-time** (same `SCORING_CONCURRENCY` pool as copy).
> - **Providers are pluggable + mock-by-default** (`app/imageset/providers/`,
>   `app/imageset/benefits.py`, `app/imageset/plan.py`): image gen (OpenAI
>   gpt-image), background removal (remove.bg), plan + feature-callout text (Claude).
>   Inert without keys/flags, so tests run offline.
> - **The compositing engine** (`app/imageset/compose.py`) is a Pillow port of the
>   source Sharp engine (scene-adaptive shadows, depth-of-field, logo, thumbnails);
>   programmatic templates in `app/imageset/templates.py` (size-comparison done).
>
> ### What's LIVE in prod (droplet `.env` flags set this session)
> - `OPENAI_API_KEY` set; `IMAGESET_IMAGE_PROVIDER=openai` → **real lifestyle image
>   generation is ON**. `ANTHROPIC_API_KEY` set → **benefit auto-fill + Copy Content
>   live**. The user was mid-testing `IMAGESET_PLAN_PROVIDER=claude` (rich scenes) —
>   **re-enable it** (it was toggled during debugging): append
>   `IMAGESET_PLAN_PROVIDER=claude` to `/home/deploy/apps/ecomm-copilot/.env` +
>   `sudo systemctl restart ecomm-copilot ecomm-copilot-worker`. Verify a flag is
>   actually in `.env` with `grep -nE '^IMAGESET_' .env` (a flag silently missing
>   cost us an hour this session). The `.env` is **manually maintained** on the
>   droplet (not written by deploy).
> - **Prefill** fetches real Walmart data and auto-generates **6 feature callouts**
>   (tight headline → benefit line each, grounded, ≤120 chars), topping up from the
>   product description when there are <6 bullets.
>
> ### ⚠️ Known caveats / likely next-ups
> - **`OPENAI_IMAGE_MODEL` defaults to `gpt-image-2`** — if real generation returns
>   "Failed" with a model-not-found error, set `OPENAI_IMAGE_MODEL` to the account's
>   valid id (likely `gpt-image-1`) in `.env` + restart. **Not yet confirmed working
>   end-to-end with the Claude plan on** — that's the user's next test.
> - **No cost-preflight gate** before real image spend: Approve generates
>   immediately (~2 lifestyle images/set ≈ $0.08). Add a confirm modal (like the
>   image-fix one) before heavy use.
> - **Only 2 of ~6 asset generators built**: LIFESTYLE (AI) + SIZE_COMPARISON
>   (programmatic). `enqueue_project_assets(only_implemented=True)` filters the rest.
>   **The big next piece the user wants: the FEATURE-CALLOUT image generator** —
>   render the headline → separator line → benefit layout (they shared an OFF! Deep
>   Woods reference image; it's in the chat). Then product-in-use + infographic.
> - Cutouts use the **mock chroma-key** (fine for white-bg Walmart mains); add a
>   `remove.bg` key (`IMAGESET_BG_PROVIDER=removebg` + `BACKGROUND_REMOVAL_API_KEY`)
>   for busy photos.
> - "View Creative Content Creation History" still isn't wired to list image-set runs.
> - Local-only dev seed left in the dev `app.db` (test user `demo-imageset@test.local`,
>   a couple of projects) — harmless, never deployed.
>
> ### Commits this session (all on main)
> `934cc8c` slice · `691954b` URL prefill · `18f2933` field reorder · `e78f66d` /ip/
> prefix + Title-Case labels · `95d75cc` 120-char detail + label + benefit auto-fill ·
> `492089e` headline+benefit callouts · `ff3c4f0` fixed 6 callouts · `a15ccbb` plan
> token/ fallback fix · `5639e49` async planning (HEAD).
>
> _(Session 12's "start here" block follows below — still accurate for the rail,
> nav labels, scoring/copy/CI features.)_

> **⚠️ The blocks immediately below are chronological session-12 notes; some
> describe intermediate states that were later changed in the same session (menu
> labels, and the `.rail-group-label`/`.nav-item-flush` rail typography — those
> classes no longer exist; the rail is now the collapsible icon design). For the
> authoritative current state and final labels, read the "Next session — start
> here" block further down.**

> **Session 12 — "View copy results" scoped + latest + missing (2026-10-07).**
> The scoring page's **View Copy Results** link now scopes to the **ticked rows**
> (`item_ids` query, built by `pdp_results.js` `initViewCopy`; falls back to the
> whole batch when none ticked), shows the **latest copy per product**
> (`copy_jobs.copy_item_ids_for_items` now returns the newest copy_item per
> product, not all versions), and **lists selected items that have no copy** with
> "Copy has not been created for this item." (computed in `pdp_scoring_view_copy`
> via `copy_states_for_items`, stashed in `session[_COPY_MISSING_KEY]`, rendered by
> `pdp_copy_results.html` as `.copy-card-missing`; the note is cleared whenever a
> fresh copy batch is created). **359 tests**, `ruff` clean.
>
> **Session 12 — View Scoring History grouped by run (2026-10-07).** The scoring
> history (`/app/activity/scored`) now shows **one row per scoring action**
> (`batch_id`), retitled **"Brands/Products Scored"**: each run lists up to three
> of its items (Brand + Product columns kept, stacked; Score on the right) with an
> **"And N more…"** line under Product, and the row reopens the whole run
> (`pdp_scoring_item`). History screen only — the dashboard's monthly scored table
> is unchanged. Code: `pages._scored_runs` + a `kind == "scored"` branch in
> `activity_all` → new `activity_scored_runs.html` + `_dash_tables.scored_runs_table`
> macro (`.dash-row-runs`/`.run-stack` CSS); `jobs.list_scored_activity` now also
> selects `batch_id`. **358 tests**, `ruff` clean.

> **Session 12 rail redesign (2026-10-07) — collapsible icon menu with tree
> lines.** The rail was reworked to a collapsible design (reference-matched):
> each main option has an **outline icon**; the five groups (Scoring, Copy,
> Creative, Reporting, Admin) are native **`<details>`** with a CSS-drawn **+/−**
> toggle, **collapsed by default**, revealing children joined by **rounded
> tree-connector lines** (trunk + elbow, `--rail-line` color token on `.rail`);
> Dashboard + Contact Us are leaf links (no toggle). The group holding the current
> page auto-opens (`active` slug ∈ group), and **`app/static/js/rail.js`**
> (external, CSP-safe, loaded in `base.html`) remembers manual open/close per tab
> via sessionStorage. Icons are inline SVG via a `rail_icon()` Jinja macro; groups
> via a `rail_group()` macro. Replaced the prior `.nav-item*`/`.rail-group-label`/
> `.rail-section` rail CSS with `.rail-leaf`/`.rail-group-head`/`.rail-ico`/
> `.rail-toggle`/`.rail-children`/`.nav-sub-item` (old classes removed as dead).
> Browser-verified (collapsed default, auto-open, +/− toggle, tree lines, JS
> persistence); **357 tests**, `ruff` clean.


> **Session 12 (2026-10-07) — left-rail navigation restructure.** The rail
> (`app/templates/app/_rail.html`) now has six top-level options in order:
> **Dashboard**; **Product Detail Page Content Scoring** (→ Score Product Detail
> Page(s) = scoring intake, View Scoring History = `/app/activity/scored`); **Copy
> Content Studio** (→ PDP Copy Content Creation, View Copy Content Creation History
> = `/app/activity/copy`); **Creative Content Studio** (→ PDP Creative Content
> Creation = placeholder `#`, not built; View Creative Content Creation History =
> `/app/activity/images`); **Reporting · Insights · Analytics** (the former
> Competitive Intelligence section, same three items); **Contact Us** (moved last).
> The three Studio groups + Reporting use the labelled-section pattern (new generic
> `.rail-section` CSS class). **Available Credits is hidden** (block removed from the
> rail). `activity_all` now sets `active_nav` per kind (`_ACTIVITY_ACTIVE_NAV`) so
> the history sub-items highlight. The old combined **View All Content Activity**
> page (`/app/content-activity`) still works by URL but is no longer linked in the
> nav. **Rail typography/alignment** (follow-up in the same session): main options
> are the larger/brighter tier (14px semibold, new `.rail-group-label`) and
> sub-items the smaller muted tier (12px); Dashboard + Contact Us sit flush with
> the group labels on one left edge (`.nav-item-flush`, mark dropped, active shown
> as a flush inset accent stripe). **Admin section unified** with the rest of the
> rail (same `.rail-section` + `.rail-group-label` as the content groups; the small
> uppercase eyebrow `.rail-section-label` and the legacy `.rail-studio`/`.rail-ci`/
> `.rail-admin` classes were removed as dead). **Signed-in account block moved** to
> sit directly above Sign Out (Sign Out top margin 66px→14px so they read as one
> bottom cluster). **Rail spacing tweaks:** extra space above Contact Us
> (`.rail-contact`, 30px) to set it off from the content groups, and a 28px top
> margin on the account block so the signed-in user name is clearly separated from
> the Admin section (and the rail body for non-admins). Browser-verified; **357
> tests**, `ruff` clean.


A working reference for picking up development. Read this first, then
`CLAUDE.md` (coding standards) and `deploy/DEPLOY.md` (infra).

> **Next session — start here (last worked 2026-10-07, session 12).**
> **Everything below is SHIPPED + DEPLOYED and verified live.** `main` at **4708c8c**;
> last Deploy green; droplet on the same commit; both services active. Tests **359
> passing**, `ruff` clean. No open/half-built work; tree clean.
>
> **Session 12 was a UI/UX pass over the left rail and the content screens.**
> Headlines (all shipped + deployed):
> 1. **Rail redesigned** into a collapsible, icon-led menu (`_rail.html` +
>    `app/static/js/rail.js` + rail CSS in `workspace.css`): an outline inline-SVG
>    icon per main option (via a `rail_icon()` macro); the five groups are native
>    `<details>` with a CSS-drawn **+/−** toggle (via a `rail_group()` macro),
>    **collapsed by default**, children joined by **rounded tree-connector lines**
>    (`--rail-line` token); Dashboard + Contact Us are leaf links (no toggle). The
>    group holding the current page auto-opens; `rail.js` (external, CSP-safe)
>    remembers manual open/close per tab via sessionStorage. Main options 13px,
>    sub-items 12px. Classes: `.rail-leaf` / `.rail-group-head` / `.rail-ico` /
>    `.rail-toggle` / `.rail-children` / `.nav-sub-item` (the earlier same-session
>    `.rail-group-label` / `.nav-item-flush` / `.rail-section*` / `.rail-studio` /
>    `.rail-ci` are **gone**). **Available Credits is hidden.** The signed-in account
>    block sits just above Sign Out.
> 2. **Final menu labels** (top to bottom): **Dashboard** · **Product Content
>    Scoring** (→ Score Product Detail Page(s) = `/app/pdp-scoring`; View Scoring
>    History = `/app/activity/scored`) · **Copy Content Studio** (→ Product Detail
>    Page Copy Content Creation = `/app/pdp-copy`; View Copy Content Creation History
>    = `/app/activity/copy`) · **Creative Content Studio** (→ **Product Detail Page
>    Image Set Creation** = placeholder `#`, not built; View Creative Content Creation
>    History = `/app/activity/images`) · **Insights** (the former Competitive
>    Intelligence section: One-Time Snapshot / Daily Monitoring / View All Competitive
>    Intelligence Activity) · **Contact Us** (with the "(questions, issues,
>    customizations etc.)" hint) · **Admin** (admins only). "Copy Content Studio"
>    wraps to two lines via an explicit `<br>` in the label.
> 3. **Breadcrumbs** now read **"<main group> · <sub-item>"** app-wide (e.g.
>    "Product Content Scoring · Score Product Detail Page(s)", "Insights · One-Time
>    Snapshot"); leaf pages (Dashboard, Contact Us) stay single; CI group pages use
>    "Insights · <group name>". `_ACTIVITY_BREADCRUMB` maps the history kinds.
> 4. **View Scoring History grouped by run** — `/app/activity/scored` shows one row
>    per scoring action (`batch_id`), titled **"Brands/Products Scored"**, listing up
>    to 3 items (Brand + Product columns, stacked; Score right) + **"And N more…"**;
>    the row reopens the whole run. History screen only. (`pages._scored_runs`,
>    `activity_scored_runs.html`, `_dash_tables.scored_runs_table`.)
> 5. **"View Copy Results"** (scoring page copy bar) now scopes to the **ticked rows**
>    (falls back to the whole batch), shows the **latest copy per product**, and
>    **lists selected items with no copy** as "Copy has not been created for this
>    item." (`pdp_scoring_view_copy` + `copy_jobs.copy_item_ids_for_items` +
>    `session[_COPY_MISSING_KEY]` rendered in `pdp_copy_results.html`).
> 6. **Smaller cleanups:** scoring intake heading → "Score Product Detail Page(s)";
>    **"Download To Excel" button removed** from the copy results page (CSV + PDF
>    remain; the `.xlsx` route still works by URL, just unlinked; `openpyxl` still a
>    dep); **"All activity" eyebrow removed** from the three content history screens.
>
> **Open housekeeping (nothing blocking):**
> - **DB backup on the droplet** — `app.db.bak-20261007-181537` (2.7M, from the
>   session-11 Re-export fix). Safe to `rm` once results look right.
> - Bot account `etdhogdk@formtests.info` already removed (confirmed; prod DB holds
>   only legit users).
>
> **Likely next-ups:**
> - **PDP Image Set Creation** — still a nav placeholder ("Product Detail Page Image
>   Set Creation", href `#`). The main unbuilt feature in the image/creative track,
>   and the user's stated focus ("image fixes, edits, and creation").
> - Carried-over from sessions 10/11: **cross-image-batch dedup** (a re-scored SKU's
>   image slots still pay per row); **per-item copy Retry** on the scoring page.
> - **Excel export** — its button is gone; decide whether to fully remove the
>   `/app/pdp-copy/results.xlsx` route + `openpyxl` dep, or keep it URL-accessible.
>   (User asked to format the CSV with column widths / AutoFit — not possible in CSV;
>   that formatting only works in `.xlsx`, so it was left as-is per their call.)
> - If signup spam continues past the honeypot: **email verification** or an
>   **allowlist** signup model.
>
> **Infra reminders:** optionally set `COPYGEN_PRICE_PER_ITEM` (copy-rewrite $
> estimate; blank = counts only); `IMAGE_UPSCALE_PRICE_PER_IMAGE` defaults to $0.04;
> image-fix is ON (Claid key live). **Deploy caution:** a push restarts the worker,
> orphaning any in-flight CI scrape — check for an active run before pushing (see
> §2/§9). *New this session:* a push twice briefly triggered **two concurrent deploys
> that raced**; git safely aborted the loser (no harm), but hardening `deploy.yml`
> (a lock, or `git reset --hard origin/main`) is a possible cleanup.
>
> ---
>
> _Session 11's "what shipped" summary now lives in the "## Session 2026-10-07
> (session 11)" detail section below; the chronological session-12 notes above this
> block have the fine-grained per-change detail._
>
> **Session 10 (still accurate, shipped + deployed).** **Batch image
> fixing is built and verified** (browser-tested on a seeded batch): the results
> table now has a **batch bar** to fix flagged images across the **whole batch** or
> just the **ticked items**, each gated by a **reusable cost-preflight modal** that
> shows the real count of *new* fixes and a dollar estimate before spending. Also
> shipped: **priority ordering** (white-bg fixes drain first), a **by-item batch ZIP
> + manifest.csv**, **Retry Failed** / **Cancel Queued**, per-row fix badges, and a
> JS-controlled auto-refresh so the modal can't be wiped mid-decision. The image-fix
> feature is **ON + verified live** (Claid key set on the droplet). Tests **338
> passing**, `ruff` + `pip-audit` clean.
>
> **SHIPPED + DEPLOYED (2026-10-07).** `main` at **7504be1**; Deploy workflow green;
> site 200; both services active. The per-fix price defaults to **$0.04** in code, so
> no droplet `.env` change was needed (set `IMAGE_UPSCALE_PRICE_PER_IMAGE` only to
> override).
>
> **Deploy hotfix landed (commit 7504be1) — read this.** The first deploy of session
> 10 (1110f72) **crashed the web service (502)**: the `image_jobs` claim-order index
> (`idx_image_jobs_claim`, on the new `priority` column) was defined in `db._SCHEMA`,
> which `ensure_schema` runs **before** `_migrate` adds the column. Fresh DBs were
> fine (CREATE TABLE includes `priority`) so tests/local passed, but the droplet's
> pre-existing `image_jobs` had no `priority` yet → `OperationalError: no such column:
> priority` on startup. Fixed by moving the index creation into `_migrate` (after the
> column is ensured) + a regression test (`test_db.test_migrate_adds_priority_to_
> preexisting_image_jobs`). **Lesson: never index a migrated-in column from `_SCHEMA`
> — it runs before `_migrate`.** Service was restored mid-incident with a manual
> additive `ALTER`/`CREATE INDEX` on the droplet, then the code hotfix deployed clean.
>
> **Possible next-ups (not started):** (1) **dedup across the batch** — a re-scored
> SKU in two rows pays twice today (cache is keyed per `scored_item_id`); dedup by
> item-id + source URL before enqueue (design decision #7 below; deliberately scoped
> OUT of session 10 to keep cost semantics simple). (2) per-item **Retry** on a
> failed single fix (batch Retry exists; per-item doesn't). (3) the older
> re-score / consistency items carried over from session 9 (below).
>
> **What session 9 shipped (all live on main + deployed):**
> 1. Image fixes are **async** on the background worker (new `image_jobs` queue,
>    mirrors `copy_jobs`). Click → enqueue → "Enhancing… ⏳" → the **fixed image shows
>    inline** when done (+ Download); the 5s meta-refresh carries it, no web-worker
>    tie-up. The original CDN image stays a link ("before").
> 2. **"Fix All Images For This Item" → one ZIP** (per item), JS-confirmed (metered),
>    cache-skip on already-fixed slots.
> 3. Main image shows **both its issues (resolution + white bg) on one line** with the
>    single combined fix; the standalone line is kept only for the white-bg-only case.
> 4. **Detail row stays open across reloads** (sessionStorage, keyed on a new per-row
>    `data-id`) — fixes the collapse under the auto-refresh + the fix-action redirect.
> 5. Old sync GET download routes replaced by **POST-enqueue** + inline/download serve
>    + ZIP routes.
>
> **Open items / decisions (nothing half-built; tree clean):**
> - **Batch image fixing** — the next-up design work; see the section below.
> - **Claid feature is ON + verified.** Key set in droplet `.env`; both `ecomm-copilot`
>   and `ecomm-copilot-worker` carry it (restart **both** to pick up any future key
>   change — session 9 moved the work to the worker). One real metered enhance was
>   confirmed working end-to-end on 2026-10-01. Claid is **metered per image**.
> - **Re-score older items:** items scored before ~02:04 CT 2026-10-02 lack
>   `white_bg_url` / `record_json`, so they won't show the combined main-image fix or
>   copy-reuse. Re-score (Score More, same URL) to populate them. Possible follow-up:
>   an in-place "Re-score" action so users don't re-paste URLs.
> - **Minor consistency:** CI group-config section *headings* still read "Run
>   snapshot" (lowercase — they're headings, not buttons); the CI snapshot/monitoring
>   screens still use the **old flashing subtitle** (only the two Content Studio
>   result screens were de-flashed). Both deferred pending user sign-off.
>
> **Still live from session 8** (unchanged): worker **concurrency** (WAL,
> `SCORING_CONCURRENCY=3` on the 8 GB droplet), the **results-table redesign**, copy
> **reuse + Excel/CSV exports**, and the **PDP → Product Detail Page** renaming. Full
> detail in the session-8 section below.
>
> **Deploy caution unchanged:** `deploy.yml` restarts the worker on every push,
> which orphans any in-flight CI scrape (marked `error`). Check for an active run
> before pushing while scrapes may be happening — see §2/§9. A docs-only push still
> deploys + restarts.

---

## Session 2026-10-07 (session 11)

**Batch copy rewrites, as a sibling to batch image fixes — and the cost modal made
truly reusable.** Prompted by the user noticing the copy and image flows felt
disconnected. **Browser-verified** on a seeded batch; **354 tests** (`ruff` +
`pip-audit` clean). **Local only — not yet committed/pushed.** No DB migration.

### What shipped
- **Unified "Bulk actions" section** (`pdp_results.html`): one card holding two
  sibling bars — **Image fixes** (unchanged from session 10) and **Copy rewrites**
  (new). Both act on the **same** row selection (the existing `item_ids` checkboxes)
  or the whole batch. The old header **"Create New Copy Content"** button is removed
  — copy entry now lives entirely in the bar.
- **Copy rewrites bar**: **Rewrite Copy For All Items** / **Rewrite Copy For Selected**
  (JS-driven, open the cost modal) + **View Copy Results** (cross-link) + a progress
  line (`N of M have new copy · K generating · J failed`). A `<noscript>` fallback
  submit keeps a no-JS path.
- **Cost modal generalized** (the reusable primitive the user asked for): the
  estimate endpoints now return **server-formatted display strings** — `summary`,
  `skipped`, `cost`, `note` — plus raw counts, and the modal just renders them. One
  modal serves image fixes **and** copy rewrites; a `data-confirm-label` sets the
  button text ("Confirm & Fix" / "Confirm & Rewrite"). `_cost_line()` + `_plural()`
  are the shared formatters. The image estimate was updated to the same shape (raw
  fields kept, so its tests are unchanged).
- **Dedup / cost-skip for copy** (`copy_jobs.copy_states_for_items`): a scored item
  is matched to its existing copy by **item id, else URL** (copy has no FK to
  scored_items). A batch rewrite **skips** items that already have a **done or
  in-flight** copy (never re-spends); an item whose only prior copy **failed** is
  eligible (a retry). Mirrors the image cache-skip. `_copy_batch_plan` is the single
  source of truth the estimate and the enqueue share; `reused` (carries
  `record_json` → generation skips the re-fetch) vs `refetch` is surfaced in the
  estimate.
- **Per-row copy badge** (`_annotate_copy` → `it['copy_state']`; **NB** the key is
  `copy_state`, not `copy` — `it.copy` in Jinja resolves to the dict's `.copy`
  method, a bug caught in testing): `✓ copy 64→88` (done, current→projected),
  `⏳ copy generating` (in-flight), `copy failed`. Hidden when the item has no copy.
- **View-copy cross-link** (`pdp_scoring_view_copy` + `copy_jobs.copy_item_ids_for_items`):
  points the copy session batch at all copy for the scored batch's products, then
  opens the copy results page.
- **Cost config** (`copygen.price_per_item`): `COPYGEN_PRICE_PER_ITEM`, USD per
  rewrite, **no default** (a rewrite's cost is token-variable + two-phase) — blank →
  counts only; set → `≈ $N` in the modal. In `.env.example` + DEPLOY.md.
- **Auto-refresh** now also stays alive while a copy rewrite is **generating**
  (`copy_pending`), reusing the pausable JS refresh from session 10.

### Deliberately kept different (not over-unified)
The **copy results stay on their dedicated comparison page** (side-by-side current
vs new text + score delta + Excel/CSV/PDF) — an image result is a thumbnail that
fits inline; a copy result is paragraphs that don't. So the *controls* unified,
the *results view* stayed specialized. And copy is **not provider-gated** (always
shown; generation needs `ANTHROPIC_API_KEY`, which the worker enforces), unlike the
image bar which gates on `IMAGE_UPSCALE_API_KEY`.

### Verified end to end (seeded batch)
Copy bar progress + per-row badges render; the copy modal showed "1 item will be
rewritten (1 re-fetch the page first)" + "2 already have copy — skipped" + counts-only
(no price set) + "Confirm & Rewrite"; confirming enqueued **only** the eligible item
and landed on the copy results page (the done + in-flight items were skipped). The
image modal still renders correctly through the shared path ("≈ $0.16 (4 × $0.04)").
No console errors.

### Tests (+16 → 354)
`test_copygen.py` (price contract), `test_copy_jobs.py` (copy_states matching by
id/URL + dedup buckets + IDOR; copy_item_ids), `test_pages.py` (copy bar visibility,
estimate counts/reused-refetch/skip/price/selected, enqueue all/selected/skip/
nothing-to-do, per-row badge, view-copy).

### Still open (next-ups)
Unchanged from session 10: cross-**image**-batch dedup (a re-scored SKU's image
slots still pay per row). New minor: per-item **Retry** on a single failed copy
(batch has none on the scoring page; the copy results page has its own re-run).

---

## Session 2026-10-07 (session 10)

**Batch image fixing (the full roadmap) + a reusable cost-preflight modal.** Built
on session 9's per-item async fixes. **Browser-verified** on a seeded batch; **337
tests** (`ruff` + `pip-audit` clean). **Local only — not yet committed/pushed.**

### What shipped
- **Batch action bar** (`pdp_results.html`, shown only when the feature's configured
  and the batch has flagged images): **"Fix All Flagged In Batch"** (whole batch) and
  **"Fix Images For Selected"** (reuses the table's existing `item_ids` checkboxes;
  enabled by JS only when ≥1 row is ticked), plus **Download Fixed Images (ZIP)**,
  **Retry Failed (N)**, **Cancel Queued (N)**, and a progress line (`done / total ·
  running · failed`). A compact per-row fix badge in the Status cell mirrors it.
- **Reusable cost-preflight modal** (`cost-modal` in the template + `pdp_results.js`
  + `.cost-modal*` CSS). A `[data-cost-action]` trigger carries `data-scope` /
  `data-estimate-url` / `data-action-url`; JS POSTs the scope to the estimate route,
  renders *"X white-bg fixes + Y upscales across Z items; N already fixed — skipped"*
  + *"≈ $NN (total × $price per fix)"*, and on confirm builds+submits the real POST.
  Kept action-agnostic so other metered features can reuse it. **Verified: a scope
  with 4 new fixes showed "≈ $0.16 (4 × $0.04)" and enqueued exactly those 4.**
- **Routes** (`pages.py`): `POST .../enhance-batch` (enqueue), `POST
  .../enhance-batch/estimate` (JSON counts+cost, no enqueue), `POST
  .../enhance-batch/retry-failed`, `POST .../enhance-batch/cancel`, `GET
  .../enhance-batch/download.zip`. `_enhance_batch_rows` resolves scope (`all=1` →
  session batch; else owned `item_ids`, IDOR-guarded). `_batch_enhance_plan` is the
  single source of truth the estimate **and** the enqueue both use (so they never
  diverge): it skips already-cached **and** already-in-flight slots, counting only
  *new* metered calls. SSRF guard unchanged (URLs come from our own scrape).
- **Priority ordering** (`image_jobs` + `db.py`): new additive `priority` column;
  `claim_next_image_job` orders `priority DESC, id`. Batch enqueue tags white-bg
  fixes priority 10, upscales 0 — an interrupted run delivers the hard Walmart
  main-image gate first. `cancel_queued_for_items` (deletes queued rows, leaves
  in-flight) and `requeue_failed_for_items` (error → queued) back the two buttons.
- **By-item batch ZIP + manifest** (`pages.pdp_scoring_enhance_batch_zip`): one folder
  per SKU (`item-<n>/`, suffixed by sid on collision), files named by position, plus
  a top-level `manifest.csv` (Item ID / Product Name / Original Image URL / Fixed
  File) so the user knows what to re-upload where.
- **Cost config** (`image_enhance.price_per_image`): reads
  `IMAGE_UPSCALE_PRICE_PER_IMAGE` — unset → default **$0.04** (Claid's per-action
  price), explicit empty → counts only, invalid/negative → default (logged). Estimate
  only; never meters/bills/blocks. In `.env.example` + DEPLOY.md.
- **Auto-refresh made pausable** (`pdp_results.js` + `head_extra`): the 5s results
  reload is now JS-driven (from a `<meta name="pdp-refresh-seconds">` marker) with a
  `<noscript>` meta-refresh fallback, so the cost modal pauses it and can't be wiped
  mid-decision. (This was a real bug caught in browser verification.)

### Tests (22 added → 337)
`test_image_enhance.py`: price contract (default/override/opt-out/bad-value).
`test_image_jobs.py`: priority claim order, cancel-queued (queued-only, IDOR),
retry-failed (errors-only). `test_pages.py`: batch bar visibility, estimate counts
(whole-batch / selected / cache-skip / in-flight-skip / $ math), enqueue (all +
selected + priority + 503 + nothing-selected + foreign-id IDOR), retry, cancel, and
the by-item ZIP + manifest (+ 404-when-empty).

### Deliberately scoped OUT (noted for next session)
Cross-batch **dedup** (design decision #7 below): a re-scored SKU in multiple rows
still pays per row, because the enhanced-image cache is keyed per `scored_item_id`.
Doing it right means paying once and fanning the result to every matching slot —
left out to keep session 10's cost semantics simple and reviewable.

### Shipped
Commits `1110f72` (feature) + `7504be1` (migration-order hotfix — see the start-here
block). Deployed to the droplet; site verified 200; both services active after a
clean startup. No droplet `.env` change was required (price defaults to $0.04).

---

## Session 2026-10-01 (session 9)

**Async image fixes + ZIP bundle (Phases 1 & 2), plus two UX refinements.** All
**shipped + deployed** (`main` at `78131ec`) and the feature is **ON + verified live**.
Tests **315** (`ruff` + `pip-audit` clean). Plan file:
`~/.claude/plans/mossy-strolling-boole.md`. Commits: `6a762ae` (Phases 1 & 2),
`78131ec` (UX refinements).

### Why
Session 8's image fixes ran **synchronously in the web request** — a click tied up a
gunicorn worker for up to ~1 min calling Claid, with no feedback and the result only
reachable by opening the downloaded file. On the shared droplet that risks starving
the web pool. This moves the work to the background worker and reworks the UX.

### What shipped
- **New `image_jobs` queue** (`app/image_jobs.py`, table in `app/db.py`). Single-phase
  lifecycle `queued → processing → done|error`, one row per `(scored_item_id, slot)`
  (`slot` = `img{N}` | `whitebg`), `UNIQUE(scored_item_id, slot)` → idempotent enqueue.
  Mirrors `copy_jobs` exactly (claim/mark/reclaim). The disk cache
  (`ci_images.enhanced_image_path`, keyed `(sid, slot, ext)`) stays the artifact store;
  the DB row only tracks status.
- **Worker** (`worker.py`): `process_image_one` (calls `image_enhance.enhance` →
  `ci_images.save_enhanced_image` → mark done; fail-loud, no secrets), `drain_image_jobs`
  (thread pool bounded by `SCORING_CONCURRENCY`, no browser/Walmart pause — it's a plain
  Claid HTTP call), `reclaim_orphaned_image_jobs` on startup, and a drain branch in
  `main()` **after copy, before CI** (lightest work).
- **Routes** (`app/routes/pages.py`): the two synchronous GET routes are **replaced** by
  `POST /app/pdp-scoring/enhance/<sid>/<index>`, `POST .../whitebg/<sid>`,
  `POST .../enhance-all/<sid>` (Phase 2 fix-all), `GET .../enhanced/<sid>/<slot>` (inline),
  `GET .../enhanced/<sid>/<slot>/download`, and `GET .../enhance-all/<sid>/download.zip`
  (stdlib zip of finished slots, named by position). `_enhance_targets` is the single
  source of truth for which fixes an item offers (image-1 upscale is suppressed when the
  combined whitebg fix applies). `_annotate_enhance` attaches per-slot state
  (done/queued/processing/error/none) + an `enhance_summary` for the fix-all/ZIP bar, and
  returns `enhance_pending` (OR'd into the existing 5s `<meta refresh>` so results appear
  live). SSRF guard unchanged — the provider only ever gets URLs from our own scrape.
- **UI** (`pdp_results.html` macro `enhance_control` + `pdp_results.js` + `.pdp-enhance-*`
  CSS in `workspace.css`): per-image button → "Enhancing…" spinner → inline image +
  Download → Retry; per-item "Fix All Images For This Item" (JS `confirm`, metered) +
  "Download All As ZIP" + "N of M fixed". Before/after = **after inline** (same-origin,
  CSP-ok), **before as a CDN link** (CSP `img-src 'self'` blocks embedding the original).
- **Tests:** new `tests/test_image_jobs.py` (queue), image-fix cases added to
  `tests/test_worker.py`, and the enhance route tests in `tests/test_pages.py` rewritten
  from sync-download to enqueue/serve/zip/fix-all + IDOR.
- **DEPLOY.md:** the enable-note now says restart **both** web + worker (worker loads the
  same `.env`, so no infra change — just needs a restart to see a newly set key).

### Follow-up UX refinements (same session, commit `78131ec`, shipped)
Two tweaks after the user tried the feature live:
- **Detail row stays open across reloads.** Previously the expanded row snapped shut on
  every 5s auto-refresh and on the POST→redirect after a fix. Now open rows are saved in
  `sessionStorage` (keyed on a new per-row `data-id`) and restored on load
  (`restoreOpen`/`persistOpen` in `pdp_results.js`). Clicks on the enhance/retry/download
  **buttons** no longer toggle the row. Browser-verified: expand → reload → still open.
- **Main image: both issues on one line.** When the main image needs both a resolution
  upscale and a white background, its flagged-image line now reads both issues and offers
  the single combined fix inline (`_annotate_enhance` + the `pdp_results.html` list). The
  separate paragraph is kept (and labelled "Main image —") only for the white-bg-only case
  (resolution fine, so it isn't in the flagged list). New test
  `test_whitebg_only_uses_standalone_line` + assertions on the consolidated line.

### Verification done
315 tests, `ruff`, `pip-audit` all green; app boot + route-registration + schema smoke
check passed. **Browser-verified** the two UX refinements on a seeded scratch DB (expand
persists across reload; combined main-image line renders). **Real Claid call verified live**
on 2026-10-01 — a genuine round-trip returned a 2000px JPEG (the previously-open
end-to-end risk is now closed).

### Next steps if resumed
- **Batch image fixing** — the main next-up; see "## Batch image fixes — design ideas" below.
- Minor nicety still open: nothing — expanded-row persistence (the plan's optional nicety)
  was done in `78131ec`.

---

## Batch image fixes — design ideas (next up)

_Design discussion captured 2026-10-01 for the user to think through; **nothing decided
or built**. This is the deferred "Phase 3," reframed. Read before building._

**The problem to manage:** fix the flagged images across a **whole scored batch** (up to
100 items, each with several flagged images), not one item at a time. The plumbing is
mostly in place — the real design challenge is **informed, controllable spend**, because
**every fix is a metered Claid call**, so one batch button could fire hundreds of paid
calls. Everything below serves that.

**What we already have to build on** (makes a batch version largely additive):
- `image_jobs` queue is **idempotent and cache-skips** any slot already fixed, so batch
  runs are naturally **resumable** (re-run only fills the gaps).
- The worker drains image jobs **concurrently** and **after** scoring/copy, so a big image
  batch yields to new scoring waves.
- Per-item **"Fix All" + ZIP** and the results **table with row checkboxes** (currently used
  for copy rewrite) already exist — reuse both.

**Key design decisions:**
1. **Scope — don't make "all" the only option.** Reuse the table's row checkboxes: a
   top-of-table bar with **"Fix images for selected"** and **"Fix all flagged in batch."**
   Add quick filters to target spend: *main-image white-bg only* (a hard Walmart gate —
   highest ROI), *sub-2000px upscales only*, or *items below score X*.
2. **Cost preflight before anything runs.** A confirm stating the real count:
   *"142 white-bg fixes + 238 upscales across 72 items; already-fixed skipped."* If we get
   Claid's per-image price, show *≈ $NN*. Add a cap/guardrail for very large runs.
3. **Prioritize high-impact fixes first** — queue main-image white-bg ahead of gallery
   upscales so a partial/interrupted run delivers the compliance wins first (add a priority
   ordering to `image_jobs`, currently FIFO by id).
4. **Batch progress + per-row badges** — a batch progress bar (reuse `_eta_label`) and a
   per-row badge "N fixes · M done · K failed," clickable to expand. All status already in
   the queue; this is aggregation queries.
5. **Failure handling + cancel** — a **"Retry failed"** batch action; the deliverable
   includes whatever succeeded; a **"Stop"** that cancels still-*queued* jobs (in-flight
   can't be refunded). Cache-skip already makes re-running safe/resumable.
6. **Delivery (differs most from per-item)** — one **batch ZIP organized by item** (a folder
   per SKU, files named by gallery position) **plus a manifest CSV** (item → original image →
   fixed filename) so the user knows what to re-upload where. The manifest is half the value
   at batch scale.
7. **Dedup across the batch** — a re-scored product can appear in multiple rows; the cache
   is keyed per `scored_item_id`, so today a duplicate pays twice. Dedup by item-id + image
   URL before enqueue.

**Recommended phased cut (if greenlit):**
1. **Batch bar "Fix flagged for selected"** (reuse checkboxes) + **cost-preflight confirm**
   + cache-skip + priority ordering (folds in cheaply). → the capability, safely.
2. **Per-row badges + batch progress bar.** → makes a long run legible.
3. **Batch ZIP (by-item folders) + manifest CSV.** → makes the output usable.
4. **Retry-failed + cancel-queued.** → makes it robust.

**Open questions for the user (decide next session):**
- **Scope default:** selected-items (safer, deliberate) vs. a true whole-batch "fix
  everything"? (Lean: selected-first.)
- **Cost:** is Claid's per-image price known? If so we can show a $ estimate; if not,
  counts only.
- **Delivery end-goal:** "ZIP + manifest to re-upload manually," or eventually **push fixed
  images directly to Walmart via their API** (a much larger, separate effort)?

---

## Session 2026-10-02 (session 8)

All shipped to `main` + deployed. Commits are listed per area. Tests: **291**.

### Results page — Product Detail Page Content Scores (`pdp_results.html`)
- Rebuilt from one-tall-card-per-item into a **dense, sortable table** that scales
  to hundreds of items. One row per item: select checkbox · thumbnail · **Brand** ·
  Product · **big Overall + bar** · per-dimension **mini-bars** · Status · expand
  caret. Click a row to expand its recommendations.
- Progressive enhancement in `app/static/js/pdp_results.js`: column-sort, text
  filter, row expand/collapse, **bulk select-all** (header checkbox, indeterminate
  state) and **Expand/Collapse all**. CSS lives in the `.pdp-*` section of
  `workspace.css`. Works with JS off (panels render open; filter inert).
- **Summary strip** (avg score + strong/moderate/needs-work bands) + a **progress
  bar with ETA** ("N of M scored · about X left") while pending — the subtitle no
  longer flashes (that cue moved to the bar). Route helpers: `_score_summary`,
  `_eta_label` (~12s/item), `_row_view` now returns `image_url`, `brand`, `record`.
- **Columns:** removed **Attributes** (still contributes to the overall score —
  just not shown), added **Brand** (left of Product; from `scored_items.brand`).

### Naming / labels
- All **user-facing "PDP" → "Product Detail Page"** (routes `/app/pdp-scoring`,
  Python identifiers, CSS classes, logs, the LLM prompt — all left unchanged).
- **All button labels Title-Cased** app-wide (buttons only; help text, section
  headings, page `<title>`s, inline nav links left as written).
- Copy results heading → "Product Detail Page Copy Content Creation"; "New batch" →
  "Create More"; "Score more" → "Score More".

### Concurrency (worker + DB)
- Scoring and copy now process **up to `SCORING_CONCURRENCY` items at once** via a
  **thread pool inside the single worker process** (`worker.drain_scoring()` /
  `worker.drain_copy()`). Default **3**, hard-capped 10, env-tunable. One process,
  so the startup orphan-reclaim stays correct (no lease/migration).
- `db.tune_connection()` applies **WAL + a 5s busy-timeout** to every connection so
  the pool's concurrent writes don't collide with web reads. `jobs.has_queued_items`
  / `copy_jobs.has_claimable_items` gate the pools. Scoring and copy never drain at
  the same time (shared memory budget). **Live at concurrency=3** on the 8 GB droplet.
- Throughput ≈ **3–5 items/min** (~15–20s/item). The ETA assumes ~12s/item; it reads
  a touch pessimistic at the very start of a batch.

### Copy flow — reuse scored content, progress, exports
- **Cross-link reuse:** "Create New Copy Content" from the scoring screen now reuses
  the content captured at scoring time instead of re-fetching the PDP. Scoring
  persists the full `PdpRecord` in new **`scored_items.record_json`** (additive
  migration), and `pages.pdp_scoring_create_copy` builds copy rows **pre-populated**
  (status `gen_queued`) via `copy_jobs.create_prefetched_copy_items` → straight to
  generation. Items without a record (older scores) fall back to the fetch path. The
  copy results page shows "Current copy captured <time> — reused from scoring".
- Copy results also got the **progress bar + ETA + de-flashed subtitle**
  (`_copy_progress`, reuses `_eta_label`).
- **Exports** (`app/copy_export.py`): "Download To Excel" (`.xlsx`, openpyxl) and
  "Download CSV" (stdlib) of the generated copy — columns Item ID / Product URL /
  Product Name / Site Description / Key Feature 1..N, one row per completed item.
  Routes `/app/pdp-copy/results.xlsx` and `.csv`.

### Imagery scoring — check all images
- Resolution now grades **every** gallery image (not the single largest edge):
  `fetch._measure_image_dims` → `PdpRecord.image_dims` (`[{url, px}]`, up to 12).
  Each image is scored on its own tier; every sub-2000px image is recorded on
  `DimensionScore.image_issues` (`{index, url, px, severity}`). Falls back to the
  old single-max tier when per-image data is absent (older results).
- White-background failure now also sets `DimensionScore.white_bg_url` (the main
  image URL) so the UI can act on it.

### AI image fixes (`app/image_enhance.py`) — config-gated, Claid.ai
- **Inert until `IMAGE_UPSCALE_API_KEY` is set** (mirrors the residential-proxy
  plumbing). Provider = **Claid.ai** (`POST /v1/image/edit`, Bearer auth). Claid
  fetches the source URL itself; we pass the flagged image's URL **from our own
  stored result** (SSRF-safe) and download the result.
- Operations: `upscale` (restorations.upscale `smart_enhance` + resize 2000) and
  `white_bg` (background→#FFFFFF **+** upscale + resize — one call fixes a low-res
  off-white main image completely, since you can't chain two downloads).
- UI (results detail, only when configured): **"Enhance to 2000px"** per sub-2000px
  gallery image; the **main image** (gallery index 1) shows ONE **"Fix & enhance
  main image"** when it also needs white-bg (its standalone enhance link is
  suppressed to avoid two half-fixes).
- Routes: `GET /app/pdp-scoring/enhance/<sid>/<index>`, `GET /app/pdp-scoring/whitebg/<sid>`
  (user-scoped/IDOR-guarded, cached under `media/enhanced/` via
  `ci_images.enhanced_image_path/has/save`, slot-keyed `img{N}` / `whitebg`).
  **First call is synchronous** (ties up a web worker up to ~1 min), cached after.
  **Metered per image.** Config: `IMAGE_UPSCALE_*` (see `.env.example` + DEPLOY.md).

### Infra / dependencies
- **Droplet resized to 8 GB** (user). `SCORING_CONCURRENCY=3` default, live.
- New deps: **`openpyxl==3.1.5`** (Excel export). **`urllib3==2.8.0`** pinned up to
  clear PYSEC-2026-4175/76/77 (published 2026-10; it comes transitively via
  `requests` and was about to fail the CI `pip-audit` for any commit).
- New column: `scored_items.record_json` (additive migration). New optional env:
  `IMAGE_UPSCALE_PROVIDER/API_KEY/MODE/TARGET_PX/OUTPUT_FORMAT`.

### Image fixes — next steps (ON HOLD, user deciding)
Proposed phased plan for a better fix-management UX (see the end-of-session
discussion):
1. **Async** — move enhancement to the background worker (like scoring/copy) with
   per-image status + a progress bar, and show the **fixed image inline** (it's
   cached same-origin, so CSP allows displaying it — unlike the original CDN image).
2. **"Fix all images for this item" → one ZIP** (user's idea) — fixes every flagged
   image + the main image and bundles them, named by position, to re-upload.
3. Batch-wide "fix all" + per-row "N fixes available" badges.
Guardrail: each fix is a metered Claid call, so add a confirm before a bulk fix.

---

## Earlier sessions (historical)

> **Session 7 (2026-09-30) — DISCOtech rebrand.** Session 7 did a **visual-only rebrand**
> to "DISCOtech" — new logo, color palette, and copy. **Read §12 "Session
> 2026-09-30 — DISCOtech rebrand" first**; it's the freshest and most detailed.
>
> **Session 7 is committed locally, not yet pushed.** Pushing to `main`
> auto-deploys (see §2/§9 "Deploy caution") — decide when ready, check for an
> active CI run first if deploying. Until pushed, none of this has touched CI
> or the droplet. Tests: **252** passing.
>
> Everything from Session 6 (2026-08-26) below is still accurate and **is** live
> on main/deployed — that work hasn't changed. Headlines from session 6:
> 1. **Brand-level Share of Digital Shelf** — a new section at the END of both the
>    snapshot and monitoring reports showing a brand's WHOLE page-1 presence (all
>    SKUs, tracked + untracked) ÷ the shelf, complementing the existing tracked-only
>    share. Page + PDF (its own page). No new scraping — reads `ci_search_results`.
> 2. **Brand Advertising Presence** — headline (Sponsored Brand / "Brand Amplifier")
>    and sponsored-video ad **detection + creative-image capture + per-brand counts**
>    on the search page. New `ci_ad_units` table, images under `MEDIA_DIR/ci_ads/`,
>    section at the end of snapshot + monitoring (page + PDF). **Requires a
>    residential proxy** (see below) — Walmart serves these ads only to residential
>    IPs, so the datacenter droplet got zero fill without it.
> 3. Small UI: Contact Us rail sub-label; PDP scoring/copy flashing message now sets
>    a time expectation ("up to 1 minute per item"); snapshot in-progress copy is now
>    "Extracting data and creating the report… / This can take up to 5 minutes."
>
> Tests: **252** passing (`ruff` + `pip-audit` clean).
>
> **NEW infra — residential proxy (metered).** A live **Oxylabs** residential proxy
> is configured in the droplet `.env` (`WALMART_PROXY_*`, see §2) and the CI scraper
> routes **every** search scrape through it (config-gated — inert if unset). This is
> what makes Walmart serve the headline/video ads. **It costs per-GB and now runs on
> every scrape, incl. the 3×/day monitoring sweeps.** A "Press & Hold" bot-challenge
> fires intermittently during ad capture; the scraper detects it (iframe-aware) and
> skips the creative screenshot (count kept, no marred image) — see §9.
>
> **Deploy caution (worker restarts):** `deploy.yml` restarts the worker, which
> **orphans any in-flight CI run** (the reclaim logic marks it `error`). Before
> pushing while runs may be happening, check for an active run first:
> `ssh droplet-deploy 'cd /home/deploy/apps/ecomm-copilot && venv/bin/python -c "import sqlite3,os;c=sqlite3.connect(os.environ.get(\"DATABASE_URL\") or \"app.db\");print([r[0] for r in c.execute(\"SELECT id FROM ci_runs WHERE status IN (\x27queued\x27,\x27running\x27)\")])"'`
>
> **No open operational items.** Open enhancement (optional): raise the ad-creative
> image hit-rate (retry a challenged keyword's capture with a fresh session/IP, or
> tune Oxylabs rotation). Video-ad brand attribution is best-effort + not yet seen
> live. See §7 session 6.

---

## 1. Snapshot

- **Live:** https://ecomm-copilot.com (HTTPS, auto-renewing cert).
- **Repo:** `github.com/ricksauls/ecomm-copilot` · **local working copy:**
  `~/Desktop/ClaudeStuff/ecomm-copilot-clean`.
- **Stack:** Python / Flask, SQLite, server-rendered Jinja templates, deployed
  by GitHub Actions to a DigitalOcean droplet.
- **Tests:** 252 passing (`ruff` clean, `pip-audit` clean).
- **Worker:** installed and running — scoring is self-serve end-to-end (intake →
  queue → background fetch+score → results). One worker only (see §6, parallelism).
  On startup it now **reclaims orphaned in-flight work in all three queues**
  (scoring, copy, CI) so a mid-fetch restart never strands a row — see §7 session 5.

**What works today:**
- Marketing **landing** page (dark), self-service **auth** (email/password +
  Google SSO), login-guarded **workspace**.
- **Dashboard** (rebuilt session 5): a 6-card KPI row over **five "this month"
  activity tables** — PDP Scored / Copy / Image Sets, then CI Snapshot / Monitoring.
  Each table is **collapsible** (native `<details>`, open by default), **column-
  sortable**, **capped at 10 rows** (rest scroll under a sticky header), shows a
  product **thumbnail (hover to enlarge)**, and its **rows are clickable → open
  that run's results**. Each has a **View all** link to its all-time screen. Two
  dedicated all-time screens also exist: **View All Content Activity**
  (`/app/content-activity`, the 3 PDP tables) and **View All Competitive
  Intelligence Activity** (`/app/competitive-intel/activity`, the 2 CI tables). See
  §7 session 5.
- **Contact Us messaging** (in-app, two-way) — users open threads (subject +
  category: question/issue/customization/other) and see replies as a
  conversation; admins get a **Messages** inbox (unread first) and reply as the
  team, with close/reopen. Unread counts show in the topbar bell + rail badges
  for both sides (shared admin inbox). See §5, §3 (`app/messages.py`).
- **PDP Content Scoring** end-to-end: intake (multi-URL or CSV, up to 100), queue,
  background fetch+score, results page (flashes while scoring, shows product
  title), and a **PDF export** of a batch.
- **PDP Copy Content Creation** end-to-end: intake (same URL/CSV, up to 100) →
  "Get Current Copy Content" (worker fetches current Title/Description/Key
  Features) → "Create new copy content" (AI rewrite via Claude) → results screen
  showing current vs new copy **side by side** with a current→projected score
  delta, plus a **PDF export** (Download PDF, `/app/pdp-copy/results.pdf`). Also
  reachable by ticking items on the scoring results and clicking "Create new copy
  content" (that path fetches **and** generates in one pass). **Live + verified**
  on the droplet (Tabasco Chipotle: current 82 → projected 96).
- **Competitive Intelligence** end-to-end, organized into **four rail menus**
  (order: One-Time Snapshot → View Snapshot, Daily Monitoring → View Monitoring;
  groups are tagged by `mode`, each setup menu manages only its own):
  1. **One-Time Snapshot** — configure a group (Brands mine/competitor →
     Products → Keywords), **Run**, see **current-state results only (no
     trends)**, download a **snapshot PDF**. The results page (rebuilt 2026-08-23)
     stacks five sections in this order: **What this group tracks** (config
     summary — now with a **main-image thumbnail grid** for the tracked products,
     mine-first; see §3 image cache), **Overall Search Ranking** (avg page-1
     ranking per brand, over the terms it appears on, **+ a page-1 placement-map
     grid**), **Search Ranking** (keyword → brand → avg ranking, ordered keyword
     then avg asc), **Overall Share of Digital Shelf** (table + a CSS/HTML
     **stacked bar chart** of each brand's organic/sponsored *share %* — not raw
     counts), and **Share of Digital Shelf** (per-keyword table, ordered keyword
     then total-share desc). The **snapshot PDF mirrors the page** (all sections
     incl. the summary with thumbnails, the SoS **stacked-bar chart**, and the
     **placement-map grid** — all drawn with reportlab shapes/images). While a run
     is queued/running the subtitle **flashes** and `ci_config.js` reloads on
     completion.
     - **Placement map** (2026-08-24): a 4-col page-1 result grid, blank except
       where each brand's *overall* average rank lands — my brand in signal red,
       competitors in ink, ties split one tile into a chip per brand, exact
       average on the tile. Grid depth = the run's deepest page-1 slot. Pure model
       in `ci_analysis.build_rank_placement_map` (shared by page + PDF).
     - **Schedule for monitoring** (2026-08-24): a button on each snapshot card
       *clones* the set into a new `mode='monitoring'` group (leaving the snapshot
       intact), enables the sweep, and queues a baseline —
       `ci_config.clone_group_as_monitoring` + `pages.ci_schedule_from_snapshot`.
  2. **View Snapshot** — pick a snapshot group from a **dropdown** and see its
     current-state results (the same five sections as the snapshot results page,
     no trends). Route `pages.ci_view_snapshot`, template `ci_view_snapshot.html`;
     the five sections come from the shared partial `_ci_results_sections.html`
     with `show_trend=False`.
  3. **Daily Monitoring** (setup; was "Monitoring Setup") — configure, **Schedule &
     Run** (turns on the 3×/day sweep at 7 AM / 3 PM / 11 PM CST **and** runs an
     immediate baseline), shows the **next scheduled run time**.
  4. **View Monitoring** — pick a monitoring group from a **dropdown**; results are
     **aggregated over the last completed calendar period** (Week Mon–Sun / Month /
     Quarter / Year), each of the five sections mirroring the snapshot layout **plus
     a "vs prior" delta column and a per-period trend sparkline** (one point per
     completed period; hover shows "period · value"). Period buttons **disable until
     their most recent completed period has data**. Download a **monitoring PDF**
     that mirrors the page. Same shared partial with `show_trend=True`. See the §7
     session note for the full model.
  The worker scrapes page-1 Walmart search per keyword, records each card's
  position + organic/sponsored type, attributes each card to a brand, and rolls up
  per-brand share-of-search. The config screen carries a help panel. Monitoring
  systemd timers are **installed and active** on the droplet (§2).
  - **Brand attribution (important, learned the hard way):** Walmart search cards
    expose an **opaque `data-item-id`** (e.g. `3K2RMCS1KI5D`), *not* the numeric
    item number. So matching parses the **numeric id from the card's `/ip/<slug>/
    <number>` URL** and matches that to tracked products (and stores it as the row
    `item_id`, so the ranking join lines up). **Sponsored** slots get a *different*
    id **and** a tracking URL with no `/ip/<number>`, so they can only be matched
    by a **brand-name fallback** (the brand name found in the card title). See
    `app/ci_scraper.py:build_result_rows` — order is numeric-id → raw-id → URL →
    brand-name. This also counts a brand's untracked SKUs toward its share.
  - **Search Ranking is brand-level and includes competitors** (mine + competitor)
    so users compare standings. Snapshot/View Snapshot show the run's average
    ranking; View Monitoring shows the **average over the completed period + a
    "vs prior" delta + a per-period trend sparkline** (see §7 session note).
  - **Share % denominator = all page-1 placements** (branded + "Other"); the
    placement count is shown on-screen. **PDF export** works for both snapshot and
    monitoring (`.../results.pdf`, `.../view/<id>/results.pdf`).
  - **Verified live** (Tabasco Original Hot Sauce group, run 3, 284 page-1 cards):
    sponsored attribution now works — 24 of 50 sponsored slots attribute to a
    tracked brand (was 0 before the fix). Share of shelf: Tabasco 67 (55 organic +
    12 sponsored), Frank's 32, Louisiana 20, Cholula 17, Other 148. Brand-level
    ranking populated for all four brands across all five keywords with
    organic/sponsored splits (e.g. Tabasco "tabasco" best #1 via sponsored). Note
    brand-name matching counts a brand's *untracked* SKUs too, so organic counts
    jumped vs run 2 (Tabasco 3→55) — that's correct share-of-shelf semantics.
- **Admin screens** (Users, Items scored, **Copy created**) for the two admin
  emails, with a new-user notification and per-user delete.

---

## 2. Infrastructure

- **Droplet:** `wm-content-tools`, `142.93.244.23`, Ubuntu 24.04 — **shared**
  with the WM share-of-voice app. **Only ~2 GB RAM** — this constrains worker
  parallelism (see §6). Don't disrupt the other services.
- **App dir:** `/home/deploy/apps/ecomm-copilot`, runs as user `deploy`.
- **Web:** `ecomm-copilot.service` → gunicorn on `127.0.0.1:8001` behind nginx
  (site `ecomm-copilot.com` + `www`). Ports 8000/8002 belong to other apps.
- **Worker:** `ecomm-copilot-worker.service` runs `worker.py` under `DISPLAY=:99`
  (headed Chrome). Installed and active. Drains three queues now: scoring, copy,
  and **Competitive Intelligence runs** (a CI run scrapes a group's keywords).
- **CI monitoring timers (installed + active):** three systemd timers
  (`ecomm-copilot-ci-{morning,afternoon,night}.timer`) enqueue monitoring runs at
  7 AM / 3 PM / 11 PM CST via `ecomm-copilot-ci-monitor@.service`
  (`python -m app.enqueue_monitoring <slot>`). Installed manually as root on
  2026-08-22 (DO Console; deploy sudo password is lost) and enabled — verified via
  `systemctl list-timers 'ecomm-copilot-ci-*'` (next fires 12:00/20:00/04:00 UTC =
  7 AM/3 PM/11 PM CST). A group only gets swept when its owner turns **monitoring
  on** for it. Re-installing after a fresh `setup-droplet.sh` is idempotent; the
  copy-paste block is in `deploy/DEPLOY.md` ("Competitive Intelligence monitoring
  timers") if the droplet is ever rebuilt (a normal git-pull deploy does not run
  setup-droplet.sh, so the timers persist untouched across deploys).
- **Xvfb:** `xvfb.service` on `:99` (from the WM scraper) — the worker reuses it.
- **DB:** SQLite at `DATABASE_URL` (`/home/deploy/apps/ecomm-copilot/app.db`),
  chmod 600. Tables: `users`, `scored_items` (+`batch_id`), `keyword_cache`,
  `copy_items` (Copy Content Creation, +`batch_id`), the CI set `ci_groups`
  (+`mode`), `ci_brands`,
  `ci_products`, `ci_keywords`, `ci_runs`, `ci_search_results`,
  `ci_share_of_search`, **`ci_ad_units`** (session 6 — brand ad sightings:
  run/group/keyword/ad_type[headline|video]/brand_id/brand_text/image_path), and the
  messaging set `message_threads`, `messages`
  (Contact Us). Schema is created + migrated idempotently at web **and** worker
  startup (`db.ensure_schema` = `_SCHEMA` + `_migrate`).
- **Media dir (cached images):** `$MEDIA_DIR` (default `media/` next to `app.db`).
  Two subdirs: `media/ci_products/<item_id>.jpg` (tracked-product mains) and, new in
  session 6, `media/ci_ads/<run>_<kw>_<type>.jpg` (captured ad creatives). Worker-
  populated, outside the repo (survives git-pull deploys), created on first write.
  Delete a file to force a re-fetch. See §3 + DEPLOY.md.
- **Secrets / config** in `/home/deploy/apps/ecomm-copilot/.env` (chmod 600,
  never committed): `SECRET_KEY`, `DATABASE_URL`, `APP_URL`,
  `GOOGLE_CLIENT_ID/SECRET`, **`ADMIN_EMAILS`** (comma-separated allowlist =
  `ricksauls@cox.net,ricksauls1@gmail.com`), — for Copy Content Creation —
  **`ANTHROPIC_API_KEY`** (the AI copy generator; the worker fails those items
  loudly if it's unset) and optional **`COPYGEN_MODEL`** (defaults to
  `claude-opus-5`), — and, new in session 6, the **residential proxy** used by the
  CI scraper so Walmart serves the headline/video ads: **`WALMART_PROXY_SERVER`**
  (live Oxylabs endpoint `http://pr.oxylabs.io:7777`), **`WALMART_PROXY_USERNAME`**,
  **`WALMART_PROXY_PASSWORD`**. Config-gated: unset → scrape direct (no ads). It's
  **metered per-GB and runs on every CI scrape** (see §9 for the proxy + captcha
  notes).
- **SSH from the Mac:** `ssh droplet-deploy` (key `~/.ssh/deploy_wm_ci`, **no
  passphrase**). Passwordless — that's the way in; you can drive the droplet
  directly. Root is only via the DO web Console (the `deploy` **sudo** password
  was lost — `passwd deploy` there to reset). The scoped sudoers rule lets
  `deploy` restart the two ecomm services without a password.

### Deploy pipeline (how shipping works)
`git push origin main` → **CI** (ruff, pip-audit, pytest) → on success the
**Deploy** workflow (`workflow_run`) SSHes in, `git pull`, `pip install -r
requirements.txt`, restarts `ecomm-copilot` (and `ecomm-copilot-worker`, guarded).
Everyday loop:

```bash
git -C ~/Desktop/ClaudeStuff/ecomm-copilot-clean add -A
git -C ~/Desktop/ClaudeStuff/ecomm-copilot-clean commit -m "..."
git -C ~/Desktop/ClaudeStuff/ecomm-copilot-clean push origin main
gh run watch -R ricksauls/ecomm-copilot   # optional
```

Actions secrets (already set): `DEPLOY_HOST`, `DEPLOY_USER`, `DEPLOY_SSH_KEY`,
`DEPLOY_FINGERPRINT` (**ECDSA** host key — the SSH action negotiates ecdsa).

---

## 3. Code map

```
app/
  __init__.py        app factory: logging, strict-CSP headers, session
                     hardening, MAX_CONTENT_LENGTH, ADMIN_EMAILS config,
                     blueprints, DB + OAuth init, before_request hooks, and three
                     context processors (static_url + admin nav counts + message
                     unread counts)
  db.py              SQLite schema + idempotent _migrate; per-request conn
  users.py           user CRUD, password hashing, record_login, list/count,
                     delete_user, count_created_since (new-user notification)
  security.py        CSRF, login_required, current_user, input validation,
                     is_admin + admin_required (ADMIN_EMAILS allowlist)
  auth.py            /signup /signin /signout + Google SSO; records login times
  oauth.py           Authlib Google client (gated on GOOGLE_CLIENT_ID/SECRET)
  pdp.py             intake parsing: URL validation, CSV parse, item-number
  scoring.py         rule-based scorer: PdpRecord -> ScoreResult (see §4)
  fetch.py           Playwright fetch + __NEXT_DATA__ parse -> PdpRecord; Pillow
                     resolution + main-image white-background check; idml specs
                     + longDescription bullets. _load_pdp_data (shared browser
                     load) + fetch_main_image_url (image URL only, for CI cache)
  ci_images.py       cached tracked-product main images: path guard (digits only,
                     no traversal), download+downscale to JPEG, has/save/from_url
  keywords.py        keyword discovery: Walmart autocomplete + competitor SERP
                     mining -> ranked target set; cache_key (category-level)
  jobs.py            scored_items queue (enqueue w/ batch_id/claim/save),
                     reclaim_orphaned_items, batch_ids_for_item, list_scored_activity
                     (optional since), dashboard counts, keyword_cache get/put
  copygen.py         AI copy rewrite: PdpRecord + keywords -> Claude (structured
                     output) -> GeneratedCopy. COPYGEN_MODEL, lazy SDK import
  copy_jobs.py       copy_items queue: two-phase fetch->generate lifecycle
                     (enqueue w/ batch_id/claim/save_current/save_generated/
                     request_generation), reclaim_orphaned_copy_items,
                     batch_ids_for_copy_item, list_copy_activity (optional since)
  messages.py        Contact Us model: threads + messages, per-side unread by
                     *message id* (not timestamp — avoids same-second ties),
                     create/reply/mark_read/set_status, unread counts, IDOR-scoped
                     reads. CATEGORIES allowlist.
  pdf_export.py      reportlab PDFs: build_results_pdf (scored batch),
                     build_copy_pdf (copy batch), build_ci_snapshot_pdf (+ SoS
                     stacked-bar chart, placement-map grid, product thumbnails),
                     build_ci_monitoring_pdf
  routes/pages.py    landing, dashboard (5 "this month" activity tables +
                     _activity_rows/_ACTIVITY_META shaping), View All screens
                     (activity_all/<kind>, content_activity, ci_activity), PDP
                     scoring + results + results.pdf + per-item results
                     (pdp_scoring_item), PDP copy (... + pdp_copy_item), scoring
                     create-copy cross-link, CI snapshot/monitoring/view + PDFs +
                     schedule-from-snapshot, /media/ci-product/<id> (cached image),
                     Contact Us (contact_home/create/thread/reply), admin
                     users/items/copy + admin messages + delete
  fixtures.py        demo data (KPI/agency scaffold; the demo table/sidebar it
                     also carried are no longer rendered — dashboard body rebuilt)
  templates/…        public_base + landing/signin/signup; app/base + _rail,
                     _topbar, dashboard, _dash_tables (shared activity-table
                     macros), activity_all, content_activity, ci_activity, pdp_*,
                     ci_*, admin_*, contact_* (shared user+admin thread view)
  static/            css/{tokens,public,workspace}.css,
                     js/{intake,admin_users,ci_*,dashboard}.js, img/{logo,...}
                     (dashboard.js: sort + 10-row cap + thumbnail hover-preview)
worker.py            background worker (systemd): drains scoring, copy, and CI
                     queues; reclaims orphaned in-flight work in all three on
                     startup. Caches each fetched item's main image
                     (_cache_item_image for scoring/copy; _cache_ci_product_images
                     for CI), best-effort
deploy/              DEPLOY.md, *.service units, nginx.conf, setup-droplet.sh
tests/               237 tests (auth, jobs, pdp, scoring, fetch, pages, keywords,
                     admin, copygen, copy_jobs, copy, ci_config/jobs/scraper/
                     analysis/worker/monitoring/pages, ci_images, messages,
                     messages_pages)
```

**Nav (rail):** **Dashboard** + **Contact Us** (top-level; Contact Us shows an
unread badge); **Content Studio** section — PDP Content Scoring (built), PDP Image
Set Creation (placeholder), PDP Copy Content Creation (built), **View All Content
Activity** (new session 5); **Competitive Intelligence** section — One-Time
Snapshot, Daily Monitoring, **View All Competitive Intelligence Activity** (new
session 5). _Session 5 removed the old **View Snapshot** / **View Monitoring** rail
items — routes `ci_view_snapshot` / `ci_view` still exist; `ci_view` is still
linked from the monitoring setup/config "View results" buttons, `ci_view_snapshot`
is now unlinked but intact._ **Admin** section (below Credits, admins only): Users, Items scored, Copy
created, **Messages** (unread badge), each with a live count. The **topbar** bell
shows unread-message counts (admin inbox for admins, own replies for users) plus
the admins-only new-user badge.

**Competitive Intelligence modules** (`app/`): `ci_config.py` (groups/brands/
products/keywords CRUD, user-scoped/IDOR-checked; groups carry a `mode` =
snapshot|monitoring; `clone_group_as_monitoring` powers snapshot→monitoring),
`ci_jobs.py` (run queue + result writers + SoS rollup), `ci_scraper.py`
(search-page card extraction + pure row builder), `ci_analysis.py` — two families:
**run-scoped `snapshot_*`** for the snapshot views (`snapshot_brand_avg_rank`,
`snapshot_rank_by_keyword_brand`, `snapshot_share_of_shelf`, `snapshot_share_by_keyword`,
`snapshot_page1_depth`, pure `build_rank_placement_map`; `snapshot_rank` is test-only)
and **calendar-period monitoring** (`PERIODS`/`PERIOD_LABELS`, `period_bounds` /
`period_label` / `period_has_data` / `available_periods`, date-scoped `_*_range`
aggregations, and `monitoring_{avg_rank, rank_by_keyword, share_of_shelf,
share_by_keyword, placement_map}` returning current + `delta` + per-period `trend`);
plus `next_monitoring_run` / `format_run_time_cst`. `enqueue_monitoring.py` (timer
entry point). **Snapshot** page + PDF share `pages._snapshot_data()`; **monitoring**
page + PDF share `pages._monitoring_data()` — so each pair never drifts.
Worker drains CI runs in `worker.process_ci_run`. Routes `pages.ci_*` (four flows:
snapshot setup + **view-snapshot**, monitoring setup + **view**) + templates
`templates/app/ci_{snapshot_home,monitoring_home,group_config,snapshot_results,
view,view_snapshot}.html` + `_ci_help.html` + the shared `_ci_results_sections.html`
partial (the 5 sections, `show_trend` toggles the delta/trend columns);
static `js/ci_{config,charts,dashboard}.js` (the `.ci-spark` sparkline + hover
tooltip live in `ci_charts.js`); PDFs via `pdf_export.build_ci_{snapshot,monitoring}_pdf`
(both go through the shared `_ci_results_flow`). Tables: `ci_groups` (+`mode`),
`ci_brands`, `ci_products`, `ci_keywords`, `ci_runs`, `ci_search_results`,
`ci_share_of_search`, `ci_ad_units`. Deploy: `deploy/ecomm-copilot-ci-*.{service,timer}`.
**Session 6 additions** (see §7): brand-level share (`ci_analysis.{snapshot,
monitoring}_brand_share_of_shelf`); ad detection (`ci_scraper.{scrape_keyword_page,
build_ad_rows,_capture_ads,_challenge_overlay_present,_proxy_from_env}`,
`ci_images.{save_ad_image,ad_image_relpath,ad_image_abspath}`,
`ci_jobs.write_ad_units`, `ci_analysis.{snapshot,monitoring}_brand_ads`,
`worker._write_keyword_ads`, route `pages.ci_ad_image`, macro
`templates/app/_ci_ads.html`, `pdf_export._brand_ads_table`). Both new sections
append to `_ci_results_sections.html` + `ci_snapshot_results.html` + `_ci_results_flow`.

---

## 4. The PDP scoring model

Weighted dimensions → 0–100 overall (weights in `app/scoring.py:WEIGHTS`). The
overall is computed **only over available dimensions** — an unmeasured/paused one
is excluded (weights renormalize), not scored 0. Each dimension returns findings
+ recommendations that map to a sellable fix.

| Dimension | Weight | Scored today | Deferred (AI/vision pass) |
|---|---|---|---|
| Imagery | 25 | count, max px (zoom), **main-image white background (blended 20%)**. Video **paused**. | infographic/lifestyle quality via vision |
| Attributes | 20 | **scoring paused** (still extracted onto the record, just not in `score_pdp`) | category-schema completeness % |
| Title | 18 | length band, ALL-CAPS, word count, **+ keyword coverage (blended 30%)** | keyword *quality*/placement via LLM |
| Key features | 18 | bullet count + length | benefit-vs-feature, keywords |
| Description | 19 | word count / depth, **+ keyword coverage (blended 30%)** | structure + SEO depth via LLM |

Currently **four** dimensions score (Attributes paused). "Blended X%" = the
signal is mixed into the dimension only when measured, so the dimension still
spans 0–100 when it isn't (same pattern for keyword coverage and white-bg).
Paused signals (video, attributes) are commented/guarded, not deleted — easy to
re-enable (search `WHITE_BG_BLEND`, `KEYWORD_BLEND`, "paused" in `scoring.py`).

### Fetch method (`fetch.py`, reused from the WM scraper)
Walmart blocks plain requests, so `fetch.py` drives **headed Chrome via
Playwright** (`channel="chrome"`, `--disable-blink-features=AutomationControlled`)
under Xvfb `:99`, reads `__NEXT_DATA__` →
`props.pageProps.initialData.data`, and maps:
- `product.name`→title; `contentLayout.modules`→video; `imageInfo.allImages`→images.
- **Attributes** ← the sibling **`data.idml.specifications`** (flat name/value;
  `specificationsV2` fallback) — *not* `data.product` (absent there) and *not*
  the on-page spec table (Walmart A/B-gates it off via
  `enableSpecificationsTable=false`).
- **Key-feature bullets** ← `product.keyFeatures`, falling back to the `<li>`s in
  **`data.idml.longDescription`** (usually where they live).
- **Resolution** ← Pillow measures image bytes (dims aren't in the JSON).
- **Main-image white background** ← `_is_white_background`: downsize the first
  image, sample the outer border band (product is centered), pass if ≥90%
  near-white (transparency flattened onto white). Deterministic, no vision.

Browser work is slow + serial → runs in the **worker**, never in a request.

### Keyword coverage (`keywords.py`, the AI-pass Phase 1, rule-based)
Per item the worker builds a **target keyword set** = Walmart **autocomplete**
(typeahead API, HTTP) + **competitor SERP title mining** (headed Chrome) →
n-gram merge/rank (ported from the WM tool's `discover_keywords.py`, generalized
to derive seeds from the title). Title/Description then score how much of that set
the copy covers. **Cached** in `keyword_cache` keyed on the item's generic SERP
terms (category-level, 7-day TTL) — discovery is ~54 s/item cold vs ~0 ms warm,
so same-category batches are much faster (first item warms it, the rest fly).

**Proven live:** Tabasco (10294528) — main image white (imagery 100), 13
attributes extracted (not scored), 6 key-feature bullets, keyword coverage on
title/description. All-in overall ≈ 80s (varies as competitor SERPs drift).

---

## 5. Admin

> **Nav changed (session #2):** the Admin rail now shows only **User Activity** and
> **System Activity** (see §7). The per-table screens below still exist as routes
> (and User Activity rolls them all into one read-only page) but are no longer in the
> nav. The bullets below describe those still-live screens.

- **Who:** the `ADMIN_EMAILS` allowlist in `.env` (server-side; `security.is_admin`
  / `admin_required` fail closed → 403 / sign-in redirect). Both `ricksauls@cox.net`
  and `ricksauls1@gmail.com` are admins.
- **Rail Admin section** (below Credits, admins only): **User Activity**
  (`/admin/activity`) + **System Activity** (`/admin/system-activity`, stub). The
  per-table admin routes (Users, Items scored, Copy created, CI Snapshots/Monitoring,
  Messages) are unlinked but intact. `_inject_admin_context` now provides only
  `is_admin` + `admin_new_user_count` (the topbar badges); the per-table rail counts
  were retired.
- **Users screen** (`/admin/users`): table of all users; per-row **Delete**
  (POST + CSRF, blocks self-delete, cascades the user's scored items; confirm
  dialog via `static/js/admin_users.js`).
- **Items scored** (`/admin/items`): recent items across all users (item, product
  title, submitter email, status, score, "Ran" time).
- **Copy created** (`/admin/copy`): recent copy items across all users (item,
  product title, submitter email, status, current + projected score, "Ran"
  time). Backed by `copy_jobs.count_copy_items` / `list_copy_items`.
- **Messages** (`/admin/messages`): the Contact Us inbox — every user thread,
  unread first, with owner email + category + status. Open one (`/admin/messages/
  <id>`) to reply as the team or close/reopen. Backed by `messages.list_all_threads`
  / `count_unread_for_admin`; the two admins share one inbox (read state is shared,
  keyed per-side by message id). See §9 gotcha on read tracking.
- **New-user notification** (topbar, admins only): counts users who signed up
  since the admin's **previous login** (`users.last_login_at` / `prev_login_at`,
  stamped on every sign-in). First-ever login falls back to account-creation time.
- **Message notification** (topbar, everyone): unread-message count — the shared
  inbox count for admins, the user's own unread replies otherwise. Injected by the
  `_inject_message_context` processor for every signed-in user.

---

## 6. Parallelism (measured; important)

The droplet has **~2 GB RAM total, ~1.1 GB free**, shared with the WM app. Each
headed-Chrome worker uses ~300–500 MB. **Measured 2026-08-21:** 2 workers dropped
free RAM to ~89 MB; **5 would OOM** the shared services — do **not** run 5 here.
The 2-worker throughput gain was modest (~1.3–1.5×) because the per-worker 8–16 s
fetch delay caps the rate. **Decision: keep the single worker + the keyword
cache** (the cache is the real, safe speedup). For genuine parallelism, **resize
the droplet to ~4 GB first**, then wire a systemd worker-pool (template unit) sized
to the RAM. The queue claim (`jobs.claim_next`) is already concurrency-safe.

---

## 7. Known gaps / next-up roadmap

**Session 2026-08-26 (session 6 — all live on main + deployed).** _Focus: two new
Competitive Intelligence report sections — brand-level Share of Digital Shelf, and
Brand Advertising Presence (headline + sponsored-video ad detection via a residential
proxy) — plus UI polish._ Read this note first. Commits `edef727`..`67ded5b`.

- **Brand-level Share of Digital Shelf (new section, end of snapshot + monitoring).**
  The existing "Overall Share of Digital Shelf" is **tracked-item-only** (a brand's
  tracked SKUs' slots ÷ all placements). The new **"Brand Share of Digital Shelf"**
  counts **all** of a brand's page-1 cards (tracked + untracked SKUs) ÷ the whole
  shelf — the whole-brand view, so competitors whose SKUs aren't individually tracked
  finally show their real presence. **No new scraping/schema**: the scraper already
  brand-attributes every card, so this reads `ci_search_results` directly.
  `ci_analysis.snapshot_brand_share_of_shelf` / `monitoring_brand_share_of_shelf`
  (+ shared `_shape_share_rows`, `_brand_level_counts`, `_assemble_share_over_period`
  — the old tracked-only functions were refactored onto the same helpers so they
  can't drift). Rendered on the page (`ci_snapshot_results.html` inline + the shared
  `_ci_results_sections.html` partial with delta/trend for monitoring) and in the PDF
  (`_ci_results_flow`, its **own page** via a PageBreak). `pages._snapshot_data` /
  `_monitoring_data` expose `brand_sos_summary`; routes pass an independent chart scale.
- **Brand Advertising Presence (new section + whole new capability).** Detects the
  search page's **headline ad** (Sponsored Brand Ad, `div[data-testid="sba-container"]`;
  brand from its "Sponsored by <brand>" line / logo alt) and **sponsored video ad**
  (`div[data-testid="VideoPlayerWrapper"]`), screenshots each creative, attributes it
  to a tracked brand by name, and reports per brand a **count** (one per keyword-
  appearance) + the latest creative thumbnail. Flow: `ci_scraper.scrape_keyword_page()`
  returns `{cards, ads}` from ONE page load (`scrape_keyword_cards` is now a thin
  wrapper); pure `build_ad_rows()` attributes brand (shared `_brand_index`);
  `worker._write_keyword_ads` saves each creative via `ci_images.save_ad_image()`
  (→ `media/ci_ads/`, served same-origin at `/media/ci-ad/<run>/<kw>/<type>`,
  path-guarded) and records rows via `ci_jobs.write_ad_units`; `ci_analysis.
  {snapshot,monitoring}_brand_ads` aggregate; report section via the shared
  `templates/app/_ci_ads.html` macro (page) + `pdf_export._brand_ads_table`
  (PDF, own page, creatives embedded). New table `ci_ad_units` (§2). **Live-validated**
  (runs 17/18): real headline ads captured + attributed (Frank's RedHot/Tabasco →
  tracked; Pace/Ragu/V8 Red → `brand_id` NULL, recorded but not shown).
  - **Requires the residential proxy (§2, §9).** Walmart's ad exchange serves these
    creatives only to residential IPs; the datacenter droplet got **zero** ad fill
    until the Oxylabs proxy was wired in. Ads are client-served, so parse the rendered
    DOM (NOT `__NEXT_DATA__`, whose `adsContext.brand` stays empty).
  - **"Press & Hold" captcha (handled).** A PerimeterX bot-challenge fires
    intermittently during ad capture (it renders in an **iframe**). `ci_scraper.
    _challenge_overlay_present` is iframe-aware (scans frame URLs + text); when a
    challenge is present the creative screenshot is **skipped** (count/brand still
    recorded, no marred image) and the captcha is never interacted with. So clean
    creatives land on un-challenged sessions (accumulating over monitoring's 3×/day
    runs); counts always work. "Capture early" does NOT help — the ad lazy-loads only
    after scroll. See §9.
  - **Video ads:** none seen live yet (campaign-dependent); video brand attribution
    is best-effort (the `<video>` has no brand text; falls back to a "Sponsored by"
    line on an ancestor). Refine when one appears.
- **UI polish.** Contact Us rail item gained a muted sub-label "(questions, issues,
  customizations etc.)"; PDP scoring/copy flashing subtitles now set a time
  expectation ("… this can take up to 1 minute per item"); the One-Time Snapshot
  in-progress subtitle + card now read "Extracting data and creating the report… /
  This can take up to 5 minutes."; and the redundant "Snapshot queued — results appear
  as the worker finishes" flash was removed ("worker" is internal jargon; the page's
  own in-progress message already confirms the run started).
- **Next-ups (carried + new):** the deprecated `actions/checkout` + `actions/
  setup-python` Node-20 bump is still open; PDP Image Set Creation is still the only
  placeholder; **new optional CI enhancement** — raise the ad-creative image hit-rate
  (retry a challenged keyword's capture with a fresh session/IP, or tune Oxylabs
  rotation), and validate video-ad brand attribution once one appears live.

**Session 2026-08-26 (session 5 — all live on main + deployed).** _Focus: the
dashboard body rebuilt into activity tables, the "View All … Activity" navigation,
run grouping, and closing the worker orphan-reclaim gap._ Read this note first.

- **Worker orphan-reclaim — CLOSED (the prior session's open item).** The scoring
  and copy queues now self-heal on startup, matching the CI queue. New
  `jobs.reclaim_orphaned_items` (fails rows stuck `scoring`) and
  `copy_jobs.reclaim_orphaned_copy_items` (fails rows stuck `fetching`/
  `generating`) run at `worker.main` alongside `ci_jobs.reclaim_orphaned_runs`.
  Orphans are marked `error` (not requeued) so a poison-pill row can't re-crash the
  worker every restart; the user re-runs deliberately. On the very first deploy it
  caught 1 real stranded scoring item on the droplet.
- **Dashboard body rebuilt → five "this month" activity tables.** Replaced the demo
  "Products losing ground" table + demo sidebar (and the "Export report" button)
  with five per-user, current-month tables: **PDP Scored** (image·date·brand·
  product·score), **Copy Created** and **Image Sets Created** (same, no score;
  Image Sets is an empty-state placeholder until that feature ships), **CI One-Time
  Snapshot** and **CI Daily Monitoring** (name·date·my-brand·my-items·competitor-
  brands·competitor-items). The KPI card **"PDP's Scored → N this month" counts
  distinct *products*** while the table counts *rows* (one per scoring run) — a
  re-scored product piles up as multiple rows, so the two legitimately differ; this
  is expected, not a bug.
- **Table UX (all in `static/js/dashboard.js` + `_dash_tables.html` macros):**
  **collapsible** (native `<details open>`, no JS), **column-sortable** (click a
  header; ▲/▼ toggles direction; numeric-aware via a whole-string `Number()` test
  so ISO dates sort as text; date cells carry the raw ISO in `data-sort` since the
  visible "Aug 26" has no year), **10-row cap** with the rest scrolling under a
  sticky header (JS sets `max-height` from the first 10 rows on bodies flagged
  `.dash-body-capped`), **single-line bold black titles**, **uniform 13px row
  font**, and a **thumbnail hover-preview** (a `position:fixed` 240px image on
  `<body>` so table overflow can't clip it).
- **Product-image cache extended to scored/copy.** `PdpRecord.main_image_url` now
  carries the PDP main-image URL through `fetch_pdp`; the worker caches it on fetch
  via the **item-id-keyed** `ci_images` cache (shared with CI — a scored item and a
  CI product with the same Walmart id share one file), served same-origin at
  `/media/ci-product/<id>`. Backfilled the 6 existing prod scored/copy items on the
  droplet (see §9 for the one-off script pattern). Older rows show a placeholder
  until re-run or backfilled.
- **Row click → open that run's results.** Each table row is an `<a>` linking to
  the activity's results. Scored/copy rows go through new per-item routes
  `pdp_scoring_item` / `pdp_copy_item` (`/app/pdp-scoring/item/<id>`,
  `/app/pdp-copy/item/<id>`) which point the **session batch** at the run and reuse
  the existing results page (polling/PDF/layout unchanged); CI snapshot rows →
  `ci_snapshot_results(group_id)`, monitoring rows → `ci_view(group_id)`.
  Ownership-checked → a foreign/missing id 404s.
- **A click opens the *whole run*, not just the one item** — new nullable
  **`batch_id`** column on `scored_items` + `copy_items` (in `_SCHEMA` + additive
  `db._migrate`). `enqueue_items` / `enqueue_copy_items` stamp one `uuid4` per
  submission; `jobs.batch_ids_for_item` / `copy_jobs.batch_ids_for_copy_item`
  return a run's sibling ids. **Backfill:** existing prod rows were grouped by
  identical `created_at` second (items enqueued together share it; separate runs
  are minutes apart) — 7 multi-item runs reconstructed for `ricksauls1@gmail.com`.
  Only fills NULL `batch_id`; new runs group natively.
- **Per-table "View all" → all-time screens.** Each dashboard table carries a
  **View all** link (shared `.wbtn.wbtn-secondary` grey button) to
  `/app/activity/<kind>` (`activity_all.html`) showing that one activity all-time
  (uncapped). Kinds: `scored`, `copy`, `images`, `ci-snapshot`, `ci-monitoring`;
  unknown kinds 404. The dashboard vs all-time split is driven by an optional
  `since` on the four list helpers (renamed `jobs.list_scored_activity` /
  `copy_jobs.list_copy_activity`; the two `ci_jobs.list_*_activity_for_user` gained
  optional `since`). `_activity_rows(kind, since)` is the single shaping entry point
  (used by dashboard + both View-All screens + the two combined screens below).
- **Two combined "View All … Activity" screens.** **View All Content Activity**
  (`/app/content-activity`, rail item under Content Studio) shows the 3 PDP tables
  all-time; **View All Competitive Intelligence Activity**
  (`/app/competitive-intel/activity`, rail item under CI) shows the 2 CI tables
  all-time. Both are dashboard-style and **capped at 10 rows**. Adding the CI screen
  **removed the old View Snapshot / View Monitoring rail items** (routes intact —
  see the §3 Nav note).
- **Shared markup + files.** Table macros live in
  `templates/app/_dash_tables.html` (`product_table`, `ci_table`, `_summary`;
  `all_url`/`cap`/optional `sub` params; rows render as `<a>` when a `result_url`
  is present). New templates: `activity_all.html`, `content_activity.html`,
  `ci_activity.html`. New static: `static/js/dashboard.js`.
- **Infra note:** a GitHub Actions **major outage** stalled deploys for hours
  mid-session (queued runs, dropped `workflow_run` events). It recovered and
  everything shipped. See the top-of-file heads-up.
- **Next-ups still open (carried):** the deprecated `actions/checkout` +
  `actions/setup-python` Node-20 bump (§7 item 6); PDP Image Set Creation is still
  the only placeholder; the AI qualitative pass, attribute completeness %, and CI
  next-ups below are unchanged.

**Session 2026-08-26 (session 4 — all live on main + deployed).** _Focus: brand
capture, dashboard, a full rebuild of the Daily Monitoring results into calendar
period-over-period, and a new View Snapshot menu._ Read this note first.

- **Brand capture (both sources) + brand backfill.** Scored/copy items now store a
  `brand` (nullable `TEXT` on `scored_items` + `copy_items`, in `_SCHEMA` + additive
  `db._migrate`). Two sources: (a) the worker reads `product.brand` from the PDP
  (`fetch._extract_brand`; `PdpRecord.brand`), and (b) the **Copy** intake form has
  an optional Brand field (`pdp.clean_brand`; trim + 120-char cap). **The Scoring
  intake has no Brand field** (removed at the user's request) — scored items get
  their brand only from the PDP. **Reconciliation: the user-entered brand wins** —
  the worker fills the scraped brand only where the column is blank
  (`brand = COALESCE(NULLIF(brand,''), ?)` in `jobs.save_result` +
  `copy_jobs.save_current_copy`). The scoring→copy cross-link carries the brand
  forward. **Backfill:** the 3 existing prod products were hand-set on the droplet
  (10294528=Tabasco, 20857711518=PLERISE, 2165321927=F.U. Larry's) via a
  parameterized `UPDATE`; older rows without a brand stay NULL until re-run.
- **Dashboard.** Now **6 KPI cards** (added **One-Time Snapshot** =
  `ci_jobs.count_snapshot_runs_for_user`, **Daily Monitoring** =
  `ci_config.count_monitoring_groups_for_user`; both with a this-month figure);
  the KPI grid is `repeat(6,1fr)` with 2-line-reserved card titles (steps to 3 then
  2 cols responsively). Portfolio **subtitle** = `"<N> brands · <M> products · As of
  <signup date>"` (brands via `jobs.count_managed_brands`, case-insensitive distinct
  across both tables; `_format_signup_date`). Breadcrumb now shows **"Dashboard"**;
  the **Add product** button was removed.
- **View Snapshot** (new menu + screen). The snapshot counterpart to View
  Monitoring: a group dropdown → the 5 snapshot sections (no trends). The 5-section
  markup now lives in one shared partial **`templates/app/_ci_results_sections.html`**
  (param `show_trend`), included by `ci_view_snapshot.html` (False) **and**
  `ci_view.html` (True). Route `pages.ci_view_snapshot`; rail order is now the
  symmetric **One-Time Snapshot → View Snapshot, Daily Monitoring → View Monitoring**.
- **Daily Monitoring view rebuilt into calendar period-over-period (the big one).**
  The View Monitoring tables no longer show a single run — they **aggregate over the
  last *completed* calendar period** and compare to the one before:
  - **Periods** (`ci_analysis.PERIODS` = `wow/mom/qoq/yoy`, labels Week/Month/
    Quarter/Year): **Week = Mon–Sun**; Month/Quarter/Year are calendar; always the
    last *completed* one (never the in-progress current). `period_bounds(period,
    index, today)` (index 0 = last completed, 1 = prior), `period_label`
    ("Aug 17–23", "Jul 2026", "Q2 2026", "2025").
  - **Availability gating:** a period button is a link only once its most recent
    completed period holds data — `period_has_data` / `available_periods`; the route
    falls back to the first available period, disables the rest (dashed/faded
    `.ci-periods .disabled`), and shows a "no completed period yet" empty state when
    none qualify.
  - **Each table = aggregate + "vs prior" delta + per-period trend.** Assemblers
    `ci_analysis.monitoring_{avg_rank, rank_by_keyword, share_of_shelf,
    share_by_keyword}` return the current-period rows (via `_*_range` date-scoped
    aggregations that mirror the run-scoped `snapshot_*`), plus `delta` vs the prior
    period (rank: prior−current so **+ = improved/moved up**; share: current−prior
    pts so **+ = gained**), plus `trend`/`trend_dates` = **one point per completed
    period** (`_period_trend`, last `TREND_PERIODS`=6, oldest→newest; `trend_dates`
    are the period labels shown in the hover tooltip). Placement map from the
    period's avg via `monitoring_placement_map`. Subtitle names the window
    ("Aggregated over Jul 2026 · vs Jun 2026").
  - **Sparkline hover tooltip** (all `.ci-spark` in `ci_charts.js`): each point has a
    transparent hit-circle + a shared `.ci-spark-tip` div; shows **"label · value"**
    — `#n` for rank (`data-unit="rank"`), `n%` for share (`data-unit="share"` +
    `data-better="high"` so a rising share renders up). Point labels come from
    `data-dates` (period labels; a raw ISO date is formatted `Mon D`, anything else
    shown as-is).
  - **Monitoring PDF matches** (`pdf_export.build_ci_monitoring_pdf`): same 5
    sections via the shared `_ci_results_flow(with_trend=True)`, now with a "vs
    prior" delta column (`_delta_cell`) and a reportlab per-period sparkline
    (`_sparkline_drawing`); header names the period. Route `ci_view_pdf` passes
    `period_label`/`prior_label`.
  - **Removed dead code** in this rework: the old rolling-window functions
    (`share_of_shelf_summary`, `rank_summary`, `share_of_shelf_trend`,
    `get_date_range`/`get_prior_date_range`, `PERIOD_DAYS`, the daily `*_trend_*`
    helpers, `_daily_total_share_by_brand`, `rank_trend`) and `ci_jobs.latest_done_run`.
    The dependency-free multi-line trend **chart** (`drawChart`/`[data-ci-chart]` in
    `ci_charts.js`, and `share_of_shelf_trend`) is gone — the sparklines replaced it.
    Note `snapshot_rank` remains (test-only, left as-is).
- **Breadcrumbs / labels:** Content Studio screens lead with **"Content Studio · …"**;
  Daily Monitoring setup breadcrumb is **"Competitive Intelligence · Daily Monitoring"**.
- **Ranking-semantics recap (unchanged, worth knowing):** ranking counts only the
  group's **tracked** items (`ci_analysis._TRACKED_ITEMS_FILTER`); share of shelf
  counts every SKU (brand-level). A tracked item's *sponsored* slot has an opaque id
  that can't be tied back, so only its organic placements count toward ranking.
- **OPEN — worker orphan-reclaim (operational, not a feature).** The scoring/copy
  queues have no startup reclaim, so a deploy (or OOM) that kills the worker
  mid-fetch strands that row in `scoring`/`fetching`/`generating` forever; the CI
  queue self-heals (`ci_jobs.reclaim_orphaned_runs` at `worker.main`). Add the
  equivalent for `scored_items`/`copy_items` at worker startup. We hit this once this
  session (a deploy restarted the worker mid-fetch of a scored item; the user re-ran
  it). Root cause is the ~2 GB RAM; the reclaim is a resilience fix.

**Session 2026-08-24 #2 (all live on main; 16 commits `fba5d6f`..`a4b4185`).**
_Focus: CI ranking/share semantics, admin consolidation, dashboard._
- **CI ranking + share are now TRACKED-ITEM-ONLY (important semantic change).**
  Search Ranking, Overall Search Ranking, and Share of Digital Shelf used to count
  every SKU the brand-name matcher swept onto the page; they now count only the
  group's **tracked products** (by Walmart item id). A brand's untracked SKUs no
  longer drag its ranking down or inflate its share. Shared SQL fragment
  `ci_analysis._TRACKED_ITEMS_FILTER`; applied in `snapshot_rank_by_keyword_brand`,
  `snapshot_brand_avg_rank`, `rank_summary`. Share rollup now buckets a placement
  under its brand only if it's the tracked item, else "Other" — so the denominator
  stays the whole page-1 shelf (share = tracked item's slots ÷ all placements).
  `ci_jobs.write_share_of_search` takes a new `tracked_item_ids` arg (worker passes
  `set(item_map)`). **Only affects new runs;** run 5's share was hand-recomputed on
  the droplet. `snapshot_rank` (best-position split) is untouched and test-only.
- **Sponsored slots now attribute to the tracked item (title matching).** Walmart
  gives a product a *different opaque id* in a sponsored slot, so id/URL matching
  never reached it. `ci_scraper.build_result_rows` now learns each tracked product's
  title from its id-matched organic card, then ties a sponsored card with the
  identical title back to that tracked item (storing the tracked numeric id so the
  ranking join reaches it). Only the tracked SKU's own sponsored slots are tied back.
  Ported from the WM SOV tool's sponsored-variant name matching. **New runs only.**
- **Orphaned-run recovery.** A worker killed mid-run (OOM on the ~2 GB droplet) left
  its run stuck `running`, which made `enqueue_monitoring` skip the group every slot
  (so a scheduled run silently never fired). `ci_jobs.reclaim_orphaned_runs` (called
  at `worker.main` startup) marks any leftover `running` run as `error`, unblocking
  the queue. Assumes one worker (see §6). This is a *resilience* fix — the root cause
  is RAM; resize to ~4 GB for reliability.
- **"Latest run" shows Central fire-time even on failure.** New
  `ci_analysis.format_run_time_cst` (UTC→CST, DST-correct); `_run_when_cst` uses the
  start/enqueue time, not `finished_at`.
- **CI "Daily Monitoring" rename** (was "Monitoring Setup") — nav + page + cross-link.
  Route names unchanged (`ci_monitoring_home`).
- **User-facing "scraping" → "extracting data"** across CI templates (running-run
  status, config hint, help). Internal names (`ci_scraper`, `scraped_at`) unchanged.
- **CI snapshot PDF polish:** page breaks after the config summary and after Search
  Ranking; more spacing around the Overall Search Ranking table; product grid in
  "What this group tracks" left-aligned with breathing room above.
- **Admin consolidated.** New read-only **User Activity** screen (`/admin/activity`,
  `admin_activity.html`) rolls every admin table into collapsible native `<details>`
  sections (CSP-safe, no JS): Messages (open by default, even when empty), Users,
  Items Scored, Copy Created, Image Sets Created (empty — feature not built), CI
  Snapshots Ran, CI Monitoring Scheduled. The **Admin rail is now just User Activity
  + System Activity** (`/admin/system-activity`, a placeholder stub to build out
  later); the individual per-table screens still exist as routes (User Activity links
  to the message thread view) but are unlinked from the nav. Retired the per-table
  rail count context vars (topbar message + new-user badges unaffected). New admin
  data helpers: `ci_jobs.{count,list}_snapshot_runs`,
  `ci_config.{count_monitoring_groups,list_monitoring_groups_admin}`.
- **Dashboard personalized + real KPIs.** Topbar breadcrumb name removed on the
  dashboard; the Portfolio header shows the signed-in user (was the demo agency
  name). The four KPI cards are now real per-user unique-product counts, each with a
  this-month figure: **Products managed** (scored ∪ copy, item-id deduped), **PDP's
  scored**, **PDP's copy created**, **PDP's images created** (0 until built). Helpers
  `jobs.count_managed_products` / `jobs.count_scored_products` /
  `copy_jobs.count_copy_products`, all with an optional `since` (ISO date) for the
  monthly figure. **Note:** "scored/copy created" counts a PDP once it's been
  *submitted* to that pipeline (any status), consistent with "products managed"; the
  user may later want *completed*-only — a one-line status filter per helper.
- **Still pending (carried to next session):** the dashboard **"brands · products"
  subtitle line** — see §11.

**Session 2026-08-24 #1 (all live on main; 7 commits `2759bbe`..`5eb45ff`).**
- **Contact Us in-app messaging** — two-way threaded support (user threads +
  category, admin inbox, replies, close/reopen), unread badges in topbar + rail
  for both sides. New `app/messages.py`, tables `message_threads`/`messages`,
  templates `contact_home`/`contact_thread`/`admin_messages`, `_inject_message_context`.
- **CI snapshot PDF** now includes the **SoS stacked-bar chart** and, under Overall
  Search Ranking, the **placement-map grid** (both reportlab shapes).
- **Placement map** on the snapshot page + PDF: each brand's overall avg rank lit
  on a page-1 result grid (mine red, competitors ink, ties split, exact avg on
  tile). `ci_analysis.build_rank_placement_map`.
- **Tracked-product main images** in "What this group tracks" (page grid + PDF
  thumbnails), mine-first, with breathing room. Worker caches each product image
  once (`ci_images.py`, `worker._cache_ci_product_images`), served same-origin from
  `/media/ci-product/<id>` (CSP `img-src 'self'`). **Note:** existing groups show
  placeholders until their next run caches images (I hand-cached the "Tabasco
  Original Hot Sauce" group's 4 items live on 2026-08-24).
- **Schedule for monitoring** button on snapshot cards (clones the set into a
  monitoring group + baseline run).

**Session 2026-08-23 (all live on main).** Focused on the CI **One-Time Snapshot**
results page + UX polish:
- **Rebuilt the snapshot results page** into five sections (see §1 for the order
  and semantics). New aggregations `snapshot_brand_avg_rank`,
  `snapshot_rank_by_keyword_brand`, `snapshot_share_by_keyword` in `ci_analysis.py`;
  page + PDF share `pages._snapshot_data()`.
- **Share-of-shelf stacked bar chart** (CSS/HTML, CSP-safe, no library): segments
  are the table's **organic/sponsored share %** (raw counts are organic-heavy and
  mislead); bars fill the plot width, are labeled with total-share %, and
  bottom-align via a fixed-height `.sos-col-plot` (so a wrapping brand name can't
  lift a bar). Styles: `.sos-*`, `.ci-summary`, `.header-actions` in `workspace.css`.
- **CI snapshot PDF now mirrors the page** (`build_ci_snapshot_pdf`, keyword-only
  args) — summary + both ranking tables + both share tables; chart omitted.
- **Button-contrast fixes:** `wbtn-primary` buttons were being restyled to
  low-contrast text by `.ci-periods a`; moved them to the new **`.header-actions`**
  wrapper (Download PDF on snapshot + View results on the config header; View
  Monitoring header de-inlined). See §9.
- **UX:** subtitle **flashes while scraping** (same cue as PDP scoring); **item-URL
  fields autofill** `pdp.WALMART_IP_PREFIX` (`https://www.walmart.com/ip/`) on PDP
  scoring/copy + CI product so the user only appends the number (`collect_items`
  now requires an item number and silently skips a bare prefix; see §9); CI
  **keywords accept a comma-separated list** (add several at once, IDOR-guarded
  route, note in the form).

Done earlier (kept for context): worker install; attribute extraction;
key-feature extraction; keyword coverage Phase 1 + category cache; main-image
white-bg check; admin screens; PDF export; HTTPS/cache-busting fixes;
**PDP Copy Content Creation** (AI copy rewrite — the generation half of the AI
pass; `app/copygen.py`, `app/copy_jobs.py`, `copy_items` table, worker two-phase
fetch→generate, results with projected-score delta, scoring cross-link).
Also this cycle (2026-08-22, all live on main): **copy CSV cap 200→100** +
Imagery card copy; **worker schema-race fix** (`db.ensure_schema`, see §9); **copy
results PDF export**; **admin "Copy created" screen** (`/admin/copy`).
**Competitive Intelligence** shipped end-to-end this cycle: built the whole
feature (7 `ci_*` tables, config CRUD, search scraper, worker CI queue, 3×/day
monitoring timers, analysis + dashboards); then **restructured into 3 menus**
(One-Time Snapshot / Monitoring Setup / View Monitoring) with per-mode groups and
two CI PDF exports; **reorganized the rail** (Dashboard / Content Studio / CI);
and fixed brand attribution — **numeric item id parsed from the card URL** (the
`data-item-id` is opaque) plus a **brand-name fallback so sponsored slots attribute**,
with **brand-level Search Ranking incl. competitors** and the page-1 placement
count shown. Also tweaked URL-field hint copy ("…with item number at the end").

1. **AI pass — remaining qualitative half (needs Claude + `ANTHROPIC_API_KEY`).**
   The **copy rewrite** half now ships (see above). Still open: keyword
   *quality*/placement judgment folded back into *scoring*, and **vision** for
   infographic/lifestyle image quality. Use Claude (see the `claude-api` skill for
   current model IDs; note `temperature` is removed on Opus 5/4.8 — get
   determinism from output caching, not temp). Also: a human "approved" gate on
   the discovered keyword set (today top-N auto-approved); smarter seed derivation.
   **Copy-gen Phase 2 next-ups:** cache generated copy by content hash +
   "Regenerate"; prompt-cache the stable prefix; PDF/export of the rewrite;
   optional inline editing of the generated copy.
2. **Attribute completeness %** — today it's a raw count proxy; wire a
   per-category expected-attribute schema to make it a true % (and re-enable the
   Attributes dimension when ready — it's paused, not removed).
3. **Competitive benchmarking** — score top-N competitors for the item's head
   terms and show the gap to the category leader.
4. **Other nav screens** — PDP Image Set Creation is the only remaining
   placeholder (`href="#"`) under Content Studio. (PDP Copy Content Creation and
   all three Competitive Intelligence flows are built; PDF export is done for CI.)
   **CI next-ups:** surface the `is_new_sku` flag (already captured) as a
   new-competitor-SKU alert; competitive benchmarking on the CI data (gap to the
   category leader per keyword); optional CSV export; richer rank trends as
   monitoring accumulates multi-day history; consider a per-keyword page-1 depth
   cap (today the scraper takes all cards the item-stack yields, ~50/keyword).
5. **Nice-to-haves:** retry `blocked` items, a scoring history view.
6. **CI/infra maintenance:** the Actions runs warn that `actions/checkout` and
   `actions/setup-python` still target the **deprecated Node 20** (GitHub is
   force-running them on Node 24 for now). Bump those action versions in a small
   PR before a runner change breaks the pipeline. (The **View-Monitoring page** and
   the **monitoring PDF** were rebuilt 2026-08-25 to mirror the snapshot layout plus
   trend lines — see the session note below.)
7. **Snapshot ranking semantics to keep in mind:** "Overall Search Ranking" is a
   two-stage average (avg per keyword, then across the terms a brand placed on) so
   it reconciles with the per-keyword "Search Ranking" table; absent terms are
   excluded, not penalized. Per-keyword "Share of Digital Shelf" uses **each
   keyword's own slots** as the denominator (rows sum to ~100% incl. "Other").

---

## 8. Local development

```bash
cd ~/Desktop/ClaudeStuff/ecomm-copilot-clean
.venv/bin/pip install -r requirements-dev.txt   # playwright, Pillow, reportlab
.venv/bin/ruff check . && .venv/bin/python -m pytest -q
```

- Local `.env`: `SESSION_COOKIE_SECURE=false` (session cookie over
  `http://localhost`); `DATABASE_URL` empty → local `app.db` (gitignored);
  `ADMIN_EMAILS` unset locally → no admins (set it in a test to exercise admin).
- Preview server: Browser-pane `preview_start` with config `ecomm-copilot-preview`
  (port 5050). **Templates are cached — restart the preview server after editing
  a `.html`.** CSS/JS are static. (Note: the public surface is near-black, so
  screenshots of dark sections can look blank — verify via `read_page`/text.)
- Live browser fetch / keyword mining / white-bg can't run from the Mac (Walmart
  blocks it, no local Xvfb). Test parsing/scoring with fixtures; validate live on
  the droplet over SSH, e.g.:
  `ssh droplet-deploy 'cd /home/deploy/apps/ecomm-copilot && env DISPLAY=:99 venv/bin/python -c "from app.fetch import fetch_pdp; r=fetch_pdp(\"https://www.walmart.com/ip/10294528\",\"10294528\"); print(r.title, r.main_image_white_bg)"'`

---

## 9. Gotchas learned (save yourself the debugging)

- **Strict CSP** (`script-src 'self'`): no inline scripts/handlers. Per-screen JS
  is an external file under `/static/js`, loaded via the `scripts` block.
- **Static cache-busting:** nginx serves `/static` with `expires 30d`. Reference
  assets in templates via `static_url('…')` (context-processor helper), **never**
  raw `url_for('static', …)` — `static_url` appends `?v=<mtime>` so edits reach
  users. Symptom if you forget: a deployed CSS change needs a hard refresh.
  (Favicons are cached even more aggressively — expect a hard refresh there.)
- **CI installs pinned `requirements-dev.txt`** — don't let tool versions float;
  new deps must pass `pip-audit` or CI blocks the deploy.
- **Walmart bot block:** direct `requests` → block page; only headed Chrome under
  Xvfb gets through. Autocomplete (typeahead API) is plain HTTP and works.
- **Deploy host key:** pin the **ECDSA** fingerprint, not ed25519.
- **Root on the droplet:** deploy sudo password is lost — DO web Console for root
  steps (`passwd deploy` there to reset if desired). SSH as `deploy` is
  passwordless (key), so day-to-day droplet work doesn't need root.
- **`setup-droplet.sh` vs TLS (fixed):** certbot writes the 443 block into the
  nginx site file in place; the script used to overwrite it every run and drop
  HTTPS (→ `ERR_CERT_COMMON_NAME_INVALID`, serving the default `7bcrfp` cert). It
  now skips the overwrite when a 443 block exists. If you hit the cert error, fix
  (root, DO Console — cert still exists):
  `certbot install --cert-name ecomm-copilot.com --nginx` then
  `nginx -t && systemctl reload nginx`.
- **DB migrations:** `CREATE TABLE IF NOT EXISTS` won't alter an existing table
  and SQLite has no `ADD COLUMN IF NOT EXISTS` — add new columns in `db._migrate`
  (checks `PRAGMA table_info`). New *tables* can go straight in `_SCHEMA`.
- **Worker ensures its own schema:** `db.ensure_schema(conn)` (idempotent
  `_SCHEMA` + `_migrate`) is called by BOTH `init_db` (web) and `worker.connect()`.
  This exists because on the copy_items deploy the worker restarted **before** the
  web app created the table and crashed with `no such table: copy_items` (it
  self-healed after one systemd restart). Don't reintroduce a dependence on the
  web app initializing the DB first — new tables are safe for the worker now.
- **`_row_view` in `routes/pages.py`** shapes scored_items rows for the
  results template/JSON — add any new column there too, or it won't render
  (bit us with `title`).
- **Concurrent sessions:** avoid two chats committing in this folder at once —
  they race.
- **`.ci-periods a` restyles anchors:** the period-pill rule (`.ci-periods a`,
  specificity 0,1,1) beats `.wbtn-primary` (0,1,0) and forces low-contrast text
  onto a primary button's dark fill. Put `.wbtn` header buttons in **`.header-actions`**,
  not `.ci-periods` (which is only for the View-Monitoring period pills). This bit
  us three times (Download PDF, View results, View-Monitoring header).
- **Item-URL fields autofill a prefix:** `pdp.WALMART_IP_PREFIX` prefills the URL
  inputs and `intake.js` keeps a matching `URL_PREFIX` copy (keep them in sync).
  `pdp.collect_items` now **requires an item number** — a URL that is just the
  prefix (an untouched autofill row) is skipped silently; an edited-but-numberless
  URL is a reject. So item-less URLs are no longer accepted for scoring/copy.
- **CI snapshot page ↔ PDF:** both render from `pages._snapshot_data()`. When you
  add or reshape a snapshot section, update that helper (and `build_ci_snapshot_pdf`)
  or the page and PDF drift.
- **Message read tracking is by *message id*, not timestamp:** `message_threads`
  stores `user_last_read_msg_id` / `admin_last_read_msg_id`; a thread is unread for
  a side when a message from the *other* side has a larger id. This was a
  deliberate fix — a timestamp compare (`created_at > last_read_at`) misses a reply
  created in the *same second* as a read (`datetime('now')` is 1-second resolution),
  so unread badges would silently not appear. Don't switch it back to timestamps.
- **Product images are worker-cached, so they lag first use:** a group shows image
  placeholders until a run caches them (`worker._cache_ci_product_images` fetches
  each uncached product's PDP once). To backfill without a full re-run, cache
  directly on the droplet, e.g.:
  `ssh droplet-deploy 'cd /home/deploy/apps/ecomm-copilot && env DISPLAY=:99 venv/bin/python -c "from app.fetch import fetch_main_image_url; from app import ci_images; u=fetch_main_image_url(\"https://www.walmart.com/ip/<ITEM>\",\"<ITEM>\"); print(ci_images.cache_product_image_from_url(\"<ITEM>\", u))"'`
  Served from `/media/ci-product/<id>` (same-origin; CSP already allows `img-src 'self'`).
  The `sqlite3` CLI is **not** installed on the droplet — inspect the DB with
  `venv/bin/python -c "import sqlite3; ..."` instead.
- **CI ad capture needs the residential proxy, and it's metered (session 6):**
  Walmart serves headline/video ads only to residential IPs. `WALMART_PROXY_*` in the
  droplet `.env` (live Oxylabs) makes `ci_scraper.scrape_keyword_page` route through
  it (config-gated: unset → direct scrape, no ads). It bills per-GB and runs on
  **every** CI scrape, incl. the 3×/day monitoring timers. To check the exit is
  residential: `ssh droplet-deploy 'set -a; . /home/deploy/apps/ecomm-copilot/.env; set +a; curl -s -x "$WALMART_PROXY_SERVER" -U "$WALMART_PROXY_USERNAME:$WALMART_PROXY_PASSWORD" https://ip.oxylabs.io/location'`.
- **"Press & Hold" captcha renders in an IFRAME:** a PerimeterX bot-challenge fires
  intermittently *during ad capture* (after the load-time block check). Its text
  isn't in the main-page body (it's in an iframe), so `ci_scraper.
  _challenge_overlay_present` scans **frame URLs + frame text** too; a challenged
  capture **skips the creative screenshot** (count/brand kept, no marred image) and
  **never touches the captcha** (per the no-CAPTCHA rule). Marred creatives already
  stored can be cleaned by nulling `ci_ad_units.image_path` for the run + deleting
  `media/ci_ads/<run>_*.jpg`.
- **Deploy restarts the worker → orphans an in-flight CI run** (reclaim marks it
  `error`). Before pushing while runs may be happening, check for an active run first
  (see the top-of-file "Deploy caution" one-liner).
- **Recoloring a logo's text when the ring's own shading is nearly the same
  color (session 7):** don't try to protect the ring by *position* (a bounding
  box or circle) — any fixed-radius margin either leaves a decorative
  accent-shape un-recolored (looks like a hole punched in the letters) or, if
  tightened, eats into the letterform where it intentionally sits close to the
  ring. Classify by **color** instead: sample real pixels to find where the
  letter's dark fill and the ring's darkest shadow actually diverge in HLS
  lightness (here: letters ≤0.13, ring shadow ≥0.15 — a real but narrow gap),
  threshold on that, and use **zero dilation** on the protected zone (any
  margin re-opens a notch where the letterform intentionally sits close to the
  ring) — clean up stray antialiased pixels with a small closing on the
  recolor mask instead. Reusable script: `scripts/recolor_wordmark.py`. See
  §12 for the full story.
- **Templates/CSS edits need a dev-server restart to appear** (`python
  app.run()` doesn't set `TEMPLATES_AUTO_RELOAD`, so Jinja's compiled-template
  cache goes stale) — a browser refresh alone won't show the change. Swapping a
  static *file* (an image, unchanged filename) does not need a restart —
  `static_url()`'s mtime-based cache-buster handles that.

---

## 10. References

- Memory: `project_ecomm_copilot` (auto-loaded) tracks live status.
- WM scraper (fetch method + Xvfb precedent + keyword discovery source):
  `~/Desktop/ClaudeStuff/WM Dot Com Update` — `pdp_scraper.py`,
  `discover_keywords.py`, `score_content.py`, and its `README.md` (xvfb unit).

---

## 11. Brand capture + dashboard "brands · products" subtitle — DONE + DEPLOYED

**Status: live on main and deployed (2026-08-25/26).** The §7 "Session 2026-08-26"
note has the current summary (incl. the Scoring-form field removal and the prod
backfill); the detail below is the original build for reference. Both halves shipped:

**1. Capture the brand when scraping.** `fetch._extract_brand` reads
`product.brand` from `__NEXT_DATA__` (handles the plain-string and nested
`{"name": …}` shapes; empty when absent). `PdpRecord` gained a `brand` field
(`scoring.py`); the worker passes `pdp.brand` into `jobs.save_result` and
`copy_jobs.save_current_copy`.

**2. Capture the brand the user enters at intake.** The **Copy** intake form
(`pdp_copy.html`) has an optional batch-level **Brand** field (above step 1;
`.brand-field`/`.brand-input` in `workspace.css`); the route reads it via
`pdp.clean_brand` (trim + 120-char bound, blank→None) and stores it on every
enqueued row. **The Scoring intake has no brand field** (removed 2026-08-25 at the
user's request) — scored items get their brand only from the PDP on fetch. The
scoring→copy cross-link still carries any brand forward from the scored row.

**Reconciliation rule (important):** the **user-entered brand wins**. The worker
fills the scraped brand only where the column is still blank —
`brand = COALESCE(NULLIF(brand, ''), ?)` in both save functions — so a deliberate
user label is never overwritten by Walmart's PDP value.

**Storage:** nullable `brand TEXT` on **both** `scored_items` and `copy_items`
(added to `_SCHEMA` and idempotently in `db._migrate`; existing rows stay NULL until
re-run). Not added to `_row_view` — brand doesn't render on the results screens.

**Count + subtitle:** `jobs.count_managed_brands(conn, uid, since=None)` =
`COUNT(DISTINCT LOWER(TRIM(brand)))` across `scored_items ∪ copy_items` (case-insensitive
so "Tabasco"/"TABASCO" don't double-count; NULL/blank excluded). The dashboard route
overrides `view_model["agency"]["subtitle"]` to
`f"{brands} brands · {products} products · As of {signup}"` where products reuses
`count_managed_products` and `signup` is `g.user["created_at"]` formatted by
`_format_signup_date` (→ e.g. "Aug 24, 2026"). "Walmart" is dropped. Verified live in
preview reading `0 brands · 0 products · As of Aug 24, 2026`.

**Follow-ups (optional):** existing rows have `brand = NULL` until re-scored, so the
count starts low and grows (accepted). A one-off droplet re-fetch backfill is
possible but not required. The `fixtures.get_dashboard()` demo subtitle string is now
dead for the real page (route always overrides it) but left in place.

---

### Original spec (kept for reference)

Context: prior session personalized the dashboard header and made the four KPI cards
real (see §7 session #2). This was the *remaining* change to the line **above** those
cards — the `<p class="subtitle">` under the Portfolio header, which used to render
demo text: `15 brands · 148 products · Walmart · week of Aug 10`
(`fixtures.get_dashboard()["agency"]["subtitle"]`).

**What the user asked for, exactly:**
1. **Brands** = the number of distinct brands the signed-in user has *scored, created
   copy for, or created creative image sets for*.
2. **Products** = the number of distinct products across the same three activities —
   this is the same figure as the "Products managed" KPI
   (`jobs.count_managed_products(db, uid)`), so reuse it.
3. **Remove "Walmart"** from the line.
4. **Date** → `"As of <signup date>"` where the date is when the user signed up
   (`g.user["created_at"]`, a UTC `YYYY-MM-DD HH:MM:SS` string — format it, e.g.
   `As of Aug 20, 2026`).
   So the line becomes roughly: `<N> brands · <M> products · As of Aug 20, 2026`.

**Agreed approach for brands (user chose "capture the real brand going forward"):**
Scored/copy items do **not** store a brand today (the tables keep only item id, url,
title; `result_json` has no brand). So:
- **Extract the brand during fetch.** Walmart's PDP `__NEXT_DATA__` exposes the brand
  at `props.pageProps.initialData.data.product.brand` (verify the exact key against a
  live PDP — `fetch.py` already reads `product.name` from the same object). Add a
  `brand` field to `PdpRecord` (`app/scoring.py`) and populate it in
  `fetch._load_pdp_data` / `fetch_pdp`.
- **Store it.** Add a nullable `brand TEXT` column to **both** `scored_items` and
  `copy_items` via `db._migrate` (PRAGMA table_info guard — SQLite has no ADD COLUMN
  IF NOT EXISTS; see §9). Write it where the worker saves the fetched record
  (`jobs.save_result` for scoring; `copy_jobs.save_current_copy` for copy). Also add
  it to `_row_view` in `routes/pages.py` if it needs to render anywhere (§9 gotcha).
- **Count it.** Add `jobs.count_managed_brands(conn, user_id)` mirroring
  `count_managed_products` but `COUNT(DISTINCT brand)` across `scored_items` ∪
  `copy_items` (union creative/image-set table in once that ships), excluding NULL/''.
- **Expectation:** existing rows have `brand = NULL` until re-scored, so the brand
  count starts low and grows — this is understood/accepted. (A one-off re-fetch
  backfill on the droplet is possible but not required.)

**Where to wire it:** the dashboard route (`pages.dashboard`) already overrides
`view_model["agency"]["name"]` and rebuilds `view_model["kpis"]`. Override
`view_model["agency"]["subtitle"]` there too, e.g.
`f"{brands} brands · {products} products · As of {signup_str}"`.

**Also still open from earlier (unchanged):** PDP Image Set Creation is still a
placeholder (`href="#"`); the "PDP's images created" KPI and the creative side of
these brand/product counts stay 0 until that feature is built. The dashboard's
"Products losing ground" table and the remaining fixture bits are still demo data.

---

## 12. Session 2026-09-30 — DISCOtech rebrand (committed, not yet pushed)

**Status: visual rebrand complete, verified locally (252 tests pass),
committed to `main` locally.** Touched ~30 templates/CSS/Python files, deleted
2 (old logo/favicon PNGs), added 3 (the final logo/favicon assets) + the
`scripts/` directory. **Not yet pushed** — decide on that first (see the
top-of-file banner).

**Scope agreed with the user:** full rebrand of name/logo/colors/typography/copy
*in the app and docs only*. The GitHub repo name, the droplet's systemd units
(`ecomm-copilot.service`, `ecomm-copilot-worker.service`), the nginx site, env
var names, and the domain (`ecomm-copilot.com`) are all **deliberately
untouched** — that's a separate, later pass to do together with the domain
swap, since it touches shared production infra (see §2/§9). `deploy/DEPLOY.md`
and the systemd-unit comments in `worker.py`/`enqueue_monitoring.py` still say
"ecomm-copilot" on purpose — they describe what's actually running.

### What changed

**1. Text rename.** "ecomm-copilot" → "DISCOtech" across every template
`<title>`, alt text, and visible copy (bulk sed on the common
`— ecomm-copilot{% endblock %}` title suffix, plus a few one-off strings:
`signin.html` "New to...", `contact_thread.html` "...team"). Old tagline "Your
eCommerce Team, Amplified." → "Your eCommerce CoPilot." (landing `<h1>` +
`_rail.html` tagline + footer). `README.md`/`CLAUDE.md` headers → "DISCOtech
(ecomm-copilot)" (keeps the real repo/folder name visible since that hasn't
changed yet). Two Python docstrings (`app/__init__.py`, `app/fixtures.py`)
renamed; the systemd-referencing comments were **not** touched (see above).

**2. Color palette (`tokens.css`).** Every CSS custom-property **name** is
unchanged — only the hex **values** moved — so none of the ~400 `var(--x)` call
sites elsewhere in the CSS needed to change. New values: `--black`→Midnight
`#0B1220`, `--graphite`→Navy `#132A52`, `--mid-gray`→Slate `#64748B`,
`--canvas`→Light Gray `#EAEFF7`, plus a few derived neutrals to fill gaps the
named palette didn't cover (`--faint-gray`, `--cool-gray`, `--border`,
`--divider`, `--placeholder`, `--control-border`, `--row-hover`). One **new**
token, `--accent` (Electric Blue `#2E6DFF`), was split out for the handful of
spots that were always brand-identity, not a warning: `.red-rule`, the
active-nav-item dot (`.nav-item.active .mark`), the landing page's step-number
accent (`.step-num.accent`), and "this is my brand" highlighting in the CI rank
map (`.rankmap-*.mine`). **`--signal-red` was deliberately left red** and kept
every other job — validation errors, `status-blocked`/`status-error` badges,
decline deltas, unread/alert dots, destructive-hover, and generic interactive
hover (sortable headers, "add" links, etc.). Rationale: red is the one hue
users already read as "needs attention"; swapping it for a brand color would
quietly make error states less recognizable. `app/static/js/ci_charts.js`'s
hardcoded hex (`MINE`, grid stroke, axis-label fill) were synced to match so
the dependency-free SVG charts don't drift from the CSS tokens.

**3. Logo — the long way round.** The user went through several rounds of
asset deliveries; what's actually in the repo now is the end state. Read this
if the logo ever needs to be regenerated or a defect shows up again:

- **Only one logo asset ships in the app:** `app/static/img/discotech-wordmark.png`
  (2400×655, white text, transparent bg) — used via plain `<img>` in
  `_rail.html`, `landing.html` (header + footer), `signin.html`, `signup.html`,
  all sized by CSS (`.brand-logo { height: 48–52px; width: auto; }`). No SVG
  ships in the repo — the earlier vector approach (outlined `<text>` paths,
  `inline_svg()` Jinja helper) was tried and then abandoned in favor of this
  raster file; `inline_svg()` was removed from `app/__init__.py` again when
  that happened. Don't reintroduce it without reason.
- **Why raster, not vector:** the user's actual source of truth is an
  AI-rendered master image with a richer glossy/glow 3D "disco ball" look than
  hand-coded SVG gradients can reproduce. The clean master lives at
  `~/Desktop/Work - Income/DISCOtech (ecomm-copilot)/Branding/Web-Ready
  Creative/logos/discotech-wordmark-2400.png` (dark-navy text, meant for a
  *light* background — the opposite of what this app's chrome needs).
- **The recolor problem (the hard part).** The app needs white text on dark
  surfaces, but the source only has dark-navy text. A naive "recolor dark
  pixels to white" pass is unsafe because **the ring's own internal shadow
  band is almost the same dark navy as the letters** — several failed
  attempts before landing on the right method:
  - A rectangular column cut to protect the ring left a visible dark triangular
    notch (a decorative accent flanking the ring) biting into the "C" and "t"
    once their surroundings turned white.
  - A padded circle had the same problem — the accent sat inside the padding.
  - Flood-filling connected components (to tell "ring" from "letter" by
    touching-vs-separate) failed because the ring's soft outer **glow**
    (desaturated, low-opacity) forms a continuous alpha>40 bridge all the way
    to the nearby letters, merging them into one component.
  - **What worked:** classify every pixel by its own HLS color, not its
    position. Sampled real pixels to find the dividing line: letter-navy fill
    tops out at **lightness 0.13**; the ring's own darkest shadow starts at
    **lightness 0.15** — a real, if narrow, gap. A pixel is "ring, protect it"
    when `saturation > 0.30 and lightness > 0.14`; everything else opaque gets
    recolored to white. **No dilation** on that protected zone — even 1px
    re-opens a visible notch at the two spots where the letterform
    intentionally almost touches the ring. A small closing (7×7) on the
    *recolor* mask afterward mops up the last handful of antialiased stray
    pixels without that risk. The working script (verified byte-identical to
    the installed asset) is saved at `scripts/recolor_wordmark.py` — re-run it
    against an updated source master if the logo ever changes again, don't
    re-derive this from scratch. It needs numpy/scipy, which aren't app
    dependencies — see the script's docstring.
  - Verify any future regeneration by scanning for stray navy pixels **outside
    a generous ring-centered exclusion circle** (this bit us once — too tight
    an exclusion radius makes the scan blind to the exact defect near the
    ring). Check all four letter-tip contact points: top and bottom horns of
    "C", left edge and top of "t".
- **The favicon's delivered asset was also broken.** The user's
  `favicons/favicon.ico` was cropped from the full lockup+tagline composite,
  not an isolated icon — it showed fragments of "tech" and "...merce Co..."
  bleeding in at the edges. `favicons/favicon-512.png`, however, **was**
  clean. Fix: built a fresh multi-size `.ico` (16/32/48/64) with Pillow
  directly from `favicon-512.png`, not from the delivered `.ico`. Both files
  now live in `app/static/img/` (`favicon.ico`, `favicon-512.png`); linked via
  two `<link rel="icon">` tags in `base.html`/`public_base.html`.
- **Three more asset folders surfaced in `~/Downloads` mid-session that are
  NOT used and should not be used:**
  - `DISCOtech_vector_logo_rebuild/` — byte-identical to a vector file already
    evaluated and abandoned earlier in the session. Not a new fix.
  - `DISCOtech_web_assets_fixed_v2 2/` and `.../fixed_v2 3/` — attempt to fix
    the favicon/crop issues but introduce **new** problems: visible
    noise/fringing around the glow (same bad-cutout pattern as one of the
    earlier flawed ChatGPT exports), washed-out low-contrast letters, and a
    sliver of the tagline text bleeding into the bottom of the wordmark crop.
    Confirmed by direct inspection — don't switch to these without asking the
    user to regenerate them properly first.

**4. Landing page copy + spacing.** `.hero` top padding `96px → 48px`
(`public.css`) to tighten the gap under the sticky header. The descriptive
sub-paragraph ("See which listings are losing ground…") was replaced with a
short brand tagline, styled to match the actual gradient treatment from the
logo lockup's SVG source (new `.hero-tagline` class: bold, uppercase,
`letter-spacing: 0.14em`, text filled with the same 4-stop
cyan→blue→violet→magenta `linear-gradient` via `background-clip: text`, not
plain gray body text).

**5. Cleanup.** `git rm`'d the old `ecomm-copilot-logo.png` and `favicon.png`
(confirmed unreferenced first). Removed several now-superseded intermediate
SVG files from earlier in the session (never committed, so plain `rm`).

### Verification

All done against the local dev server (`.claude/launch.json` → `ecomm-copilot`,
port 5001; **note:** `ecomm-copilot-preview` on port 5050 may be in use by
another session — use the `ecomm-copilot` entry or free the port). Checked the
landing page, sign-in/sign-up, and the authenticated dashboard/rail at mobile
(375px), narrow desktop (560–900px), and full desktop (1280px) widths. A
throwaway local account exists in the dev DB from testing:
`rebrand-check@example.com` / `TempPass!2345` — fine to leave or delete.

**Static-asset note:** template/CSS/Python edits need a dev-server **restart**
to show up (`TEMPLATES_AUTO_RELOAD` isn't forced on, so Jinja caches
compiled templates) — a plain browser refresh is not enough after editing a
`.html` or `.py` file. Swapping a static image file (like the logo PNG) does
**not** need a restart; `static_url()`'s `?v=<mtime>` cache-buster handles that
on its own.

### Commit message used

```
Rebrand to DISCOtech: logo, color palette, and landing copy

Visual-only rebrand — name/logo/colors/typography/copy change in the app
and docs. Repo name, droplet services, domain, and env vars are untouched
on purpose; that's a separate pass alongside the eventual domain swap.
```

Single commit on `main`, local only — see `git log -1` for the hash; not yet
pushed.

### Next session should probably

1. **Decide on pushing/deploying.** Pushing to `main` auto-deploys (see §2/§9
   "Deploy caution") — check for an active CI run first if deploying.
2. If the result still isn't quite right anywhere, the exact recolor
   parameters are documented above — don't start over from scratch.
3. Whenever the domain/repo rename happens: update `deploy/DEPLOY.md`, the
   systemd unit names, nginx site config, GitHub repo name, and the
   `worker.py`/`enqueue_monitoring.py` comments together, in one coordinated
   pass (see the "Scope agreed" note above for why these were held back).
4. Nothing else from §7's roadmap changed this session — it's all still open.
