"""Individual item tracking for portfolio products.

A portfolio item the user flags as *tracked* is watched over time: cheap commerce
facts (price / stock / rating / reviews) captured **daily** and a full
content-readiness re-score **weekly**. This module owns the tracked flag, the
daily-facts queue (``portfolio_fact_jobs``), and the dated snapshots
(``portfolio_item_facts``). The weekly readiness re-score reuses the existing
scoring queue (:mod:`app.jobs`), so there's no separate store for it here.

Every read/write that a request can reach is scoped by ``user_id`` so one user
can't touch another's items (the IDOR boundary); the worker-side claim/save
helpers run in the background process and key off the job row instead. All SQL is
parameterized.

Functions take an explicit ``sqlite3.Connection`` so they work inside a Flask
request (``app.db.get_db()``) and in the worker/enqueuer processes alike.
"""

import logging
import sqlite3

logger = logging.getLogger(__name__)


# ── tracked flag (request-side, user-scoped) ─────────────────────────────────────

def set_tracked(conn: sqlite3.Connection, user_id: int, portfolio_item_id: int,
                tracked: bool) -> bool:
    """Turn tracking on/off for one of the user's portfolio items.

    Returns True if a row was updated (the item exists and belongs to the user),
    False otherwise — the caller uses that to 404 a forged/foreign id (IDOR gate).
    """
    cur = conn.execute(
        "UPDATE portfolio_items SET tracked = ?, updated_at = datetime('now') "
        "WHERE id = ? AND user_id = ?",
        (1 if tracked else 0, portfolio_item_id, user_id),
    )
    conn.commit()
    if cur.rowcount:
        logger.info("Portfolio item id=%s tracked=%s (user_id=%s)",
                    portfolio_item_id, bool(tracked), user_id)
    return cur.rowcount == 1


def list_tracked(conn: sqlite3.Connection, user_id: int) -> list[sqlite3.Row]:
    """Return the user's tracked portfolio items (newest first)."""
    return conn.execute(
        "SELECT * FROM portfolio_items WHERE user_id = ? AND tracked = 1 "
        "ORDER BY id DESC",
        (user_id,),
    ).fetchall()


def count_tracked(conn: sqlite3.Connection, user_id: int) -> int:
    """Count the user's tracked items (for the Portfolio header / dashboard)."""
    return int(conn.execute(
        "SELECT COUNT(*) FROM portfolio_items WHERE user_id = ? AND tracked = 1",
        (user_id,),
    ).fetchone()[0])


# ── daily-facts queue (enqueuer + worker) ────────────────────────────────────────

def has_active_fact_job(conn: sqlite3.Connection, portfolio_item_id: int) -> bool:
    """True if a facts job for this item is already queued or in flight.

    Guards the daily enqueuer against piling up duplicate fetches when the worker
    is backed up (same idea as the CI sweep's ``has_active_run``).
    """
    return conn.execute(
        "SELECT 1 FROM portfolio_fact_jobs "
        "WHERE portfolio_item_id = ? AND status IN ('queued', 'fetching') LIMIT 1",
        (portfolio_item_id,),
    ).fetchone() is not None


def enqueue_fact_jobs(conn: sqlite3.Connection) -> int:
    """Queue a daily facts fetch for every tracked item without one in flight.

    Runs in the daily enqueuer process across ALL users (not request-scoped).
    Returns the number of jobs enqueued. Items whose URL is missing are skipped
    (nothing to fetch).
    """
    # demo = 0 excludes seeded showcase items (app.seed_demo): their facts snapshots
    # are curated, so a live PDP fetch must not run against them. Real items are demo=0.
    items = conn.execute(
        "SELECT id, user_id, item_id, walmart_url FROM portfolio_items "
        "WHERE tracked = 1 AND demo = 0"
    ).fetchall()
    enqueued = 0
    for it in items:
        if not it["walmart_url"]:
            continue
        if has_active_fact_job(conn, it["id"]):
            continue
        conn.execute(
            "INSERT INTO portfolio_fact_jobs "
            "(portfolio_item_id, user_id, walmart_item_id, walmart_url, status) "
            "VALUES (?, ?, ?, ?, 'queued')",
            (it["id"], it["user_id"], it["item_id"], it["walmart_url"]),
        )
        enqueued += 1
    conn.commit()
    logger.info("Daily facts: enqueued %d of %d tracked item(s)", enqueued, len(items))
    return enqueued


def has_claimable_fact_job(conn: sqlite3.Connection) -> bool:
    """True if any facts job is waiting — lets the worker gate this drain."""
    return conn.execute(
        "SELECT 1 FROM portfolio_fact_jobs WHERE status = 'queued' LIMIT 1"
    ).fetchone() is not None


def claim_next_fact_job(conn: sqlite3.Connection) -> sqlite3.Row | None:
    """Atomically claim the oldest queued facts job, marking it ``fetching``.

    Conditional UPDATE so a claim can't double-grab a row; returns None when the
    queue is empty. (The facts drain is processed one-at-a-time, but the atomic
    claim keeps it safe regardless.)
    """
    while True:
        candidate = conn.execute(
            "SELECT id FROM portfolio_fact_jobs WHERE status = 'queued' ORDER BY id LIMIT 1"
        ).fetchone()
        if candidate is None:
            return None
        updated = conn.execute(
            "UPDATE portfolio_fact_jobs SET status = 'fetching' "
            "WHERE id = ? AND status = 'queued'",
            (candidate["id"],),
        )
        conn.commit()
        if updated.rowcount == 1:
            return conn.execute(
                "SELECT * FROM portfolio_fact_jobs WHERE id = ?", (candidate["id"],)
            ).fetchone()
        # Lost the race; try the next queued row.


def save_facts(conn: sqlite3.Connection, job: sqlite3.Row, facts: dict) -> int:
    """Write a dated snapshot from a completed facts fetch and close the job.

    ``facts`` carries the fields :func:`app.fetch.fetch_item_facts` returns
    (price, price_string, in_stock, rating, review_count, image_count, has_video,
    title); any missing key stores NULL. Booleans persist as 0/1. Returns the new
    snapshot row id.
    """
    cur = conn.execute(
        "INSERT INTO portfolio_item_facts "
        "(portfolio_item_id, user_id, walmart_item_id, price, price_string, "
        " in_stock, rating, review_count, image_count, has_video, title) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (
            job["portfolio_item_id"], job["user_id"], job["walmart_item_id"],
            facts.get("price"), facts.get("price_string"),
            _as_int_bool(facts.get("in_stock")),
            facts.get("rating"), facts.get("review_count"),
            facts.get("image_count"), _as_int_bool(facts.get("has_video")),
            facts.get("title"),
        ),
    )
    conn.execute(
        "UPDATE portfolio_fact_jobs SET status = 'done', finished_at = datetime('now'), "
        "message = NULL WHERE id = ?",
        (job["id"],),
    )
    conn.commit()
    logger.info("Saved facts snapshot item=%s job=%s", job["portfolio_item_id"], job["id"])
    return int(cur.lastrowid)


def mark_fact_failed(conn: sqlite3.Connection, job_id: int, message: str) -> None:
    """Mark a facts job ``error`` with a short reason (blocked, fetch failure)."""
    conn.execute(
        "UPDATE portfolio_fact_jobs SET status = 'error', finished_at = datetime('now'), "
        "message = ? WHERE id = ?",
        (message[:500], job_id),
    )
    conn.commit()


_ORPHAN_MESSAGE = "Interrupted — the worker restarted mid-fetch (marked failed on startup)."


def reclaim_orphaned_fact_jobs(conn: sqlite3.Connection) -> int:
    """Fail any facts job stuck ``fetching`` — call once on worker startup.

    The facts drain runs in the single worker process, so at startup every
    ``fetching`` row is orphaned (the process that owned it died mid-fetch). A
    missed daily snapshot is harmless — the next day's run captures a fresh one —
    so we don't requeue; we just clear the stuck state. Returns the count.
    """
    cur = conn.execute(
        "UPDATE portfolio_fact_jobs SET status = 'error', finished_at = datetime('now'), "
        "message = ? WHERE status = 'fetching'",
        (_ORPHAN_MESSAGE,),
    )
    conn.commit()
    if cur.rowcount:
        logger.warning("Reclaimed %d orphaned portfolio facts job(s)", cur.rowcount)
    return cur.rowcount


# ── facts history (read-side, user-scoped) — used by the trend UI ────────────────

def list_facts(conn: sqlite3.Connection, user_id: int, portfolio_item_id: int,
               limit: int | None = None) -> list[sqlite3.Row]:
    """Return a tracked item's fact snapshots oldest-first (for a trend chart).

    User-scoped: a snapshot is returned only when the item belongs to the caller.
    ``limit`` caps to the most recent N (still returned oldest-first).
    """
    if limit is not None:
        rows = conn.execute(
            "SELECT * FROM portfolio_item_facts "
            "WHERE portfolio_item_id = ? AND user_id = ? "
            "ORDER BY captured_at DESC, id DESC LIMIT ?",
            (portfolio_item_id, user_id, limit),
        ).fetchall()
        return list(reversed(rows))
    return conn.execute(
        "SELECT * FROM portfolio_item_facts "
        "WHERE portfolio_item_id = ? AND user_id = ? "
        "ORDER BY captured_at, id",
        (portfolio_item_id, user_id),
    ).fetchall()


def latest_facts(conn: sqlite3.Connection, user_id: int,
                 portfolio_item_id: int) -> sqlite3.Row | None:
    """Return the most recent fact snapshot for a user's item, or None."""
    return conn.execute(
        "SELECT * FROM portfolio_item_facts "
        "WHERE portfolio_item_id = ? AND user_id = ? "
        "ORDER BY captured_at DESC, id DESC LIMIT 1",
        (portfolio_item_id, user_id),
    ).fetchone()


def ratings_score(conn: sqlite3.Connection, user_id: int, brands: list[str],
                  as_of: str | None = None) -> dict:
    """Reviews & Ratings for a set of brands — the report's second Conversion driver.

    Averages each tracked product's *latest* captured star rating (one reading per
    product, newest ``captured_at`` wins) and sums their review counts, over the
    brand's managed portfolio items. Scoping to ``brands`` (the CI group's own brand
    names, matched case/space-insensitively) ties this to the same brand context as
    Content Readiness; an empty ``brands`` list short-circuits to an empty result.

    ``as_of`` (an ISO datetime) computes the figure as it stood at a past moment —
    the latest reading *on or before* that date — which is how the report derives the
    period-over-period delta and the Avg Star Rating trend without a separate history
    table (the daily/weekly facts snapshots are the history).

    Returns ``{avg, rated_count, review_total}`` — ``avg`` the mean star rating to one
    decimal (``None`` when no rated product qualifies), ``rated_count`` the number of
    products averaged, and ``review_total`` the summed review counts (0 when unknown).
    """
    wanted = [b.strip().lower() for b in brands if b and b.strip()]
    if not wanted:
        return {"avg": None, "rated_count": 0, "review_total": 0}

    placeholders = ",".join("?" for _ in wanted)
    params: list = [user_id, *wanted]
    as_of_clause = ""
    if as_of:
        as_of_clause = " AND f.captured_at <= ?"
        params.append(as_of)

    # One row per tracked product: its most recent rated snapshot (newest
    # captured_at, id as the tiebreak). Joined to portfolio_items for the brand
    # scope. Only snapshots that actually carried a rating count.
    rows = conn.execute(
        "SELECT rating, review_count FROM ("
        "  SELECT f.rating AS rating, f.review_count AS review_count,"
        "         ROW_NUMBER() OVER (PARTITION BY f.portfolio_item_id"
        "           ORDER BY f.captured_at DESC, f.id DESC) AS rn"
        "  FROM portfolio_item_facts f"
        "  JOIN portfolio_items p ON p.id = f.portfolio_item_id"
        "  WHERE f.user_id = ? AND f.rating IS NOT NULL"
        "    AND LOWER(TRIM(p.brand)) IN (" + placeholders + ")" + as_of_clause +
        ") WHERE rn = 1",
        params,
    ).fetchall()

    if not rows:
        return {"avg": None, "rated_count": 0, "review_total": 0}

    ratings = [r["rating"] for r in rows]
    review_total = sum(r["review_count"] or 0 for r in rows)
    avg = round(sum(ratings) / len(ratings), 1)
    logger.debug("Ratings user_id=%s brands=%s as_of=%s → avg=%s n=%d reviews=%d",
                 user_id, wanted, as_of, avg, len(ratings), review_total)
    return {"avg": avg, "rated_count": len(ratings), "review_total": review_total}


def ratings_by_item(conn: sqlite3.Connection, user_id: int, brands: list[str]) -> list[dict]:
    """Latest star rating + review count for each of a brand's managed products.

    Backs the report's Ratings & Reviews slide (the per-item table and reviews-by-item
    chart). Unlike :func:`ratings_score` this keeps products separate and includes the
    brand's items that have **no** captured rating yet (``rating``/``review_count`` come
    back ``None``) so the table can show them as "—", mirroring the on-screen view.
    Returns ``[{item_id, title, rating, review_count}]`` most-reviewed first (rated
    products before unrated), then by title. An empty ``brands`` scope short-circuits.
    """
    wanted = [b.strip().lower() for b in brands if b and b.strip()]
    if not wanted:
        return []

    placeholders = ",".join("?" for _ in wanted)
    # Every managed item for the brand, LEFT-joined to its most recent facts snapshot
    # (newest captured_at wins), so an unrated item still appears with NULL rating.
    rows = conn.execute(
        "SELECT p.item_id AS item_id, p.title AS title, f.rating AS rating, "
        "       f.review_count AS review_count "
        "FROM portfolio_items p "
        "LEFT JOIN ("
        "  SELECT portfolio_item_id, rating, review_count FROM ("
        "    SELECT portfolio_item_id, rating, review_count, ROW_NUMBER() OVER ("
        "      PARTITION BY portfolio_item_id ORDER BY captured_at DESC, id DESC) AS rn "
        "    FROM portfolio_item_facts WHERE user_id = ?"
        "  ) WHERE rn = 1"
        ") f ON f.portfolio_item_id = p.id "
        "WHERE p.user_id = ? AND LOWER(TRIM(p.brand)) IN (" + placeholders + ") "
        # Rated products first (NULL review_count sinks via COALESCE), highest volume
        # at the top, then alphabetical so the order is stable.
        "ORDER BY COALESCE(f.review_count, -1) DESC, p.title",
        [user_id, user_id, *wanted],
    ).fetchall()
    return [{"item_id": r["item_id"], "title": r["title"], "rating": r["rating"],
             "review_count": r["review_count"]} for r in rows]


def _as_int_bool(value) -> int | None:
    """Normalize a tri-state boolean fact to 1/0/NULL for storage."""
    if value is None:
        return None
    return 1 if value else 0
