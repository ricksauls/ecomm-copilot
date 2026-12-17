"""Render a Business Performance Report to a 16:9 PDF deck (reportlab).

Takes the dict from :func:`app.report.assemble_business_report` and draws a
fixed-layout slide deck — one page per slide at 13.333in × 7.5in (960×540 pt),
the standard widescreen slide size, so the PDF and the PPTX
(:mod:`app.report_pptx`) share proportions. Drawn on a low-level canvas (absolute
positioning) rather than a flowing document, because slides are fixed layouts
with full-bleed title/section backgrounds a flowing frame can't express.

Pure-Python and synchronous (reportlab only, no browser, no system libraries),
so it runs inside a web request or the background worker on the droplet exactly
like the existing exports in :mod:`app.pdf_export`, whose self-contained chart
drawings (share-of-shelf stacked bar, rank placement grid) this module reuses.

Theme: the DISCOtech palette (Midnight + Electric Blue), kept here as constants
rather than imported from CSS — reportlab needs RGB values, and the palette is
stable (see app/static/css/tokens.css for the source of truth).
"""

import io
import logging

from reportlab.graphics import renderPDF
from reportlab.graphics.shapes import Drawing
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph, Table, TableStyle

from app.pdf_export import _sos_chart, trend_line_chart

logger = logging.getLogger(__name__)

# ── Page geometry: 16:9 widescreen (matches the PPTX). ───────────────────────
PAGE_W, PAGE_H = 13.333 * inch, 7.5 * inch
MARGIN = 0.6 * inch

# ── DISCOtech palette (see app/static/css/tokens.css). ───────────────────────
MIDNIGHT = colors.HexColor("#0b1220")   # dark title/section/close backgrounds
NAVY = colors.HexColor("#132a52")
ACCENT = colors.HexColor("#2e6dff")     # Electric Blue — headings, accents
INK = colors.HexColor("#0b1220")        # primary text on light
SLATE = colors.HexColor("#64748b")      # secondary text
COOL = colors.HexColor("#94a3b8")       # labels, captions
BORDER = colors.HexColor("#d7deea")
DIVIDER = colors.HexColor("#eef2f8")
CARD_BG = colors.HexColor("#f3f6fb")
WHITE = colors.white
GREEN = colors.HexColor("#16a34a")
RED = colors.HexColor("#ff3b30")
AMBER = colors.HexColor("#d97706")

# A tracked product averaging within the top-10 page-1 slots reads as strong (green);
# weaker than that is flagged amber on the Search Rank slide's Tracked Products table.
RANK_STRONG_MAX = 10
GOLD = colors.HexColor("#f5b301")       # YOUR BRAND badge on the brand-placement grid
GREEN_BG = colors.HexColor("#e9f7ef")
AMBER_BG = colors.HexColor("#fdf4e3")

# Impact / priority → pill color.
_TONE_COLOR = {"good": GREEN, "warn": AMBER, "bad": RED, "muted": COOL,
               "info": ACCENT, "up": GREEN, "down": RED, "flat": COOL}
_IMPACT_COLOR = {"High": RED, "Medium": AMBER, "Low": SLATE}


def _style(size, color=INK, *, bold=False, leading=None, align=TA_LEFT, tracking=0) -> ParagraphStyle:
    """A ParagraphStyle for wrapped text drawn onto the canvas."""
    return ParagraphStyle(
        f"s{size}{'b' if bold else ''}", fontName="Helvetica-Bold" if bold else "Helvetica",
        fontSize=size, leading=leading or size * 1.25, textColor=color, alignment=align,
    )


def _para(c, text, x, y_top, width, style) -> float:
    """Draw a wrapped paragraph with its TOP-LEFT at (x, y_top); return its height.

    reportlab's origin is bottom-left, so we wrap to learn the height, then place
    the frame so its top sits at ``y_top`` (the layout math everywhere else here
    reasons top-down, like slides do).
    """
    p = Paragraph(text, style)
    _w, h = p.wrap(width, PAGE_H)
    p.drawOn(c, x, y_top - h)
    return h


def _label(c, text, x, y_top, color=COOL, size=8.5):
    """The tracked-uppercase label used above most blocks (letter-spaced)."""
    _tracked(c, text.upper(), x, y_top - size, "Helvetica-Bold", size, color, 1.1)


def _tracked(c, text, x, y, font, size, color, spacing):
    """Draw letter-spaced text via reportlab's char spacing (no fake glyphs).

    Uses ``setCharSpace`` — the canvas's real tracking — rather than inserting
    spacer characters, which render as tofu boxes in the built-in fonts.
    """
    t = c.beginText(x, y)
    t.setFont(font, size)
    t.setFillColor(color)
    t.setCharSpace(spacing)  # char spacing is a text-object setting, not a canvas one
    t.textOut(text)
    c.drawText(t)


def _slide_number(c, n, total):
    """Small page marker, bottom-right, matching the deck's footer."""
    c.setFont("Helvetica", 7.5)
    c.setFillColor(COOL)
    c.drawRightString(PAGE_W - MARGIN, MARGIN * 0.6, f"{n:02d} / {total:02d}")


def _bg(c, color):
    """Fill the whole page with one color (full-bleed slide background)."""
    c.setFillColor(color)
    c.rect(0, 0, PAGE_W, PAGE_H, stroke=0, fill=1)


def _heading(c, text, y_top=PAGE_H - MARGIN, sub=None):
    """Standard content-slide heading: accent rule + title (+ optional subtitle).

    Returns the y (top) where body content can begin below the heading.
    """
    c.setFillColor(ACCENT)
    c.rect(MARGIN, y_top - 3, 34, 3, stroke=0, fill=1)
    c.setFont("Helvetica-Bold", 26)
    c.setFillColor(INK)
    c.drawString(MARGIN, y_top - 34, text)
    y = y_top - 48
    if sub:
        c.setFont("Helvetica", 11)
        c.setFillColor(SLATE)
        c.drawString(MARGIN, y - 10, sub)
        y -= 24
    return y - 10


# ── Slides ───────────────────────────────────────────────────────────────────

def _title_slide(c, meta):
    """Cover: Midnight field, product name, report title, brand + period."""
    _bg(c, MIDNIGHT)
    c.setFillColor(ACCENT)
    c.rect(MARGIN, PAGE_H - MARGIN - 3, 54, 4, stroke=0, fill=1)
    _tracked(c, "DISCOTECH", MARGIN, PAGE_H - MARGIN - 34, "Helvetica-Bold", 15,
             colors.HexColor("#eaeff7"), 2.0)

    c.setFont("Helvetica-Bold", 46)
    c.setFillColor(WHITE)
    c.drawString(MARGIN, PAGE_H / 2 + 6, "Performance Report")
    c.setFont("Helvetica", 20)
    c.setFillColor(colors.HexColor("#94a3b8"))
    c.drawString(MARGIN, PAGE_H / 2 - 28, "Search & Content Readiness")

    # Brand + period footer block.
    c.setFillColor(ACCENT)
    c.rect(MARGIN, MARGIN + 34, 28, 2, stroke=0, fill=1)
    c.setFont("Helvetica-Bold", 16)
    c.setFillColor(WHITE)
    line = meta["brand_name"]
    if meta.get("period_label"):
        line += f"  ·  {meta['period_label']}"
    c.drawString(MARGIN, MARGIN + 10, line)
    c.setFont("Helvetica", 10)
    c.setFillColor(colors.HexColor("#64748b"))
    c.drawString(MARGIN, MARGIN - 8, f"Generated {meta['generated_at']}")


def _agenda_slide(c, has_data):
    """What the report covers — numbered sections (Discovery omitted w/o CI data)."""
    _bg(c, WHITE)
    y = _heading(c, "What's Inside")
    rows = [("01", "Summary", "Headline KPIs and this period's highlights")]
    if has_data:
        rows.append(("02", "Product Discovery", "Search ranking and share of digital shelf"))
    rows.append((f"{len(rows) + 1:02d}", "Content Readiness",
                 "Primary content quality, scored per product"))
    rows.append((f"{len(rows) + 1:02d}", "Action Plan",
                 "Prioritized recommendations and next steps"))
    # Row type sizes are ~20% larger than the headline agenda default so the
    # contents list reads comfortably from a distance (the slide heading is
    # unchanged). Row pitch grew in step so the bigger type keeps its breathing room.
    ry = y - 10
    for num, title, desc in rows:
        c.setFont("Helvetica-Bold", 26)
        c.setFillColor(ACCENT)
        c.drawString(MARGIN, ry - 22, num)
        c.setFont("Helvetica-Bold", 20)
        c.setFillColor(INK)
        c.drawString(MARGIN + 60, ry - 15, title)
        c.setFont("Helvetica", 13)
        c.setFillColor(SLATE)
        c.drawString(MARGIN + 60, ry - 36, desc)
        ry -= 74


def _kpi_card(c, x, y_top, w, h, label, card):
    """One KPI tile: label, big value, delta pill, caption. ``card`` may be empty."""
    c.setFillColor(CARD_BG)
    c.setStrokeColor(BORDER)
    c.roundRect(x, y_top - h, w, h, 6, stroke=1, fill=1)
    pad = 16
    _label(c, label, x + pad, y_top - pad + 2)
    value = card.get("value") if card.get("available") else "—"
    c.setFont("Helvetica-Bold", 40)
    c.setFillColor(INK if card.get("available") else COOL)
    c.drawString(x + pad, y_top - h + 56, value or "—")
    # Delta pill.
    delta = card.get("delta") or {}
    if delta.get("display"):
        c.setFont("Helvetica-Bold", 10)
        c.setFillColor(_TONE_COLOR.get(delta.get("dir"), COOL))
        c.drawString(x + pad, y_top - h + 36, delta["display"])
    # Caption: single line, no wrap — shrink the font just enough to keep a margin
    # inside the tile so a long caption (e.g. "Avg page-1 rank across keywords")
    # never crowds the border on the narrower equal-width tiles.
    caption = card.get("caption", "")
    cap_size = 9.0
    max_w = w - 2 * pad
    while cap_size > 7.0 and c.stringWidth(caption, "Helvetica", cap_size) > max_w:
        cap_size -= 0.5
    c.setFont("Helvetica", cap_size)
    c.setFillColor(SLATE)
    c.drawString(x + pad, y_top - h + 18, caption)


def _panel(c, x, y_top, w, h, *, fill=WHITE, title=None):
    """A rounded container (Summary driver groups, Search Rank cards/tables). An
    optional ``title`` is drawn as the panel's bold header."""
    c.setFillColor(fill)
    c.setStrokeColor(BORDER)
    c.roundRect(x, y_top - h, w, h, 8, stroke=1, fill=1)
    if title:
        c.setFont("Helvetica-Bold", 13)
        c.setFillColor(INK)
        c.drawString(x + 18, y_top - 26, title)


def _chart_legend(c, x, y, items):
    """A one-line legend: colored swatch + label per entry, laid left→right."""
    cx = x
    for color, label, dashed in items:
        if dashed:
            c.setStrokeColor(color)
            c.setLineWidth(1.4)
            c.setDash(3, 2)
            c.line(cx, y + 3, cx + 12, y + 3)
            c.setDash()
        else:
            c.setFillColor(color)
            c.rect(cx, y, 10, 6, stroke=0, fill=1)
        cx += 15
        c.setFont("Helvetica", 7.5)
        c.setFillColor(SLATE)
        c.drawString(cx, y, label)
        cx += c.stringWidth(label, "Helvetica", 7.5) + 16


def _summary_slide(c, data):
    """Summary — Discovery Drivers (Avg Rank + Share KPIs over a shared trend) and
    Conversion Drivers (Content Readiness KPI + trend): the deck's at-a-glance
    overall-performance snapshot (the first slide stakeholders look at)."""
    _bg(c, WHITE)
    y = _heading(c, "Summary", sub="Overall KPI health")
    cards = data["cards"]
    usable = PAGE_W - 2 * MARGIN
    group_gap = 24
    disc_w = (usable - group_gap) / 2      # equal-width Discovery / Conversion panels
    conv_w = usable - group_gap - disc_w
    card_top = y - 10
    card_h = card_top - MARGIN          # fill down to the bottom margin
    pad = 18
    tile_h = 116

    def _group(x, w, title, tiles, chart):
        _panel(c, x, card_top, w, card_h)
        _label(c, title, x + pad, card_top - pad + 4, color=ACCENT, size=10)
        inner_w = w - 2 * pad
        tile_top = card_top - pad - 16
        if len(tiles) == 2:
            tw = (inner_w - 14) / 2
            _kpi_card(c, x + pad, tile_top, tw, tile_h, tiles[0][0], tiles[0][1])
            _kpi_card(c, x + pad + tw + 14, tile_top, tw, tile_h, tiles[1][0], tiles[1][1])
        else:
            _kpi_card(c, x + pad, tile_top, inner_w, tile_h, tiles[0][0], tiles[0][1])
        # Trend chart fills the space between the tiles and the card's bottom edge.
        chart_bottom = (card_top - card_h) + pad + 10
        chart_top = tile_top - tile_h - 10
        chart_h = max(70, chart_top - chart_bottom)
        drawing = chart(inner_w, chart_h)
        if isinstance(drawing, Drawing):  # a Spacer (thin history) is skipped
            renderPDF.draw(drawing, c, x + pad, chart_bottom)
        return chart_bottom

    # Discovery: a dual-axis trend — Share of Page 1 (blue area, left %) overlaid with
    # Avg Search Rank (amber dashed, right axis, inverted). Rank rides along only when
    # it shares the share series' period axis (same points), else Share plots alone.
    sh = cards["shelf_share"]["trend"]
    rk = cards["avg_rank"]["trend"]
    right_vals = rk["values"] if len(rk["values"]) == len(sh["values"]) else None

    def _disc_chart(w, h):
        return trend_line_chart(sh["values"], sh["dates"], unit="%", width=w, height=h,
                                right_values=right_vals, right_invert=True)

    cb = _group(MARGIN, disc_w,
                "Discovery Drivers",
                [("Avg Search Rank", cards["avg_rank"]),
                 ("Share of Page 1", cards["shelf_share"])],
                _disc_chart)
    _chart_legend(c, MARGIN + pad, cb - 12,
                  [(ACCENT, "Share of Page 1 %", False),
                   (AMBER, "Avg Search Rank", True)])

    # Conversion mirrors Discovery's dual-axis form: Content Readiness (blue area,
    # left 0–100) with Avg Star Rating (red dashed, right axis) when the two series
    # share a period axis; else readiness plots alone and the rating stays in its tile.
    rd = cards["content_readiness"]["trend"]
    rt = cards["reviews_ratings"]["trend"]
    rating_right = rt["values"] if len(rt["values"]) == len(rd["values"]) else None

    def _conv_chart(w, h):
        return trend_line_chart(rd["values"], rd["dates"], unit="", width=w, height=h,
                                right_values=rating_right, right_color=RED,
                                right_decimals=1)

    conv_x = MARGIN + disc_w + group_gap
    cb2 = _group(conv_x, conv_w, "Conversion Drivers",
                 [("Content Readiness", cards["content_readiness"]),
                  ("Reviews & Ratings", cards["reviews_ratings"])],
                 _conv_chart)
    if rating_right is not None:
        _chart_legend(c, conv_x + pad, cb2 - 12,
                      [(ACCENT, "Content Readiness", False),
                       (RED, "Avg Star Rating", True)])


def _bullet_box(c, x, y_top, w, h, title, title_color, bg, bullets):
    """A titled box of bullet lines (the Wins / Attention blocks)."""
    c.setFillColor(bg)
    c.setStrokeColor(bg)
    c.roundRect(x, y_top - h, w, h, 5, stroke=0, fill=1)
    pad = 16
    # Box title + bullet type sit ~20% above the old 11/10pt so the Wins / Attention
    # lists read at a glance; the slide heading is unchanged.
    c.setFont("Helvetica-Bold", 13)
    c.setFillColor(title_color)
    c.drawString(x + pad, y_top - pad - 5, title)
    by = y_top - pad - 30
    style = _style(12, INK, leading=16)
    for b in bullets:
        c.setFillColor(title_color)
        c.circle(x + pad + 3, by - 4, 2.0, stroke=0, fill=1)
        h_used = _para(c, b, x + pad + 16, by + 1, w - pad * 2 - 16, style)
        by -= max(h_used, 17) + 7
        if by < y_top - h + 10:
            break


def _highlights_slide(c, data):
    """Wins (green) and Attention Needed (amber), stacked."""
    _bg(c, WHITE)
    y = _heading(c, "Highlights")
    hl = data["highlights"]
    usable = PAGE_W - 2 * MARGIN
    total_h = y - MARGIN - 10
    box_h = (total_h - 20) / 2
    _bullet_box(c, MARGIN, y - 10, usable, box_h, "WINS", GREEN, GREEN_BG, hl["wins"])
    _bullet_box(c, MARGIN, y - 10 - box_h - 20, usable, box_h,
                "ATTENTION NEEDED", AMBER, AMBER_BG, hl["attention"])


def _section_slide(c, num, title, desc):
    """Full-bleed Midnight section divider."""
    _bg(c, MIDNIGHT)
    _tracked(c, f"SECTION {num}", MARGIN, PAGE_H / 2 + 54, "Helvetica-Bold", 12, ACCENT, 2.0)
    c.setFont("Helvetica-Bold", 40)
    c.setFillColor(WHITE)
    c.drawString(MARGIN, PAGE_H / 2 - 4, title)
    if desc:
        c.setFont("Helvetica", 13)
        c.setFillColor(colors.HexColor("#94a3b8"))
        c.drawString(MARGIN, PAGE_H / 2 - 34, desc)


def _table(c, header, rows, col_widths, x, y_top, *, max_rows=None):
    """Build + draw a compact data table top-anchored at (x, y_top)."""
    if max_rows:
        rows = rows[:max_rows]
    cell = _style(9, INK, leading=11)
    muted = _style(9, SLATE, leading=11)
    data = [[Paragraph(f"<b>{h}</b>", _style(8, SLATE)) for h in header]]
    for r in rows:
        data.append([Paragraph(str(v), muted if i and i == len(r) - 0 else cell)
                     for i, v in enumerate(r)])
    if len(data) == 1:
        data.append([Paragraph("No data.", muted)] + [""] * (len(header) - 1))
    t = Table(data, colWidths=col_widths)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), CARD_BG),
        ("LINEBELOW", (0, 0), (-1, -1), 0.5, DIVIDER),
        ("LINEBELOW", (0, 0), (-1, 0), 0.75, BORDER),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
    ]))
    _w, h = t.wrap(sum(col_widths), PAGE_H)
    t.drawOn(c, x, y_top - h)
    return h


def _trend_band(c, data, card_key, title, y_top, *, invert, unit):
    """Draw a full-width trend chart below the heading for the rank / shelf slides.

    Returns the y the rest of the slide should flow from: just under the chart when
    there was enough history to plot one, otherwise ``y_top`` unchanged so a data-thin
    report simply falls back to its tables with no empty gap."""
    trend = data["cards"][card_key]["trend"]
    usable = PAGE_W - 2 * MARGIN
    chart = trend_line_chart(trend["values"], trend["dates"], width=usable, height=132,
                             invert=invert, unit=unit)
    if not isinstance(chart, Drawing):  # too little history → tables only, no gap
        return y_top
    _label(c, title, MARGIN, y_top, color=ACCENT, size=9)
    chart_top = y_top - 14
    renderPDF.draw(chart, c, MARGIN, chart_top - chart.height)
    return chart_top - chart.height - 18


def _slide_table(c, x, y_top, w, columns, rows, *, max_rows=12, header_h=24, row_h=26):
    """A compact table drawn inside a panel: a CARD_BG header band, then one row per
    entry with a hairline divider. ``columns`` is ``[(header, width_frac, align)]``
    (align "left"/"right"); ``rows`` is a list of per-column ``(text, color, bold)``
    cells. Left-aligned text is ellipsis-truncated to its column so a long product
    name can't spill into the next column. ``row_h`` is set by the caller so the rows
    always fit the panel's height."""
    inset = 12
    widths = [w * frac for _, frac, _ in columns]
    xs, acc = [], x
    for wd in widths:
        xs.append(acc)
        acc += wd
    c.setFillColor(CARD_BG)
    c.rect(x, y_top - header_h, w, header_h, stroke=0, fill=1)
    c.setFont("Helvetica-Bold", 10)
    c.setFillColor(SLATE)
    for (hdr, _frac, align), xx, wd in zip(columns, xs, widths):
        if align == "right":
            c.drawRightString(xx + wd - inset, y_top - header_h + 9, hdr)
        else:
            c.drawString(xx + inset, y_top - header_h + 9, hdr)

    ry = y_top - header_h
    for row in rows[:max_rows]:
        ry -= row_h
        for (_hdr, _frac, align), xx, wd, cell in zip(columns, xs, widths, row):
            text, color, bold = cell
            font = "Helvetica-Bold" if bold else "Helvetica"
            c.setFont(font, 11)
            if align != "right":
                avail = wd - inset - 6
                while text and c.stringWidth(text, font, 11) > avail:
                    text = text[:-1]
                    if c.stringWidth(text + "…", font, 11) <= avail:
                        text += "…"
                        break
            c.setFillColor(color)
            if align == "right":
                c.drawRightString(xx + wd - inset, ry + 9, text)
            else:
                c.drawString(xx + inset, ry + 9, text)
        c.setStrokeColor(DIVIDER)
        c.setLineWidth(0.5)
        c.line(x + 6, ry, x + w - 6, ry)


def _rank_slide(c, data):
    """Search Rank — mirrors the on-screen Performance view: an Average Search Rank
    KPI card + inverted trend chart across the top, then Tracked Products (per-SKU
    avg rank, color-coded) and Tracked Keywords tables below."""
    _bg(c, WHITE)
    y = _heading(c, "Search Rank", sub="Average page-1 position across tracked keywords")
    disc = data["discovery"]
    card = data["cards"]["avg_rank"]
    usable = PAGE_W - 2 * MARGIN
    pad = 18
    top = y - 8
    row1_h = 176
    gap = 18
    kpi_w = usable * 0.25
    trend_w = usable - kpi_w - gap

    # ── KPI card (top-left) — the headline, matching the Summary slide's figure.
    _panel(c, MARGIN, top, kpi_w, row1_h, fill=CARD_BG)
    c.setFont("Helvetica", 12)
    c.setFillColor(SLATE)
    c.drawString(MARGIN + pad, top - pad - 10, "Average Search Rank")
    c.setFont("Helvetica-Bold", 46)
    c.setFillColor(INK if card["available"] else COOL)
    c.drawString(MARGIN + pad, top - pad - 66, card["value"] if card["available"] else "—")
    delta = card.get("delta") or {}
    if delta.get("display"):
        c.setFont("Helvetica-Bold", 14)
        c.setFillColor(_TONE_COLOR.get(delta.get("dir"), COOL))
        c.drawString(MARGIN + pad, top - pad - 92, delta["display"])

    # ── Trend chart (top-right).
    tx = MARGIN + kpi_w + gap
    _panel(c, tx, top, trend_w, row1_h, fill=CARD_BG, title="Search Rank Trend")
    tr = card["trend"]
    chart = trend_line_chart(tr["values"], tr["dates"], width=trend_w - 2 * pad,
                             height=row1_h - 58, invert=True)
    if isinstance(chart, Drawing):
        renderPDF.draw(chart, c, tx + pad, (top - row1_h) + 16)

    # ── Tracked Products + Tracked Keywords (bottom row).
    row2_top = top - row1_h - 20
    row2_h = row2_top - MARGIN
    tbl_gap = 20
    tbl_w = (usable - tbl_gap) / 2

    prod_rows = []
    for i, p in enumerate(disc.get("tracked_products", []), 1):
        if p["avg_rank"] is None:
            rank_txt, rank_col = "—", COOL
        else:
            rank_txt = f"{p['avg_rank']:g}"
            rank_col = GREEN if p["avg_rank"] <= RANK_STRONG_MAX else AMBER
        prod_rows.append([(str(i), SLATE, False), (p["name"], INK, True),
                          (rank_txt, rank_col, True)])
    prod_rows = prod_rows or [[("—", COOL, False), ("No tracked products", COOL, False),
                               ("", COOL, False)]]
    kw_rows = [[(str(i), SLATE, False), (k, INK, False)]
               for i, k in enumerate(disc.get("tracked_keywords", []), 1)]
    kw_rows = kw_rows or [[("—", COOL, False), ("No tracked keywords", COOL, False)]]

    # One row height for both tables, sized so the taller list still fits its panel
    # (caps at 26pt so short lists aren't stretched, floors at 18pt for density).
    header_h = 24
    body_top = row2_top - 44
    avail_h = body_top - MARGIN - 10
    n_rows = min(max(len(prod_rows), len(kw_rows)), 14)
    row_h = min(26.0, max(18.0, (avail_h - header_h) / max(n_rows, 1)))
    tbl_kwargs = {"max_rows": 14, "header_h": header_h, "row_h": row_h}

    _panel(c, MARGIN, row2_top, tbl_w, row2_h, title="Tracked Products")
    _slide_table(c, MARGIN + 8, body_top, tbl_w - 16,
                 [("#", 0.08, "left"), ("Product", 0.70, "left"), ("Avg Rank", 0.22, "right")],
                 prod_rows, **tbl_kwargs)

    kx = MARGIN + tbl_w + tbl_gap
    _panel(c, kx, row2_top, tbl_w, row2_h, title="Tracked Keywords")
    _slide_table(c, kx + 8, body_top, tbl_w - 16,
                 [("#", 0.08, "left"), ("Keyword", 0.92, "left")],
                 kw_rows, **tbl_kwargs)


def _brand_placement_marker(value):
    """The page-1 grid slot (1..48) a brand's average rank lands in — the nearest
    whole position, clamped to the grid. Returns None when there's no rank to place."""
    try:
        return max(1, min(48, int(float(value) + 0.5)))
    except (TypeError, ValueError):
        return None


def _brand_rank_slide(c, data):
    """Average Search Rank Of Brand — a 48-slot page-1 placement grid with YOUR BRAND
    marked at the brand's average rank, beside a left column of title + brand image.
    Visualizes the single headline rank from the Search Rank slide as a position."""
    _bg(c, WHITE)
    card = data["cards"]["avg_rank"]
    meta = data["meta"]
    usable = PAGE_W - 2 * MARGIN
    left_w = usable * 0.30
    gap = 28
    lx = MARGIN
    top = PAGE_H - MARGIN

    # ── Left column: title, subtitle, brand image (or a lettered placeholder).
    title_p = Paragraph("Average Search Rank Of Brand",
                        _style(30, color=ACCENT, bold=True, leading=34))
    _tw, th = title_p.wrap(left_w, 200)
    title_p.drawOn(c, lx, top - th)
    sub_y = top - th - 16
    sub_p = Paragraph("Placement across all item-keyword combinations (organic + paid)",
                      _style(12.5, color=SLATE, leading=17))
    _sw, sh = sub_p.wrap(left_w, 120)
    sub_p.drawOn(c, lx, sub_y - sh)

    img_top = sub_y - sh - 24
    side = min(left_w, img_top - MARGIN)
    iy = img_top - side
    img_path = meta.get("brand_image")
    drawn = False
    if img_path:
        try:  # a corrupt/unsupported cache file must not sink the whole deck
            c.drawImage(ImageReader(img_path), lx, iy, side, side,
                        preserveAspectRatio=True, anchor="c", mask="auto")
            drawn = True
        except Exception:  # degrade to the placeholder on any image error, never crash
            logger.warning("Brand image failed to render: %s", img_path, exc_info=True)
    if not drawn:
        c.setFillColor(CARD_BG)
        c.setStrokeColor(BORDER)
        c.roundRect(lx, iy, side, side, 10, stroke=1, fill=1)
        letter = (meta.get("brand_name") or "?").strip()[:1].upper()
        c.setFillColor(ACCENT)
        c.setFont("Helvetica-Bold", min(side * 0.5, 120))
        c.drawCentredString(lx + side / 2, iy + side / 2 - side * 0.18, letter)

    # ── Right column: the 4×12 placement grid.
    gx = MARGIN + left_w + gap
    gw = usable - left_w - gap
    gy_top = PAGE_H - MARGIN
    gh = gy_top - MARGIN
    cols, rows, cgap = 4, 12, 7
    cw = (gw - (cols - 1) * cgap) / cols
    ch = (gh - (rows - 1) * cgap) / rows
    pos = _brand_placement_marker(card["value"]) if card["available"] else None
    for p in range(1, 49):
        col, row = (p - 1) % cols, (p - 1) // cols
        cx = gx + col * (cw + cgap)
        cyt = gy_top - row * (ch + cgap)
        if p == pos:
            c.setFillColor(ACCENT)
            c.roundRect(cx, cyt - ch, cw, ch, 6, stroke=0, fill=1)
            c.setFillColor(WHITE)
            c.setFont("Helvetica-Bold", 10)
            c.drawString(cx + 12, cyt - ch / 2 - 3.5, "YOUR BRAND")
            bw, bh = 36, 20
            bx, by = cx + cw - 12 - bw, cyt - ch / 2 - bh / 2
            c.setFillColor(GOLD)
            c.roundRect(bx, by, bw, bh, bh / 2, stroke=0, fill=1)
            c.setFillColor(INK)
            c.drawCentredString(bx + bw / 2, by + 6, card["value"])
        else:
            c.setFillColor(CARD_BG)
            c.setStrokeColor(BORDER)
            c.roundRect(cx, cyt - ch, cw, ch, 6, stroke=1, fill=1)
            c.setFillColor(SLATE)
            c.setFont("Helvetica", 11)
            c.drawCentredString(cx + cw / 2, cyt - ch / 2 - 3.5, str(p))


def _shelf_slide(c, data):
    """Share of digital shelf: a Share-of-Page-1 trend over the table + stacked-bar."""
    _bg(c, WHITE)
    y = _heading(c, "Share of Digital Shelf",
                 sub="Your page-1 slots vs. the whole shelf")
    y = _trend_band(c, data, "shelf_share", "Share of Page 1 Trend", y - 2,
                    invert=False, unit="%")
    disc = data["discovery"]
    usable = PAGE_W - 2 * MARGIN
    left_w = usable * 0.5
    rows = [[r["brand_name"], f"{r['organic_share']}%", f"{r['sponsored_share']}%",
             f"{r['total_share']}%"] for r in disc["sos_rows"]]
    _table(c, ["Brand", "Organic", "Sponsored", "Total"], rows,
           [left_w * 0.4, left_w * 0.2, left_w * 0.2, left_w * 0.2], MARGIN, y - 6,
           max_rows=10)
    chart = _sos_chart(disc["sos_rows"])
    if getattr(chart, "width", 0):
        cx = MARGIN + left_w + 26
        avail_w = usable - left_w - 26
        scale = min(1.0, avail_w / chart.width)
        chart.scale(scale, scale)
        renderPDF.draw(chart, c, cx, y - 20 - chart.height * scale)
        c.setFont("Helvetica", 8)
        c.setFillColor(SLATE)
        c.drawString(cx, y - 10, "Organic (dark) + Sponsored (gray) share per brand")


def _mix_slide(c, data):
    """Organic vs. Paid placement mix — two big percentages + context."""
    _bg(c, WHITE)
    y = _heading(c, "Organic vs. Paid Placement Mix")
    mix = data["discovery"]["mix"]
    usable = PAGE_W - 2 * MARGIN
    card_h = 150
    cw = (usable - 24) / 2
    for i, (label, pct, share, note) in enumerate([
        ("Organic Placements", mix["organic_pct"], mix["organic_share"],
         "Primary discovery channel"),
        ("Sponsored Placements", mix["sponsored_pct"], mix["sponsored_share"],
         "Paid search results"),
    ]):
        x = MARGIN + i * (cw + 24)
        c.setFillColor(CARD_BG)
        c.setStrokeColor(BORDER)
        c.roundRect(x, y - card_h, cw, card_h, 6, stroke=1, fill=1)
        _label(c, label, x + 18, y - 16)
        c.setFont("Helvetica-Bold", 44)
        c.setFillColor(INK)
        c.drawString(x + 18, y - card_h + 64, f"{pct}%")
        c.setFont("Helvetica", 10)
        c.setFillColor(SLATE)
        c.drawString(x + 18, y - card_h + 42, note)
        c.setFont("Helvetica-Bold", 10)
        c.setFillColor(ACCENT)
        c.drawString(x + 18, y - card_h + 22, f"{share}% share of page 1")


def _callout(c, x, y_top, w, tone, headline, body) -> float:
    """An insight callout: accent left-bar + headline + body; returns height used."""
    color = _TONE_COLOR.get(tone, ACCENT)
    # Headline + body ~20% above the old 11/10pt so the insight callouts read at a
    # glance; the slide heading is unchanged.
    style = _style(12, INK, leading=16)
    hstyle = _style(13, color, bold=True)
    th = _para(c, headline, x + 14, y_top, w - 20, hstyle)
    bh = _para(c, body, x + 14, y_top - th - 4, w - 20, style)
    total = th + bh + 10
    c.setFillColor(color)
    c.rect(x, y_top - total + 6, 3, total - 6, stroke=0, fill=1)
    return total


def _insights_slide(c, data):
    """Discovery Key Insights — stacked color-barred callouts."""
    _bg(c, WHITE)
    y = _heading(c, "Discovery Key Insights")
    usable = PAGE_W - 2 * MARGIN
    iy = y - 8
    for ins in data["discovery"]["insights"]:
        used = _callout(c, MARGIN, iy, usable, ins["tone"], ins["headline"], ins["body"])
        iy -= used + 14
        if iy < MARGIN:
            break


def _bar(c, x, y, w, value, color):
    """A horizontal score bar (0-100) with a filled portion."""
    track_h = 9
    c.setFillColor(DIVIDER)
    c.roundRect(x, y, w, track_h, 2, stroke=0, fill=1)
    if value:
        c.setFillColor(color)
        c.roundRect(x, y, w * min(value, 100) / 100, track_h, 2, stroke=0, fill=1)


def _readiness_slide(c, data):
    """Content Readiness Scorecard — per-dimension bars + overall."""
    _bg(c, WHITE)
    r = data["readiness"]
    sub = (f"Overall {r['overall']}/100 across {r['scored_count']} product"
           f"{'' if r['scored_count'] == 1 else 's'}" if r["available"]
           else "No products scored yet")
    y = _heading(c, "Content Readiness Scorecard", sub=sub)
    _label(c, "Primary Content", MARGIN, y - 4, color=COOL)
    ry = y - 24
    usable = PAGE_W - 2 * MARGIN
    bar_x = MARGIN + 190
    bar_w = usable - 190 - 150
    for d in r["dimensions"]:
        c.setFont("Helvetica-Bold", 11)
        c.setFillColor(INK)
        c.drawString(MARGIN, ry - 10, d["label"])
        tone = d["grade"]["tone"]
        _bar(c, bar_x, ry - 13, bar_w, d["avg"] or 0, _TONE_COLOR.get(tone, COOL))
        c.setFont("Helvetica-Bold", 12)
        c.setFillColor(INK if d["avg"] is not None else COOL)
        c.drawString(bar_x + bar_w + 14, ry - 12, f"{d['avg']}" if d["avg"] is not None else "n/a")
        # Grade pill.
        c.setFont("Helvetica-Bold", 9)
        c.setFillColor(_TONE_COLOR.get(tone, COOL))
        c.drawString(bar_x + bar_w + 50, ry - 12, d["grade"]["label"])
        ry -= 40
    if not r["dimensions"]:
        c.setFont("Helvetica", 11)
        c.setFillColor(SLATE)
        c.drawString(MARGIN, ry - 10, "Score this brand's products to populate the scorecard.")


def _item_scores_slide(c, data):
    """Per-item primary content scores table."""
    _bg(c, WHITE)
    y = _heading(c, "Content Scores by Item")
    rows = [[it["title"] or it["item_id"], f"{it['score']}", it["grade"]["label"]]
            for it in data["readiness"]["items"]]
    usable = PAGE_W - 2 * MARGIN
    _table(c, ["Item", "Score", "Grade"], rows,
           [usable * 0.64, usable * 0.16, usable * 0.20], MARGIN, y - 6, max_rows=11)


def _fixes_slide(c, data):
    """Listing Readiness Priority Fixes table."""
    _bg(c, WHITE)
    y = _heading(c, "Listing Readiness Priority Fixes")
    fixes = data["priority_fixes"]
    usable = PAGE_W - 2 * MARGIN
    rows = [[f["item"], f["issue"], f["impact"], f["action"]] for f in fixes]
    if rows:
        _table(c, ["Item", "Issue", "Impact", "Action required"], rows,
               [usable * 0.24, usable * 0.28, usable * 0.12, usable * 0.36],
               MARGIN, y - 6, max_rows=11)
    else:
        c.setFont("Helvetica", 12)
        c.setFillColor(SLATE)
        c.drawString(MARGIN, y - 30, "No content gaps flagged — all scored products meet target.")


def _recs_slide(c, data):
    """Strategic Recommendations — priority-pilled cards."""
    _bg(c, WHITE)
    y = _heading(c, "Strategic Recommendations")
    usable = PAGE_W - 2 * MARGIN
    iy = y - 6
    for rec in data["recommendations"]:
        color = _IMPACT_COLOR.get(rec["priority"], SLATE)
        # Priority pill (grown to fit the larger label); title + body ~20% above the
        # old 13/10pt so each recommendation reads clearly. Heading is unchanged.
        c.setFillColor(color)
        c.roundRect(MARGIN, iy - 19, 66, 17, 3, stroke=0, fill=1)
        c.setFont("Helvetica-Bold", 10)
        c.setFillColor(WHITE)
        c.drawString(MARGIN + 11, iy - 14, rec["priority"].upper())
        c.setFont("Helvetica-Bold", 16)
        c.setFillColor(INK)
        c.drawString(MARGIN + 78, iy - 14, rec["title"])
        bh = _para(c, rec["body"], MARGIN + 78, iy - 26, usable - 78,
                   _style(12, SLATE, leading=16))
        iy -= 26 + bh + 18
        if iy < MARGIN:
            break


def _close_slide(c, meta):
    """Closing slide."""
    _bg(c, MIDNIGHT)
    c.setFont("Helvetica-Bold", 44)
    c.setFillColor(WHITE)
    c.drawString(MARGIN, PAGE_H / 2, "Questions?")
    c.setFont("Helvetica", 13)
    c.setFillColor(colors.HexColor("#94a3b8"))
    c.drawString(MARGIN, PAGE_H / 2 - 30,
                 f"{meta['brand_name']} · {meta.get('period_label') or 'Current'} · "
                 f"DISCOtech")


def build_business_report_pdf(data: dict) -> bytes:
    """Render the assembled report dict to a PDF deck; return the bytes.

    Slide set adapts to the data: the Product Discovery section (and its slides)
    is included only when CI monitoring has a completed period; content readiness
    and the action plan always render. Every slide handles empty inputs, so a
    brand with thin data still produces a complete, sensible deck.
    """
    meta = data["meta"]
    has_data = meta["has_data"]
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=(PAGE_W, PAGE_H))
    c.setTitle(f"DISCOtech Performance Report — {meta['brand_name']}")

    # Assemble the slide call list so we can number footers consistently.
    slides = [lambda: _title_slide(c, meta),
              lambda: _agenda_slide(c, has_data),
              lambda: _summary_slide(c, data),
              lambda: _highlights_slide(c, data)]
    sec = 1
    if has_data:
        slides += [
            lambda s=sec: _section_slide(c, f"{s:02d}", "Product Discovery",
                                         "Search ranking and share of digital shelf"),
            lambda: _rank_slide(c, data),
            lambda: _brand_rank_slide(c, data),
            lambda: _shelf_slide(c, data),
            lambda: _mix_slide(c, data),
            lambda: _insights_slide(c, data),
        ]
        sec += 1
    slides += [
        lambda s=sec: _section_slide(c, f"{s:02d}", "Content Readiness",
                                     "Primary content quality, scored per product"),
        lambda: _readiness_slide(c, data),
        lambda: _item_scores_slide(c, data),
        lambda: _fixes_slide(c, data),
    ]
    sec += 1
    slides += [
        lambda s=sec: _section_slide(c, f"{s:02d}", "Action Plan",
                                     "Prioritized recommendations and next steps"),
        lambda: _recs_slide(c, data),
        lambda: _close_slide(c, meta),
    ]

    total = len(slides)
    for i, draw in enumerate(slides, start=1):
        draw()
        _slide_number(c, i, total)
        c.showPage()
    c.save()
    logger.info("Built business report PDF: brand=%s period=%s slides=%d",
                meta["brand_label"], meta["period"], total)
    return buffer.getvalue()
