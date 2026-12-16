"""Smoke tests for the three built pages.

These assert the routes render and return the expected surface, not pixel
fidelity. They exist so CI catches template/route breakage on every push.
"""


def test_landing_renders(client):
    resp = client.get("/")
    assert resp.status_code == 200
    # Verbatim hero copy from the design.
    assert b"Your eCommerce CoPilot." in resp.data


def test_static_assets_are_cache_busted(client):
    # static_url() appends a ?v=<mtime> so edited CSS/JS reaches returning users
    # despite the long Expires header on /static.
    resp = client.get("/")
    assert b"css/tokens.css?v=" in resp.data


def test_signin_renders(client):
    resp = client.get("/signin")
    assert resp.status_code == 200
    assert b"Welcome back" in resp.data


def test_dashboard_renders_when_authenticated(client, auth):
    # Registering logs the user in, so the guarded dashboard is reachable. The page
    # is now just the Portfolio header + the performance briefing; everything that
    # used to sit below the cards (KPI row, activity tables, seasonal nudges) is
    # gone while the Opportunities area is rebuilt.
    auth.register()
    resp = client.get("/app")
    assert resp.status_code == 200
    assert b"Portfolio" in resp.data
    assert b"brands" in resp.data and b"products" in resp.data
    # A fresh account has no monitoring group, so the briefing prompts setup.
    assert b"Set up tracking" in resp.data
    # The old under-card content and its enhancement script are removed.
    assert b"Scored This Month" not in resp.data
    assert b"Products managed" not in resp.data
    assert b"Products losing ground" not in resp.data
    assert b"js/dashboard.js" not in resp.data


def test_dashboard_header_drops_agency_name(client, auth):
    # The header is a plain "Portfolio" + counts; the demo agency name and the old
    # per-user email headline are no longer the page title.
    auth.register(email="rick@example.com")
    body = client.get("/app").data
    assert b"Portfolio" in body
    assert b"Meridian Commerce Group" not in body


def test_set_default_brand_persists_and_loads_and_guards_ownership(client, auth, app):
    # Saving a default brand persists it and makes the dashboard load that brand
    # when no ?group_id= is given; a group the user doesn't own is rejected.
    from app import ci_config
    from app.db import get_db
    from app.users import create_local_user

    auth.register(email="def@example.com")
    with app.app_context():
        db = get_db()
        uid = db.execute("SELECT id FROM users WHERE email = ?",
                         ("def@example.com",)).fetchone()[0]
        g1 = ci_config.create_group(db, uid, "Brand A", mode="monitoring")
        g2 = ci_config.create_group(db, uid, "Brand B", mode="monitoring")
        ci_config.add_brand(db, g1, uid, "Alpha", "mine")
        ci_config.add_brand(db, g2, uid, "Beta", "mine")
        other_uid = create_local_user("other@example.com", "password123")
        og = ci_config.create_group(db, other_uid, "Theirs", mode="monitoring")
        db.commit()

    resp = client.post("/app/dashboard/default-brand", data={"group_id": g1})
    assert resp.status_code in (302, 303)
    with app.app_context():
        db = get_db()
        saved = db.execute("SELECT default_ci_group_id FROM users WHERE id = ?",
                           (uid,)).fetchone()[0]
        assert saved == g1

    # With no group_id, the dashboard now loads the saved default (Brand A), not the
    # newest group (Brand B) — assert g1 is the selected option, since both brand
    # labels appear in the selector regardless.
    body = client.get("/app").data
    assert f'value="{g1}" selected'.encode() in body

    # A forged id for another user's group is rejected, not stored (IDOR gate).
    assert client.post("/app/dashboard/default-brand", data={"group_id": og}).status_code == 404


def test_pdp_scoring_page_renders(client, auth):
    # The guarded intake page renders with its heading, and no longer shows the
    # removed "Content Scoring" eyebrow or the topbar search / client-view UI.
    auth.register()
    resp = client.get("/app/pdp-scoring")
    assert resp.status_code == 200
    assert b"Score Product Detail Page(s)" in resp.data
    # The eyebrow line is gone (the rail nav item keeps its own label).
    assert b"(Product Detail Page) Content Scoring" not in resp.data
    assert b"Search products, brands" not in resp.data
    assert b"Client view" not in resp.data
    # "What we score" band reflects the paused dimensions: 4 cards, no Attributes
    # card, no video mention.
    assert resp.data.count(b'class="dim-name"') == 4
    assert b"four dimensions" in resp.data
    assert b">Attributes<" not in resp.data
    assert b"video" not in resp.data
    # Infographic and lifestyle scoring are off, so they're not advertised; the
    # length signals are.
    assert b"infographic" not in resp.data
    assert b"lifestyle" not in resp.data
    # "&" is HTML-escaped to "&amp;" in the rendered output.
    assert b"Character &amp; word count" in resp.data
    assert b"Word count, depth" in resp.data


def test_results_page_shows_product_title(client, auth, app):
    # End-to-end through the real route (not just the template): enqueue an item,
    # score it with a title, and confirm the results page renders that title.
    # Guards against the route's row-view dropping the title column.
    auth.register()
    client.post("/app/pdp-scoring", data={"urls": "https://www.walmart.com/ip/12345"})
    with app.app_context():
        from app import jobs
        from app.db import get_db
        db = get_db()
        row = db.execute("SELECT id FROM scored_items ORDER BY id DESC LIMIT 1").fetchone()
        jobs.save_result(db, row["id"], 80, {"overall": 80, "dimensions": []},
                         "Acme Widget Deluxe, 3-Pack")
    resp = client.get("/app/pdp-scoring/results")
    assert resp.status_code == 200
    assert b"Acme Widget Deluxe, 3-Pack" in resp.data
    # A scored batch offers the PDF download.
    assert b"Download PDF" in resp.data


def test_results_pdf_download(client, auth, app):
    auth.register()
    client.post("/app/pdp-scoring", data={"urls": "https://www.walmart.com/ip/12345"})
    with app.app_context():
        from app import jobs
        from app.db import get_db
        db = get_db()
        row = db.execute("SELECT id FROM scored_items ORDER BY id DESC LIMIT 1").fetchone()
        jobs.save_result(db, row["id"], 80, {"overall": 80, "dimensions": [
            {"key": "title", "label": "Title", "score": 80, "weight": 18,
             "available": True, "findings": ["ok"], "recommendations": ["do x"]},
        ]}, "Acme Widget")
    resp = client.get("/app/pdp-scoring/results.pdf")
    assert resp.status_code == 200
    assert resp.mimetype == "application/pdf"
    assert resp.data[:5] == b"%PDF-"  # real PDF, not an error page
    assert "attachment" in resp.headers.get("Content-Disposition", "")


def test_results_shows_progress_while_pending(client, auth):
    # A freshly enqueued (unscored) batch is pending: the subtitle shows the
    # in-progress text and a progress bar (0 of 1 so far), and no longer uses the
    # flashing class (that cue moved to the progress bar on this screen).
    auth.register()
    client.post("/app/pdp-scoring", data={"urls": "https://www.walmart.com/ip/12345"})
    resp = client.get("/app/pdp-scoring/results")
    assert b"scoring in progress" in resp.data
    assert b'role="progressbar"' in resp.data
    assert b"0 of 1 scored" in resp.data
    assert b"less than a minute left" in resp.data  # ETA for one remaining item
    assert b"subtitle-scoring" not in resp.data  # no text flashing on this screen


def test_eta_label_thresholds():
    from app.routes.pages import _eta_label

    assert _eta_label(0) is None            # nothing left -> no estimate
    assert _eta_label(1) == "less than a minute left"   # 12s
    assert _eta_label(4) == "less than a minute left"   # 48s
    assert _eta_label(5) == "about 1 min left"          # 60s
    assert _eta_label(25) == "about 5 min left"         # 300s


def test_results_pdf_requires_login(client):
    resp = client.get("/app/pdp-scoring/results.pdf")
    assert resp.status_code == 302
    assert "/signin" in resp.headers["Location"]


def test_unknown_route_404(client):
    resp = client.get("/does-not-exist")
    assert resp.status_code == 404
    assert b"This page isn't here." in resp.data


def test_security_headers_present(client):
    resp = client.get("/")
    assert resp.headers["X-Content-Type-Options"] == "nosniff"
    assert "Content-Security-Policy" in resp.headers


def test_view_all_shows_all_time_records(client, auth, app):
    # The dashboard table is month-scoped, but each View All screen shows every
    # record for that activity — including rows from earlier months.
    from app import jobs
    from app.db import get_db

    auth.register(email="va@example.com")
    with app.app_context():
        db = get_db()
        uid = db.execute("SELECT id FROM users WHERE email = ?", ("va@example.com",)).fetchone()["id"]
        ids = jobs.enqueue_items(db, uid, [
            {"url": "https://www.walmart.com/ip/555", "item": "555", "brand": "Acme"},
        ])
        jobs.save_result(db, ids[0], 77, {"overall": 77}, "Old Scored Product")
        # Backdate to a prior month so "this month" would exclude it.
        db.execute("UPDATE scored_items SET created_at = '2020-01-05 00:00:00' WHERE id = ?",
                   (ids[0],))
        db.commit()

    # View All: all-time, so the old (prior-month) row appears.
    resp = client.get("/app/activity/scored")
    assert resp.status_code == 200
    assert b"Old Scored Product" in resp.data
    assert b"Brands/Products Scored" in resp.data


def test_scoring_history_groups_by_run(client, auth, app):
    # View Scoring History rolls items up by scoring run: a run of five items is
    # ONE row showing up to three brands/products plus "And 2 more…", retitled
    # "Brands/Products Scored", and still linking back to reopen the run.
    from app import jobs
    from app.db import get_db

    auth.register(email="runs@example.com")
    with app.app_context():
        db = get_db()
        uid = db.execute("SELECT id FROM users WHERE email = ?", ("runs@example.com",)).fetchone()["id"]
        # One enqueue_items call == one batch == one run.
        ids = jobs.enqueue_items(db, uid, [
            {"url": f"https://www.walmart.com/ip/{n}", "item": str(n), "brand": f"Brand{n}"}
            for n in range(1, 6)
        ])
        for i, sid in enumerate(ids, start=1):
            jobs.save_result(db, sid, 80 + i, {"overall": 80 + i}, f"Product {i}")
        db.commit()

    body = client.get("/app/activity/scored").data
    assert b"Brands/Products Scored" in body          # retitled heading + table
    assert b"And 2 more" in body                      # 5 items - 3 shown = 2 more
    # Five items collapse into a single run row (one row link).
    assert body.count(b"dash-row-runs") == 1
    # The three most-recent items in the run show; the other two are hidden.
    assert b"Product 5" in body and b"Product 3" in body
    assert b"Product 1" not in body and b"Product 2" not in body


def test_history_search_bar_and_blob_cover_hidden_run_items(client, auth, app):
    # Every history screen carries a search box, and a grouped scoring run's
    # data-search blob covers ALL items in the run (incl. the two not shown on the
    # row) and their item numbers — so a search finds a run by any of its items.
    from app import jobs
    from app.db import get_db

    auth.register(email="search@example.com")
    with app.app_context():
        db = get_db()
        uid = db.execute("SELECT id FROM users WHERE email = ?", ("search@example.com",)).fetchone()["id"]
        ids = jobs.enqueue_items(db, uid, [
            {"url": f"https://www.walmart.com/ip/{n}", "item": str(n), "brand": f"Brand{n}"}
            for n in range(1, 6)
        ])
        for i, sid in enumerate(ids, start=1):
            jobs.save_result(db, sid, 80 + i, {"overall": 80 + i}, f"Product {i}")
        db.commit()

    body = client.get("/app/activity/scored").data
    assert b'class="dash-search"' in body                       # the filter box renders
    assert b"data-search=" in body
    # "Product 1" / "Product 2" are hidden from the row display, but their lowercased
    # text and item numbers live in the searchable blob so the run is findable by them.
    assert b"Product 1" not in body and b"product 1" in body
    assert b"brand2" in body                                    # brand of a hidden item


def test_view_all_unknown_kind_404s(client, auth):
    auth.register(email="va2@example.com")
    assert client.get("/app/activity/bogus").status_code == 404


def test_view_all_requires_login(client):
    # Guarded like the rest of the workspace — anonymous is redirected to sign-in.
    resp = client.get("/app/activity/scored")
    assert resp.status_code in (301, 302)


def test_activity_rows_link_to_results(client, auth, app):
    # View All rows carry a per-item results link, and that route opens the item's
    # results (ownership-checked).
    from app import jobs
    from app.db import get_db

    auth.register(email="rowlink@example.com")
    with app.app_context():
        db = get_db()
        uid = db.execute("SELECT id FROM users WHERE email = ?", ("rowlink@example.com",)).fetchone()["id"]
        ids = jobs.enqueue_items(db, uid, [{"url": "https://www.walmart.com/ip/321", "item": "321"}])
        jobs.save_result(db, ids[0], 88, {"overall": 88, "dimensions": []}, "Linked Product")
        db.commit()
        sid = ids[0]

    # The View All screen renders the row as a link to the per-item results route.
    body = client.get("/app/activity/scored").data
    assert f"/app/pdp-scoring/item/{sid}".encode() in body

    # Following it lands on the scoring results page for that item.
    resp = client.get(f"/app/pdp-scoring/item/{sid}", follow_redirects=True)
    assert resp.status_code == 200
    assert b"Linked Product" in resp.data


def test_activity_item_route_is_ownership_scoped(client, auth, app):
    # Another user's scored item id must not be viewable.
    from app import jobs
    from app.db import get_db

    auth.register(email="owner-a@example.com")
    with app.app_context():
        db = get_db()
        owner = db.execute("SELECT id FROM users WHERE email = ?", ("owner-a@example.com",)).fetchone()["id"]
        ids = jobs.enqueue_items(db, owner, [{"url": "https://www.walmart.com/ip/1", "item": "1"}])
        jobs.save_result(db, ids[0], 50, {"overall": 50}, "Private")
        db.commit()
        foreign_sid = ids[0]

    # Sign in as a different user; the first user's item id 404s.
    auth.logout()
    auth.register(email="intruder-b@example.com")
    assert client.get(f"/app/pdp-scoring/item/{foreign_sid}").status_code == 404


def test_view_copy_scopes_to_selection_and_lists_missing(client, auth, app):
    # "View copy results" scoped to the ticked items shows copy for those that
    # have it and lists the rest with a "copy not created" note.
    from app import copy_jobs, jobs
    from app.db import get_db
    from app.routes.pages import _BATCH_KEY

    auth.register(email="vc@example.com")
    with app.app_context():
        db = get_db()
        uid = db.execute("SELECT id FROM users WHERE email = ?", ("vc@example.com",)).fetchone()["id"]
        sids = jobs.enqueue_items(db, uid, [
            {"url": "https://w/ip/10", "item": "10", "brand": "Acme"},
            {"url": "https://w/ip/11", "item": "11", "brand": "Globex"},
        ])
        jobs.save_result(db, sids[0], 80, {"overall": 80}, "Has Copy Product")
        jobs.save_result(db, sids[1], 70, {"overall": 70}, "No Copy Product")
        # Copy exists only for the first item.
        copy_jobs.enqueue_copy_items(db, uid, [{"url": "https://w/ip/10", "item": "10"}])
        db.commit()

    with client.session_transaction() as sess:
        sess[_BATCH_KEY] = sids

    resp = client.get(
        f"/app/pdp-scoring/view-copy?item_ids={sids[0]}&item_ids={sids[1]}",
        follow_redirects=True,
    )
    assert resp.status_code == 200
    body = resp.data
    assert b"Copy has not been created for this item." in body  # the missing note
    assert b"No Copy Product" in body                           # the uncovered item is listed


def test_row_click_opens_whole_run(client, auth, app):
    # Clicking one item's row opens the whole run it was submitted with — all items
    # scored together (sharing a batch_id) appear, not just the clicked one.
    from app import jobs
    from app.db import get_db

    auth.register(email="run@example.com")
    with app.app_context():
        db = get_db()
        uid = db.execute("SELECT id FROM users WHERE email = ?", ("run@example.com",)).fetchone()["id"]
        ids = jobs.enqueue_items(db, uid, [
            {"url": "https://www.walmart.com/ip/111", "item": "111"},
            {"url": "https://www.walmart.com/ip/222", "item": "222"},
            {"url": "https://www.walmart.com/ip/333", "item": "333"},
        ])
        jobs.save_result(db, ids[0], 70, {"overall": 70}, "Run Item A")
        jobs.save_result(db, ids[1], 80, {"overall": 80}, "Run Item B")
        jobs.save_result(db, ids[2], 90, {"overall": 90}, "Run Item C")
        # A separate, later run — must NOT bleed into the first run's results.
        other = jobs.enqueue_items(db, uid, [{"url": "https://www.walmart.com/ip/999", "item": "999"}])
        jobs.save_result(db, other[0], 60, {"overall": 60}, "Other Run Item")
        db.commit()
        clicked = ids[1]

    # Clicking the middle item of the run opens all three run items, not the other run.
    resp = client.get(f"/app/pdp-scoring/item/{clicked}", follow_redirects=True)
    assert resp.status_code == 200
    assert b"Run Item A" in resp.data
    assert b"Run Item B" in resp.data
    assert b"Run Item C" in resp.data
    assert b"Other Run Item" not in resp.data


def test_content_activity_route_removed(client, auth):
    # The combined "View All Content Activity" roll-up was retired in the nav
    # redesign (history now lives inside each tool's workspace); the route 404s.
    auth.register(email="ca@example.com")
    assert client.get("/app/content-activity").status_code == 404


def test_rail_routes_workspaces_not_separate_histories(client, auth):
    # After the redesign the rail routes to each workspace by its feature name and
    # carries NO separate "View … History" items — history is a tab inside the
    # tool (see test_workspace_has_create_and_history_tabs). CI is unchanged.
    auth.register()
    rail = client.get("/app").data

    # Workspaces are present under their shortened feature labels. Content Scoring
    # and Product Copy are single-workspace leaves (the copy tool is reached
    # straight off the "Product Copy" leaf, no sub-menu); Creative Studio keeps
    # its three children.
    assert b"Content Scoring" in rail
    assert b"Product Copy" in rail
    assert b"Creative Studio" in rail
    for label in (b"Product Image Import",
                  b"Product Image Set Creator", b"Seasonal Campaigns"):
        assert label in rail

    # The old action-worded labels and the per-category history twins are gone.
    for gone in (b"View Scoring History", b"View Copy Content Creation History",
                 b"View Creative Content Creation History",
                 b"View Acquired Images History", b"View Seasonal Campaign History",
                 b"Product Content Scoring", b"Copy Content Studio",
                 b"Creative Content Studio"):
        assert gone not in rail


def test_workspace_has_create_and_history_tabs(client, auth):
    # Each content tool renders the Create New / History workspace tab bar, with
    # the History tab linking to that tool's activity view.
    auth.register()
    page = client.get("/app/pdp-scoring").data
    assert b"ws-tabs" in page
    assert b"Create New" in page and b"History" in page
    assert b"/app/activity/scored" in page  # the History tab's href


# The History tab is named after what each workspace produces, on both the
# Create-New view and the History view. Keep the two in sync (a mismatch would
# show two different names for the same tab as the user switches).
_WORKSPACE_HISTORY_LABELS = {
    "/app/pdp-scoring": b"History - Content Scored",
    "/app/pdp-copy": b"History - Copy Created",
    "/app/import-images": b"History - Images Acquired",
    "/app/pdp-image-set": b"History - Image Sets Created",
    "/app/seasonal": b"History - Seasonal Campaigns Created",
}
_ACTIVITY_HISTORY_LABELS = {
    "/app/activity/scored": b"History - Content Scored",
    "/app/activity/copy": b"History - Copy Created",
    "/app/activity/acquired": b"History - Images Acquired",
    "/app/activity/images": b"History - Image Sets Created",
}


def test_create_views_render_named_history_labels(client, auth):
    auth.register()
    for url, label in _WORKSPACE_HISTORY_LABELS.items():
        resp = client.get(url)
        assert resp.status_code == 200, url
        assert label in resp.data, url


def test_history_views_render_named_history_labels(client, auth):
    auth.register()
    for url, label in _ACTIVITY_HISTORY_LABELS.items():
        resp = client.get(url)
        assert resp.status_code == 200, url
        assert label in resp.data, url


def test_ci_activity_shows_monitoring_table_all_time(client, auth, app):
    # View All CI Activity: the Daily Monitoring table, all-time, with its nav item
    # and the old View Snapshot / View Monitoring nav items removed from the rail.
    from app import ci_config, ci_jobs
    from app.db import get_db

    auth.register(email="cia@example.com")
    with app.app_context():
        db = get_db()
        uid = db.execute("SELECT id FROM users WHERE email = ?", ("cia@example.com",)).fetchone()["id"]
        mon = ci_config.create_group(db, uid, "Mon Group", mode="monitoring")
        ci_jobs.enqueue_run(db, mon, "monitoring", slot="morning")  # gives the table a row

    resp = client.get("/app/competitive-intel/activity")
    assert resp.status_code == 200
    assert b"View All Competitive Intelligence Activity" in resp.data
    assert b"Daily Monitoring" in resp.data
    assert b"Mon Group" in resp.data  # the monitoring group's row
    # Monitoring rows link to that group's View Monitoring dashboard.
    assert f"/app/competitive-intel/view?group_id={mon}".encode() in resp.data

    # Rail (as of session 31): the Insights area was reworked, so the old
    # View-Snapshot/Monitoring leaves AND this View-All-CI-Activity leaf are all
    # hidden from the rail. The activity page above still renders directly.
    dash = client.get("/app").data
    assert b"/app/competitive-intel/activity" not in dash
    assert b">View Snapshot<" not in dash
    assert b">View Monitoring<" not in dash


def test_ci_activity_requires_login(client):
    resp = client.get("/app/competitive-intel/activity")
    assert resp.status_code in (301, 302)


# --- AI image enhancement (config-gated) ------------------------------------

_IMAGERY_WITH_ISSUE = {
    "overall": 72,
    "dimensions": [{
        "key": "imagery", "label": "Imagery", "score": 72, "available": True,
        "recommendations": [],
        "image_issues": [{"index": 2, "url": "https://i5.walmartimages.com/seo/x.jpg",
                          "px": 1200, "severity": "mid"}],
    }],
}


def _seed_scored_with_issue(client, auth, app):
    """Register, enqueue one item (into the session batch), score it with a
    flagged image, and return its scored_items id."""
    auth.register()
    client.post("/app/pdp-scoring", data={"urls": "https://www.walmart.com/ip/12345"})
    with app.app_context():
        from app import jobs
        from app.db import get_db
        db = get_db()
        row = db.execute("SELECT id FROM scored_items ORDER BY id DESC LIMIT 1").fetchone()
        jobs.save_result(db, row["id"], 72, _IMAGERY_WITH_ISSUE, "Prod")
        return row["id"]


def _seed_cached_enhanced(app, sid, slot, data=b"ENHANCED", ext="jpg"):
    """Simulate the worker having produced a fix: write the slot's cache file."""
    with app.app_context():
        from app import ci_images
        ci_images.save_enhanced_image(sid, slot, data, ext)


def _seed_other_users_item(app, result, email):
    """Create a second user with one scored item carrying ``result``; return its id.

    Used by the IDOR tests: the logged-in user must not reach another user's item.
    """
    with app.app_context():
        from app import jobs
        from app.db import get_db
        from app.users import create_local_user
        db = get_db()
        other = create_local_user(email, "password123")
        ids = jobs.enqueue_items(db, other, [{"url": "https://www.walmart.com/ip/9", "item": "9"}])
        jobs.save_result(db, ids[0], result.get("overall", 70), result, "Other")
        return ids[0]


def test_enhance_button_hidden_when_not_configured(client, auth, app):
    _seed_scored_with_issue(client, auth, app)
    resp = client.get("/app/pdp-scoring/results")
    assert b"Image 2" in resp.data              # the flag is shown
    assert b"Enhance to 2000px" not in resp.data  # but not the upscale action


def test_enhance_button_shown_when_configured(client, auth, app, monkeypatch):
    _seed_scored_with_issue(client, auth, app)
    monkeypatch.setattr("app.image_enhance.is_configured", lambda: True)
    resp = client.get("/app/pdp-scoring/results")
    assert b"Enhance to 2000px" in resp.data
    # The action is now a POST form targeting the enqueue route.
    assert b'method="post"' in resp.data


def test_enhance_enqueue_is_post_only(client, auth, app, monkeypatch):
    sid = _seed_scored_with_issue(client, auth, app)
    monkeypatch.setattr("app.image_enhance.is_configured", lambda: True)
    # The enqueue action moved from GET-download to POST; a GET is not allowed.
    assert client.get(f"/app/pdp-scoring/enhance/{sid}/2").status_code == 405


def test_enhance_enqueue_not_configured_returns_503(client, auth, app, monkeypatch):
    sid = _seed_scored_with_issue(client, auth, app)
    monkeypatch.setattr("app.image_enhance.is_configured", lambda: False)
    assert client.post(f"/app/pdp-scoring/enhance/{sid}/2").status_code == 503


def test_enhance_enqueue_creates_job(client, auth, app, monkeypatch):
    sid = _seed_scored_with_issue(client, auth, app)
    monkeypatch.setattr("app.image_enhance.is_configured", lambda: True)
    resp = client.post(f"/app/pdp-scoring/enhance/{sid}/2")
    assert resp.status_code == 302  # redirects back to results
    with app.app_context():
        from app.db import get_db
        row = get_db().execute(
            "SELECT * FROM image_jobs WHERE scored_item_id = ? AND slot = 'img2'", (sid,)
        ).fetchone()
        assert row["status"] == "queued"
        assert row["operation"] == "upscale"
        # The provider gets the URL from our stored scrape, never request input.
        assert row["source_url"] == "https://i5.walmartimages.com/seo/x.jpg"


def test_enhance_enqueue_is_idempotent(client, auth, app, monkeypatch):
    sid = _seed_scored_with_issue(client, auth, app)
    monkeypatch.setattr("app.image_enhance.is_configured", lambda: True)
    client.post(f"/app/pdp-scoring/enhance/{sid}/2")
    client.post(f"/app/pdp-scoring/enhance/{sid}/2")  # double click
    with app.app_context():
        from app.db import get_db
        n = get_db().execute(
            "SELECT COUNT(*) FROM image_jobs WHERE scored_item_id = ? AND slot = 'img2'",
            (sid,),
        ).fetchone()[0]
        assert n == 1


def test_enhance_enqueue_rejects_other_users_item(client, auth, app, monkeypatch):
    _seed_scored_with_issue(client, auth, app)
    monkeypatch.setattr("app.image_enhance.is_configured", lambda: True)
    other_sid = _seed_other_users_item(app, _IMAGERY_WITH_ISSUE, "other@example.com")
    assert client.post(f"/app/pdp-scoring/enhance/{other_sid}/2").status_code == 404


def test_enhanced_serve_inline_and_download(client, auth, app, monkeypatch, tmp_path):
    monkeypatch.setenv("MEDIA_DIR", str(tmp_path))
    sid = _seed_scored_with_issue(client, auth, app)
    monkeypatch.setattr("app.image_enhance.is_configured", lambda: True)
    _seed_cached_enhanced(app, sid, "img2", b"UPSCALED")

    inline = client.get(f"/app/pdp-scoring/enhanced/{sid}/img2")
    assert inline.status_code == 200
    assert inline.data == b"UPSCALED"
    assert "attachment" not in inline.headers.get("Content-Disposition", "")

    dl = client.get(f"/app/pdp-scoring/enhanced/{sid}/img2/download")
    assert dl.status_code == 200
    assert dl.data == b"UPSCALED"
    assert "attachment" in dl.headers.get("Content-Disposition", "")


def test_enhanced_serve_404_before_ready(client, auth, app, monkeypatch, tmp_path):
    monkeypatch.setenv("MEDIA_DIR", str(tmp_path))
    sid = _seed_scored_with_issue(client, auth, app)
    monkeypatch.setattr("app.image_enhance.is_configured", lambda: True)
    assert client.get(f"/app/pdp-scoring/enhanced/{sid}/img2").status_code == 404


def test_enhanced_serve_rejects_bad_slot(client, auth, app, monkeypatch, tmp_path):
    monkeypatch.setenv("MEDIA_DIR", str(tmp_path))
    sid = _seed_scored_with_issue(client, auth, app)
    monkeypatch.setattr("app.image_enhance.is_configured", lambda: True)
    # A slot outside the img{N}/whitebg allowlist is rejected before any FS access.
    assert client.get(f"/app/pdp-scoring/enhanced/{sid}/evil").status_code == 404


def test_enhanced_serve_rejects_other_users_item(client, auth, app, monkeypatch, tmp_path):
    monkeypatch.setenv("MEDIA_DIR", str(tmp_path))
    _seed_scored_with_issue(client, auth, app)
    monkeypatch.setattr("app.image_enhance.is_configured", lambda: True)
    other_sid = _seed_other_users_item(app, _IMAGERY_WITH_ISSUE, "other@example.com")
    _seed_cached_enhanced(app, other_sid, "img2", b"UPSCALED")
    assert client.get(f"/app/pdp-scoring/enhanced/{other_sid}/img2").status_code == 404


def test_results_shows_enhancing_while_queued(client, auth, app, monkeypatch):
    sid = _seed_scored_with_issue(client, auth, app)
    monkeypatch.setattr("app.image_enhance.is_configured", lambda: True)
    client.post(f"/app/pdp-scoring/enhance/{sid}/2")  # enqueue (not yet processed)
    data = client.get("/app/pdp-scoring/results").data
    assert b"Enhancing" in data
    # An in-flight fix keeps the auto-refresh alive so the result appears live.
    assert b'http-equiv="refresh"' in data


def test_results_shows_download_link_when_done(client, auth, app, monkeypatch, tmp_path):
    monkeypatch.setenv("MEDIA_DIR", str(tmp_path))
    sid = _seed_scored_with_issue(client, auth, app)
    monkeypatch.setattr("app.image_enhance.is_configured", lambda: True)
    _seed_cached_enhanced(app, sid, "img2", b"UPSCALED")
    data = client.get("/app/pdp-scoring/results").data
    # The finished fix offers a download link (+ a ZIP of what's ready). The inline
    # thumbnail was dropped to save space, so there's no <img> preview of the result.
    assert f"/app/pdp-scoring/enhanced/{sid}/img2/download".encode() in data
    assert b"Fix and Download" in data
    assert b"Enhanced image preview" not in data  # the thumbnail <img> is gone
    assert b"Fix And Download All As Zip" in data


# --- Fix-all + ZIP (Phase 2) -------------------------------------------------

_IMAGERY_MANY = {"overall": 66, "dimensions": [{
    "key": "imagery", "label": "Imagery", "score": 66, "available": True,
    "recommendations": [],
    "image_issues": [
        {"index": 1, "url": "https://i5/1.jpg", "px": 1024, "severity": "low"},
        {"index": 2, "url": "https://i5/2.jpg", "px": 1266, "severity": "mid"},
    ],
    "white_bg_url": "https://i5/main.jpg",
}]}


def _seed_scored_many(client, auth, app):
    auth.register()
    client.post("/app/pdp-scoring", data={"urls": "https://www.walmart.com/ip/12345"})
    with app.app_context():
        from app import jobs
        from app.db import get_db
        db = get_db()
        row = db.execute("SELECT id FROM scored_items ORDER BY id DESC LIMIT 1").fetchone()
        jobs.save_result(db, row["id"], 66, _IMAGERY_MANY, "Prod")
        return row["id"]


def test_fix_all_enqueues_every_slot(client, auth, app, monkeypatch):
    sid = _seed_scored_many(client, auth, app)
    monkeypatch.setattr("app.image_enhance.is_configured", lambda: True)
    assert client.post(f"/app/pdp-scoring/enhance-all/{sid}").status_code == 302
    with app.app_context():
        from app.db import get_db
        slots = {r["slot"] for r in get_db().execute(
            "SELECT slot FROM image_jobs WHERE scored_item_id = ?", (sid,)
        ).fetchall()}
        # Image 1 is covered by the combined whitebg fix, so it isn't enqueued alone.
        assert slots == {"img2", "whitebg"}


def test_fix_all_skips_already_cached(client, auth, app, monkeypatch, tmp_path):
    monkeypatch.setenv("MEDIA_DIR", str(tmp_path))
    sid = _seed_scored_many(client, auth, app)
    monkeypatch.setattr("app.image_enhance.is_configured", lambda: True)
    _seed_cached_enhanced(app, sid, "img2", b"DONE")  # already fixed
    client.post(f"/app/pdp-scoring/enhance-all/{sid}")
    with app.app_context():
        from app.db import get_db
        slots = {r["slot"] for r in get_db().execute(
            "SELECT slot FROM image_jobs WHERE scored_item_id = ?", (sid,)
        ).fetchall()}
        assert slots == {"whitebg"}  # the cached img2 wasn't re-queued


def test_enhance_zip_bundles_finished_fixes(client, auth, app, monkeypatch, tmp_path):
    import io
    import zipfile

    monkeypatch.setenv("MEDIA_DIR", str(tmp_path))
    sid = _seed_scored_many(client, auth, app)
    monkeypatch.setattr("app.image_enhance.is_configured", lambda: True)
    _seed_cached_enhanced(app, sid, "img2", b"IMG2")
    _seed_cached_enhanced(app, sid, "whitebg", b"MAIN")
    resp = client.get(f"/app/pdp-scoring/enhance-all/{sid}/download.zip")
    assert resp.status_code == 200
    assert resp.mimetype == "application/zip"
    names = set(zipfile.ZipFile(io.BytesIO(resp.data)).namelist())
    assert names == {"image-2-2000px.jpg", "main-image-fixed.jpg"}


def test_enhance_zip_404_when_nothing_ready(client, auth, app, monkeypatch, tmp_path):
    monkeypatch.setenv("MEDIA_DIR", str(tmp_path))
    sid = _seed_scored_many(client, auth, app)
    monkeypatch.setattr("app.image_enhance.is_configured", lambda: True)
    assert client.get(f"/app/pdp-scoring/enhance-all/{sid}/download.zip").status_code == 404


# --- White-background fix (config-gated) -------------------------------------

_IMAGERY_WHITE_BG = {
    "overall": 70,
    "dimensions": [{
        "key": "imagery", "label": "Imagery", "score": 70, "available": True,
        "recommendations": [("Set the main image to the product on a pure white background "
                            "(a Walmart main-image requirement)")],
        "image_issues": [],
        "white_bg_url": "https://i5.walmartimages.com/seo/main.jpg",
    }],
}


def _seed_scored_white_bg(client, auth, app):
    auth.register()
    client.post("/app/pdp-scoring", data={"urls": "https://www.walmart.com/ip/12345"})
    with app.app_context():
        from app import jobs
        from app.db import get_db
        db = get_db()
        row = db.execute("SELECT id FROM scored_items ORDER BY id DESC LIMIT 1").fetchone()
        jobs.save_result(db, row["id"], 70, _IMAGERY_WHITE_BG, "Prod")
        return row["id"]


def test_whitebg_route_requires_login(client):
    # POST-only enqueue route; an unauthenticated POST redirects to sign-in.
    assert client.post("/app/pdp-scoring/whitebg/1").status_code == 302


def test_whitebg_button_hidden_when_not_configured(client, auth, app):
    _seed_scored_white_bg(client, auth, app)
    assert b"Fix &amp; enhance main image" not in client.get("/app/pdp-scoring/results").data


def test_whitebg_button_shown_when_configured(client, auth, app, monkeypatch):
    _seed_scored_white_bg(client, auth, app)
    monkeypatch.setattr("app.image_enhance.is_configured", lambda: True)
    assert b"Fix &amp; enhance main image" in client.get("/app/pdp-scoring/results").data


def test_whitebg_enqueue_creates_job(client, auth, app, monkeypatch):
    sid = _seed_scored_white_bg(client, auth, app)
    monkeypatch.setattr("app.image_enhance.is_configured", lambda: True)
    assert client.post(f"/app/pdp-scoring/whitebg/{sid}").status_code == 302
    with app.app_context():
        from app.db import get_db
        row = get_db().execute(
            "SELECT * FROM image_jobs WHERE scored_item_id = ? AND slot = 'whitebg'", (sid,)
        ).fetchone()
        assert row["operation"] == "white_bg"
        assert row["source_url"] == "https://i5.walmartimages.com/seo/main.jpg"


def test_whitebg_enqueue_rejects_other_users_item(client, auth, app, monkeypatch):
    _seed_scored_white_bg(client, auth, app)
    monkeypatch.setattr("app.image_enhance.is_configured", lambda: True)
    other_sid = _seed_other_users_item(app, _IMAGERY_WHITE_BG, "other2@example.com")
    assert client.post(f"/app/pdp-scoring/whitebg/{other_sid}").status_code == 404


def test_main_image_fix_consolidates_enhance_and_white_bg(client, auth, app, monkeypatch):
    # When the main image (index 1) needs both resolution and white-bg, its separate
    # "Enhance" action is suppressed and the single combined action is offered;
    # gallery images keep their own enhance action.
    sid = _seed_scored_many(client, auth, app)
    monkeypatch.setattr("app.image_enhance.is_configured", lambda: True)
    data = client.get("/app/pdp-scoring/results").data
    # Main image (index 1): no standalone enhance form; combined action instead.
    assert f'action="/app/pdp-scoring/enhance/{sid}/1"'.encode() not in data
    assert b"Fix &amp; enhance main image" in data
    assert f'action="/app/pdp-scoring/whitebg/{sid}"'.encode() in data
    # Both issues (resolution + white bg) are noted on the main image's own line,
    # not split into a separate paragraph below the list.
    assert b"not on a pure white background" in data
    assert b'class="pdp-whitebg-fix"' not in data  # the standalone paragraph isn't used here
    # Gallery image (index 2): keeps its own enhance form.
    assert f'action="/app/pdp-scoring/enhance/{sid}/2"'.encode() in data


def test_whitebg_only_uses_standalone_line(client, auth, app, monkeypatch):
    # When the main image is the right resolution but NOT on white (so it isn't in
    # the flagged-resolution list), the combined fix gets its own labelled line.
    sid = _seed_scored_white_bg(client, auth, app)
    monkeypatch.setattr("app.image_enhance.is_configured", lambda: True)
    data = client.get("/app/pdp-scoring/results").data
    assert b'class="pdp-whitebg-fix"' in data
    assert b"Main image" in data
    assert f'action="/app/pdp-scoring/whitebg/{sid}"'.encode() in data


# --- Batch image fixing (whole-batch + selected) + cost preflight ------------

def _seed_batch_two(client, auth, app):
    """Register and score a two-item batch into the session.

    Item A (``_IMAGERY_MANY``): one gallery upscale (img2) + the combined
    main-image white-bg fix (whitebg) — img1 is covered by whitebg, not enqueued
    alone. Item B (``_IMAGERY_WITH_ISSUE``): one gallery upscale (img2). So the
    batch offers 3 fixes total — 2 upscales + 1 white-bg — across 2 items.
    """
    auth.register()
    with app.app_context():
        from app import jobs
        from app.db import get_db
        db = get_db()
        uid = db.execute("SELECT id FROM users ORDER BY id LIMIT 1").fetchone()["id"]
        sids = jobs.enqueue_items(db, uid, [
            {"url": "https://www.walmart.com/ip/111", "item": "111"},
            {"url": "https://www.walmart.com/ip/222", "item": "222"},
        ])
        jobs.save_result(db, sids[0], 66, _IMAGERY_MANY, "ProdA")
        jobs.save_result(db, sids[1], 72, _IMAGERY_WITH_ISSUE, "ProdB")
    # Point the session's "current batch" at these two items (the route normally
    # does this at intake; we seed directly so the test controls the batch).
    with client.session_transaction() as sess:
        sess["pdp_batch_ids"] = sids
    return sids


def test_batch_bar_hidden_when_not_configured(client, auth, app):
    _seed_batch_two(client, auth, app)
    assert b"Fix Images For All Items" not in client.get("/app/pdp-scoring/results").data


def test_batch_bar_shown_when_configured(client, auth, app, monkeypatch):
    _seed_batch_two(client, auth, app)
    monkeypatch.setattr("app.image_enhance.is_configured", lambda: True)
    data = client.get("/app/pdp-scoring/results").data
    assert b"Fix Images For All Items" in data
    assert b"Fix Images For Selected" in data


def test_batch_estimate_counts_whole_batch(client, auth, app, monkeypatch):
    _seed_batch_two(client, auth, app)
    monkeypatch.setattr("app.image_enhance.is_configured", lambda: True)
    monkeypatch.setenv("IMAGE_UPSCALE_PRICE_PER_IMAGE", "0.04")
    est = client.post("/app/pdp-scoring/enhance-batch/estimate", data={"all": "1"}).get_json()
    assert est["total"] == 3
    assert est["whitebg"] == 1
    assert est["upscale"] == 2
    assert est["items"] == 2
    assert est["already_fixed"] == 0
    assert est["price_per_image"] == 0.04
    assert est["est_cost"] == 0.12  # 3 × $0.04


def test_batch_estimate_selected_subset_only(client, auth, app, monkeypatch):
    sids = _seed_batch_two(client, auth, app)
    monkeypatch.setattr("app.image_enhance.is_configured", lambda: True)
    # Only item B (one upscale) is ticked.
    est = client.post(
        "/app/pdp-scoring/enhance-batch/estimate", data={"item_ids": str(sids[1])}
    ).get_json()
    assert est["total"] == 1
    assert est["upscale"] == 1
    assert est["whitebg"] == 0
    assert est["items"] == 1


def test_batch_estimate_skips_already_fixed(client, auth, app, monkeypatch, tmp_path):
    monkeypatch.setenv("MEDIA_DIR", str(tmp_path))
    sids = _seed_batch_two(client, auth, app)
    monkeypatch.setattr("app.image_enhance.is_configured", lambda: True)
    _seed_cached_enhanced(app, sids[0], "img2", b"DONE")  # A's upscale already done
    est = client.post("/app/pdp-scoring/enhance-batch/estimate", data={"all": "1"}).get_json()
    assert est["total"] == 2          # A whitebg + B img2
    assert est["already_fixed"] == 1  # A img2 skipped


def test_batch_estimate_skips_in_flight(client, auth, app, monkeypatch):
    sids = _seed_batch_two(client, auth, app)
    monkeypatch.setattr("app.image_enhance.is_configured", lambda: True)
    client.post(f"/app/pdp-scoring/enhance/{sids[1]}/2")  # B img2 already queued
    est = client.post("/app/pdp-scoring/enhance-batch/estimate", data={"all": "1"}).get_json()
    # The queued slot isn't a *new* charge, so it's excluded from the estimate.
    assert est["total"] == 2  # A img2 + A whitebg


def test_batch_enqueue_all_sets_priority(client, auth, app, monkeypatch):
    _seed_batch_two(client, auth, app)
    monkeypatch.setattr("app.image_enhance.is_configured", lambda: True)
    assert client.post("/app/pdp-scoring/enhance-batch", data={"all": "1"}).status_code == 302
    with app.app_context():
        from app.db import get_db
        rows = get_db().execute(
            "SELECT slot, operation, priority FROM image_jobs"
        ).fetchall()
        assert len(rows) == 3
        by_op = {r["operation"]: r["priority"] for r in rows}
        # White-bg (the hard Walmart gate) drains ahead of gallery upscales.
        assert by_op["white_bg"] == 10
        assert by_op["upscale"] == 0


def test_batch_enqueue_selected_only(client, auth, app, monkeypatch):
    sids = _seed_batch_two(client, auth, app)
    monkeypatch.setattr("app.image_enhance.is_configured", lambda: True)
    client.post("/app/pdp-scoring/enhance-batch", data={"item_ids": str(sids[1])})
    with app.app_context():
        from app.db import get_db
        rows = get_db().execute(
            "SELECT scored_item_id FROM image_jobs"
        ).fetchall()
        assert {r["scored_item_id"] for r in rows} == {sids[1]}


def test_batch_enqueue_not_configured_returns_503(client, auth, app, monkeypatch):
    _seed_batch_two(client, auth, app)
    monkeypatch.setattr("app.image_enhance.is_configured", lambda: False)
    assert client.post("/app/pdp-scoring/enhance-batch", data={"all": "1"}).status_code == 503


def test_batch_enqueue_nothing_selected_is_noop(client, auth, app, monkeypatch):
    _seed_batch_two(client, auth, app)
    monkeypatch.setattr("app.image_enhance.is_configured", lambda: True)
    resp = client.post("/app/pdp-scoring/enhance-batch", data={})  # neither all nor ids
    assert resp.status_code == 302
    with app.app_context():
        from app.db import get_db
        assert get_db().execute("SELECT COUNT(*) FROM image_jobs").fetchone()[0] == 0


def test_batch_enqueue_ignores_foreign_ids(client, auth, app, monkeypatch):
    _seed_batch_two(client, auth, app)
    monkeypatch.setattr("app.image_enhance.is_configured", lambda: True)
    other_sid = _seed_other_users_item(app, _IMAGERY_WITH_ISSUE, "stranger@example.com")
    client.post("/app/pdp-scoring/enhance-batch", data={"item_ids": str(other_sid)})
    with app.app_context():
        from app.db import get_db
        # A foreign id resolves to no owned rows → nothing enqueued (IDOR guard).
        assert get_db().execute("SELECT COUNT(*) FROM image_jobs").fetchone()[0] == 0


def test_batch_retry_requeues_failed(client, auth, app, monkeypatch):
    sids = _seed_batch_two(client, auth, app)
    monkeypatch.setattr("app.image_enhance.is_configured", lambda: True)
    client.post(f"/app/pdp-scoring/enhance/{sids[1]}/2")  # queue B img2
    with app.app_context():
        from app import image_jobs
        from app.db import get_db
        db = get_db()
        job = db.execute("SELECT id FROM image_jobs").fetchone()
        image_jobs.mark_image_failed(db, job["id"], "boom")
    client.post("/app/pdp-scoring/enhance-batch/retry-failed", data={"all": "1"})
    with app.app_context():
        from app.db import get_db
        assert get_db().execute("SELECT status FROM image_jobs").fetchone()["status"] == "queued"


def test_batch_cancel_drops_queued(client, auth, app, monkeypatch):
    sids = _seed_batch_two(client, auth, app)
    monkeypatch.setattr("app.image_enhance.is_configured", lambda: True)
    client.post(f"/app/pdp-scoring/enhance/{sids[1]}/2")  # queue B img2
    client.post("/app/pdp-scoring/enhance-batch/cancel", data={"all": "1"})
    with app.app_context():
        from app.db import get_db
        assert get_db().execute("SELECT COUNT(*) FROM image_jobs").fetchone()[0] == 0


def test_batch_zip_by_item_with_manifest(client, auth, app, monkeypatch, tmp_path):
    import io
    import zipfile

    monkeypatch.setenv("MEDIA_DIR", str(tmp_path))
    sids = _seed_batch_two(client, auth, app)
    monkeypatch.setattr("app.image_enhance.is_configured", lambda: True)
    _seed_cached_enhanced(app, sids[0], "img2", b"A2")
    _seed_cached_enhanced(app, sids[0], "whitebg", b"AMAIN")
    _seed_cached_enhanced(app, sids[1], "img2", b"B2")
    resp = client.get("/app/pdp-scoring/enhance-batch/download.zip")
    assert resp.status_code == 200
    assert resp.mimetype == "application/zip"
    names = set(zipfile.ZipFile(io.BytesIO(resp.data)).namelist())
    # One folder per item (by Walmart item number), files named by position.
    assert "item-111/image-2-2000px.jpg" in names
    assert "item-111/main-image-fixed.jpg" in names
    assert "item-222/image-2-2000px.jpg" in names
    assert "manifest.csv" in names
    manifest = zipfile.ZipFile(io.BytesIO(resp.data)).read("manifest.csv").decode()
    assert "Item ID,Product Name,Original Image URL,Fixed File" in manifest
    assert "item-111/main-image-fixed.jpg" in manifest


def test_batch_zip_404_when_nothing_ready(client, auth, app, monkeypatch, tmp_path):
    monkeypatch.setenv("MEDIA_DIR", str(tmp_path))
    _seed_batch_two(client, auth, app)
    monkeypatch.setattr("app.image_enhance.is_configured", lambda: True)
    assert client.get("/app/pdp-scoring/enhance-batch/download.zip").status_code == 404


# --- Batch copy rewrites (scoring-page bulk action + cost preflight) ----------

_COPY_RECORD = {"title": "Acme Hot Sauce", "bullets": ["a", "b"],
                "description": "desc", "target_keywords": ["hot sauce"]}


def _seed_batch_for_copy(client, auth, app):
    """Two scored items carrying record_json (so a rewrite reuses the scored content)."""
    auth.register()
    with app.app_context():
        from app import jobs
        from app.db import get_db
        db = get_db()
        uid = db.execute("SELECT id FROM users ORDER BY id LIMIT 1").fetchone()["id"]
        sids = jobs.enqueue_items(db, uid, [
            {"url": "https://www.walmart.com/ip/501", "item": "501"},
            {"url": "https://www.walmart.com/ip/502", "item": "502"},
        ])
        jobs.save_result(db, sids[0], 70, {"dimensions": []}, "ProdA", record=_COPY_RECORD)
        jobs.save_result(db, sids[1], 75, {"dimensions": []}, "ProdB", record=_COPY_RECORD)
    with client.session_transaction() as sess:
        sess["pdp_batch_ids"] = sids
    return sids


def _give_done_copy(app, item, url, projected=95):
    with app.app_context():
        from app import copy_jobs
        from app.db import get_db
        db = get_db()
        uid = db.execute("SELECT id FROM users ORDER BY id LIMIT 1").fetchone()["id"]
        cid = copy_jobs.enqueue_copy_items(db, uid, [{"url": url, "item": item}])[0]
        copy_jobs.save_generated_copy(db, cid, new={}, projected_overall=projected)
        return cid


def test_copy_bar_shown_when_scored(client, auth, app):
    _seed_batch_for_copy(client, auth, app)
    data = client.get("/app/pdp-scoring/results").data
    assert b"Copy rewrites" in data
    assert b"Rewrite Copy For All Items" in data


def test_copy_estimate_counts_all_reused(client, auth, app, monkeypatch):
    _seed_batch_for_copy(client, auth, app)
    monkeypatch.delenv("COPYGEN_PRICE_PER_ITEM", raising=False)
    est = client.post("/app/pdp-scoring/create-copy/estimate", data={"all": "1"}).get_json()
    assert est["total"] == 2
    assert est["reused"] == 2          # both carry record_json → no re-fetch
    assert est["refetch"] == 0
    assert est["already_copied"] == 0
    assert est["price_per_item"] is None  # no default → counts only
    assert est["cost"] == ""
    assert "2 items will be rewritten" in est["summary"]


def test_copy_estimate_with_price(client, auth, app, monkeypatch):
    _seed_batch_for_copy(client, auth, app)
    monkeypatch.setenv("COPYGEN_PRICE_PER_ITEM", "0.10")
    est = client.post("/app/pdp-scoring/create-copy/estimate", data={"all": "1"}).get_json()
    assert est["est_cost"] == 0.20
    assert "$0.20" in est["cost"]


def test_copy_estimate_skips_already_copied(client, auth, app):
    _seed_batch_for_copy(client, auth, app)
    _give_done_copy(app, "501", "https://www.walmart.com/ip/501")
    est = client.post("/app/pdp-scoring/create-copy/estimate", data={"all": "1"}).get_json()
    assert est["total"] == 1
    assert est["already_copied"] == 1


def test_copy_estimate_selected_subset(client, auth, app):
    sids = _seed_batch_for_copy(client, auth, app)
    est = client.post(
        "/app/pdp-scoring/create-copy/estimate", data={"item_ids": str(sids[1])}
    ).get_json()
    assert est["total"] == 1


def test_copy_batch_enqueue_all_creates_jobs(client, auth, app):
    _seed_batch_for_copy(client, auth, app)
    resp = client.post("/app/pdp-scoring/create-copy", data={"all": "1"})
    assert resp.status_code == 302
    assert "/app/pdp-copy/results" in resp.headers["Location"]
    with app.app_context():
        from app.db import get_db
        assert get_db().execute("SELECT COUNT(*) FROM copy_items").fetchone()[0] == 2


def test_copy_batch_enqueue_selected_only(client, auth, app):
    sids = _seed_batch_for_copy(client, auth, app)
    client.post("/app/pdp-scoring/create-copy", data={"item_ids": str(sids[1])})
    with app.app_context():
        from app.db import get_db
        rows = get_db().execute("SELECT item_id FROM copy_items").fetchall()
        assert {r["item_id"] for r in rows} == {"502"}


def test_copy_batch_skips_already_copied(client, auth, app):
    _seed_batch_for_copy(client, auth, app)
    _give_done_copy(app, "501", "https://www.walmart.com/ip/501")  # 501 already has copy
    client.post("/app/pdp-scoring/create-copy", data={"all": "1"})
    with app.app_context():
        from app.db import get_db
        items = [r["item_id"] for r in get_db().execute(
            "SELECT item_id FROM copy_items"
        ).fetchall()]
        assert items.count("501") == 1  # not re-created
        assert items.count("502") == 1  # the only new rewrite


def test_copy_batch_nothing_to_do_returns_to_scoring(client, auth, app):
    _seed_batch_for_copy(client, auth, app)
    _give_done_copy(app, "501", "https://www.walmart.com/ip/501")
    _give_done_copy(app, "502", "https://www.walmart.com/ip/502")
    resp = client.post("/app/pdp-scoring/create-copy", data={"all": "1"})
    assert resp.status_code == 302
    # Everything already had copy → nothing enqueued, bounce back to scoring.
    assert "/app/pdp-scoring/results" in resp.headers["Location"]


def test_copy_badge_rendered_for_done(client, auth, app):
    _seed_batch_for_copy(client, auth, app)
    _give_done_copy(app, "501", "https://www.walmart.com/ip/501")
    data = client.get("/app/pdp-scoring/results").data
    assert b"pdp-copy-badge all-done" in data


def test_view_copy_sets_batch_and_redirects(client, auth, app):
    _seed_batch_for_copy(client, auth, app)
    _give_done_copy(app, "501", "https://www.walmart.com/ip/501")
    resp = client.get("/app/pdp-scoring/view-copy")
    assert resp.status_code == 302
    assert "/app/pdp-copy/results" in resp.headers["Location"]


def test_dashboard_briefing_prompts_setup_without_monitoring(client, auth):
    # A fresh account has no monitoring groups, so the performance briefing shows
    # the "set up tracking" prompt rather than empty gauges.
    auth.register()
    body = client.get("/app").data
    assert b"Set up Competitive Tracking" in body
    assert b"Set up tracking" in body
    # No cards are built in this state.
    assert b"briefing-card" not in body


def test_dashboard_briefing_renders_three_cards_with_data(client, auth, app):
    # With a monitoring group that has current-week data, the three performance
    # cards render for the group's own brand.
    from app import ci_analysis, ci_config, ci_jobs
    from app.db import get_db

    auth.register(email="brief@example.com")
    with app.app_context():
        db = get_db()
        uid = db.execute("SELECT id FROM users WHERE email = ?",
                         ("brief@example.com",)).fetchone()[0]
        gid = ci_config.create_group(db, uid, "Hot Sauce", mode="monitoring")
        mine = ci_config.add_brand(db, gid, uid, "Tabasco", "mine")
        comp = ci_config.add_brand(db, gid, uid, "Frank's", "competitor")
        kid = ci_config.add_keyword(db, gid, uid, "hot sauce")
        rid = ci_jobs.enqueue_run(db, gid, run_type="monitoring")
        # Seed share-of-search inside the last completed week so a period is offered.
        day = ci_analysis.period_bounds("wow", 0)[0]
        db.execute(
            "INSERT INTO ci_share_of_search (run_id, group_id, keyword_id, date, slot, "
            "brand_id, organic_count, sponsored_count, total_count) VALUES (?,?,?,?,?,?,?,?,?)",
            (rid, gid, kid, day, None, mine, 8, 0, 8))
        db.execute(
            "INSERT INTO ci_share_of_search (run_id, group_id, keyword_id, date, slot, "
            "brand_id, organic_count, sponsored_count, total_count) VALUES (?,?,?,?,?,?,?,?,?)",
            (rid, gid, kid, day, None, comp, 2, 0, 2))
        # Register x1 as a tracked product so Search Ranking (Discoverability) and
        # shelf share (Competition) both have a tracked SKU to measure, then place
        # it on page 1.
        db.execute(
            "INSERT INTO ci_products (group_id, brand_id, name, walmart_item_id, walmart_url) "
            "VALUES (?,?,?,?,?)", (gid, mine, None, "x1", "https://www.walmart.com/ip/x/x1"))
        db.execute(
            "INSERT INTO ci_search_results (run_id, group_id, keyword_id, scraped_at, position, "
            "position_type, item_id, brand_id, is_new_sku) VALUES (?,?,?,?,?,?,?,?,0)",
            (rid, gid, kid, day, 1, "organic", "x1", mine))
        # A scored product for the brand so the Conversion card has a readiness score.
        db.execute("INSERT INTO scored_items (user_id, item_id, url, brand, overall) "
                   "VALUES (?,?,?,?,?)", (uid, "1", "u", "Tabasco", 85))
        # Phase 2: Discoverability is sourced from per-item tracking. Add a tracked
        # portfolio item (mine brand) with a page-1 reading in the current week.
        from app import portfolio
        portfolio.add_item(db, uid, "Tabasco", "https://www.walmart.com/ip/Item/9001", None)
        p = db.execute("SELECT id FROM portfolio_items WHERE item_id = '9001'").fetchone()
        pkid = db.execute("SELECT id FROM portfolio_keywords WHERE portfolio_item_id = ? AND slot = 1",
                          (p["id"],)).fetchone()["id"]
        db.execute(
            "INSERT INTO portfolio_rank_readings (portfolio_item_id, keyword_id, user_id, "
            "walmart_item_id, captured_at, rank, item_slots, total_slots) "
            "VALUES (?,?,?,'9001',?,1,1,4)", (p["id"], pkid, uid, day))
        db.commit()

    body = client.get("/app").data
    assert b"briefing-card" in body
    assert b"Discoverability" in body
    assert b"Conversion" in body
    assert b"Share of Search" in body  # the Competition card, renamed
    assert b"Tabasco" in body        # the brand label
    assert b"Dig it" in body         # the renamed Explore link
    assert b"#1.0" in body           # Discoverability shows the tracked item's page-1 rank


def test_sparkline_spec_scales_and_signs_direction():
    # The Opportunities sparkline helper: empty -> None; a single point -> just a
    # dot; direction is signed last-vs-first; a flat series lands on the mid-line.
    from app.routes.pages import _SPARK_H, _sparkline

    assert _sparkline([]) is None

    one = _sparkline([50])
    assert one["single"] is True and one["dir"] == "flat"

    up = _sparkline([60, 70, 90])
    assert up["single"] is False and up["dir"] == "up"
    assert len(up["points"].split()) == 3          # one point per value
    down = _sparkline([90, 50])
    assert down["dir"] == "down"

    flat = _sparkline([80, 80, 80])
    assert flat["dir"] == "flat"
    # A flat series draws along the vertical mid-line (every y equals H/2).
    ys = {pt.split(",")[1] for pt in flat["points"].split()}
    assert ys == {str(_SPARK_H / 2)}


def test_sparkline_hover_hits_label_per_point():
    # Each point gets a transparent hover target (charttip.js tooltip): "<date> ·
    # <value>" when dates are supplied, else the value alone. Integer-valued
    # readings (lead counts) drop the trailing ".0".
    from app.routes.pages import _sparkline

    with_dates = _sparkline([3.0, 5.0], dates=["Aug 10–16", "Aug 17–23"])
    assert len(with_dates["hits"]) == 2
    assert with_dates["hits"][0]["label"] == "Aug 10–16 · 3"   # whole -> no ".0"
    assert with_dates["hits"][1]["label"] == "Aug 17–23 · 5"
    # Hit coords coincide with the plotted points (same xy()), so the target sits
    # on the dot it describes.
    first_pt = _sparkline([3.0, 5.0])["points"].split()[0]
    assert (str(with_dates["hits"][0]["x"]) + "," + str(with_dates["hits"][0]["y"])) == first_pt

    # No dates -> value-only labels; a fractional value keeps one decimal.
    bare = _sparkline([2.5, 4.0])
    assert bare["hits"][0]["label"] == "2.5"
    assert bare["hits"][1]["label"] == "4"


def test_card_chart_emits_hover_points():
    # _card_chart carries per-point hover data for charttip.js: viewBox coords, the
    # period label, and the metric value formatted by kind ("#N" for rank, "N%" for
    # share). The points align 1:1 with the drawn line.
    from app.routes.pages import _card_chart

    rank = _card_chart([3.0, 1.0], ["Aug 10", "Aug 17"], "rank")
    assert [p["value"] for p in rank["points"]] == ["#3", "#1"]
    assert [p["date"] for p in rank["points"]] == ["Aug 10", "Aug 17"]
    assert len(rank["points"]) == len(rank["line"].split())   # one point per reading

    share = _card_chart([12.0, 18.5], ["Aug 10", "Aug 17"], "share")
    assert [p["value"] for p in share["points"]] == ["12.0%", "18.5%"]

    # Too few points to draw a line -> no chart (and so no hover data) at all.
    assert _card_chart([5.0], ["Aug 10"], "share") is None


def test_dashboard_header_lifts_controls_and_uses_context_line(client, auth, app):
    # The brand/period controls live in the page header (not a separate low row),
    # and the old stacked "Your Summary" block is now a slim brand·period context
    # line above the cards.
    from app import ci_config
    from app.db import get_db

    auth.register(email="hdr@example.com")
    with app.app_context():
        db = get_db()
        uid = db.execute("SELECT id FROM users WHERE email = ?", ("hdr@example.com",)).fetchone()[0]
        gid = ci_config.create_group(db, uid, "Hot Sauce", mode="monitoring")
        ci_config.add_brand(db, gid, uid, "Tabasco", "mine")
        db.commit()

    body = client.get("/app").data
    assert b"dash-header" in body         # merged header
    assert b"briefing-select" in body     # the brand selector renders in the header
    assert b"briefing-context" in body       # slim brand/period line replaces the old block
    assert b'class="briefing-brand"' not in body  # old stacked "Your Summary" heading is gone


def test_dashboard_brand_selector_is_csp_safe(client, auth, app):
    # Regression: the brand selector must NOT use an inline onchange handler — the
    # app's CSP is `script-src 'self'`, which blocks inline scripts, so an inline
    # handler silently fails in production (the dropdown can't switch brands). It
    # auto-submits via the external briefing.js, with a no-JS submit button fallback.
    from app import ci_config
    from app.db import get_db

    auth.register(email="csp@example.com")
    with app.app_context():
        db = get_db()
        uid = db.execute("SELECT id FROM users WHERE email = ?", ("csp@example.com",)).fetchone()[0]
        gid = ci_config.create_group(db, uid, "Hot Sauce", mode="monitoring")
        ci_config.add_brand(db, gid, uid, "Tabasco", "mine")
        db.commit()

    body = client.get("/app").data
    assert b"briefing-select" in body       # the selector renders (a group exists)
    assert b"onchange" not in body          # no inline handler (CSP would block it)
    assert b"js/briefing.js" in body        # auto-submit comes from the external file
    assert b"briefing-go" in body           # no-JS submit fallback is present


def test_insights_opportunities_no_monitoring_group_shows_setup(client, auth):
    # Both Insights leaves are real views now (Performance + Opportunities); the old
    # /app/insights/<section> stub is gone. Without a monitoring brand, Opportunities
    # prompts the user to set tracking up.
    auth.register()
    body = client.get("/app/insights/opportunities").data
    assert b"No tracked brand yet" in body
    # The removed stub slug no longer resolves.
    assert client.get("/app/insights/bogus").status_code == 404


def test_rail_shows_new_insights_items_and_hides_old(client, auth):
    # The Insights group now lists the two new sections; the three prior leaves are
    # hidden from the rail (their routes still exist, just unlinked here).
    auth.register()
    body = client.get("/app").data
    assert b"Performance" in body
    assert b"Opportunities" in body
    # The old rail label was unique to that leaf, so its absence proves it's hidden.
    assert b"View All Competitive Intelligence Activity" not in body


def test_dashboard_opportunities_rank_content_and_competitive_gaps(client, auth, app):
    # Below the three cards, the Opportunities list surfaces ranked, deep-linked
    # actions: image/copy content gaps (from scoring) + keywords a competitor leads.
    import json

    from app import ci_analysis, ci_config, ci_jobs
    from app.db import get_db

    auth.register(email="opps@example.com")
    with app.app_context():
        db = get_db()
        uid = db.execute("SELECT id FROM users WHERE email = ?",
                         ("opps@example.com",)).fetchone()[0]
        gid = ci_config.create_group(db, uid, "Hot Sauce", mode="monitoring")
        mine = ci_config.add_brand(db, gid, uid, "Tabasco", "mine")
        comp = ci_config.add_brand(db, gid, uid, "Frank's", "competitor")
        kw_win = ci_config.add_keyword(db, gid, uid, "hot sauce")
        kw_lose = ci_config.add_keyword(db, gid, uid, "pepper sauce")
        rid = ci_jobs.enqueue_run(db, gid, run_type="monitoring")
        day = ci_analysis.period_bounds("wow", 0)[0]
        # "hot sauce": we lead (8 vs 2). "pepper sauce": a competitor leads (2 vs 8),
        # so it's one lost keyword -> a competitive opportunity.
        for kid, mine_ct, comp_ct in ((kw_win, 8, 2), (kw_lose, 2, 8)):
            db.execute(
                "INSERT INTO ci_share_of_search (run_id, group_id, keyword_id, date, slot, "
                "brand_id, organic_count, sponsored_count, total_count) VALUES (?,?,?,?,?,?,?,?,?)",
                (rid, gid, kid, day, None, mine, mine_ct, 0, mine_ct))
            db.execute(
                "INSERT INTO ci_share_of_search (run_id, group_id, keyword_id, date, slot, "
                "brand_id, organic_count, sponsored_count, total_count) VALUES (?,?,?,?,?,?,?,?,?)",
                (rid, gid, kid, day, None, comp, comp_ct, 0, comp_ct))

        # Two scored Tabasco products with dimension detail: one weak imagery (image
        # gap), one weak title (copy gap).
        def score(item_id, dims):
            db.execute(
                "INSERT INTO scored_items (user_id, item_id, url, brand, overall, result_json) "
                "VALUES (?,?,?,?,?,?)",
                (uid, item_id, "u", "Tabasco", 60,
                 json.dumps({"overall": 60, "dimensions":
                             [{"key": k, "label": k, "score": s, "available": True}
                              for k, s in dims]})))
        score("1", [("imagery", 40), ("title", 95)])
        score("2", [("imagery", 100), ("title", 30)])
        db.commit()

    body = client.get("/app").data
    assert b"opp-row" in body
    assert b"opp-meter-wrap" in body   # content rows use the proportion meter
    assert b"opp-spark" in body        # the competitive row uses the trend sparkline
    # The sparkline now carries per-point hover targets + the tooltip script, so it
    # matches the CI screens' hover behaviour (charttip.js reuses .ci-spark-hit).
    assert b"ci-spark-hit" in body
    assert b"data-value=" in body
    assert b"js/charttip.js" in body
    assert b"Improve images on 1 product" in body
    assert b"Strengthen copy on 1 product" in body
    assert b"Win back 1 keyword" in body


def test_dashboard_opportunities_empty_state_when_all_strong(client, auth, app):
    # With a monitoring group but no content/competitive gaps, the list shows the
    # "all caught up" note instead of rows.
    from app import ci_analysis, ci_config, ci_jobs
    from app.db import get_db

    auth.register(email="allgood@example.com")
    with app.app_context():
        db = get_db()
        uid = db.execute("SELECT id FROM users WHERE email = ?",
                         ("allgood@example.com",)).fetchone()[0]
        gid = ci_config.create_group(db, uid, "Hot Sauce", mode="monitoring")
        mine = ci_config.add_brand(db, gid, uid, "Tabasco", "mine")
        kid = ci_config.add_keyword(db, gid, uid, "hot sauce")
        rid = ci_jobs.enqueue_run(db, gid, run_type="monitoring")
        day = ci_analysis.period_bounds("wow", 0)[0]
        # We lead the only keyword and have no scored products -> no opportunities.
        db.execute(
            "INSERT INTO ci_share_of_search (run_id, group_id, keyword_id, date, slot, "
            "brand_id, organic_count, sponsored_count, total_count) VALUES (?,?,?,?,?,?,?,?,?)",
            (rid, gid, kid, day, None, mine, 10, 0, 10))
        db.commit()

    body = client.get("/app").data
    assert b"opp-row" not in body
    assert b"No open opportunities" in body


# ── Performance Insights screen ──────────────────────────────────────────────

def _seed_performance(app, email):
    """Give ``email`` a monitoring brand (for the brand selector) plus two tracked
    portfolio items, each with a page-1 reading in the current week, so the
    Performance Discovery tabs have per-item tracking data. Returns the group id."""
    from app import ci_analysis, ci_config, portfolio
    from app.db import get_db
    with app.app_context():
        db = get_db()
        uid = db.execute("SELECT id FROM users WHERE email = ?", (email,)).fetchone()[0]
        gid = ci_config.create_group(db, uid, "Hot Sauce", mode="monitoring")
        ci_config.add_brand(db, gid, uid, "Tabasco", "mine")
        ci_config.add_brand(db, gid, uid, "Frank's", "competitor")
        day0 = ci_analysis.period_bounds("wow", 0)[0]
        for item, name, rank in (("111", "Tabasco Original Sauce", 3),
                                 ("222", "Tabasco Green Pepper Sauce", 5)):
            portfolio.add_item(db, uid, "Tabasco", f"https://www.walmart.com/ip/Item/{item}", None)
            p = db.execute("SELECT id FROM portfolio_items WHERE item_id = ?", (item,)).fetchone()
            db.execute("UPDATE portfolio_items SET title = ? WHERE id = ?", (name, p["id"]))
            kid = db.execute("SELECT id FROM portfolio_keywords WHERE portfolio_item_id = ? AND slot = 1",
                             (p["id"],)).fetchone()["id"]
            db.execute(
                "INSERT INTO portfolio_rank_readings (portfolio_item_id, keyword_id, user_id, "
                "walmart_item_id, captured_at, rank, item_slots, total_slots) "
                "VALUES (?,?,?,?,?,?,1,4)", (p["id"], kid, uid, item, day0, rank))
        db.commit()
        return gid


def _perf_item_pk(app, email, item_id):
    """The portfolio-items id for one of _seed_performance's items (the drill key)."""
    from app.db import get_db
    with app.app_context():
        return get_db().execute(
            "SELECT p.id FROM portfolio_items p JOIN users u ON u.id = p.user_id "
            "WHERE u.email = ? AND p.item_id = ?", (email, item_id)).fetchone()["id"]


def test_performance_rank_tab_renders(client, auth, app):
    auth.register(email="perf@example.com")
    _seed_performance(app, "perf@example.com")
    body = client.get("/app/insights/performance").data
    assert b"Average Search Rank" in body
    assert b"Tabasco Green Pepper Sauce" in body   # a tracked product row
    assert b"Tracked Products" in body
    assert b"data-perf-trend" in body


def test_performance_is_csp_safe(client, auth, app):
    # The controls auto-submit via an external file, not an inline handler (CSP
    # blocks inline scripts); the Go button is the no-JS fallback.
    auth.register(email="perfcsp@example.com")
    _seed_performance(app, "perfcsp@example.com")
    body = client.get("/app/insights/performance").data
    assert b"js/performance.js" in body
    assert b"onchange" not in body
    assert b"perf-go" in body


def _seed_perf_weeks(app, email, item_id, weeks):
    """Add weekly rank readings for one of :func:`_seed_performance`'s items across
    period indices 1..weeks-1 (period 0 is already seeded), so the trend pager has more
    than one window of history to page through."""
    from app import ci_analysis
    from app.db import get_db
    with app.app_context():
        db = get_db()
        uid = db.execute("SELECT id FROM users WHERE email = ?", (email,)).fetchone()[0]
        p = db.execute("SELECT id FROM portfolio_items WHERE item_id = ?", (item_id,)).fetchone()["id"]
        kid = db.execute("SELECT id FROM portfolio_keywords WHERE portfolio_item_id = ? AND slot = 1",
                         (p,)).fetchone()["id"]
        for i in range(1, weeks):
            day = ci_analysis.period_bounds("wow", i)[0]
            db.execute(
                "INSERT INTO portfolio_rank_readings (portfolio_item_id, keyword_id, user_id, "
                "walmart_item_id, captured_at, rank, item_slots, total_slots) "
                "VALUES (?,?,?,?,?,?,1,4)", (p, kid, uid, item_id, day, 3))
        db.commit()


def test_readiness_dim_context_windows_to_six_points():
    # The readiness drill used to chart every scoring run (~26 points). It now collapses
    # to one point per completed period in the paged 6-period window, like the other tabs,
    # while the headline KPI stays at the item's current state regardless of paging.
    from app import ci_analysis
    from app.routes import pages
    period = "wow"
    runs = []
    for i in range(7, -1, -1):  # oldest (i=7) → newest (i=0), one run per week
        end = ci_analysis.period_bounds(period, i)[1]
        runs.append({"as_of": f"{end} 12:00:00", "overall": 50 + i, "dimensions": {}})
    ctx0 = pages._readiness_dim_context(runs, period, 0)
    assert len(ctx0["all"]["series"]["values"]) == ci_analysis.TREND_PERIODS   # exactly 6
    assert ctx0["all"]["series"]["dates"][-1] == ci_analysis.period_label(period, 0)
    assert ctx0["all"]["metric"] == "50/100"   # headline = current run (i=0)
    # Paged one window back: only the two oldest runs fall inside [11…6]; the headline
    # metric is unchanged by paging (still the current state).
    ctx6 = pages._readiness_dim_context(runs, period, ci_analysis.TREND_PAGE_STEP)
    assert len(ctx6["all"]["series"]["values"]) == 2
    assert ctx6["all"]["metric"] == "50/100"


def test_performance_trend_pager_hidden_without_history(client, auth, app):
    # One week of data fits a single window, so the pager is omitted entirely.
    auth.register(email="perfpager0@example.com")
    _seed_performance(app, "perfpager0@example.com")
    body = client.get("/app/insights/performance").data
    assert b"perf-pager" not in body


def test_performance_trend_pager_pages_through_history(client, auth, app):
    auth.register(email="perfpager@example.com")
    gid = _seed_performance(app, "perfpager@example.com")
    _seed_perf_weeks(app, "perfpager@example.com", "111", 8)  # 8 weeks → older windows exist
    body = client.get("/app/insights/performance").data
    assert b"perf-pager" in body
    assert b"Older periods" in body       # the ← link into the previous window
    assert b"off=6" in body               # links to the prior 6-period page
    assert b"Newer periods" not in body   # at the newest window, Newer is disabled
    # Paged one window back: Newer now links home (off=0); a forged/overflow offset is
    # clamped to the oldest page rather than 500-ing.
    paged = client.get(f"/app/insights/performance?group_id={gid}&off=6").data
    assert b"Newer periods" in paged
    assert b"off=0" in paged
    assert client.get(f"/app/insights/performance?group_id={gid}&off=9999").status_code == 200
    assert client.get(f"/app/insights/performance?group_id={gid}&off=-4").status_code == 200


def test_performance_shelf_tab(client, auth, app):
    auth.register(email="perfshelf@example.com")
    _seed_performance(app, "perfshelf@example.com")
    body = client.get("/app/insights/performance?tab=shelf").data
    assert b"Share of Search" in body
    assert b"Tracked Products" in body   # the all-items table on the share tab
    # Seed readings carry no organic/paid split, so the decomposition block stays
    # hidden until a post-split reading lands.
    assert b"share-split-bar" not in body


def test_performance_shelf_all_items_table_has_three_columns(client, auth, app):
    # The All-items Share of Search table shows Total Share, Organic and Paid columns
    # (in that order); the Organic/Paid cells read "—" until a split reading lands.
    auth.register(email="perfcols@example.com")
    _seed_performance(app, "perfcols@example.com")
    body = client.get("/app/insights/performance?tab=shelf").data
    head = body.split(b"<tbody")[0]
    assert head.index(b"Total Share") < head.index(b"Organic") < head.index(b"Paid")
    assert b"\xe2\x80\x94" in body   # an em dash — Organic/Paid "collecting" before any split


def test_performance_shelf_shows_organic_paid_split(client, auth, app):
    # With split-bearing readings, the Share of Search drill decomposes into Organic /
    # Paid sub-metrics, a composition bar, and a one-line mix read.
    auth.register(email="perfsplit@example.com")
    _seed_performance(app, "perfsplit@example.com")
    pk = _perf_item_pk(app, "perfsplit@example.com", "111")
    from app.db import get_db
    with app.app_context():
        db = get_db()
        # Backfill the split onto item 111's reading: its single slot is a paid one,
        # and 2 of the page's 4 slots are ads.
        db.execute(
            "UPDATE portfolio_rank_readings SET item_sponsored_slots = 1, "
            "total_sponsored_slots = 2 WHERE walmart_item_id = ?", ("111",))
        db.commit()
    body = client.get(f"/app/insights/performance?tab=shelf&item={pk}").data
    assert b"share-split-bar" in body
    assert b">Organic<" in body and b">Paid<" in body
    assert b"is paid" in body            # the mix line


def test_share_trend_series_stacks_when_split_available():
    # ≥2 split-bearing periods → a stacked organic/paid series: `values` carries the
    # per-period blended totals (organic+paid) for the shared share domain/axis code,
    # plus the organic/paid arrays and the stacked flag the two area fills read.
    from app.routes.pages import _share_trend_series
    s = _share_trend_series([10, 12], [5, 4], ["W1", "W2"], [15, 16], ["W1", "W2"])
    assert s["stacked"] is True
    assert s["organic"] == [10, 12] and s["paid"] == [5, 4]
    assert s["values"] == [15, 16]
    assert s["dates"] == ["W1", "W2"] and s["unit"] == "share"


def test_share_trend_series_falls_back_to_single_line():
    # <2 split-bearing periods → the single total-share line (no stacked flag), so a
    # window still collecting its split keeps the familiar one-line trend.
    from app.routes.pages import _share_trend_series
    s = _share_trend_series([10], [5], ["W2"], [12, 15], ["W1", "W2"])
    assert "stacked" not in s
    assert s["values"] == [12, 15] and s["dates"] == ["W1", "W2"]
    assert s["unit"] == "share"


def test_performance_shelf_trend_stacks_organic_paid(client, auth, app):
    # With split-bearing readings in two periods, the brand Share of Search trend is a
    # stacked organic/paid area: the chart's data-series carries the "stacked" flag
    # (performance.js then draws organic + paid bands instead of one line).
    auth.register(email="perfstack@example.com")
    gid = _seed_performance(app, "perfstack@example.com")
    from app import ci_analysis
    from app.db import get_db
    with app.app_context():
        db = get_db()
        uid = db.execute("SELECT id FROM users WHERE email = ?",
                         ("perfstack@example.com",)).fetchone()[0]
        # The seed left a current-week reading per item with a NULL split. Add a prior-
        # week reading per item and set the organic/paid split on both weeks so two trend
        # periods have a known split (the stacked series needs ≥2).
        prior_day = ci_analysis.period_bounds("wow", 1)[0]
        for item, rank in (("111", 3), ("222", 5)):
            p = db.execute("SELECT id FROM portfolio_items WHERE item_id = ?", (item,)).fetchone()
            kid = db.execute("SELECT id FROM portfolio_keywords WHERE portfolio_item_id = ? AND slot = 1",
                             (p["id"],)).fetchone()["id"]
            db.execute(
                "INSERT INTO portfolio_rank_readings (portfolio_item_id, keyword_id, user_id, "
                "walmart_item_id, captured_at, rank, item_slots, total_slots, "
                "item_sponsored_slots, total_sponsored_slots) VALUES (?,?,?,?,?,?,1,4,0,1)",
                (p["id"], kid, uid, item, prior_day, rank))
        db.execute("UPDATE portfolio_rank_readings SET item_sponsored_slots = 0, "
                   "total_sponsored_slots = 1 WHERE item_sponsored_slots IS NULL")
        db.commit()
    body = client.get(f"/app/insights/performance?group_id={gid}&tab=shelf").data
    assert b'"stacked"' in body            # the stacked organic/paid trend series


def test_performance_shelf_drill_split_block_is_live(client, auth, app):
    # The item drill's Share of Search split block is the client-updatable variant
    # (data-kw-split) and the keyword-swap context carries each keyword's own split, so
    # selecting a keyword rescopes the Organic/Paid block, not just the headline.
    auth.register(email="perfkwsplit@example.com")
    gid = _seed_performance(app, "perfkwsplit@example.com")
    pk = _perf_item_pk(app, "perfkwsplit@example.com", "111")
    from app.db import get_db
    with app.app_context():
        db = get_db()
        db.execute("UPDATE portfolio_rank_readings SET item_sponsored_slots = 1, "
                   "total_sponsored_slots = 2 WHERE walmart_item_id = ?", ("111",))
        db.commit()
    body = client.get(f"/app/insights/performance?group_id={gid}&item={pk}&tab=shelf").data
    assert b"data-kw-split" in body          # the client-updatable split block
    assert b'"split"' in body                # per-keyword split in the swap context


def test_perf_item_detail_share_context_per_keyword_split(client, auth, app):
    # Each keyword in the share drill carries its own organic/paid split and, with ≥2
    # split-bearing periods, a stacked trend series — the data behind "selecting a keyword
    # rescopes the whole card (split block + stacked chart)".
    auth.register(email="perfkwstack@example.com")
    _seed_performance(app, "perfkwstack@example.com")
    from app import ci_analysis, portfolio
    from app.db import get_db
    from app.routes.pages import _perf_item_detail
    with app.app_context():
        db = get_db()
        uid = db.execute("SELECT id FROM users WHERE email = ?",
                         ("perfkwstack@example.com",)).fetchone()[0]
        p = db.execute("SELECT id FROM portfolio_items WHERE item_id = '111'").fetchone()
        kid = db.execute("SELECT id FROM portfolio_keywords WHERE portfolio_item_id = ? AND slot = 1",
                         (p["id"],)).fetchone()["id"]
        # The seed left a current-week reading; add a prior-week one and give both a split
        # so this keyword has two split-bearing trend periods (→ a stacked series).
        prior_day = ci_analysis.period_bounds("wow", 1)[0]
        db.execute(
            "INSERT INTO portfolio_rank_readings (portfolio_item_id, keyword_id, user_id, "
            "walmart_item_id, captured_at, rank, item_slots, total_slots, "
            "item_sponsored_slots, total_sponsored_slots) VALUES (?,?,?,?,?,3,1,4,1,2)",
            (p["id"], kid, uid, "111", prior_day))
        db.execute("UPDATE portfolio_rank_readings SET item_sponsored_slots = 1, "
                   "total_sponsored_slots = 2 WHERE walmart_item_id = '111' "
                   "AND item_sponsored_slots IS NULL")
        db.commit()
        item = portfolio.get_item(db, uid, p["id"])
        detail = _perf_item_detail(db, uid, item, "wow", tab="shelf")["detail"]
    ctx = detail["share_keyword_context"]
    assert ctx["all"]["split"]["available"] is True        # item-level split (default view)
    kw = ctx["keywords"][0]
    assert kw["split"]["available"] is True                # per-keyword split block data
    assert kw["series"]["stacked"] is True                 # stacked per-keyword trend


def test_performance_unknown_tab_falls_back_to_rank(client, auth, app):
    auth.register(email="perftab@example.com")
    _seed_performance(app, "perftab@example.com")
    body = client.get("/app/insights/performance?tab=bogus").data
    assert b"Average Search Rank" in body     # defaulted to the Search Rank tab


def test_performance_item_drilldown_rescopes(client, auth, app):
    auth.register(email="perfdrill@example.com")
    gid = _seed_performance(app, "perfdrill@example.com")
    pk = _perf_item_pk(app, "perfdrill@example.com", "222")
    body = client.get(f"/app/insights/performance?group_id={gid}&item={pk}").data
    assert b"Rank by keyword" in body              # drilled view's in-card keyword list
    assert b"All items" in body                    # back chip
    assert b"Tabasco Green Pepper Sauce" in body   # the drilled item in the bar
    # The drill's bottom table is now the brand all-items "Tracked Products" table, scoped
    # to just this one item (one row) — the same format every tab's drill ends in.
    assert b"Tracked Products" in body
    assert b"Avg Rank" in body                     # the rank metric column header


def test_performance_item_drill_is_tab_scoped(client, auth, app):
    # The item drill shows only the active tab's metric via an interactive per-keyword
    # card: Rank tab = rank KPI + "Rank by keyword" list (no share card, no commerce
    # snapshot); Share tab = share KPI + "Share by keyword" list. Tab *labels* always
    # render in the tab bar, so these assert on markers unique to each card, not labels.
    auth.register(email="perfdetail@example.com")
    gid = _seed_performance(app, "perfdetail@example.com")
    pk = _perf_item_pk(app, "perfdetail@example.com", "222")
    from app.db import get_db
    with app.app_context():
        db = get_db()
        uid = db.execute("SELECT id FROM users WHERE email = ?",
                         ("perfdetail@example.com",)).fetchone()[0]
        for day, price in (("2026-10-10", 3.98), ("2026-10-11", 3.50)):
            db.execute(
                "INSERT INTO portfolio_item_facts (portfolio_item_id, user_id, walmart_item_id, "
                "captured_at, price, price_string, in_stock, rating, review_count, image_count, "
                "has_video) VALUES (?,?,?,?,?,?,1,4.5,120,5,0)",
                (pk, uid, "222", day, price, f"${price:.2f}"))
        db.commit()
    rank = client.get(f"/app/insights/performance?group_id={gid}&item={pk}&tab=rank").data
    assert b"This item's avg page-1 position" in rank      # the rank KPI card
    assert b"Rank by keyword" in rank                      # the in-card selectable list
    assert b"data-kw-context" in rank                      # payload for the chart/KPI swap
    assert b"All keywords" in rank                          # the reset-to-average option
    assert b'data-kw-id="all"' in rank                       # the default option
    assert rank.count(b"data-kw-id=") >= 2                   # all + >=1 keyword option
    assert b"This item's page-1 slots" not in rank         # share card is on its own tab
    assert b"Snapshot history" not in rank                 # commerce snapshot not rendered
    assert b"$3.50" not in rank                            # ...nor the weekly facts

    shelf = client.get(f"/app/insights/performance?group_id={gid}&item={pk}&tab=shelf").data
    assert b"This item's page-1 slots" in shelf            # the share KPI card
    assert b"Share by keyword" in shelf                    # the in-card selectable share list
    assert b"data-kw-context" in shelf                     # payload for the chart/KPI swap
    assert b'data-kw-id="all"' in shelf                      # the default option
    assert b"This item's avg page-1 position" not in shelf  # rank card is on its own tab
    # The drill's bottom table is the brand all-items products table scoped to this item:
    # the Share tab keeps its Total Share / Organic / Paid columns.
    assert b"Tracked Products" in shelf
    assert b"Total Share" in shelf


def test_performance_rank_brand_card_lists_tracked_keywords(client, auth, app):
    # The Search Rank brand card lists the deduped union of tracked keywords as chips,
    # filling the card's otherwise-empty lower half.
    auth.register(email="perfkw@example.com")
    gid = _seed_performance(app, "perfkw@example.com")
    body = client.get(f"/app/insights/performance?group_id={gid}&tab=rank").data
    assert b"kw-pill" in body            # at least one keyword chip
    assert b"kpi-keywords-label" in body  # the "Tracking N keywords" label


def test_performance_shelf_brand_card_lists_tracked_keywords(client, auth, app):
    # The Share of Search brand card lists the same deduped union of tracked keywords
    # as chips in its lower half, mirroring the Search Rank brand card.
    auth.register(email="perfkwshelf@example.com")
    gid = _seed_performance(app, "perfkwshelf@example.com")
    body = client.get(f"/app/insights/performance?group_id={gid}&tab=shelf").data
    assert b"kw-pill" in body            # at least one keyword chip
    assert b"kpi-keywords-label" in body  # the "Tracking N keywords" label


def test_performance_forged_item_falls_back_to_all_items(client, auth, app):
    # An ?item= that isn't one of the brand's SKUs never drills — it falls back to
    # the all-items (brand) view, so a forged id can't reach another user's data.
    auth.register(email="perfforge@example.com")
    gid = _seed_performance(app, "perfforge@example.com")
    body = client.get(f"/app/insights/performance?group_id={gid}&item=999999").data
    assert b"Tracked Products" in body
    assert b"Keyword Performance" not in body


def test_performance_group_idor_falls_back_to_own_view(client, auth, app):
    # User A owns a monitoring group; user B requesting it by id is not the owner, so
    # B sees their own (empty) state — never A's brand/products.
    auth.register(email="perfowner@example.com")
    gid = _seed_performance(app, "perfowner@example.com")
    auth.logout()
    auth.register(email="perfother@example.com")
    body = client.get(f"/app/insights/performance?group_id={gid}").data
    assert b"Tabasco Green Pepper Sauce" not in body   # A's data never leaks to B
    assert b"No tracked brand yet" in body          # B has none of their own


def test_performance_no_monitoring_group_shows_setup(client, auth):
    auth.register(email="perfnone@example.com")
    body = client.get("/app/insights/performance").data
    assert b"No tracked brand yet" in body


def _seed_readiness(app, email):
    """A monitoring brand with CI data (so the Performance screen has a period) plus
    two scored products under that brand, for the Content Readiness tab."""
    import json as _json

    from app.db import get_db
    gid = _seed_performance(app, email)  # Tabasco mine + items 111/222 + CI results
    with app.app_context():
        db = get_db()
        uid = db.execute("SELECT id FROM users WHERE email = ?", (email,)).fetchone()[0]

        def score(item_id, title, overall, dims):
            db.execute(
                "INSERT INTO scored_items (user_id, item_id, url, title, brand, overall, result_json) "
                "VALUES (?,?,?,?,?,?,?)",
                (uid, item_id, "u", title, "Tabasco", overall,
                 _json.dumps({"overall": overall, "dimensions":
                              [{"key": k, "label": k, "score": s, "available": True} for k, s in dims]})))
        score("111", "Tabasco Original Sauce", 90, [("imagery", 95), ("title", 88), ("description", 90)])
        score("222", "Tabasco Green Pepper Sauce", 58, [("imagery", 45), ("title", 60), ("description", 70)])
        db.commit()
    return gid


def test_performance_readiness_tab_brand_view(client, auth, app):
    auth.register(email="rdtab@example.com")
    gid = _seed_readiness(app, "rdtab@example.com")
    body = client.get(f"/app/insights/performance?group_id={gid}&tab=readiness").data
    assert b"Content Readiness" in body
    assert b"/100" in body                          # the KPI metric + per-row overall cells
    assert b"Tabasco Green Pepper Sauce" in body     # a scored product row
    assert b"data-perf-trend" in body               # the readiness trend chart
    assert b"Tracked Keywords" not in body           # readiness has no keyword table
    # The all-items table now shows overall + per-dimension content scores (PDP-style).
    assert b"Content Scores" in body
    assert b"Key features" in body                   # a dimension column header
    assert b"perf-readiness-dash" in body


def test_performance_readiness_item_drilldown_shows_dimensions(client, auth, app):
    auth.register(email="rddrill@example.com")
    gid = _seed_readiness(app, "rddrill@example.com")
    pk = _perf_item_pk(app, "rddrill@example.com", "222")
    # The drill is now an interactive per-dimension trend (the same kw-select swap the
    # Rank / Share tabs use), scoped to the Content Readiness tab.
    body = client.get(f"/app/insights/performance?group_id={gid}&item={pk}&tab=readiness").data
    assert b"data-kw-drill" in body                   # interactive drill is wired
    assert b"All dimensions" in body                  # the "reset to overall" option
    assert b"Content Readiness Trend" in body         # the trend chart title
    assert b"Imagery" in body and b"Description" in body
    assert b"All items" in body                       # the back chip
    # The Content Scores table stays at the bottom, scoped to this one item.
    assert b"Content Scores" in body
    assert b"perf-readiness-dash" in body


def test_performance_readiness_card_shows_dimension_averages(client, auth, app):
    # The All-Items Content Readiness card gains a "Score by dimension" list — each
    # content dimension's average across the brand's scored products, mirroring the
    # single-item card's per-dimension list (static, non-interactive on the brand view).
    auth.register(email="rdavg@example.com")
    gid = _seed_readiness(app, "rdavg@example.com")
    body = client.get(f"/app/insights/performance?group_id={gid}&tab=readiness").data
    assert b"Score by dimension" in body
    assert b"kw-opt is-static" in body            # rendered static, not an interactive swap
    # The Rank / Share brand cards don't show it (readiness-only).
    rank = client.get(f"/app/insights/performance?group_id={gid}&tab=rank").data
    assert b"Score by dimension" not in rank


def test_performance_readiness_table_rows_expand_with_recommendations(client, auth, app):
    # The Content Scores table's rows expand (PDP-style) to each dimension's score +
    # recommendations, with links to the tool that fixes it.
    auth.register(email="rdrec@example.com")
    gid = _seed_performance(app, "rdrec@example.com")
    import json as _json

    from app.db import get_db
    with app.app_context():
        db = get_db()
        uid = db.execute("SELECT id FROM users WHERE email = ?",
                         ("rdrec@example.com",)).fetchone()[0]
        db.execute(
            "INSERT INTO scored_items (user_id, item_id, url, title, brand, overall, result_json) "
            "VALUES (?,?,?,?,?,?,?)",
            (uid, "222", "u", "Tabasco Green Pepper Sauce", "Tabasco", 58,
             _json.dumps({"overall": 58, "dimensions": [
                 {"key": "imagery", "label": "Imagery", "score": 45, "available": True,
                  "recommendations": ["Add a lifestyle image"]},
                 {"key": "title", "label": "Title", "score": 95, "available": True,
                  "recommendations": []},
             ]})))
        db.commit()
    body = client.get(f"/app/insights/performance?group_id={gid}&tab=readiness").data
    assert b"Add a lifestyle image" in body        # the recommendation text in the detail panel
    assert b"No changes recommended" in body        # the strong dimension's "looks good" line
    assert b"Expand all" in body                     # the expand-all control
    assert b"perf-detail-row" in body                # the expandable detail row
    assert b"Improve images" in body                 # link to the Image Set tool (imagery)
    assert b"Improve copy" in body                    # link to Product Copy (copy dimensions)


def test_performance_readiness_tab_offered_and_dashboard_links_to_it(client, auth, app):
    auth.register(email="rdbar@example.com")
    gid = _seed_readiness(app, "rdbar@example.com")
    # The tab bar now offers Content Readiness.
    assert b"Content Readiness" in client.get(f"/app/insights/performance?group_id={gid}").data
    # The dashboard's Conversion card "Dig it" opens the readiness tab.
    assert b"tab=readiness" in client.get(f"/app?group_id={gid}").data
# ── Opportunities Insights screen ────────────────────────────────────────────

def _seed_opportunities(app, email):
    """Give ``email`` a monitoring brand with an image gap, a copy gap, and one
    competitor-led keyword, so the Opportunities page has all three sections.
    Returns the monitoring group id."""
    import json as _json

    from app import ci_analysis, ci_config, ci_jobs
    from app.db import get_db
    with app.app_context():
        db = get_db()
        uid = db.execute("SELECT id FROM users WHERE email = ?", (email,)).fetchone()[0]
        gid = ci_config.create_group(db, uid, "Hot Sauce", mode="monitoring")
        mine = ci_config.add_brand(db, gid, uid, "Tabasco", "mine")
        comp = ci_config.add_brand(db, gid, uid, "Frank's", "competitor")
        kw_win = ci_config.add_keyword(db, gid, uid, "hot sauce")
        kw_lose = ci_config.add_keyword(db, gid, uid, "wing sauce")
        rid = ci_jobs.enqueue_run(db, gid, run_type="monitoring")
        day = ci_analysis.period_bounds("wow", 0)[0]
        # "hot sauce": we lead; "wing sauce": a competitor leads -> a competitive gap.
        for kid, mine_ct, comp_ct in ((kw_win, 8, 2), (kw_lose, 2, 8)):
            for brand, ct in ((mine, mine_ct), (comp, comp_ct)):
                db.execute(
                    "INSERT INTO ci_share_of_search (run_id, group_id, keyword_id, date, slot, "
                    "brand_id, organic_count, sponsored_count, total_count) VALUES (?,?,?,?,?,?,?,?,?)",
                    (rid, gid, kid, day, None, brand, ct, 0, ct))

        def score(item_id, title, dims):
            db.execute(
                "INSERT INTO scored_items (user_id, item_id, url, title, brand, overall, result_json) "
                "VALUES (?,?,?,?,?,?,?)",
                (uid, item_id, "u", title, "Tabasco", 60,
                 _json.dumps({"overall": 60, "dimensions":
                              [{"key": k, "label": k, "score": s, "available": True} for k, s in dims]})))
        score("111", "Tabasco Habanero Sauce", [("imagery", 45), ("title", 95)])   # image gap
        score("222", "Tabasco Sriracha Sauce", [("imagery", 100), ("description", 48)])  # copy gap
        db.commit()
        return gid


def test_discovery_opportunity_lane(client, auth, app):
    # A tracked item with a keyword off page 1 produces a Discovery ("Search") gap on
    # both the dashboard briefing and the Opportunities page — the new Discovery lane.
    auth.register(email="discopp@example.com")
    from app import ci_analysis, ci_config, portfolio
    from app.db import get_db
    with app.app_context():
        db = get_db()
        uid = db.execute("SELECT id FROM users WHERE email = ?",
                         ("discopp@example.com",)).fetchone()[0]
        gid = ci_config.create_group(db, uid, "Hot Sauce", mode="monitoring")
        ci_config.add_brand(db, gid, uid, "Tabasco", "mine")
        portfolio.add_item(db, uid, "Tabasco", "https://www.walmart.com/ip/Item/7777", None)
        p = db.execute("SELECT id FROM portfolio_items WHERE item_id = '7777'").fetchone()
        db.execute("UPDATE portfolio_items SET title = 'Tabasco Scorpion Sauce' WHERE id = ?", (p["id"],))
        kid = db.execute("SELECT id FROM portfolio_keywords WHERE portfolio_item_id = ? AND slot = 1",
                         (p["id"],)).fetchone()["id"]
        day = ci_analysis.period_bounds("wow", 0)[0]
        # Measured but off page 1: rank NULL, zero own slots out of a measured shelf.
        db.execute(
            "INSERT INTO portfolio_rank_readings (portfolio_item_id, keyword_id, user_id, "
            "walmart_item_id, captured_at, rank, item_slots, total_slots) "
            "VALUES (?,?,?,'7777',?,NULL,0,6)", (p["id"], kid, uid, day))
        db.commit()

    dash = client.get(f"/app?group_id={gid}").data
    assert b"Win page-1 rankings" in dash          # the Discovery briefing opportunity

    opps = client.get(f"/app/insights/opportunities?group_id={gid}").data
    assert b"Search gap" in opps                    # the Discovery summary chip
    assert b"Tabasco Scorpion Sauce" in opps        # the off-page-1 item


def test_opportunities_renders_grouped_gaps(client, auth, app):
    auth.register(email="oppins@example.com")
    gid = _seed_opportunities(app, "oppins@example.com")
    body = client.get(f"/app/insights/opportunities?group_id={gid}").data
    # Three groups, with the actual affected items and their fix links.
    assert b"Images" in body and b"Copy" in body and b"Competitive" in body
    assert b"Tabasco Habanero Sauce" in body and b"Imagery 45" in body
    assert b"Tabasco Sriracha Sauce" in body
    assert b"wing sauce" in body and b"Frank" in body     # competitor-led keyword
    assert b"Create image set" in body
    assert b"Open Product Copy" in body
    assert b"See the gap" in body
    # Per-item fix links carry the prefill ?url= for the product.
    assert b"url=" in body


def test_opportunities_is_csp_safe(client, auth, app):
    auth.register(email="oppcsp@example.com")
    gid = _seed_opportunities(app, "oppcsp@example.com")
    body = client.get(f"/app/insights/opportunities?group_id={gid}").data
    assert b"js/performance.js" in body    # external controls JS
    assert b"onchange" not in body


def test_opportunities_group_idor_falls_back(client, auth, app):
    # User A owns the brand; user B requesting it by id sees their own (empty) state.
    auth.register(email="oppa@example.com")
    gid = _seed_opportunities(app, "oppa@example.com")
    auth.logout()
    auth.register(email="oppb@example.com")
    body = client.get(f"/app/insights/opportunities?group_id={gid}").data
    assert b"Tabasco Habanero Sauce" not in body
    assert b"No tracked brand yet" in body


def test_opportunities_prefill_deep_links_into_fix_workflow(client, auth, app):
    # A ?url= deep-link now PRE-SELECTS the matching managed item in the intake's
    # dropdown (the intakes select only from the portfolio). An item the user
    # doesn't manage, or a forged non-Walmart url, pre-selects nothing.
    from app import portfolio
    from app.db import get_db

    auth.register(email="opppf@example.com")
    _seed_opportunities(app, "opppf@example.com")
    with app.app_context():
        db = get_db()
        uid = db.execute("SELECT id FROM users WHERE email = ?",
                         ("opppf@example.com",)).fetchone()[0]
        # Item 222 must be in the portfolio for the deep-link to have an option.
        portfolio.add_item(db, uid, "Tabasco", "https://www.walmart.com/ip/222", None)
        db.commit()

    good = client.get("/app/pdp-copy?url=https://www.walmart.com/ip/222").data
    # The option for item 222 is rendered selected.
    assert b'value="https://www.walmart.com/ip/222"' in good
    assert b"selected" in good
    # An unmanaged item (111 was scored but never added) pre-selects nothing.
    other = client.get("/app/pdp-copy?url=https://www.walmart.com/ip/111").data
    assert b"selected" not in other
    # A forged non-Walmart url never appears in the page.
    forged = client.get("/app/pdp-copy?url=https://evil.example/x").data
    assert b"evil.example" not in forged
