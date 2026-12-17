"""Portfolio-wide performance roll-ups for the Discovery lane.

The per-item capture pipeline (:mod:`app.item_rank`) stores one daily rank +
share-of-search reading per tracked item per keyword in ``portfolio_rank_readings``.
That module's readers are single-item, calendar-bucket views. The Discovery surfaces
— the Dashboard *Discoverability* card, the Performance *Search Rank* / *Share of
Search* tabs, and the Discovery opportunities lane — instead need **cross-item**
roll-ups over an arbitrary date window, the window being whatever Dashboard *period*
the user has selected (mapped to dates by :func:`app.ci_analysis.period_bounds`).

Separation of concerns: the route layer owns the period→window mapping and the
delta/trend loop (it calls these functions once per period, mirroring the Content
Readiness tab's ``_readiness_trend``); this module stays period-agnostic and simply
aggregates one ``[start, end]`` window.

Every read is ``user_id``-scoped and only ever counts tracked items
(``portfolio_items.tracked = 1``); all SQL is parameterized.
"""

import logging
import sqlite3

logger = logging.getLogger(__name__)


def _pct(item_slots: int | None, total_slots: int | None) -> int | None:
    """Share of search as a 0–100 percent, or ``None`` when the shelf was never
    measured. Shares sum the raw slot counts over the window (not a mean of daily
    percentages), matching :func:`app.item_rank._aggregate`."""
    return round(100 * item_slots / total_slots) if total_slots else None


def _split_shares(split_item_slots: int | None, item_sponsored: int | None,
                  split_total_slots: int | None) -> tuple[int | None, int | None]:
    """Decompose share of search into ``(organic_pct, paid_pct)``.

    Decomposition definition: each is the item's slots *of that kind* over **all**
    page-1 slots, so ``organic + paid`` equals the blended share — "how much of my
    visibility is earned vs bought". ``item_sponsored`` is the paid numerator; organic
    is its complement (``split_item_slots − item_sponsored``).

    The three sums must be taken over **only** the readings that carry the split (rows
    where ``item_sponsored_slots IS NOT NULL``); readings captured before the split
    shipped are excluded by the caller so a window straddling the migration doesn't
    understate paid. Returns ``(None, None)`` when no split-bearing slots were measured
    (the "collecting" state) — distinct from a measured ``0%``.
    """
    if not split_total_slots:
        return None, None
    sponsored = item_sponsored or 0
    paid = round(100 * sponsored / split_total_slots)
    organic = round(100 * (split_item_slots - sponsored) / split_total_slots)
    return organic, paid


# Split-scoped slot sums (organic/paid share's numerators + denominator), taken only
# over readings that carry the split. Shared verbatim by every roll-up's SELECT so the
# organic/paid math is identical everywhere; ``item_sponsored_slots`` is SUMmed raw
# because SQLite's SUM ignores NULLs (all-NULL → NULL → "collecting").
_SPLIT_SUMS_SQL = (
    "SUM(CASE WHEN r.item_sponsored_slots IS NOT NULL THEN r.item_slots ELSE 0 END) AS split_item_slots, "
    "SUM(CASE WHEN r.item_sponsored_slots IS NOT NULL THEN r.total_slots ELSE 0 END) AS split_total_slots, "
    "SUM(r.item_sponsored_slots) AS item_sponsored_slots "
)


def _brand_filter(brands: list[str] | None) -> tuple[str, list]:
    """Build an optional ``AND p.brand IN (...)`` fragment + its params.

    Discovery is scoped to the Dashboard's selected brand by passing that group's
    "mine" brand names; ``None``/empty means every tracked item (brand-agnostic).
    """
    if not brands:
        return "", []
    placeholders = ",".join("?" for _ in brands)
    return f" AND p.brand IN ({placeholders})", list(brands)


def earliest_reading_date(conn: sqlite3.Connection, user_id: int,
                          brands: list[str] | None = None,
                          item_pk: int | None = None) -> str | None:
    """Oldest rank/share reading date (``captured_at``) in the given scope, or ``None``.

    Powers the Performance-screen trend pager's "how far back can we go" bound: the
    returned date converts (via :func:`ci_analysis.periods_ago`) into the deepest window
    index that still holds data, so the Older control can be disabled at the true edge of
    history rather than letting the user page into blank windows. Scoped to one tracked
    item (``item_pk``) for a drill, else to the brand's tracked items (``brands``; ``None``
    = every tracked item). Returns the stored timestamp string unchanged (ISO), or
    ``None`` when nothing has been collected yet.
    """
    frag, bparams = _brand_filter(brands)
    item_clause, iparams = ("", [])
    if item_pk is not None:
        item_clause, iparams = (" AND r.portfolio_item_id = ?", [item_pk])
    row = conn.execute(
        "SELECT MIN(r.captured_at) AS first_seen "
        "FROM portfolio_rank_readings r "
        "JOIN portfolio_items p ON p.id = r.portfolio_item_id "
        "WHERE r.user_id = ? AND p.tracked = 1" + frag + item_clause,
        [user_id] + bparams + iparams,
    ).fetchone()
    return row["first_seen"] if row else None


def portfolio_rank_summary(conn: sqlite3.Connection, user_id: int,
                           start: str, end: str,
                           brands: list[str] | None = None) -> dict:
    """Window roll-up of rank + share-of-search across the user's tracked items.

    Returns the Discoverability headline numbers for one ``[start, end]`` window:

    * ``avg_rank`` — mean page-1 position over every tracked item×keyword reading in
      the window (``None`` if nothing ranked); lower is better.
    * ``share`` — tracked slots ÷ all page-1 slots over the window, 0–100 percent
      (``None`` if the shelf was never measured).
    * ``organic_share`` / ``paid_share`` — the share split into earned vs sponsored
      visibility (Decomposition; they sum to ``share`` over split-bearing readings).
      Both ``None`` until a post-migration reading lands (see :func:`_split_shares`).
    * ``items_total`` / ``items_ranked`` — tracked items with any reading / with at
      least one page-1 slot in the window.
    * ``keywords_total`` / ``keywords_no_rank`` — (item, keyword) pairs measured /
      never on page 1 in the window (feeds the card narrative + Discovery opportunity).
    * ``n`` — reading count (``0`` ⇒ nothing collected yet, a "gathering" state).
    """
    frag, bparams = _brand_filter(brands)
    # One grouped read per (item, keyword) pair; item- and portfolio-level figures
    # are derived in Python so share stays a sum-of-slots ratio, never an avg-of-avgs.
    rows = conn.execute(
        "SELECT r.portfolio_item_id AS item, "
        "       SUM(r.item_slots) AS item_slots, "
        "       SUM(r.total_slots) AS total_slots, " + _SPLIT_SUMS_SQL +
        "     , SUM(CASE WHEN r.rank IS NOT NULL THEN r.rank ELSE 0 END) AS rank_sum, "
        "       COUNT(r.rank) AS rank_n, "   # COUNT(col) ignores NULLs → page-1 hits
        "       COUNT(*) AS n "
        "FROM portfolio_rank_readings r "
        "JOIN portfolio_items p ON p.id = r.portfolio_item_id "
        "WHERE r.user_id = ? AND p.tracked = 1 "
        "  AND r.captured_at BETWEEN ? AND ?" + frag + " "
        "GROUP BY r.portfolio_item_id, r.keyword_id",
        [user_id, start, end] + bparams,
    ).fetchall()

    rank_sum = sum(r["rank_sum"] for r in rows)
    rank_n = sum(r["rank_n"] for r in rows)
    item_slots = sum(r["item_slots"] for r in rows)
    total_slots = sum(r["total_slots"] for r in rows)
    # Split-scoped sums (only readings carrying the organic/paid split) feed the
    # Decomposition; kept separate from the blended item_slots/total_slots above so a
    # window straddling the split's migration still reports a correct total share.
    split_item_slots = sum(r["split_item_slots"] for r in rows)
    split_total_slots = sum(r["split_total_slots"] for r in rows)
    item_sponsored = sum((r["item_sponsored_slots"] or 0) for r in rows)
    organic_share, paid_share = _split_shares(split_item_slots, item_sponsored, split_total_slots)
    items_total = len({r["item"] for r in rows})
    items_ranked = len({r["item"] for r in rows if r["rank_n"]})
    keywords_total = len(rows)
    keywords_no_rank = sum(1 for r in rows if not r["rank_n"])

    summary = {
        "avg_rank": round(rank_sum / rank_n, 1) if rank_n else None,
        "share": _pct(item_slots, total_slots),
        "organic_share": organic_share,
        "paid_share": paid_share,
        "items_total": items_total,
        "items_ranked": items_ranked,
        "keywords_total": keywords_total,
        "keywords_no_rank": keywords_no_rank,
        "n": sum(r["n"] for r in rows),
    }
    logger.debug("Portfolio rank summary user_id=%s window=%s..%s brands=%s n=%s avg_rank=%s share=%s",
                 user_id, start, end, brands, summary["n"], summary["avg_rank"], summary["share"])
    return summary


def tracked_items_with_readings(conn: sqlite3.Connection, user_id: int,
                                start: str, end: str,
                                brands: list[str] | None = None) -> list[dict]:
    """One row per tracked item with its window rank + share, plus the organic/paid
    ``*_share`` split (the all-items table). ``organic_share`` / ``paid_share`` are
    ``None`` until a post-migration reading lands (see :func:`_split_shares`).

    LEFT JOIN so a tracked item with no readings in the window still appears (the
    page shows it as "collecting" / "not ranked"), ordered newest-first like the
    Portfolio list. ``name`` prefers the backfilled title, falling back to the item #.
    """
    frag, bparams = _brand_filter(brands)
    rows = conn.execute(
        "SELECT p.id AS id, p.item_id AS item_id, p.title AS title, p.brand AS brand, "
        "       AVG(r.rank) AS avg_rank, "
        "       SUM(r.item_slots) AS item_slots, SUM(r.total_slots) AS total_slots, " + _SPLIT_SUMS_SQL +
        "     , COUNT(r.id) AS n "
        "FROM portfolio_items p "
        "LEFT JOIN portfolio_rank_readings r "
        "  ON r.portfolio_item_id = p.id AND r.user_id = p.user_id "
        "  AND r.captured_at BETWEEN ? AND ? "
        "WHERE p.user_id = ? AND p.tracked = 1" + frag + " "
        "GROUP BY p.id ORDER BY p.id DESC",
        [start, end, user_id] + bparams,
    ).fetchall()
    out = []
    for r in rows:
        organic_share, paid_share = _split_shares(
            r["split_item_slots"], r["item_sponsored_slots"], r["split_total_slots"])
        out.append({
            "id": r["id"],
            "item_id": r["item_id"],
            "name": r["title"] or r["item_id"],
            "brand": r["brand"],
            "avg_rank": round(r["avg_rank"], 1) if r["avg_rank"] is not None else None,
            "share": _pct(r["item_slots"], r["total_slots"]),
            "organic_share": organic_share,
            "paid_share": paid_share,
            # Raw window slot counts, for callers that need placement counts or a
            # higher-precision share than the integer-percent ``share`` above.
            "item_slots": r["item_slots"] or 0,
            "total_slots": r["total_slots"] or 0,
            "sponsored_slots": r["item_sponsored_slots"] or 0,
            "n": r["n"],
        })
    return out


def item_window_summary(conn: sqlite3.Connection, user_id: int, item_pk: int,
                        start: str, end: str) -> dict:
    """One tracked item's window rank + share (the drill-down headline numbers),
    plus the organic/paid ``*_share`` split (Decomposition; ``None`` until a
    post-migration reading lands — see :func:`_split_shares`).

    User-scoped (IDOR) via the ``portfolio_items`` join, so a forged/foreign item id
    yields an empty window (``n = 0``) rather than another user's data.
    """
    row = conn.execute(
        "SELECT AVG(r.rank) AS avg_rank, SUM(r.item_slots) AS item_slots, "
        "       SUM(r.total_slots) AS total_slots, COUNT(r.id) AS n, " + _SPLIT_SUMS_SQL +
        "FROM portfolio_rank_readings r "
        "JOIN portfolio_items p ON p.id = r.portfolio_item_id "
        "WHERE r.user_id = ? AND p.id = ? AND p.tracked = 1 "
        "  AND r.captured_at BETWEEN ? AND ?",
        (user_id, item_pk, start, end),
    ).fetchone()
    organic_share, paid_share = _split_shares(
        row["split_item_slots"], row["item_sponsored_slots"], row["split_total_slots"])
    return {
        "avg_rank": round(row["avg_rank"], 1) if row["avg_rank"] is not None else None,
        "share": _pct(row["item_slots"], row["total_slots"]),
        "organic_share": organic_share,
        "paid_share": paid_share,
        "n": row["n"] or 0,
    }


def item_keyword_readings(conn: sqlite3.Connection, user_id: int, item_pk: int,
                          start: str, end: str) -> list[dict]:
    """Per-keyword rank + share for ONE tracked item over the window (drill table).

    User-scoped (IDOR) through the ``portfolio_items`` join. Lists the item's
    non-blank keyword slots in slot order; a slot with no readings in the window
    comes back with ``avg_rank``/``share`` = ``None`` ("collecting").
    """
    rows = conn.execute(
        "SELECT k.id AS keyword_id, k.slot AS slot, k.kind AS kind, k.keyword AS keyword, "
        "       AVG(r.rank) AS avg_rank, "
        "       SUM(r.item_slots) AS item_slots, SUM(r.total_slots) AS total_slots, "
        "       COUNT(r.id) AS n "
        "FROM portfolio_keywords k "
        "JOIN portfolio_items p ON p.id = k.portfolio_item_id "
        "LEFT JOIN portfolio_rank_readings r "
        "  ON r.keyword_id = k.id AND r.user_id = k.user_id "
        "  AND r.captured_at BETWEEN ? AND ? "
        "WHERE k.portfolio_item_id = ? AND p.user_id = ? "
        "  AND k.keyword IS NOT NULL AND TRIM(k.keyword) <> '' "
        "GROUP BY k.id ORDER BY k.slot",
        [start, end, item_pk, user_id],
    ).fetchall()
    return [{
        "keyword_id": r["keyword_id"],
        "slot": r["slot"],
        "kind": r["kind"],
        "keyword": r["keyword"],
        "avg_rank": round(r["avg_rank"], 1) if r["avg_rank"] is not None else None,
        "share": _pct(r["item_slots"], r["total_slots"]),
        "n": r["n"],
    } for r in rows]


def item_keyword_window_ranks(conn: sqlite3.Connection, user_id: int, item_pk: int,
                              start: str, end: str) -> dict[int, float | None]:
    """``{keyword_id: avg_rank}`` for one item's non-blank keywords over a window.

    The per-period building block for the drill's per-keyword rank trends: called
    once per trend period so each keyword gets its own series. User-scoped (IDOR)
    through the ``portfolio_items`` join, so a forged item id yields no rows.
    """
    rows = conn.execute(
        "SELECT k.id AS keyword_id, AVG(r.rank) AS avg_rank "
        "FROM portfolio_keywords k "
        "JOIN portfolio_items p ON p.id = k.portfolio_item_id "
        "LEFT JOIN portfolio_rank_readings r "
        "  ON r.keyword_id = k.id AND r.user_id = k.user_id "
        "  AND r.captured_at BETWEEN ? AND ? "
        "WHERE k.portfolio_item_id = ? AND p.user_id = ? AND p.tracked = 1 "
        "  AND k.keyword IS NOT NULL AND TRIM(k.keyword) <> '' "
        "GROUP BY k.id",
        [start, end, item_pk, user_id],
    ).fetchall()
    return {r["keyword_id"]: (round(r["avg_rank"], 1) if r["avg_rank"] is not None else None)
            for r in rows}


def item_keyword_window_shares(conn: sqlite3.Connection, user_id: int, item_pk: int,
                               start: str, end: str) -> dict[int, int | None]:
    """``{keyword_id: share_pct}`` for one item's non-blank keywords over a window.

    The per-period building block for the drill's per-keyword share trends (the
    share sibling of :func:`item_keyword_window_ranks`): share is this item's
    page-1 slots over all page-1 slots on that keyword. User-scoped (IDOR).
    """
    rows = conn.execute(
        "SELECT k.id AS keyword_id, SUM(r.item_slots) AS item_slots, "
        "       SUM(r.total_slots) AS total_slots "
        "FROM portfolio_keywords k "
        "JOIN portfolio_items p ON p.id = k.portfolio_item_id "
        "LEFT JOIN portfolio_rank_readings r "
        "  ON r.keyword_id = k.id AND r.user_id = k.user_id "
        "  AND r.captured_at BETWEEN ? AND ? "
        "WHERE k.portfolio_item_id = ? AND p.user_id = ? AND p.tracked = 1 "
        "  AND k.keyword IS NOT NULL AND TRIM(k.keyword) <> '' "
        "GROUP BY k.id",
        [start, end, item_pk, user_id],
    ).fetchall()
    return {r["keyword_id"]: _pct(r["item_slots"], r["total_slots"]) for r in rows}


def item_keyword_window_split_shares(
        conn: sqlite3.Connection, user_id: int, item_pk: int,
        start: str, end: str) -> dict[int, tuple[int | None, int | None]]:
    """``{keyword_id: (organic_pct, paid_pct)}`` for one item's non-blank keywords.

    The organic/paid sibling of :func:`item_keyword_window_shares`: it decomposes each
    keyword's share into earned vs bought using the same split-scoped sums as the item
    and brand roll-ups (:data:`_SPLIT_SUMS_SQL` + :func:`_split_shares`), so the drill's
    per-keyword split block and stacked per-keyword trend read identically to the item
    level. ``(None, None)`` for a keyword still collecting its split. User-scoped (IDOR)
    through the ``portfolio_items`` join.
    """
    rows = conn.execute(
        "SELECT k.id AS keyword_id, " + _SPLIT_SUMS_SQL +
        "FROM portfolio_keywords k "
        "JOIN portfolio_items p ON p.id = k.portfolio_item_id "
        "LEFT JOIN portfolio_rank_readings r "
        "  ON r.keyword_id = k.id AND r.user_id = k.user_id "
        "  AND r.captured_at BETWEEN ? AND ? "
        "WHERE k.portfolio_item_id = ? AND p.user_id = ? AND p.tracked = 1 "
        "  AND k.keyword IS NOT NULL AND TRIM(k.keyword) <> '' "
        "GROUP BY k.id",
        [start, end, item_pk, user_id],
    ).fetchall()
    return {r["keyword_id"]: _split_shares(
        r["split_item_slots"], r["item_sponsored_slots"], r["split_total_slots"])
        for r in rows}
