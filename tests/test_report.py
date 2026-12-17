"""Tests for the Business Report feature: data assembly, storage, renderers, routes.

Covers app.report (assembly + grading + rule-based highlights/recs), app.jobs's
new readiness_dimension_averages, app.report_store (file + row CRUD, IDOR, path
confinement), the two renderers (app.report_pdf / app.report_pptx build valid
bytes), and the /app/reports routes (auth, IDOR, format/period validation,
generate → stream + record, download, delete).
"""

import io
import json
import os
import zipfile
from datetime import UTC, datetime, timedelta

import pytest

from app import ci_analysis, ci_config, ci_jobs, jobs, report, report_store, tracking
from app.db import get_db
from app.users import create_local_user

# ── Seeding helpers ──────────────────────────────────────────────────────────

def _uid(db, email="user@example.com"):
    """The id of a user created via the auth flow (lookup by email)."""
    return db.execute("SELECT id FROM users WHERE email = ?", (email,)).fetchone()["id"]


def _scored(db, uid, item_id, title, brand, t, f, d, img, *, findings=None):
    """Insert a scored product with primary-dimension detail. ``findings`` optionally
    maps a dimension key to its scorer findings list, so tests can exercise the
    metric-backed Priority Fixes / sub-metric paths with realistic notes."""
    findings = findings or {}
    overall = round((t + f + d + img) / 4)
    result = {"overall": overall, "dimensions": [
        {"key": "imagery", "label": "Imagery", "score": img, "weight": 25,
         "available": True, "findings": findings.get("imagery", [])},
        {"key": "title", "label": "Title", "score": t, "weight": 25,
         "available": True, "findings": findings.get("title", [])},
        {"key": "key_features", "label": "Key Features", "score": f, "weight": 30,
         "available": True, "findings": findings.get("key_features", [])},
        {"key": "description", "label": "Description", "score": d, "weight": 20,
         "available": True, "findings": findings.get("description", [])},
    ]}
    db.execute(
        "INSERT INTO scored_items (user_id, item_id, url, title, brand, status, overall, result_json) "
        "VALUES (?,?,?,?,?,'scored',?,?)",
        (uid, item_id, f"https://www.walmart.com/ip/x/{item_id}", title, brand, overall,
         json.dumps(result)))


def _seed_monitoring(db, uid, *, with_ci=True, with_scores=True):
    """A monitoring group with (optionally) a completed period of CI data + scores.

    Returns the group id. CI data lands in the last completed WEEK relative to the
    real today, so assemble_business_report (which uses today=None) sees it.
    """
    gid = ci_config.create_group(db, uid, "Tabasco", mode="monitoring")
    mine = ci_config.add_brand(db, gid, uid, "Tabasco", "mine")
    comp = ci_config.add_brand(db, gid, uid, "Frank's RedHot", "competitor")
    items = [("AAA111", "Tabasco Original 5 oz"), ("BBB222", "Tabasco Chipotle 5 oz")]
    for iid, name in items:
        db.execute(
            "INSERT INTO ci_products (group_id, brand_id, name, walmart_item_id, walmart_url) "
            "VALUES (?,?,?,?,?)", (gid, mine, name, iid, f"https://www.walmart.com/ip/x/{iid}"))
    kids = [ci_config.add_keyword(db, gid, uid, k) for k in ("hot sauce", "pepper sauce")]
    rid = ci_jobs.enqueue_run(db, gid)

    if with_ci:
        cur_s, _ = ci_analysis.period_bounds("wow", 0)
        pri_s, _ = ci_analysis.period_bounds("wow", 1)
        # keyword 0: mine ranks + holds shelf; keyword 1: mine absent, competitor leads.
        db.execute("INSERT INTO ci_search_results (run_id, group_id, keyword_id, scraped_at, "
                   "position, position_type, item_id, brand_id, is_new_sku) VALUES (?,?,?,?,?,?,?,?,0)",
                   (rid, gid, kids[0], cur_s, 3, "organic", "AAA111", mine))
        db.execute("INSERT INTO ci_search_results (run_id, group_id, keyword_id, scraped_at, "
                   "position, position_type, item_id, brand_id, is_new_sku) VALUES (?,?,?,?,?,?,?,?,0)",
                   (rid, gid, kids[0], pri_s, 6, "organic", "AAA111", mine))
        for kid in kids:
            db.execute("INSERT INTO ci_search_results (run_id, group_id, keyword_id, scraped_at, "
                       "position, position_type, item_id, brand_id, is_new_sku) VALUES (?,?,?,?,?,?,?,?,0)",
                       (rid, gid, kid, cur_s, 2, "organic", "COMP1", comp))
        for kid, (mo, ms) in zip(kids, [(4, 2), (0, 0)]):
            db.execute("INSERT INTO ci_share_of_search (run_id, group_id, keyword_id, date, slot, "
                       "brand_id, organic_count, sponsored_count, total_count) VALUES (?,?,?,?,?,?,?,?,?)",
                       (rid, gid, kid, cur_s, None, mine, mo, ms, mo + ms))
            db.execute("INSERT INTO ci_share_of_search (run_id, group_id, keyword_id, date, slot, "
                       "brand_id, organic_count, sponsored_count, total_count) VALUES (?,?,?,?,?,?,?,?,?)",
                       (rid, gid, kid, cur_s, None, comp, 5, 1, 6))

    if with_scores:
        _scored(db, uid, "AAA111", "Tabasco Original 5 oz", "Tabasco", 92, 88, 95, 90)
        # The weak product carries realistic findings so the metric-backed Priority
        # Fixes path fires: a 60-word description (High) and a 4-image gallery (Medium).
        _scored(db, uid, "BBB222", "Tabasco Chipotle 5 oz", "Tabasco", 70, 60, 48, 85,
                findings={"description": ["60-word description (below the ~150 recommendation)"],
                          "imagery": ["Only 4 images"]})
    db.commit()
    return gid


# ── grade() ──────────────────────────────────────────────────────────────────

def test_grade_bands():
    assert report.grade(95)["label"] == "Excellent"
    assert report.grade(80)["label"] == "Good"       # pinned to READINESS_STRONG_MIN
    assert report.grade(79)["label"] == "Needs Attention"
    assert report.grade(40)["label"] == "Critical"
    assert report.grade(None) == {"label": "n/a", "tone": "muted"}


def test_letter_grade_bands():
    # Compact A/B/C on the app's own score bands (strong 80+, moderate 60-79, weak <60).
    assert report.letter_grade(95) == {"label": "A", "tone": "good"}
    assert report.letter_grade(80)["label"] == "A"     # pinned to READINESS_STRONG_MIN
    assert report.letter_grade(79)["label"] == "B"
    assert report.letter_grade(60)["label"] == "B"
    assert report.letter_grade(59)["label"] == "C"
    assert report.letter_grade(None)["tone"] == "muted"


def test_item_submetric_from_stored_data_only():
    # Title: character count of the stored title (always available).
    assert report._item_submetric("title", "Tabasco Original 5 oz", []) == "21ch"
    assert report._item_submetric("title", "", ["ignored"]) is None
    # Key features: bullet count from the scorer's deterministic finding.
    assert report._item_submetric("key_features", None, ["6 key features"]) == "6 blt"
    assert report._item_submetric("key_features", None, ["Only 2 key features"]) == "2 blt"
    assert report._item_submetric("key_features", None, ["No key features"]) == "0 blt"
    assert report._item_submetric("key_features", None, ["unrelated"]) is None
    # Description: word count from either finding phrasing.
    assert report._item_submetric("description", None, ["149-word description"]) == "149w"
    assert report._item_submetric("description", None, ["Only 40 words"]) == "40w"
    # Imagery (and anything else) is omitted by design — no guessed metric.
    assert report._item_submetric("imagery", None, ["Main image on white background"]) is None


def test_item_score_rows_shape():
    detail = [{
        "item_id": "A1", "title": "Tabasco Chipotle 5 oz", "overall": 66,
        "dimensions": {"title": 70, "key_features": 100, "description": 48, "imagery": 85},
        "dims": {
            "title": {"label": "Title", "score": 70, "available": True,
                      "recommendations": [], "findings": ["8 words (enough descriptors)"]},
            "key_features": {"label": "Key features", "score": 100, "available": True,
                             "recommendations": [], "findings": ["6 key features"]},
            "description": {"label": "Description", "score": 48, "available": True,
                            "recommendations": [], "findings": ["53-word description"]},
            "imagery": {"label": "Imagery", "score": 85, "available": True,
                        "recommendations": [], "findings": ["Main image OK"]},
        },
    }]
    rows = report._item_score_rows(detail)
    assert len(rows) == 1
    row = rows[0]
    assert row["score"] == 66 and row["letter"]["label"] == "B"
    # Cells follow the fixed primary order; each carries a tone + cheap sub-metric.
    assert [c["key"] for c in row["cells"]] == list(jobs.PRIMARY_DIMENSION_ORDER)
    by_key = {c["key"]: c for c in row["cells"]}
    assert by_key["title"]["sub"] == "21ch" and by_key["title"]["tone"] == "warn"
    assert by_key["key_features"]["sub"] == "6 blt"
    assert by_key["description"]["sub"] == "53w" and by_key["description"]["tone"] == "bad"
    assert by_key["imagery"]["sub"] is None and by_key["imagery"]["score"] == 85


# ── readiness_dimension_averages ─────────────────────────────────────────────

def test_dimension_averages(app):
    with app.app_context():
        db = get_db()
        uid = create_local_user("dim@example.com", "password123")
        _scored(db, uid, "X1", "A", "Tabasco", 90, 80, 60, 100)
        _scored(db, uid, "X2", "B", "Tabasco", 80, 60, 40, 80)
        db.commit()
        dims = jobs.readiness_dimension_averages(db, uid, ["Tabasco"])
        by = {d["key"]: d["avg"] for d in dims}
        assert by == {"title": 85, "key_features": 70, "description": 50, "imagery": 90}
        # Order is the fixed primary order; secondary content never appears.
        assert [d["key"] for d in dims] == list(jobs.PRIMARY_DIMENSION_ORDER)
        assert jobs.readiness_dimension_averages(db, uid, []) == []


# ── assemble_business_report ─────────────────────────────────────────────────

def test_assemble_no_data(app):
    with app.app_context():
        db = get_db()
        uid = create_local_user("nd@example.com", "password123")
        gid = ci_config.create_group(db, uid, "Empty", mode="monitoring")
        data = report.assemble_business_report(db, uid, ci_config.get_group(db, gid, uid), "wow")
        assert data["meta"]["has_data"] is False
        assert all(not c["available"] for c in data["cards"].values())
        # Every KPI card still carries a (empty) trend, so a data-thin report draws
        # the number alone and the chart helpers fall back cleanly.
        for key in ("avg_rank", "shelf_share", "content_readiness", "reviews_ratings"):
            tr = data["cards"][key]["trend"]
            assert tr["values"] == [] and tr["dates"] == [] and "unit" in tr
        # Reviews & Ratings is a dash until a tracked product has a captured rating.
        assert data["cards"]["reviews_ratings"]["available"] is False
        assert data["readiness"]["available"] is False
        # Always builds a sensible fallback rather than empty lists.
        assert data["highlights"]["wins"] and data["highlights"]["attention"]
        assert data["recommendations"]
        # Secondary content / reviews never present.
        assert "reviews" not in data and "secondary" not in data


def test_assemble_populated(app):
    with app.app_context():
        db = get_db()
        uid = create_local_user("pop@example.com", "password123")
        gid = _seed_monitoring(db, uid)
        data = report.assemble_business_report(db, uid, ci_config.get_group(db, gid, uid), "wow")
        assert data["meta"]["has_data"] is True
        assert data["cards"]["avg_rank"]["available"]
        assert data["cards"]["shelf_share"]["available"]
        assert data["cards"]["content_readiness"]["available"]
        # Readiness scorecard is primary dimensions only.
        assert [d["key"] for d in data["readiness"]["dimensions"]] == list(jobs.PRIMARY_DIMENSION_ORDER)
        # Per-item Content Scores rows carry overall + letter grade and one cell per
        # primary dimension (worst-first: Chipotle overall 66 before Original 91).
        items = data["readiness"]["items"]
        assert [it["item_id"] for it in items] == ["BBB222", "AAA111"]
        assert items[0]["letter"]["label"] in {"A", "B", "C"}
        assert [c["key"] for c in items[0]["cells"]] == list(jobs.PRIMARY_DIMENSION_ORDER)
        # Title sub-metric is the stored title's char count even without findings.
        title_cell = next(c for c in items[0]["cells"] if c["key"] == "title")
        assert title_cell["sub"] == f"{len('Tabasco Chipotle 5 oz')}ch"
        # The weak product (Chipotle) drives metric-backed priority fixes: a High
        # thin-description fix and a Medium thin-gallery fix, each citing the real count.
        fixes = data["priority_fixes"]
        assert any(f["impact"] == "High" and "60w" in f["issue"]
                   and "150-word minimum" in f["issue"] for f in fixes)
        assert any(f["impact"] == "Medium" and "4 images" in f["issue"] for f in fixes)
        assert any(r["priority"] == "High" for r in data["recommendations"])
        # "pepper sauce" has no mine ranking → flagged as a no-rank keyword.
        assert "pepper sauce" in data["discovery"]["no_rank_keywords"]
        # Each card carries a trend series aligned to its own period axis. The rank
        # fixture spans the current + prior period, so its line is drawable (2 pts);
        # every value is numeric and dates line up 1:1 with values.
        rank_tr = data["cards"]["avg_rank"]["trend"]
        assert rank_tr["unit"] == "rank"
        assert len(rank_tr["values"]) == len(rank_tr["dates"]) >= 2
        assert all(isinstance(v, (int, float)) for v in rank_tr["values"])
        for key, unit in (("shelf_share", "share"), ("content_readiness", "score")):
            tr = data["cards"][key]["trend"]
            assert tr["unit"] == unit
            assert len(tr["values"]) == len(tr["dates"])


def _detail_row(item_id, title, dims):
    """A minimal readiness_items_detail row for _priority_fixes: each dims value is a
    dict with optional score/findings/recommendations/available."""
    full = {k: {"label": k, "score": d.get("score"), "available": d.get("available", True),
                "findings": d.get("findings", []),
                "recommendations": d.get("recommendations", [])}
            for k, d in dims.items()}
    return {"item_id": item_id, "title": title, "dims": full}


def test_priority_fixes_one_row_per_measured_gap():
    long_title = "T" * 90   # exceeds the 75-char ideal
    rows = [
        _detail_row("T1", long_title, {
            "description": {"findings": ["53-word description (below the ~150 recommendation)"]},
            "key_features": {"findings": ["No key features"]},
            "imagery": {"findings": ["Only 4 images"]},
            "title": {"findings": ["Title length 90 chars (well outside 50-75)"]},
        }),
        _detail_row("T2", "Short", {   # 5-char title (below 50); empty description → 0 words
            "description": {"recommendations": ["Add a description (150+ words, scannable, keyword-rich)"]},
            "imagery": {"findings": ["8 images (rich gallery)"]},  # at/above 6 → no row
            "title": {"findings": ["Title length 5 chars (well outside 50-75)"]},
        }),
        _detail_row("T3", "x" * 60, {  # 60-char title (in range); rich description
            "description": {"findings": ["180-word description"]},  # >= 150 → no row
        }),
    ]
    fixes = report._priority_fixes(rows)
    by = {(f["item"], f["issue"]): f["impact"] for f in fixes}
    # T1: thin description is High (below the 80-word floor); missing bullets + thin
    # gallery are Medium; an over-length title is a Low presentation fix.
    assert by[(long_title, "Description only 53w — below 150-word minimum")] == "High"
    assert by[(long_title, "No key features — below 3-bullet minimum")] == "Medium"
    assert by[(long_title, "Only 4 images — below the 6-image target")] == "Medium"
    assert by[(long_title, "Title 90ch — exceeds 75-char ideal")] == "Low"
    # T2: an empty description reads as 0 words (High); a 5-char title is below 50 (Low);
    # a rich 8-image gallery is at/above the target, so no imagery row.
    assert by[("Short", "Description only 0w — below 150-word minimum")] == "High"
    assert by[("Short", "Title 5ch — below 50-char minimum")] == "Low"
    assert not any(it == "Short" and "image" in iss.lower() for (it, iss) in by)
    # T3: every metric meets target → no rows at all for that product.
    assert not any(it == "x" * 60 for (it, iss) in by)
    # Every fix carries a non-empty action (the scorer's canonical remedy).
    assert all(f["action"] for f in fixes)


def test_priority_fixes_skips_metrics_without_a_count():
    # A dimension the scorer scored but left no parseable count (e.g. an AI-only path)
    # yields no row — the slide never guesses a number it can't read.
    rows = [_detail_row("T1", "x" * 60, {
        "description": {"findings": ["Keyword-rich copy"]},   # no word count stated
        "key_features": {"findings": ["Benefit-led bullets"]},  # no count
        "imagery": {"available": False, "findings": []},        # not measured
    })]
    assert report._priority_fixes(rows) == []


def test_meta_brand_name_prefers_mine_brand(app):
    with app.app_context():
        db = get_db()
        uid = create_local_user("bn@example.com", "password123")
        # A group named by category, tracking a differently-named brand: the deck's
        # identity (cover, close, doc title) should read the brand, not the category.
        gid = ci_config.create_group(db, uid, "Sunscreen", mode="monitoring")
        ci_config.add_brand(db, gid, uid, "Hawaiian Tropic", "mine")
        ci_config.add_brand(db, gid, uid, "Banana Boat", "competitor")
        db.commit()
        meta = report.assemble_business_report(
            db, uid, ci_config.get_group(db, gid, uid), "wow")["meta"]
        assert meta["brand_label"] == "Sunscreen"       # group/category name (internal)
        assert meta["brand_name"] == "Hawaiian Tropic"  # the brand (deck identity)

        # A group with no own brand falls back to the group name — never blank.
        gid2 = ci_config.create_group(db, uid, "Empty Cat", mode="monitoring")
        db.commit()
        meta2 = report.assemble_business_report(
            db, uid, ci_config.get_group(db, gid2, uid), "wow")["meta"]
        assert meta2["brand_name"] == "Empty Cat"


# ── Renderers ────────────────────────────────────────────────────────────────

def _data(app, **kw):
    with app.app_context():
        db = get_db()
        uid = create_local_user(kw.pop("email", "r@example.com"), "password123")
        gid = _seed_monitoring(db, uid, **kw)
        return report.assemble_business_report(db, uid, ci_config.get_group(db, gid, uid), "wow")


def test_pdf_builds(app):
    from app.report_pdf import build_business_report_pdf
    pdf = build_business_report_pdf(_data(app))
    assert pdf[:5] == b"%PDF-"
    assert len(pdf) > 5000


def test_pdf_builds_no_data(app):
    from app.report_pdf import build_business_report_pdf
    with app.app_context():
        db = get_db()
        uid = create_local_user("pdfnd@example.com", "password123")
        gid = ci_config.create_group(db, uid, "Empty", mode="monitoring")
        data = report.assemble_business_report(db, uid, ci_config.get_group(db, gid, uid), "wow")
    assert build_business_report_pdf(data)[:5] == b"%PDF-"


def test_pptx_builds(app):
    from app.report_pptx import build_business_report_pptx
    pptx = build_business_report_pptx(_data(app, email="rp@example.com"))
    # A .pptx is a zip; it must contain the presentation part.
    assert zipfile.is_zipfile(io.BytesIO(pptx))
    with zipfile.ZipFile(io.BytesIO(pptx)) as z:
        assert "ppt/presentation.xml" in z.namelist()


# ── Trend charts ─────────────────────────────────────────────────────────────

def test_trend_line_chart_draws_or_falls_back():
    """The reportlab helper returns a real Drawing once there are two points to join,
    and an empty Spacer (not an error) when history is too thin to plot a line."""
    from reportlab.graphics.shapes import Drawing
    from reportlab.platypus import Spacer

    from app.pdf_export import trend_line_chart
    drawn = trend_line_chart([12, 10, 9, 7], ["w1", "w2", "w3", "w4"], invert=True)
    assert isinstance(drawn, Drawing)
    # A dual-axis chart (share + rank overlay) is still one Drawing.
    dual = trend_line_chart([4.5, 5.0, 6.0], ["w1", "w2", "w3"], unit="%",
                            right_values=[12, 10, 9], right_invert=True)
    assert isinstance(dual, Drawing)
    # One point (or none) can't form a line → graceful empty spacer.
    assert isinstance(trend_line_chart([80], ["w1"]), Spacer)
    assert isinstance(trend_line_chart([], []), Spacer)


def test_pptx_rank_trend_axis_is_reversed(app):
    """The PPTX Search Rank trend must flip its value axis (a better rank sits
    higher), so the native chart reads like the rest of the deck."""
    from pptx import Presentation
    from pptx.enum.chart import XL_CHART_TYPE
    from pptx.oxml.ns import qn

    from app.report_pptx import build_business_report_pptx
    pptx = build_business_report_pptx(_data(app, email="rpax@example.com"))
    prs = Presentation(io.BytesIO(pptx))
    line_axes = []
    for slide in prs.slides:
        for shape in slide.shapes:
            if not shape.has_chart:
                continue
            chart = shape.chart
            if chart.chart_type == XL_CHART_TYPE.LINE_MARKERS:
                scaling = chart.value_axis._element.find(qn("c:scaling"))
                orient = scaling.find(qn("c:orientation"))
                line_axes.append(orient is not None and orient.get("val") == "maxMin")
    # At least one line chart (the rank trend) is reversed; the share/readiness
    # trends keep the normal orientation.
    assert any(line_axes) and not all(line_axes)


# ── Reviews & Ratings ────────────────────────────────────────────────────────

def _add_tracked_item(db, uid, brand, url, item_id):
    cur = db.execute(
        "INSERT INTO portfolio_items (user_id, brand, walmart_url, item_id, dedupe_key, "
        "tracked) VALUES (?,?,?,?,?,1)", (uid, brand, url, item_id, item_id or url.lower()))
    return cur.lastrowid


def _add_fact(db, uid, pid, item_id, rating, reviews, captured_at=None):
    if captured_at is None:
        db.execute("INSERT INTO portfolio_item_facts (portfolio_item_id, user_id, "
                   "walmart_item_id, rating, review_count) VALUES (?,?,?,?,?)",
                   (pid, uid, item_id, rating, reviews))
    else:
        db.execute("INSERT INTO portfolio_item_facts (portfolio_item_id, user_id, "
                   "walmart_item_id, rating, review_count, captured_at) VALUES (?,?,?,?,?,?)",
                   (pid, uid, item_id, rating, reviews, captured_at))


def test_ratings_score_brand_scoped_latest_and_as_of(app):
    with app.app_context():
        db = get_db()
        uid = create_local_user("rate@example.com", "password123")
        p1 = _add_tracked_item(db, uid, "Tabasco", "https://w/ip/1", "T1")
        p2 = _add_tracked_item(db, uid, "Tabasco", "https://w/ip/2", "T2")
        pc = _add_tracked_item(db, uid, "Frank's", "https://w/ip/3", "F1")
        # Two snapshots for p1: the newer rating wins (one reading per product).
        _add_fact(db, uid, p1, "T1", 4.0, 100, "2026-01-01 00:00:00")
        _add_fact(db, uid, p1, "T1", 4.6, 150, "2026-02-01 00:00:00")
        _add_fact(db, uid, p2, "T2", 4.8, 50, "2026-02-01 00:00:00")
        _add_fact(db, uid, pc, "F1", 3.0, 999, "2026-02-01 00:00:00")  # other brand
        db.commit()
        # Latest per item, scoped to Tabasco: mean(4.6, 4.8)=4.7; reviews 150+50.
        assert tracking.ratings_score(db, uid, ["Tabasco"]) == {
            "avg": 4.7, "rated_count": 2, "review_total": 200}
        # The competitor brand isn't mixed in.
        assert tracking.ratings_score(db, uid, ["Frank's"])["avg"] == 3.0
        # as_of before p1's newer snapshot (and before p2's) sees only p1's 4.0.
        assert tracking.ratings_score(db, uid, ["Tabasco"], as_of="2026-01-15 00:00:00") == {
            "avg": 4.0, "rated_count": 1, "review_total": 100}
        # Empty / unmatched brand → empty result, no crash.
        assert tracking.ratings_score(db, uid, [])["avg"] is None
        assert tracking.ratings_score(db, uid, ["Nope"])["avg"] is None


def test_ratings_by_item_latest_and_includes_unrated(app):
    with app.app_context():
        db = get_db()
        uid = create_local_user("rbi@example.com", "password123")
        p1 = _add_tracked_item(db, uid, "Tabasco", "https://w/ip/1", "T1")
        p2 = _add_tracked_item(db, uid, "Tabasco", "https://w/ip/2", "T2")
        _add_tracked_item(db, uid, "Tabasco", "https://w/ip/3", "T3")  # never rated
        pc = _add_tracked_item(db, uid, "Frank's", "https://w/ip/4", "F1")
        _add_fact(db, uid, p1, "T1", 4.0, 100, "2026-01-01 00:00:00")
        _add_fact(db, uid, p1, "T1", 4.6, 150, "2026-02-01 00:00:00")  # newer wins
        _add_fact(db, uid, p2, "T2", 4.8, 50, "2026-02-01 00:00:00")
        _add_fact(db, uid, pc, "F1", 3.0, 999, "2026-02-01 00:00:00")   # other brand
        db.commit()
        rows = tracking.ratings_by_item(db, uid, ["Tabasco"])
        # Most-reviewed first; the unrated item still appears (rating/reviews None), last.
        assert [r["item_id"] for r in rows] == ["T1", "T2", "T3"]
        assert rows[0]["rating"] == 4.6 and rows[0]["review_count"] == 150
        assert rows[2]["item_id"] == "T3"  # the never-rated item still surfaces, last
        assert rows[2]["rating"] is None and rows[2]["review_count"] is None
        assert tracking.ratings_by_item(db, uid, []) == []


def test_rating_tone_bands():
    assert report._rating_tone(4.5) == "good"
    assert report._rating_tone(4.0) == "good"
    assert report._rating_tone(3.9) == "warn"
    assert report._rating_tone(3.0) == "warn"
    assert report._rating_tone(2.9) == "bad"
    assert report._rating_tone(None) == "muted"


def test_ratings_block_available_and_empty(app):
    with app.app_context():
        db = get_db()
        uid = create_local_user("rblk@example.com", "password123")
        p1 = _add_tracked_item(db, uid, "Tabasco", "https://w/ip/1", "T1")
        p2 = _add_tracked_item(db, uid, "Tabasco", "https://w/ip/2", "T2")
        _add_fact(db, uid, p1, "T1", 4.8, 300, "2026-02-01 00:00:00")
        _add_fact(db, uid, p2, "T2", 2.6, 40, "2026-02-01 00:00:00")
        db.commit()
        r = report._ratings(db, uid, ["Tabasco"], "wow", has_data=False)
        assert r["available"] is True
        assert r["avg_card"]["value"] == "3.7"            # mean(4.8, 2.6)
        assert r["reviews_card"]["value"] == "340"        # 300 + 40
        assert r["avg_card"]["delta"]["display"] is None  # no prior period → no delta
        tones = {it["item_id"]: it["tone"] for it in r["items"]}
        assert tones == {"T1": "good", "T2": "bad"}
        # No brand / no ratings → unavailable, dashes, empty list.
        empty = report._ratings(db, uid, [], "wow", has_data=False)
        assert empty["available"] is False
        assert empty["avg_card"]["value"] is None and empty["items"] == []


def _add_keyword(db, uid, pid, slot, keyword):
    cur = db.execute(
        "INSERT INTO portfolio_keywords (portfolio_item_id, user_id, slot, kind, keyword) "
        "VALUES (?,?,?,?,?)", (pid, uid, slot, "search", keyword))
    return cur.lastrowid


def _add_rank_reading(db, uid, pid, kid, item_id, rank, captured_at):
    db.execute(
        "INSERT INTO portfolio_rank_readings (portfolio_item_id, keyword_id, user_id, "
        "walmart_item_id, captured_at, rank, item_slots, total_slots) "
        "VALUES (?,?,?,?,?,?,1,10)", (pid, kid, uid, item_id, captured_at, rank))


def test_search_rank_tracked_products_and_keywords(app):
    """The Search Rank slide's per-item tables: products are brand-scoped and
    best-rank-first; keywords are the de-duplicated union across those items."""
    with app.app_context():
        db = get_db()
        uid = create_local_user("rankdetail@example.com", "password123")
        gid = _seed_monitoring(db, uid)                    # mine brand = "Tabasco"
        when = (datetime.now(UTC) - timedelta(days=10)).strftime("%Y-%m-%d")
        p1 = _add_tracked_item(db, uid, "Tabasco", "https://w/ip/a", "A1")
        p2 = _add_tracked_item(db, uid, "Tabasco", "https://w/ip/b", "B2")
        pc = _add_tracked_item(db, uid, "Frank's", "https://w/ip/c", "C3")  # other brand
        k1 = _add_keyword(db, uid, p1, 1, "best hot sauce")
        k1b = _add_keyword(db, uid, p1, 2, "tabasco")
        k2 = _add_keyword(db, uid, p2, 1, "tabasco")       # same term on another item
        kc = _add_keyword(db, uid, pc, 1, "wing sauce")
        _add_rank_reading(db, uid, p1, k1, "A1", 4, when)
        _add_rank_reading(db, uid, p1, k1b, "A1", 6, when)  # p1 avg 5.0 → strong
        _add_rank_reading(db, uid, p2, k2, "B2", 12, when)  # p2 avg 12 → weak
        _add_rank_reading(db, uid, pc, kc, "C3", 1, when)   # other brand → excluded
        db.commit()
        disc = report.assemble_business_report(
            db, uid, ci_config.get_group(db, gid, uid), "wow")["discovery"]
        # Brand-scoped (no Frank's), best rank first.
        assert [p["avg_rank"] for p in disc["tracked_products"]] == [5.0, 12.0]
        assert disc["tracked_products"][0]["name"]  # SKU name present for the table
        # De-duplicated keyword union across the brand's items; Frank's excluded.
        assert disc["tracked_keywords"] == ["best hot sauce", "tabasco"]


def test_brand_placement_marker_rounds_and_clamps():
    from app.report_pdf import _brand_placement_marker
    assert _brand_placement_marker("5.1") == 5       # nearest whole slot
    assert _brand_placement_marker("7.5") == 8        # .5 rounds up
    assert _brand_placement_marker("1.2") == 1
    assert _brand_placement_marker("99") == 48        # clamped to the 48-slot grid
    assert _brand_placement_marker("0.1") == 1        # clamped to slot 1
    assert _brand_placement_marker("—") is None       # unavailable → no marker
    assert _brand_placement_marker(None) is None


def test_placement_slot_rounds_and_clamps():
    """The per-item slot shares the brand marker's rounding/clamping, over floats."""
    assert report._placement_slot(4.8) == 5          # nearest whole slot
    assert report._placement_slot(7.5) == 8           # .5 rounds up
    assert report._placement_slot(0.1) == 1           # clamped to slot 1
    assert report._placement_slot(99) == 48           # clamped to the 48-slot grid
    assert report._placement_slot(None) is None       # unranked → no slot


def test_tracked_products_carry_slot_and_image(app):
    """Each tracked product gets its placement slot and a cached-image path (None when
    nothing is cached), so the per-item placement slides can draw and mark the grid."""
    with app.app_context():
        db = get_db()
        uid = create_local_user("slotdetail@example.com", "password123")
        gid = _seed_monitoring(db, uid)
        when = (datetime.now(UTC) - timedelta(days=10)).strftime("%Y-%m-%d")
        p1 = _add_tracked_item(db, uid, "Tabasco", "https://w/ip/a", "A1")
        k1 = _add_keyword(db, uid, p1, 1, "tabasco")
        _add_rank_reading(db, uid, p1, k1, "A1", 5, when)     # avg 5.0 → slot 5
        db.commit()
        prod = report.assemble_business_report(
            db, uid, ci_config.get_group(db, gid, uid), "wow")["discovery"]["tracked_products"][0]
        assert prod["slot"] == 5
        assert "image_path" in prod and prod["image_path"] is None  # no cached image


def test_item_placement_pages_chunks_ranked_only():
    """Ranked items pair two-per-slide; unranked items (no slot) are dropped."""
    from app.report_pdf import _item_placement_pages
    data = {"discovery": {"tracked_products": [
        {"name": "A", "slot": 3}, {"name": "B", "slot": 8},
        {"name": "C", "slot": 12}, {"name": "D", "slot": None},  # unranked → skipped
    ]}}
    pages = _item_placement_pages(data)
    assert [[p["name"] for p in pg] for pg in pages] == [["A", "B"], ["C"]]


def test_renderers_include_item_placement_slides(app):
    """With ranked tracked items, both decks gain per-item placement slides after the
    brand view and still render (PDF magic bytes / a valid PPTX zip)."""
    from app.report_pdf import _item_placement_pages, build_business_report_pdf
    from app.report_pptx import build_business_report_pptx
    with app.app_context():
        db = get_db()
        uid = create_local_user("itemplace@example.com", "password123")
        gid = _seed_monitoring(db, uid)
        when = (datetime.now(UTC) - timedelta(days=10)).strftime("%Y-%m-%d")
        for i, iid in enumerate(("A1", "B2"), 1):
            pid = _add_tracked_item(db, uid, "Tabasco", f"https://w/ip/{iid}", iid)
            kid = _add_keyword(db, uid, pid, 1, "tabasco")
            _add_rank_reading(db, uid, pid, kid, iid, i * 4, when)  # ranks 4, 8
        db.commit()
        data = report.assemble_business_report(db, uid, ci_config.get_group(db, gid, uid), "wow")
    # Two ranked items → one placement page (pair).
    assert len(_item_placement_pages(data)) == 1
    assert build_business_report_pdf(data)[:5] == b"%PDF-"
    assert zipfile.is_zipfile(io.BytesIO(build_business_report_pptx(data)))


def _add_slot_reading(db, uid, pid, kid, item_id, rank, held, total, sponsored, when):
    db.execute(
        "INSERT INTO portfolio_rank_readings (portfolio_item_id, keyword_id, user_id, "
        "walmart_item_id, captured_at, rank, item_slots, total_slots, item_sponsored_slots) "
        "VALUES (?,?,?,?,?,?,?,?,?)", (pid, kid, uid, item_id, when, rank, held, total, sponsored))


def test_item_share_detail_counts_and_share(app):
    """Per-item Share of Page 1: two-decimal share + organic/paid placement counts
    (organic = held − sponsored), highest-share first; both decks still render."""
    from app.report_pdf import _item_share_pages, build_business_report_pdf
    from app.report_pptx import build_business_report_pptx
    with app.app_context():
        db = get_db()
        uid = create_local_user("ishare@example.com", "password123")
        gid = _seed_monitoring(db, uid)
        when = (datetime.now(UTC) - timedelta(days=10)).strftime("%Y-%m-%d %H:%M:%S")
        p1 = _add_tracked_item(db, uid, "Tabasco", "https://w/ip/a", "A1")
        p2 = _add_tracked_item(db, uid, "Tabasco", "https://w/ip/b", "B2")
        k1 = _add_keyword(db, uid, p1, 1, "hot sauce")
        k2 = _add_keyword(db, uid, p2, 1, "hot sauce")
        _add_slot_reading(db, uid, p1, k1, "A1", 4, 6, 264, 3, when)  # 2.27%, 3 organic / 3 paid
        _add_slot_reading(db, uid, p2, k2, "B2", 7, 3, 264, 0, when)  # 1.14%, 3 organic / 0 paid
        db.commit()
        data = report.assemble_business_report(db, uid, ci_config.get_group(db, gid, uid), "wow")
        shares = data["discovery"]["item_shares"]
        assert [(s["share"], s["organic"], s["paid"]) for s in shares] == [(2.27, 3, 3), (1.14, 3, 0)]
        assert "image_path" in shares[0]  # carries the product-image path (None when uncached)
        assert len(_item_share_pages(data)) == 1
        assert build_business_report_pdf(data)[:5] == b"%PDF-"
        assert zipfile.is_zipfile(io.BytesIO(build_business_report_pptx(data)))


def test_item_share_pages_chunks_five():
    """Tracked products pack five-per-slide for the per-product share grid."""
    from app.report_pdf import _item_share_pages
    data = {"discovery": {"item_shares": [{"name": str(i)} for i in range(7)]}}
    assert [len(p) for p in _item_share_pages(data)] == [5, 2]


def test_placement_mix_trend_organic_paid_of_whole_shelf(app):
    """The Placement-Mix trend: mine organic + paid as % of the WHOLE page-1 shelf per
    period (so the two stack to the brand's total share). _seed_monitoring gives mine
    4 organic + 2 sponsored of an 18-card shelf → 22.22% / 11.11%."""
    with app.app_context():
        db = get_db()
        uid = create_local_user("mixtrend@example.com", "password123")
        gid = _seed_monitoring(db, uid)
        trend = report.assemble_business_report(
            db, uid, ci_config.get_group(db, gid, uid), "wow")["discovery"]["mix"]["trend"]
        assert len(trend["organic"]) == len(trend["paid"]) == len(trend["dates"])
        assert (trend["organic"][-1], trend["paid"][-1]) == (22.22, 11.11)


def test_meta_brand_image_prefers_cached_mine_product(tmp_path, monkeypatch):
    from app import report
    # mine-first ordering means the first product with a cached file is the brand's own.
    img = tmp_path / "logo.png"
    img.write_bytes(b"x")
    products = [
        {"brand_type": "mine", "image_path": None},          # mine, nothing cached
        {"brand_type": "mine", "image_path": str(img)},      # mine, cached → chosen
        {"brand_type": "competitor", "image_path": "/nope"},
    ]
    assert report._brand_image(products) == str(img)
    # No cached file anywhere → None (slide falls back to the lettered placeholder).
    assert report._brand_image([{"image_path": None}, {"image_path": "/missing"}]) is None


def test_reviews_ratings_card_populated(app):
    with app.app_context():
        db = get_db()
        uid = create_local_user("rrcard@example.com", "password123")
        gid = _seed_monitoring(db, uid)            # mine brand = "Tabasco"
        p1 = _add_tracked_item(db, uid, "Tabasco", "https://w/ip/9", "Z9")
        _add_fact(db, uid, p1, "Z9", 4.5, 320)     # captured now → latest reading
        db.commit()
        data = report.assemble_business_report(db, uid, ci_config.get_group(db, gid, uid), "wow")
        rr = data["cards"]["reviews_ratings"]
        assert rr["available"] is True
        assert rr["value"] == "4.5"
        assert rr["trend"]["unit"] == "rating"
        assert "320" in rr["caption"]


# ── report_store ─────────────────────────────────────────────────────────────

@pytest.fixture
def media(tmp_path, monkeypatch):
    """Point the media root at a clean temp dir for storage tests."""
    monkeypatch.setenv("MEDIA_DIR", str(tmp_path))
    return tmp_path


def test_store_save_get_list_delete(app, media):
    with app.app_context():
        db = get_db()
        uid = create_local_user("st@example.com", "password123")
        rid = report_store.save_report(
            db, user_id=uid, group_id=None, brand_label="Tabasco", period="wow",
            period_label="This week", fmt="pdf", data=b"%PDF-xyz", filename="r.pdf")
        row = report_store.get_report(db, rid, uid)
        assert row["brand_label"] == "Tabasco" and row["size_bytes"] == 8
        # File exists on disk under the media root.
        assert os.path.isfile(report_store.abspath(row["rel_path"]))
        assert len(report_store.list_reports(db, uid)) == 1
        # Delete removes both row and file.
        assert report_store.delete_report(db, rid, uid) is True
        assert report_store.get_report(db, rid, uid) is None


def test_store_idor(app, media):
    with app.app_context():
        db = get_db()
        owner = create_local_user("owner@example.com", "password123")
        other = create_local_user("other@example.com", "password123")
        rid = report_store.save_report(
            db, user_id=owner, group_id=None, brand_label="B", period="wow",
            period_label=None, fmt="pdf", data=b"x", filename="r.pdf")
        # Another user can neither read nor delete it.
        assert report_store.get_report(db, rid, other) is None
        assert report_store.delete_report(db, rid, other) is False
        assert report_store.get_report(db, rid, owner) is not None


def test_store_rejects_bad_format(app, media):
    with app.app_context():
        db = get_db()
        uid = create_local_user("bad@example.com", "password123")
        with pytest.raises(ValueError):
            report_store.save_report(db, user_id=uid, group_id=None, brand_label="B",
                                     period="wow", period_label=None, fmt="exe",
                                     data=b"x", filename="r.exe")


def test_store_abspath_confinement():
    # A tampered relative path escaping the media root resolves to None.
    assert report_store.abspath("../../etc/passwd") is None
    assert report_store.abspath("reports/1/../../../../etc/passwd") is None


# ── Routes ───────────────────────────────────────────────────────────────────

def test_reports_requires_login(client):
    resp = client.get("/app/reports")
    assert resp.status_code in (301, 302)
    assert "/signin" in resp.headers["Location"]


def test_reports_home_tabs(client, auth):
    auth.register()
    assert client.get("/app/reports").status_code == 200
    assert client.get("/app/reports?tab=history").status_code == 200
    # An unknown tab falls back to create, not an error.
    assert client.get("/app/reports?tab=bogus").status_code == 200


def test_generate_and_history(client, auth, app, media):
    auth.register()
    with app.app_context():
        gid = _seed_monitoring(get_db(), _uid(get_db()))
    # Generate a PDF — streamed as a download and recorded in History.
    resp = client.post("/app/reports/generate",
                       data={"group_id": gid, "period": "wow", "fmt": "pdf"})
    assert resp.status_code == 200
    assert resp.mimetype == "application/pdf"
    assert "attachment" in resp.headers["Content-Disposition"]
    assert resp.data[:5] == b"%PDF-"
    # History now lists it with a working download link.
    with app.app_context():
        reports = report_store.list_reports(get_db(), _uid(get_db()))
        assert len(reports) == 1 and reports[0]["fmt"] == "pdf"
        rid = reports[0]["id"]
    dl = client.get(f"/app/reports/download/{rid}")
    assert dl.status_code == 200 and dl.data[:5] == b"%PDF-"


def test_generate_pptx(client, auth, app, media):
    auth.register()
    with app.app_context():
        gid = _seed_monitoring(get_db(), _uid(get_db()))
    resp = client.post("/app/reports/generate",
                       data={"group_id": gid, "period": "wow", "fmt": "pptx"})
    assert resp.status_code == 200
    assert "presentationml" in resp.mimetype
    assert zipfile.is_zipfile(io.BytesIO(resp.data))


def test_generate_idor_and_bad_format(client, auth, app, media):
    auth.register()
    # A forged group id (belongs to no one here) → 404, not a leak.
    assert client.post("/app/reports/generate",
                       data={"group_id": 9999, "period": "wow", "fmt": "pdf"}).status_code == 404
    with app.app_context():
        gid = _seed_monitoring(get_db(), _uid(get_db()))
    # A bad format is rejected before any work.
    assert client.post("/app/reports/generate",
                       data={"group_id": gid, "period": "wow", "fmt": "exe"}).status_code == 400


def test_generate_rejects_other_users_group(client, auth, app, media):
    # A group owned by someone else must 404 for the logged-in user (IDOR).
    with app.app_context():
        other = create_local_user("stranger@example.com", "password123")
        gid = _seed_monitoring(get_db(), other)
    auth.register()  # logs in as user@example.com
    assert client.post("/app/reports/generate",
                       data={"group_id": gid, "period": "wow", "fmt": "pdf"}).status_code == 404


def test_download_delete_idor(client, auth, app, media):
    auth.register()
    with app.app_context():
        db = get_db()
        mine = report_store.save_report(db, user_id=_uid(db), group_id=None, brand_label="B",
                                        period="wow", period_label=None, fmt="pdf",
                                        data=b"%PDF-x", filename="r.pdf")
        stranger = create_local_user("x@example.com", "password123")
        theirs = report_store.save_report(db, user_id=stranger, group_id=None, brand_label="B",
                                          period="wow", period_label=None, fmt="pdf",
                                          data=b"%PDF-y", filename="r.pdf")
    # Can't download another user's report.
    assert client.get(f"/app/reports/download/{theirs}").status_code == 404
    assert client.get(f"/app/reports/download/{mine}").status_code == 200
    # Deleting another user's report is a no-op (redirect, row survives).
    client.post(f"/app/reports/{theirs}/delete")
    with app.app_context():
        assert report_store.get_report(get_db(), theirs, _uid(get_db(), "x@example.com")) is not None
    # Deleting own report works.
    client.post(f"/app/reports/{mine}/delete")
    with app.app_context():
        assert report_store.get_report(get_db(), mine, _uid(get_db())) is None
