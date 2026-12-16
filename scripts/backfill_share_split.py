#!/usr/bin/env python3
"""One-off backfill: give an account's historical rank readings an organic/paid
split, so the Share of Search -> Organic/Paid block shows immediately for a demo.

Only the two new columns (item_sponsored_slots / total_sponsored_slots) are written,
so Total Share and every other visible number stay identical. Scoped to one account's
tracked items. Dry run by default; --apply writes; --revert undoes it.
"""
import argparse
import sqlite3
import sys

DEFAULT_CUTOFF = "2026-11-09"
PAID_BUCKETS = (0.0, 0.25, 0.45, 0.65)
PAGE_AD_BASE = 0.20


def _paid_fraction(item_key: str) -> float:
    h = 0
    for ch in item_key or "":
        h = (h * 31 + ord(ch)) & 0xFFFFFFFF
    return PAID_BUCKETS[h % len(PAID_BUCKETS)]


def _split_for_row(item_key: str, item_slots: int, total_slots: int):
    frac = _paid_fraction(item_key)
    item_spon = max(0, min(item_slots, round(item_slots * frac)))
    page_ads = round(total_slots * (PAGE_AD_BASE + frac * 0.25))
    total_spon = max(item_spon, min(total_slots, page_ads))
    return item_spon, total_spon


def _resolve_user(conn, email):
    row = conn.execute("SELECT id FROM users WHERE email = ?", (email,)).fetchone()
    if not row:
        sys.exit(f"No user found for email {email!r} in this database.")
    return int(row[0])


def backfill(conn, uid, apply):
    rows = conn.execute(
        "SELECT r.id, r.walmart_item_id, r.item_slots, r.total_slots "
        "FROM portfolio_rank_readings r "
        "JOIN portfolio_items p ON p.id = r.portfolio_item_id "
        "WHERE r.user_id = ? AND p.tracked = 1 AND r.item_sponsored_slots IS NULL",
        (uid,),
    ).fetchall()
    updates = []
    for rid, item_key, item_slots, total_slots in rows:
        isp, tsp = _split_for_row(item_key or str(rid), item_slots or 0, total_slots or 0)
        updates.append((isp, tsp, rid))
    print(f"Backfill: {len(updates)} historical reading(s) would get an organic/paid split.")
    for isp_s, tsp_s, rid_s in updates[:3]:
        print(f"  sample item_sponsored={isp_s} total_sponsored={tsp_s} (id={rid_s})")
    if apply and updates:
        conn.executemany(
            "UPDATE portfolio_rank_readings "
            "SET item_sponsored_slots = ?, total_sponsored_slots = ? WHERE id = ?",
            updates,
        )
        conn.commit()
        print(f"APPLIED: wrote the split onto {len(updates)} reading(s).")
    elif not apply:
        print("Dry run - nothing written. Re-run with --apply to write.")
    return len(updates)


def revert(conn, uid, cutoff, apply):
    n = conn.execute(
        "SELECT COUNT(*) FROM portfolio_rank_readings "
        "WHERE user_id = ? AND captured_at < ? AND item_sponsored_slots IS NOT NULL",
        (uid, cutoff),
    ).fetchone()[0]
    print(f"Revert: {n} reading(s) before {cutoff} would have their split nulled.")
    if apply and n:
        conn.execute(
            "UPDATE portfolio_rank_readings "
            "SET item_sponsored_slots = NULL, total_sponsored_slots = NULL "
            "WHERE user_id = ? AND captured_at < ? AND item_sponsored_slots IS NOT NULL",
            (uid, cutoff),
        )
        conn.commit()
        print(f"APPLIED: reverted {n} reading(s).")
    elif not apply:
        print("Dry run - nothing written. Re-run with --apply to revert.")
    return n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", required=True)
    ap.add_argument("--email", required=True)
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--revert", action="store_true")
    ap.add_argument("--cutoff", default=DEFAULT_CUTOFF)
    args = ap.parse_args()
    conn = sqlite3.connect(args.db)
    try:
        uid = _resolve_user(conn, args.email)
        print(f"Target: {args.email} (user_id={uid}) in {args.db}")
        if args.revert:
            revert(conn, uid, args.cutoff, args.apply)
        else:
            backfill(conn, uid, args.apply)
    finally:
        conn.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
