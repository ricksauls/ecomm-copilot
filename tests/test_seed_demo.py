"""Tests for the demo-account seeder (app.seed_demo) and its sweep-exclusion flag.

Covers three things the demo depends on:
  • the `demo` column migrates onto a pre-existing portfolio_items table;
  • the three item-tracking sweeps skip demo=1 items (so a seeded story is never
    scraped) while still processing real items;
  • seed()/—reset build the expected, idempotent, self-consistent dataset.
"""

import sqlite3
from datetime import date, timedelta

import pytest

from app import (
    access,
    db,
    enqueue_item_tracking,
    item_rank,
    portfolio_perf,
    seed_demo,
    tracking,
)
from app.db import get_db
from app.users import create_local_user

# Derived from the seeder's own data so these stay correct as the demo lineup grows:
# every brand contributes its hero item plus its extra SKUs; each brand is one CI group.
EXPECTED_SHOWCASE = len(seed_demo.SHOWCASE_BRANDS) + sum(
    len(b.get("extra_items", ())) for b in seed_demo.SHOWCASE_BRANDS
)
EXPECTED_SANDBOX = len(seed_demo.SANDBOX_ITEMS)
EXPECTED_GROUPS = len(seed_demo.SHOWCASE_BRANDS)


def _insert(db_conn, uid, item_id, *, tracked, demo, brand="Tabasco", keyword="hot sauce"):
    """Insert a tracked/untracked item with one keyword; return its pk."""
    db_conn.execute(
        "INSERT INTO portfolio_items (user_id, brand, walmart_url, item_id, dedupe_key, "
        "title, title_status, tracked, demo) VALUES (?, ?, ?, ?, ?, ?, 'done', ?, ?)",
        (uid, brand, f"https://www.walmart.com/ip/{item_id}", item_id, item_id,
         f"{brand} {item_id}", tracked, demo),
    )
    pk = db_conn.execute(
        "SELECT id FROM portfolio_items WHERE item_id = ?", (item_id,)
    ).fetchone()["id"]
    db_conn.execute(
        "INSERT INTO portfolio_keywords (portfolio_item_id, user_id, slot, kind, keyword) "
        "VALUES (?, ?, 1, 'search', ?)",
        (pk, uid, keyword),
    )
    db_conn.commit()
    return pk


# ── Schema / migration ────────────────────────────────────────────────────────

def test_schema_has_demo_column_defaulting_zero(app):
    with app.app_context():
        conn = get_db()
        uid = create_local_user("s1@example.com", "password123")
        pk = _insert(conn, uid, "111", tracked=1, demo=0)
        assert conn.execute(
            "SELECT demo FROM portfolio_items WHERE id = ?", (pk,)
        ).fetchone()["demo"] == 0


def test_migrate_adds_demo_to_preexisting_portfolio_items():
    """A droplet DB whose portfolio_items predates the demo column migrates cleanly."""
    conn = sqlite3.connect(":memory:")
    # Pre-demo shape: has tracked/title/title_status but no demo column.
    conn.executescript(
        """
        CREATE TABLE portfolio_items (
          id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL,
          brand TEXT, walmart_url TEXT NOT NULL, item_id TEXT, amazon_url TEXT,
          dedupe_key TEXT NOT NULL, title TEXT, title_status TEXT NOT NULL DEFAULT 'queued',
          tracked INTEGER NOT NULL DEFAULT 0,
          created_at TEXT DEFAULT (datetime('now')), updated_at TEXT DEFAULT (datetime('now'))
        );
        """
    )
    conn.commit()

    db.ensure_schema(conn)  # must not raise "no such column: demo"

    cols = {r[1] for r in conn.execute("PRAGMA table_info(portfolio_items)")}
    assert "demo" in cols
    db.ensure_schema(conn)  # idempotent on the migrated DB


# ── Sweep exclusion ─────────────────────────────────────────────────────────

def test_sweeps_exclude_demo_items_but_keep_real_ones(app):
    with app.app_context():
        conn = get_db()
        uid = create_local_user("s2@example.com", "password123")
        _insert(conn, uid, "real-1", tracked=1, demo=0)   # should be swept
        _insert(conn, uid, "demo-1", tracked=1, demo=1)   # must be skipped

        # Daily rank sweep: one (item, keyword) job — the real item only.
        assert item_rank.enqueue_rank_jobs(conn) == 1
        # Weekly facts sweep: one job — the real item only.
        assert tracking.enqueue_fact_jobs(conn) == 1
        # Weekly readiness re-score: one re-score — the real item only.
        assert enqueue_item_tracking.enqueue_weekly_readiness(conn) == 1


# ── Seed build ───────────────────────────────────────────────────────────────

def test_seed_builds_expected_story(app):
    with app.app_context():
        conn = get_db()
        uid = create_local_user("s3@example.com", "password123")
        counts = seed_demo.seed(conn, uid, days=30)
        conn.commit()

        assert counts["showcase"] == EXPECTED_SHOWCASE
        assert counts["sandbox"] == EXPECTED_SANDBOX
        assert counts["groups"] == EXPECTED_GROUPS
        assert counts["readings"] > 0 and counts["scores"] > 0

        # Showcase: tracked + demo-flagged; sandbox: neither.
        assert conn.execute(
            "SELECT COUNT(*) c FROM portfolio_items WHERE user_id = ? AND demo = 1 AND tracked = 1",
            (uid,)).fetchone()["c"] == EXPECTED_SHOWCASE
        assert conn.execute(
            "SELECT COUNT(*) c FROM portfolio_items WHERE user_id = ? AND demo = 0 AND tracked = 0",
            (uid,)).fetchone()["c"] == EXPECTED_SANDBOX

        # Readiness scores carry the demo batch marker and are 'scored'.
        assert conn.execute(
            "SELECT COUNT(*) c FROM scored_items WHERE user_id = ? AND batch_id = ? "
            "AND status = 'scored'", (uid, seed_demo.DEMO_BATCH_ID)).fetchone()["c"] > 0

        # Dashboard defaults to the hero (first) brand's group.
        default_gid = conn.execute(
            "SELECT default_ci_group_id FROM users WHERE id = ?", (uid,)).fetchone()[0]
        hero = conn.execute(
            "SELECT id FROM ci_groups WHERE user_id = ? AND name = ?",
            (uid, seed_demo.SHOWCASE_BRANDS[0]["group"])).fetchone()["id"]
        assert default_gid == hero

        # The seeded items must NOT be swept (demo=1), and sandbox is untracked.
        assert item_rank.enqueue_rank_jobs(conn) == 0

        # Insights sees every showcase item (tracked=1) with readings in-window.
        end = date.today().isoformat()
        start = (date.today() - timedelta(days=30)).isoformat()
        rows = portfolio_perf.tracked_items_with_readings(conn, uid, start, end)
        assert len([r for r in rows if r["n"] > 0]) == EXPECTED_SHOWCASE

        # Seeded readings carry the organic/paid split (so the Organic/Paid block shows
        # without any backfill).
        assert conn.execute(
            "SELECT COUNT(*) c FROM portfolio_rank_readings r "
            "JOIN portfolio_items p ON p.id = r.portfolio_item_id "
            "WHERE p.user_id = ? AND r.item_sponsored_slots IS NOT NULL", (uid,)
        ).fetchone()["c"] > 0
        # The portfolio roll-up now reports a real organic/paid split for the brand.
        summ = portfolio_perf.portfolio_rank_summary(conn, uid, start, end)
        assert summ["organic_share"] is not None and summ["paid_share"] is not None
        # At least one showcase item's keywords differ in Share of Search (not just rank).
        showcase = conn.execute(
            "SELECT id FROM portfolio_items WHERE user_id = ? AND demo = 1", (uid,)
        ).fetchall()
        varied = any(
            len({kw["share"] for kw in portfolio_perf.item_keyword_readings(conn, uid, it["id"], start, end)
                 if kw["share"] is not None}) > 1
            for it in showcase
        )
        assert varied, "expected an item's keywords to differ in share of search"


def test_rank_reading_split_is_consistent_and_bounded():
    import random
    rng = random.Random(42)
    for _ in range(300):
        r = seed_demo._rank_reading("losing", 0.5, False, rng, kw_factor=1.0)
        isp, tsp = r["item_sponsored_slots"], r["total_sponsored_slots"]
        assert 0 <= isp <= r["item_slots"]
        assert isp <= tsp <= r["total_slots"]
        # A sponsored rank exists iff the item holds a paid slot (kept consistent).
        assert (r["sponsored_rank"] is not None) == (isp > 0)


def test_rank_reading_kw_factor_scales_share():
    import random

    def summed_share(factor):
        rng = random.Random(7)
        item = total = 0
        for i in range(60):
            r = seed_demo._rank_reading("leader", i / 59, False, rng, kw_factor=factor)
            item += r["item_slots"]
            total += r["total_slots"]
        return item / total

    # Same role + seed → identical rng draws; only the per-keyword factor moves share.
    assert summed_share(1.35) > summed_share(0.65)


def test_seed_reset_is_idempotent_and_spares_real_items(app):
    with app.app_context():
        conn = get_db()
        uid = create_local_user("s4@example.com", "password123")
        # A real item the presenter might have added — reset must not touch it.
        real_pk = _insert(conn, uid, "999001", tracked=1, demo=0, brand="RealCo")

        first = seed_demo.seed(conn, uid, days=30)
        conn.commit()

        seed_demo._reset(conn, uid)
        second = seed_demo.seed(conn, uid, days=30)
        conn.commit()

        assert first == second  # deterministic re-seed yields identical counts
        # Exactly one set of demo content remains (no duplication).
        assert conn.execute(
            "SELECT COUNT(*) c FROM portfolio_items WHERE user_id = ? AND demo = 1",
            (uid,)).fetchone()["c"] == EXPECTED_SHOWCASE
        # The real item survived the reset.
        assert conn.execute(
            "SELECT COUNT(*) c FROM portfolio_items WHERE id = ?", (real_pk,)
        ).fetchone()["c"] == 1


# ── Viewer grant (owner/helper split) ──────────────────────────────────────────

def test_viewer_grant_gives_helper_full_portfolio_access(app):
    """Seeding under an owner + --viewer-email lets the viewer see the whole story.

    Mirrors the demo setup: an admin owns the data, a separate user-role login is
    granted whole-portfolio view access and resolves to the owner's full portfolio.
    """
    with app.app_context():
        conn = get_db()
        owner_id = create_local_user("owner@example.com", "password123")
        viewer_id = create_local_user("viewer@example.com", "password123")

        seed_demo.seed(conn, owner_id, days=30)
        returned = seed_demo._grant_all(conn, owner_id, "viewer@example.com")
        conn.commit()
        assert returned == viewer_id

        # Exactly one 'all' grant, owner -> viewer.
        rows = conn.execute(
            "SELECT owner_user_id, grantee_user_id, scope_type, scope_ref "
            "FROM portfolio_grants"
        ).fetchall()
        assert len(rows) == 1
        assert tuple(rows[0]) == (owner_id, viewer_id, "all", None)

        # The viewer resolves — through app.access — to the owner's whole portfolio.
        viewer = conn.execute(
            "SELECT * FROM users WHERE id = ?", (viewer_id,)
        ).fetchone()
        scope = access.resolve_item_scope(conn, viewer)
        assert scope.owner_id == owner_id
        assert scope.unrestricted and not scope.denied
        ci = access.resolve_ci_scope(conn, viewer)
        assert ci.owner_id == owner_id and ci.unrestricted
        assert access.is_helper(conn, viewer) is True


def test_viewer_grant_is_idempotent(app):
    """Re-running the grant (every re-seed does) never duplicates the row."""
    with app.app_context():
        conn = get_db()
        owner_id = create_local_user("o2@example.com", "password123")
        create_local_user("v2@example.com", "password123")
        seed_demo._grant_all(conn, owner_id, "v2@example.com")
        seed_demo._grant_all(conn, owner_id, "v2@example.com")
        conn.commit()
        assert conn.execute(
            "SELECT COUNT(*) c FROM portfolio_grants"
        ).fetchone()["c"] == 1


def test_viewer_grant_rejects_self_and_missing(app):
    """A grant to the owner itself, or to a nonexistent account, is a hard error."""
    with app.app_context():
        conn = get_db()
        owner_id = create_local_user("o3@example.com", "password123")
        with pytest.raises(SystemExit):
            seed_demo._grant_all(conn, owner_id, "o3@example.com")  # self
        with pytest.raises(SystemExit):
            seed_demo._grant_all(conn, owner_id, "nobody@example.com")  # missing
