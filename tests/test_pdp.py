"""Tests for PDP Content Scoring: URL/CSV parsing and the intake route."""

import io

from werkzeug.datastructures import FileStorage

from app import pdp

# --- Unit: validation and parsing ----------------------------------------


def test_validate_item_url_accepts_http_and_https():
    url = "https://www.walmart.com/ip/10294528"
    assert pdp.validate_item_url(url) == url
    assert pdp.validate_item_url("  http://walmart.com/ip/1  ") == "http://walmart.com/ip/1"


def test_validate_item_url_rejects_non_http_and_junk():
    assert pdp.validate_item_url("javascript:alert(1)") is None
    assert pdp.validate_item_url("ftp://host/x") is None
    assert pdp.validate_item_url("just some text") is None
    assert pdp.validate_item_url("") is None
    assert pdp.validate_item_url("https://" + "a" * 3000) is None


def test_item_number_from_url():
    assert pdp.item_number_from_url("https://www.walmart.com/ip/seort/10294528") == "10294528"
    assert pdp.item_number_from_url("https://www.walmart.com/ip/10294528") == "10294528"
    assert pdp.item_number_from_url("https://www.walmart.com/ip/some-name") is None


def test_clean_brand_trims_bounds_and_blanks_to_none():
    assert pdp.clean_brand("  Tabasco  ") == "Tabasco"
    assert pdp.clean_brand("") is None
    assert pdp.clean_brand("   ") is None
    assert pdp.clean_brand(None) is None
    assert len(pdp.clean_brand("x" * 500)) == pdp.MAX_BRAND_LEN


def test_collect_items_dedupes_and_reports_rejects():
    accepted, rejected = pdp.collect_items(
        [
            "https://www.walmart.com/ip/1",
            "https://www.walmart.com/ip/1",  # duplicate
            "not-a-url",
            "",  # empty is ignored, not rejected
        ],
        None,
    )
    assert accepted == ["https://www.walmart.com/ip/1"]
    assert rejected == ["not-a-url"]


def test_collect_items_skips_untouched_autofill_prefix():
    # The intake fields autofill WALMART_IP_PREFIX; a row left at just the prefix
    # (no item number) is incomplete and should be dropped silently, not rejected.
    accepted, rejected = pdp.collect_items(
        [
            pdp.WALMART_IP_PREFIX,           # untouched autofill -> skipped
            pdp.WALMART_IP_PREFIX + "10294528",  # completed -> accepted
            "https://www.walmart.com/ip/no-number",  # item-less, edited -> rejected
        ],
        None,
    )
    assert accepted == ["https://www.walmart.com/ip/10294528"]
    assert rejected == ["https://www.walmart.com/ip/no-number"]


def test_urls_from_csv_scans_any_cell():
    data = b"url\nhttps://www.walmart.com/ip/111\nsomething,https://www.walmart.com/ip/222\ngarbage\n"
    fs = FileStorage(stream=io.BytesIO(data), filename="items.csv")
    assert pdp.urls_from_csv(fs) == [
        "https://www.walmart.com/ip/111",
        "https://www.walmart.com/ip/222",
    ]


# --- Route ---------------------------------------------------------------


def test_pdp_requires_login(client):
    resp = client.get("/app/pdp-scoring")
    assert resp.status_code == 302
    assert "/signin" in resp.headers["Location"]


def test_pdp_get_renders_form(client, auth, app):
    from app import portfolio
    from app.db import get_db

    auth.register()
    with app.app_context():
        db = get_db()
        uid = db.execute("SELECT id FROM users LIMIT 1").fetchone()[0]
        portfolio.add_item(db, uid, "Tabasco", "https://www.walmart.com/ip/10294528", None)
        db.commit()
    resp = client.get("/app/pdp-scoring")
    assert resp.status_code == 200
    assert b"Score Items" in resp.data
    # Items are chosen from the managed-items dropdown; manual URL entry and CSV
    # upload were removed (adding items lives on Portfolio Management).
    assert b"Choose from your managed items" in resp.data
    assert b'id="pf-managed-urls"' in resp.data
    # The dropdown is searchable (portfolio.js filters the options in place via the
    # same data-portfolio-filter contract as the Portfolio list / CI setup).
    assert b"data-portfolio-filter" in resp.data
    assert b"data-filter-search" in resp.data
    assert b"js/portfolio.js" in resp.data
    assert b'id="csv"' not in resp.data
    # The scoring intake has no brand field (brand is captured from the PDP by the
    # worker, not typed here).
    assert b'name="brand"' not in resp.data


def test_pdp_post_enqueues_and_redirects(client, auth):
    auth.register()
    resp = client.post(
        "/app/pdp-scoring",
        data={"urls": ["https://www.walmart.com/ip/10294528", "not-a-url"]},
    )
    assert resp.status_code == 302
    assert resp.headers["Location"].endswith("/app/pdp-scoring/results")
    # The results page shows the enqueued item as queued (worker not running).
    results = client.get("/app/pdp-scoring/results")
    assert results.status_code == 200
    assert b"10294528" in results.data
    assert b"Queued" in results.data


def test_pdp_post_csv_no_longer_accepted(client, auth):
    # CSV upload was removed from the scoring intake — the only input is the
    # managed-items dropdown — so a posted CSV is ignored and nothing enqueues.
    auth.register()
    resp = client.post(
        "/app/pdp-scoring",
        data={"csv": (io.BytesIO(b"https://www.walmart.com/ip/555\n"), "items.csv")},
        content_type="multipart/form-data",
    )
    assert resp.status_code == 400
    # The rejected CSV enqueues nothing, so the results page shows the
    # empty-batch state and no scored row for the posted "/ip/555" item.
    # Assert that directly instead of scanning the page for the bare digits
    # "555": those also appear in the mtime-based "?v=" cache-buster on every
    # static asset URL (static_url in app/__init__.py), so on a fresh CI
    # checkout whose timestamp happened to contain "555" the old substring
    # check flaked (green on an immediate rerun at a different second).
    results = client.get("/app/pdp-scoring/results")
    assert b"No items in this batch" in results.data
    assert b"/ip/555" not in results.data


def test_pdp_post_empty_is_rejected(client, auth):
    auth.register()
    resp = client.post("/app/pdp-scoring", data={"urls": ["not-a-url"]})
    assert resp.status_code == 400
    assert b"Select at least one managed item" in resp.data


def test_pdp_status_reports_pending(client, auth):
    auth.register()
    client.post("/app/pdp-scoring", data={"urls": ["https://www.walmart.com/ip/10294528"]})
    status = client.get("/app/pdp-scoring/status").get_json()
    assert status["pending"] is True
    assert status["items"][0]["item_id"] == "10294528"
    assert status["items"][0]["status"] == "queued"
