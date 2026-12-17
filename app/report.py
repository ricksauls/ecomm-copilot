"""Assemble the data for a Business Performance Report.

One report covers a single monitoring brand (a CI group) over one completed
period, built entirely from data the dashboard and Insights already compute:
search ranking + share of digital shelf (``app.ci_analysis``) and content
readiness (``app.jobs``). :func:`assemble_business_report` returns one plain
dict that both renderers — :mod:`app.report_pdf` and :mod:`app.report_pptx` —
consume unchanged, so the two outputs can never drift in substance.

Deliberately excluded (the app captures neither, and the agency example we
mirror showed them as N/A): ratings & reviews, and all secondary / below-the-
fold content (brand story, comparison charts, product video). The scorecard is
primary content only (see :data:`app.jobs.PRIMARY_DIMENSION_ORDER`).

This module is request- and worker-safe: it takes an open connection, a user id,
an already-ownership-validated group row, and a validated period key, and never
touches Flask ``g`` / ``request`` / ``url_for``. The scheduling worker (PR B)
calls it the same way the on-demand route does.
"""

import logging
import os
from datetime import UTC, datetime

from app import (
    ci_analysis,
    ci_config,
    ci_images,
    item_keywords,
    jobs,
    portfolio_perf,
    tracking,
)

logger = logging.getLogger(__name__)

# Content-readiness grade bands. "Good" is pinned to the same strong-content
# target the Opportunities list and Performance tab use (jobs.READINESS_STRONG_MIN,
# currently 80), so a product the app flags green in one place reads "Good" here.
_GRADE_BANDS = (
    (90, "Excellent", "good"),
    (jobs.READINESS_STRONG_MIN, "Good", "good"),
    (60, "Needs Attention", "warn"),
    (0, "Critical", "bad"),
)


def grade(score) -> dict:
    """Map a 0-100 content score to ``{label, tone}`` (tone: good|warn|bad).

    ``None`` (an unscored dimension) yields a muted n/a so a scorecard row still
    renders. The bands are checked high-to-low; the first threshold met wins.
    """
    if score is None:
        return {"label": "n/a", "tone": "muted"}
    for threshold, label, tone in _GRADE_BANDS:
        if score >= threshold:
            return {"label": label, "tone": tone}
    return {"label": "Critical", "tone": "bad"}


def _delta(value, *, lower_is_better: bool = False, unit: str = "pts") -> dict:
    """Shape a period-over-period delta for display: ``{display, dir}``.

    ``dir`` is up|down|flat for coloring (up = improved). ``lower_is_better``
    flips the sense for rank, where a negative numeric change (moved toward #1)
    is an improvement. A ``None`` delta (no prior period) yields ``display=None``.
    """
    if value is None:
        return {"display": None, "dir": "flat"}
    improved = (value < 0) if lower_is_better else (value > 0)
    worsened = (value > 0) if lower_is_better else (value < 0)
    direction = "up" if improved else ("down" if worsened else "flat")
    mag = abs(value)
    # Drop a trailing .0 so whole numbers read cleanly ("2 pts", not "2.0 pts").
    mag_str = f"{mag:g}"
    sign = "↑" if improved else ("↓" if worsened else "→")
    return {"display": f"{sign} {mag_str} {unit}".strip(), "dir": direction}


def _mine_rows(rows: list[dict]) -> list[dict]:
    """The caller's own-brand rows from a mixed mine/competitor result set."""
    return [r for r in rows if r.get("type") == "mine"]


def _avg_trend(mine_rows: list[dict]) -> dict:
    """Collapse the mine rows' per-period ``trend``/``trend_dates`` into one averaged
    line on a shared period axis, so the summary/rank charts plot a single "my
    portfolio" series (mirroring the headline KPI's mine-average). A period a brand
    didn't measure is simply absent from its row's trend, so it's averaged over
    whatever brands did have a reading. Returns ``{dates, values}`` oldest→newest."""
    agg: dict[str, list[float]] = {}
    order: list[str] = []
    for r in mine_rows:
        for d, v in zip(r.get("trend_dates", []), r.get("trend", []), strict=False):
            if v is None:
                continue
            if d not in agg:
                agg[d] = []
                order.append(d)
            agg[d].append(v)
    return {"dates": order,
            "values": [round(sum(agg[d]) / len(agg[d]), 1) for d in order]}


def _placement_slot(value) -> int | None:
    """The page-1 grid slot (1..48) an average rank lands in — nearest whole
    position, clamped to the grid. ``None`` when there's no rank to place. Shared by
    the per-item placement grids so both renderers mark the same cell as the data
    layer intends (the brand-card equivalent is ``report_pdf._brand_placement_marker``)."""
    try:
        return max(1, min(48, int(float(value) + 0.5)))
    except (TypeError, ValueError):
        return None


def _tracked_rank_detail(conn, user_id, mine_brands, period) -> dict:
    """Per-item avg search rank + the tracked-keyword union for the Search Rank
    slide's Tracked Products / Tracked Keywords tables (the per-item tracking view),
    over the same window the rank trend spans (the last TREND_PERIODS periods).

    Products are best-rank-first with unranked items (no reading in the window) last;
    keywords are the de-duplicated union across those items, sorted alphabetically so
    the list is stable regardless of item order. This is sourced from per-item tracking
    (``portfolio_rank_readings`` / ``portfolio_keywords``), so individual SKU ranks give
    product-level detail under the slide's brand-level headline rather than summing to
    it exactly.

    Each product also carries its cached ``image_path`` (digit item ids only — the
    cache guards against non-numeric ids) and its placement ``slot`` so the per-item
    placement slides can render a product thumbnail and mark the right grid cell."""
    start = ci_analysis.period_bounds(period, ci_analysis.TREND_PERIODS - 1)[0]
    end = ci_analysis.period_bounds(period, 0)[1]
    items = portfolio_perf.tracked_items_with_readings(
        conn, user_id, f"{start} 00:00:00", f"{end} 23:59:59", brands=mine_brands)
    products = [{"name": it["name"], "item_id": it["item_id"], "avg_rank": it["avg_rank"],
                 "slot": _placement_slot(it["avg_rank"]),
                 "image_path": (ci_images.product_image_path(it["item_id"])
                                if ci_images.has_product_image(it["item_id"]) else None)}
                for it in items]
    # Best (lowest) rank first; unranked items sink to the bottom of the table.
    products.sort(key=lambda p: (p["avg_rank"] is None, p["avg_rank"] or 0.0))

    kw_map = item_keywords.list_keywords_by_item(conn, user_id, [it["id"] for it in items])
    seen, keywords = set(), []
    for it in items:
        for row in kw_map.get(it["id"], []):
            k = (row["keyword"] or "").strip()
            if k and k.lower() not in seen:
                seen.add(k.lower())
                keywords.append(k)
    keywords.sort(key=str.lower)
    return {"tracked_products": products, "tracked_keywords": keywords}


def _item_share_detail(conn, user_id, mine_brands, period) -> dict:
    """Per-item Share of Page 1 with organic/paid placement counts, for the per-product
    share slide. Over the same TREND_PERIODS window as the rank detail: ``share`` is the
    item's page-1 slots as a two-decimal percentage of the whole page-1 shelf, split into
    earned (organic) and sponsored (paid) placement counts (organic + paid = held slots).
    Highest-share first, so the strongest products lead the slide; carries each item's
    cached image for the product thumbnail."""
    start = ci_analysis.period_bounds(period, ci_analysis.TREND_PERIODS - 1)[0]
    end = ci_analysis.period_bounds(period, 0)[1]
    items = portfolio_perf.tracked_items_with_readings(
        conn, user_id, f"{start} 00:00:00", f"{end} 23:59:59", brands=mine_brands)
    cards = []
    for it in items:
        held = it["item_slots"]
        # Sponsored can't exceed the slots the item holds; clamp so organic stays ≥ 0
        # even if split and blended sums disagree on a partially-migrated window.
        paid = min(it["sponsored_slots"], held)
        cards.append({
            "name": it["name"], "item_id": it["item_id"],
            "image_path": (ci_images.product_image_path(it["item_id"])
                           if ci_images.has_product_image(it["item_id"]) else None),
            "share": round(100 * held / it["total_slots"], 2) if it["total_slots"] else None,
            "organic": held - paid, "paid": paid,
        })
    cards.sort(key=lambda c: (c["share"] is None, -(c["share"] or 0.0)))
    return {"item_shares": cards}


def _period_metric_trend(conn, user_id, brands, period, score_fn) -> dict:
    """A conversion-metric trend over the last :data:`ci_analysis.TREND_PERIODS`
    periods, one point per period at its closing state (``score_fn`` evaluated with
    ``as_of`` = the period end). Independent of CI scrape data — the period axis is
    just date math — so the Conversion Drivers charts populate even without a
    completed CI period, skipping periods where the metric had no reading yet.
    ``score_fn(conn, user_id, brands, as_of=...)`` returns a dict with an ``avg``.
    Oldest→newest."""
    values, dates = [], []
    for i in range(ci_analysis.TREND_PERIODS - 1, -1, -1):
        end = ci_analysis.period_bounds(period, i)[1]
        stats = score_fn(conn, user_id, brands, as_of=f"{end} 23:59:59")
        if stats["avg"] is None:
            continue
        values.append(stats["avg"])
        dates.append(ci_analysis.period_label(period, i))
    return {"dates": dates, "values": values}


def _product_views(products) -> list[dict]:
    """Tracked-product rows for the report, mine-first, with the cached image path.

    Unlike the route helper of the same name, this carries only ``image_path``
    (the cache file the PDF embeds) — no ``url_for`` — so it works in the worker
    without an app/request context. A product with no cached image gets ``None``.
    """
    products = sorted(products, key=lambda p: 0 if p["brand_type"] == "mine" else 1)
    views = []
    for p in products:
        item_id = p["walmart_item_id"]
        cached = ci_images.has_product_image(item_id)
        views.append({
            "name": p["name"],
            "walmart_item_id": item_id,
            "brand_name": p["brand_name"],
            "brand_type": p["brand_type"],
            "image_path": ci_images.product_image_path(item_id) if cached else None,
        })
    return views


def _brand_image(products) -> str | None:
    """The first mine-brand product's cached image, for the brand-placement slide's
    left panel. ``_product_views`` sorts mine-first, so the first product carrying a
    cached file is the brand's own; returns None when nothing is cached (the slide
    falls back to a lettered placeholder)."""
    for p in products:
        path = p.get("image_path")
        if path and os.path.exists(path):
            return path
    return None


def _summary_cards(conn, user_id, group_id, period, mine_brands, has_data) -> dict:
    """The three headline KPIs, mirroring the dashboard's performance briefing.

    Search Rank + Shelf Share come from the period's CI aggregation; Content
    Readiness from the brand's latest scores (with a period-over-period delta when
    CI data anchors a prior period). Each card is ``{value, delta, caption,
    available}``; ``available`` False means "gathering data" and the renderer
    shows a dash. Kept in lockstep with ``pages._performance_briefing`` — same
    source functions, same mine-average rule.
    """
    # Each card carries a ``trend`` ({dates, values, unit}) for the slide's line
    # chart — the series behind the headline number, over the last TREND_PERIODS
    # periods (empty = no history yet, so the renderer shows the number alone).

    # ── Search Rank: average page-1 position of my tracked SKUs (lower is better).
    rank_card = {"value": None, "delta": _delta(None), "caption": "Across keywords",
                 "available": False, "trend": {"dates": [], "values": [], "unit": "rank"}}
    if has_data:
        ranks = _mine_rows(ci_analysis.monitoring_avg_rank(conn, group_id, period))
        rank_card["trend"] = {**_avg_trend(ranks), "unit": "rank"}
        scored = [r for r in ranks if r["avg_position"] is not None]
        if scored:
            avg_pos = round(sum(r["avg_position"] for r in scored) / len(scored), 1)
            deltas = [r["delta"] for r in scored if r["delta"] is not None]
            rank_delta = round(sum(deltas) / len(deltas), 1) if deltas else None
            rank_card.update({
                "value": f"{avg_pos:g}",
                # monitoring_avg_rank frames delta as prior-minus-current, so a
                # positive delta already means "moved up" — not lower-is-better here.
                "delta": _delta(rank_delta, unit="spots"),
                "caption": "Avg page-1 rank across keywords", "available": True,
            })

    # ── Shelf Share: my tracked SKUs' page-1 slots ÷ the whole page-1 shelf.
    share_card = {"value": None, "delta": _delta(None), "caption": "Share of page 1",
                  "available": False, "trend": {"dates": [], "values": [], "unit": "share"}}
    if has_data:
        shelf = ci_analysis.monitoring_tracked_shelf_share(conn, group_id, period)
        share_card = {
            "value": f"{shelf['share']}%", "delta": _delta(shelf["delta"]),
            "caption": "Total share of page 1", "available": True,
            # The KPI's own period series — its last point is this card's number.
            "trend": {"dates": shelf["trend_dates"], "values": shelf["trend"],
                      "unit": "share"},
        }

    # ── Content Readiness: average latest overall score of the brand's products.
    # Trend is CI-independent (date-math axis), so it populates even without a
    # completed CI period.
    read_trend = {**_period_metric_trend(conn, user_id, mine_brands, period,
                                         jobs.readiness_score), "unit": "score"}
    read_card = {"value": None, "delta": _delta(None), "caption": "Across portfolio",
                 "available": False, "trend": read_trend}
    cur = jobs.readiness_score(conn, user_id, mine_brands)
    if cur["avg"] is not None:
        r_delta = None
        if has_data:
            prior_end = ci_analysis.period_bounds(period, 1)[1]
            prior = jobs.readiness_score(conn, user_id, mine_brands,
                                         as_of=f"{prior_end} 23:59:59")
            if prior["avg"] is not None:
                r_delta = cur["avg"] - prior["avg"]
        read_card.update({
            "value": f"{cur['avg']}", "delta": _delta(r_delta),
            "caption": f"{cur['scored_count']} product"
                       f"{'' if cur['scored_count'] == 1 else 's'} scored",
            "available": True,
        })

    # ── Reviews & Ratings: average latest star rating across the brand's tracked
    # products, from the daily/weekly commerce-facts snapshots. Like readiness it's
    # CI-independent; the tile reads a dash until a product has a captured rating.
    rate_trend = {**_period_metric_trend(conn, user_id, mine_brands, period,
                                         tracking.ratings_score), "unit": "rating"}
    rate_card = {"value": None, "delta": _delta(None), "caption": "No ratings yet",
                 "available": False, "trend": rate_trend}
    rc = tracking.ratings_score(conn, user_id, mine_brands)
    if rc["avg"] is not None:
        rate_delta = None
        if has_data:
            prior_end = ci_analysis.period_bounds(period, 1)[1]
            prior_r = tracking.ratings_score(conn, user_id, mine_brands,
                                             as_of=f"{prior_end} 23:59:59")
            if prior_r["avg"] is not None:
                rate_delta = round(rc["avg"] - prior_r["avg"], 1)
        rate_card.update({
            "value": f"{rc['avg']:g}", "delta": _delta(rate_delta, unit="stars"),
            "caption": f"{rc['review_total']:,} review"
                       f"{'' if rc['review_total'] == 1 else 's'} · "
                       f"{rc['rated_count']} product"
                       f"{'' if rc['rated_count'] == 1 else 's'}",
            "available": True,
        })

    return {"avg_rank": rank_card, "shelf_share": share_card,
            "content_readiness": read_card, "reviews_ratings": rate_card,
            "readiness_detail": cur}  # scored_count / needs_attention_count for highlights


def _mix(sos_rows: list[dict]) -> dict:
    """Organic-vs-paid split of the brand's own page-1 placements.

    Sums the mine rows' organic/sponsored shelf shares, then splits the two
    against each other (``organic_pct`` = organic ÷ (organic+sponsored)). Returns
    both the split and the raw shelf shares; all zero when the brand holds no shelf.
    """
    mine = _mine_rows(sos_rows)
    organic = round(sum(r["organic_share"] for r in mine), 2)
    sponsored = round(sum(r["sponsored_share"] for r in mine), 2)
    total = organic + sponsored
    return {
        "organic_share": organic, "sponsored_share": sponsored,
        "organic_pct": round(organic / total * 100) if total else 0,
        "sponsored_pct": round(sponsored / total * 100) if total else 0,
    }


def _no_rank_keywords(share_rows: list[dict]) -> list[str]:
    """Measured keywords where none of my tracked SKUs hold a page-1 slot."""
    measured = {r["keyword"] for r in share_rows}
    present = {r["keyword"] for r in share_rows
              if r.get("type") == "mine" and r.get("total_share", 0) > 0}
    return sorted(measured - present)


def _competitor_led_keywords(share_rows: list[dict]) -> list[dict]:
    """Keywords where a competitor holds more total shelf share than my brand.

    Returns ``[{keyword, leader, leader_share, mine_share}]`` worst-gap first —
    the raw material for both an Attention highlight and a recommendation.
    """
    by_kw: dict[str, dict] = {}
    for r in share_rows:
        kw = r["keyword"]
        slot = by_kw.setdefault(kw, {"mine": 0.0, "leader": None, "leader_share": 0.0})
        if r.get("type") == "mine":
            slot["mine"] = max(slot["mine"], r.get("total_share", 0))
        else:
            if r.get("total_share", 0) > slot["leader_share"]:
                slot["leader_share"] = r.get("total_share", 0)
                slot["leader"] = r["brand_name"]
    led = [
        {"keyword": kw, "leader": v["leader"], "leader_share": v["leader_share"],
         "mine_share": v["mine"]}
        for kw, v in by_kw.items()
        if v["leader"] and v["leader_share"] > v["mine"]
    ]
    led.sort(key=lambda x: x["leader_share"] - x["mine_share"], reverse=True)
    return led


def _highlights(cards, discovery, readiness) -> dict:
    """Rule-based Wins / Attention bullets, derived from the assembled sections.

    Every bullet is backed by a real figure already in the report; nothing is
    invented. Both lists are capped so the slide stays scannable, and each falls
    back to a single neutral line when there's nothing notable to say.
    """
    wins: list[str] = []
    attention: list[str] = []

    rank, share, read = cards["avg_rank"], cards["shelf_share"], cards["content_readiness"]
    detail = cards["readiness_detail"]

    # Wins
    no_rank = discovery["no_rank_keywords"]
    measured = {r["keyword"] for r in discovery["share_rows"]}
    if measured and not no_rank:
        wins.append(f"Tracked products rank on page 1 for all {len(measured)} "
                    f"keyword{'' if len(measured) == 1 else 's'} — full coverage.")
    if rank["available"] and rank["delta"]["dir"] == "up":
        wins.append(f"Average search rank improved ({rank['delta']['display']}).")
    if share["available"] and share["delta"]["dir"] == "up":
        wins.append(f"Share of page 1 is up ({share['delta']['display']}).")
    for d in readiness["dimensions"]:
        if d["avg"] is not None and d["avg"] >= 90:
            wins.append(f"{d['label']} content is excellent ({d['avg']}/100) across the portfolio.")
    if read["available"] and detail["needs_attention_count"] == 0 and detail["scored_count"]:
        wins.append("All scored products are in good content shape.")

    # Attention
    if no_rank:
        shown = ", ".join(f'"{k}"' for k in no_rank[:4])
        more = f" (+{len(no_rank) - 4} more)" if len(no_rank) > 4 else ""
        attention.append(f"No page-1 ranking on {len(no_rank)} keyword"
                         f"{'' if len(no_rank) == 1 else 's'}: {shown}{more}.")
    led = discovery["competitor_led_keywords"]
    if led:
        kws = ", ".join(f'"{x["keyword"]}"' for x in led[:3])
        attention.append(f"A competitor leads the shelf on {kws}.")
    if share["available"] and share["delta"]["dir"] == "down":
        attention.append(f"Share of page 1 slipped ({share['delta']['display']}).")
    weak = [d for d in readiness["dimensions"]
            if d["avg"] is not None and d["avg"] < jobs.READINESS_STRONG_MIN]
    for d in weak:
        attention.append(f"{d['label']} averages {d['avg']}/100 — below the "
                         f"{jobs.READINESS_STRONG_MIN} target.")
    if read["available"] and detail["needs_attention_count"]:
        n = detail["needs_attention_count"]
        attention.append(f"{n} product{'' if n == 1 else 's'} ha"
                         f"{'s' if n == 1 else 've'} content scoring below target.")

    if not wins:
        wins.append("No standout wins this period — see the detail sections.")
    if not attention:
        attention.append("No pressing issues flagged this period.")
    return {"wins": wins[:6], "attention": attention[:6]}


def _insights(cards, discovery) -> list[dict]:
    """Two-to-four narrative callouts for the Discovery Key Insights slide.

    Each is ``{tone, headline, body}`` (tone: info|good|warn), mirroring the
    agency example's color-barred callouts. Built from the same figures as the
    highlights, phrased as a short analytical paragraph.
    """
    out: list[dict] = []
    mix = discovery["mix"]
    no_rank = discovery["no_rank_keywords"]
    measured = {r["keyword"] for r in discovery["share_rows"]}

    if measured and not no_rank:
        out.append({"tone": "good", "headline": "Full Keyword Coverage",
                    "body": f"Tracked products appear on page 1 for all "
                            f"{len(measured)} tracked keyword"
                            f"{'' if len(measured) == 1 else 's'} — complete visibility "
                            f"across the terms shoppers use."})
    elif no_rank:
        out.append({"tone": "warn", "headline": "Visibility Gaps",
                    "body": f"{len(no_rank)} tracked keyword"
                            f"{'' if len(no_rank) == 1 else 's'} return no page-1 "
                            f"placement for your products — the clearest near-term "
                            f"opportunity to win new shelf."})

    if mix["organic_share"] or mix["sponsored_share"]:
        ratio = (f"{mix['organic_pct']}% organic / {mix['sponsored_pct']}% paid")
        tone = "warn" if mix["sponsored_pct"] > mix["organic_pct"] else "info"
        out.append({"tone": tone, "headline": "Organic vs. Paid Mix",
                    "body": f"Your page-1 presence splits {ratio}. "
                            + ("Paid placements are carrying visibility — an opening to "
                               "build organic rank and reduce ad reliance."
                               if mix["sponsored_pct"] > mix["organic_pct"]
                               else "Organic placement is doing the heavy lifting, a "
                                    "durable position that doesn't depend on ad spend.")})

    led = discovery["competitor_led_keywords"]
    if led:
        top = led[0]
        out.append({"tone": "warn", "headline": "Competitive Pressure",
                    "body": f"{top['leader']} leads the shelf on \"{top['keyword']}\" "
                            f"({top['leader_share']}% vs your {top['mine_share']}%). "
                            f"Targeted placement here could close the gap."})

    if cards["avg_rank"]["available"]:
        d = cards["avg_rank"]["delta"]
        if d["dir"] == "up":
            out.append({"tone": "good", "headline": "Rankings Improving",
                        "body": f"Average search rank moved up this period "
                                f"({d['display']}), a sign content and placement work "
                                f"is compounding."})
    return out[:4]


def _priority_fixes(breakdown) -> list[dict]:
    """Listing-readiness fix rows from the content-gap breakdown.

    One row per gapped product/dimension: ``{item, issue, impact, action}``.
    Impact is High for a copy gap (copy drives indexing + conversion directly),
    Medium for an imagery gap — matching how the Opportunities area prioritizes.
    Worst scores first so the highest-leverage fixes lead.
    """
    fixes: list[dict] = []
    for it in breakdown["copy_items"]:
        # weak is worst-first; name the weakest copy dimension in the issue.
        worst = it["weak"][0]
        others = len(it["weak"]) - 1
        issue = f"{worst['label']} scores {worst['score']}/100"
        if others:
            issue += f" (+{others} more copy field{'' if others == 1 else 's'} below target)"
        fixes.append({
            "item": it["title"] or it["item_id"], "issue": issue, "impact": "High",
            "action": "Rewrite copy to lift the weak fields above target.",
        })
    for it in breakdown["image_items"]:
        fixes.append({
            "item": it["title"] or it["item_id"],
            "issue": f"Imagery scores {it['score']}/100",
            "impact": "Medium",
            "action": "Add/upgrade images (resolution, count, lifestyle coverage).",
        })
    # High impact first, then by nothing in particular (stable within group).
    fixes.sort(key=lambda f: 0 if f["impact"] == "High" else 1)
    return fixes


def _recommendations(cards, discovery, readiness, breakdown) -> list[dict]:
    """Prioritized strategic recommendations: ``[{priority, title, body}]``.

    Rule-based from the same gaps that drive Priority Fixes and the highlights,
    but phrased as initiatives (the "Action Plan" section), High→Low. Each is
    grounded in a figure from the report; an all-healthy brand gets a single
    "maintain" recommendation rather than an empty slide.
    """
    recs: list[dict] = []

    copy_n = breakdown["copy_gap_count"]
    if copy_n:
        recs.append({"priority": "High", "title": "Strengthen Product Copy",
                     "body": f"{copy_n} product{'' if copy_n == 1 else 's'} ha"
                             f"{'s' if copy_n == 1 else 've'} copy fields scoring below "
                             f"the {jobs.READINESS_STRONG_MIN}-point target. Rewriting "
                             f"titles, key features and descriptions improves search "
                             f"indexing and conversion — the highest-leverage fix."})

    led = discovery["competitor_led_keywords"]
    if led:
        kws = ", ".join(f'"{x["keyword"]}"' for x in led[:3])
        recs.append({"priority": "High", "title": "Win Back Contested Shelf",
                     "body": f"Competitors lead the page-1 shelf on {kws}. Prioritize "
                             f"organic optimization and targeted sponsored placement on "
                             f"these terms to recover share."})

    no_rank = discovery["no_rank_keywords"]
    if no_rank:
        kws = ", ".join(f'"{k}"' for k in no_rank[:3])
        recs.append({"priority": "Medium", "title": "Build Page-1 Presence",
                     "body": f"Your products don't rank on page 1 for {len(no_rank)} "
                             f"tracked keyword{'' if len(no_rank) == 1 else 's'} "
                             f"({kws}…). Sponsored placement plus keyword-aligned copy "
                             f"can establish an initial foothold."})

    img_n = breakdown["image_gap_count"]
    if img_n:
        recs.append({"priority": "Medium", "title": "Upgrade Product Imagery",
                     "body": f"{img_n} product{'' if img_n == 1 else 's'} fall"
                             f"{'s' if img_n == 1 else ''} short on imagery (resolution, "
                             f"count, or lifestyle coverage). Richer image sets lift both "
                             f"conversion and the content-readiness score."})

    if not recs:
        recs.append({"priority": "Low", "title": "Maintain Momentum",
                     "body": "No critical gaps this period. Hold the current content and "
                             "placement cadence, and keep monitoring for competitor moves."})
    return recs


def assemble_business_report(conn, user_id: int, group, period: str) -> dict:
    """Build the full report data dict for one brand (``group``) over ``period``.

    ``group`` is an already-ownership-validated CI group row/dict (the caller runs
    the IDOR check); ``period`` is a validated period key. Returns the single dict
    both renderers consume. Degrades gracefully: with no completed CI period,
    ``meta.has_data`` is False and the discovery sections are empty, but content
    readiness (which is independent of CI runs) still populates, so the report
    always builds.
    """
    group_id = group["id"]
    brands = ci_config.list_brands(conn, group_id, user_id)
    mine_brands = [b["name"] for b in brands if b["type"] == "mine"]
    competitor_brands = [b["name"] for b in brands if b["type"] != "mine"]
    keywords = [k["keyword"] for k in ci_config.list_keywords(conn, group_id, user_id)]
    products = _product_views(ci_config.list_products(conn, group_id, user_id))

    available = ci_analysis.available_periods(conn, group_id)
    has_data = period in available
    period_label = ci_analysis.period_label(period) if has_data else None
    prior_label = ci_analysis.period_label(period, 1) if has_data else None

    logger.info("Assembling business report user_id=%s group_id=%s period=%s has_data=%s",
                user_id, group_id, period, has_data)

    # ── Discovery (CI) sections — only when a completed period has data. ───────
    if has_data:
        avg_ranks = ci_analysis.monitoring_avg_rank(conn, group_id, period)
        rank_rows = ci_analysis.monitoring_rank_by_keyword(conn, group_id, period)
        sos_rows = ci_analysis.monitoring_share_of_shelf(conn, group_id, period)
        brand_sos_rows = ci_analysis.monitoring_brand_share_of_shelf(conn, group_id, period)
        share_rows = ci_analysis.monitoring_share_by_keyword(conn, group_id, period)
        rank_map = ci_analysis.monitoring_placement_map(conn, group_id, period, avg_ranks)
    else:
        avg_ranks = rank_rows = sos_rows = brand_sos_rows = share_rows = []
        rank_map = None

    discovery = {
        "avg_ranks": avg_ranks, "rank_rows": rank_rows, "rank_map": rank_map,
        "sos_rows": sos_rows, "brand_sos_rows": brand_sos_rows, "share_rows": share_rows,
        # Current-period organic/paid split + the stacked organic/paid SOV trend.
        "mix": {**_mix(sos_rows),
                "trend": ci_analysis.monitoring_placement_mix_trend(conn, group_id, period)
                if has_data else {"dates": [], "organic": [], "paid": []}},
        "no_rank_keywords": _no_rank_keywords(share_rows),
        "competitor_led_keywords": _competitor_led_keywords(share_rows),
        # Per-item Tracked Products + Tracked Keywords for the Search Rank slide.
        **_tracked_rank_detail(conn, user_id, mine_brands, period),
        # Per-item Share of Page 1 (organic/paid counts) for the per-product share slide.
        **_item_share_detail(conn, user_id, mine_brands, period),
    }

    # ── Content Readiness (independent of CI period data). ─────────────────────
    breakdown = jobs.readiness_breakdown(conn, user_id, mine_brands)
    dims = jobs.readiness_dimension_averages(conn, user_id, mine_brands)
    for d in dims:
        d["grade"] = grade(d["avg"])
    items = jobs.readiness_items(conn, user_id, mine_brands)
    for it in items:
        it["grade"] = grade(it["score"])
    overall = jobs.readiness_score(conn, user_id, mine_brands)
    readiness = {
        "overall": overall["avg"], "scored_count": overall["scored_count"],
        "needs_attention_count": overall["needs_attention_count"],
        "available": overall["avg"] is not None,
        "dimensions": dims, "items": items,
    }

    cards = _summary_cards(conn, user_id, group_id, period, mine_brands, has_data)
    discovery["insights"] = _insights(cards, discovery)
    highlights = _highlights(cards, discovery, readiness)
    priority_fixes = _priority_fixes(breakdown)
    recommendations = _recommendations(cards, discovery, readiness, breakdown)
    # Drop the internal detail blob before returning (highlights has consumed it).
    cards.pop("readiness_detail", None)

    # The deck's human identity is the user's own brand(s), not the CI group's
    # category name (a group like "Sunscreen" tracks the brand "Hawaiian Tropic").
    # ``brand_label`` stays the group/category name for internal/log use; the cover,
    # closing slide and document title read ``brand_name``. Falls back to the group
    # name when a group has no own brand yet, so the identity is never blank.
    brand_name = " / ".join(mine_brands) if mine_brands else group["name"]

    return {
        "meta": {
            "brand_label": group["name"], "brand_name": brand_name,
            "period": period, "period_label": period_label, "prior_label": prior_label,
            "generated_at": datetime.now(UTC).strftime("%Y-%m-%d %H:%M UTC"),
            "generated_date": datetime.now(UTC).strftime("%Y-%m-%d"),
            "has_data": has_data,
            "my_brands": mine_brands, "competitor_brands": competitor_brands,
            "keywords": keywords, "products": products, "product_count": len(products),
            "brand_image": _brand_image(products),
        },
        "cards": cards,
        "highlights": highlights,
        "discovery": discovery,
        "readiness": readiness,
        "priority_fixes": priority_fixes,
        "recommendations": recommendations,
    }
