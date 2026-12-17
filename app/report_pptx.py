"""Render a Business Performance Report to a 16:9 PowerPoint deck (python-pptx).

Takes the same dict as :mod:`app.report_pdf` (from
:func:`app.report.assemble_business_report`) and produces a native, fully
editable ``.pptx`` — every title, table, number and chart is a real PowerPoint
object the user can tweak, which is the point of offering PPTX alongside the PDF.

Mirrors the PDF deck slide-for-slide and uses the same DISCOtech palette, so the
two downloads are visually consistent. Pure-Python (python-pptx + lxml, no
Office/COM, no browser), so it runs in a web request or the background worker on
the droplet. Share of shelf is drawn as a native stacked-column chart (editable
in PowerPoint); everything else is shapes, text boxes and tables.
"""

import io
import logging

from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_LEGEND_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

logger = logging.getLogger(__name__)

# ── 16:9 widescreen geometry (matches the PDF). All layout math is in inches. ─
PAGE_W, PAGE_H = 13.333, 7.5
MARGIN = 0.6
FONT = "Inter"  # self-hosted brand font; PowerPoint falls back cleanly if absent

# ── DISCOtech palette (see app/static/css/tokens.css). ───────────────────────
MIDNIGHT = RGBColor(0x0B, 0x12, 0x20)
ACCENT = RGBColor(0x2E, 0x6D, 0xFF)
INK = RGBColor(0x0B, 0x12, 0x20)
SLATE = RGBColor(0x64, 0x74, 0x8B)
COOL = RGBColor(0x94, 0xA3, 0xB8)
BORDER = RGBColor(0xD7, 0xDE, 0xEA)
DIVIDER = RGBColor(0xEE, 0xF2, 0xF8)
CARD_BG = RGBColor(0xF3, 0xF6, 0xFB)
TRACK = RGBColor(0xE2, 0xE8, 0xF0)      # score-bar track on light panels
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
PALE = RGBColor(0xEA, 0xEF, 0xF7)
GREEN = RGBColor(0x16, 0xA3, 0x4A)
RED = RGBColor(0xFF, 0x3B, 0x30)
AMBER = RGBColor(0xD9, 0x77, 0x06)

# A tracked product averaging within the top-10 page-1 slots reads as strong (green);
# weaker than that is flagged amber on the Search Rank slide's Tracked Products table.
RANK_STRONG_MAX = 10
GOLD = RGBColor(0xF5, 0xB3, 0x01)   # YOUR BRAND badge on the brand-placement grid
GREEN_BG = RGBColor(0xE9, 0xF7, 0xEF)
AMBER_BG = RGBColor(0xFD, 0xF4, 0xE3)

_TONE = {"good": GREEN, "warn": AMBER, "bad": RED, "muted": COOL, "info": ACCENT,
         "up": GREEN, "down": RED, "flat": COOL}
_IMPACT = {"High": RED, "Medium": AMBER, "Low": SLATE}


# ── Low-level slide helpers ──────────────────────────────────────────────────

# Content Scores by Item table: Item + Overall, then the four primary dimensions
# (labels match app.jobs.PRIMARY_DIMENSION_ORDER). Fractions sum to 1.
_SCORE_COLS = ("Item", "Overall", "Title", "Key Features", "Description", "Imagery")
_SCORE_FRACS = (0.33, 0.13, 0.135, 0.135, 0.135, 0.135)


def _slide(prs):
    """A fresh blank slide (layout 6 is the blank layout in the default template)."""
    return prs.slides.add_slide(prs.slide_layouts[6])


def _fill_bg(slide, color):
    """Paint the whole slide with one color via a full-bleed borderless rectangle."""
    shp = slide.shapes.add_shape(1, 0, 0, Inches(PAGE_W), Inches(PAGE_H))  # 1 = rectangle
    shp.fill.solid()
    shp.fill.fore_color.rgb = color
    shp.line.fill.background()
    shp.shadow.inherit = False
    return shp


def _rect(slide, x, y, w, h, fill=None, line=None, line_w=0.75):
    """A positioned rectangle (card / pill / bar). Dimensions in inches."""
    shp = slide.shapes.add_shape(1, Inches(x), Inches(y), Inches(w), Inches(h))
    shp.shadow.inherit = False
    if fill is None:
        shp.fill.background()
    else:
        shp.fill.solid()
        shp.fill.fore_color.rgb = fill
    if line is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = line
        shp.line.width = Pt(line_w)
    return shp


def _round_rect(slide, x, y, w, h, fill=None, line=None, line_w=0.75, radius=0.5):
    """A rounded rectangle (panel / pill / bar). ``radius`` is the corner-radius
    adjustment as a fraction of the shorter side (0 = square, 0.5 = full
    stadium). Dimensions in inches."""
    shp = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
                                 Inches(x), Inches(y), Inches(w), Inches(h))
    shp.shadow.inherit = False
    try:
        shp.adjustments[0] = radius
    except (IndexError, ValueError):  # shape without an adjustment handle
        pass
    if fill is None:
        shp.fill.background()
    else:
        shp.fill.solid()
        shp.fill.fore_color.rgb = fill
    if line is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = line
        shp.line.width = Pt(line_w)
    return shp


def _text(slide, x, y, w, h, text, size, color, *, bold=False, align=PP_ALIGN.LEFT,
          anchor=MSO_ANCHOR.TOP, spacing=None, font=FONT):
    """A single-run text box. Returns the shape for further tweaks."""
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.name = font
    run.font.color.rgb = color
    if spacing is not None:
        _set_tracking(run, spacing)
    return box


def _multi_text(slide, x, y, w, h, paragraphs, *, align=PP_ALIGN.CENTER,
                anchor=MSO_ANCHOR.MIDDLE):
    """A text box with one or more paragraphs, each a list of ``(text, size, color,
    bold)`` runs. Used for the Content Scores cells — a score line plus a sub-metric
    line, or a score + letter-grade pair on one line — which a single ``_text`` run
    can't express."""
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = False
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for pi, runs in enumerate(paragraphs):
        p = tf.paragraphs[0] if pi == 0 else tf.add_paragraph()
        p.alignment = align
        for text, size, color, bold in runs:
            run = p.add_run()
            run.text = text
            run.font.size = Pt(size)
            run.font.bold = bold
            run.font.name = FONT
            run.font.color.rgb = color
    return box


def _set_tracking(run, pts):
    """Apply letter-spacing (tracking) to a run — python-pptx has no API for it,
    so set the ``spc`` attribute on the run's ``<a:rPr>`` directly (EMU-ish: the
    attribute is in 1/100 pt)."""
    run.font._rPr.set("spc", str(int(pts * 100)))


def _label(slide, x, y, text, color=COOL, size=8.5, w=4.0):
    """The tracked-uppercase label used above most blocks."""
    _text(slide, x, y, w, 0.25, text.upper(), size, color, bold=True, spacing=1.0)


def _heading(slide, title, sub=None):
    """Accent rule + title (+ optional subtitle); returns the y where body starts."""
    _rect(slide, MARGIN, MARGIN, 0.47, 0.04, fill=ACCENT)
    _text(slide, MARGIN, MARGIN + 0.08, PAGE_W - 2 * MARGIN, 0.6, title, 26, INK, bold=True)
    y = MARGIN + 0.72
    if sub:
        _text(slide, MARGIN, y, PAGE_W - 2 * MARGIN, 0.3, sub, 12, SLATE)
        y += 0.36
    return y + 0.1


def _bullets(slide, x, y, w, h, title, color, bg, bullets):
    """A titled box of bullet lines (Wins / Attention)."""
    _rect(slide, x, y, w, h, fill=bg)
    # Box title + bullet type ~20% above the old 11/10.5pt so the lists read at a
    # glance; the slide heading is unchanged.
    _text(slide, x + 0.22, y + 0.18, w - 0.44, 0.3, title, 13, color, bold=True)
    box = slide.shapes.add_textbox(Inches(x + 0.22), Inches(y + 0.56),
                                   Inches(w - 0.44), Inches(h - 0.74))
    tf = box.text_frame
    tf.word_wrap = True
    for i, b in enumerate(bullets):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(6)
        run = p.add_run()
        run.text = f"•  {b}"
        run.font.size = Pt(12.5)
        run.font.name = FONT
        run.font.color.rgb = INK


# ── Slides ───────────────────────────────────────────────────────────────────

def _title_slide(prs, meta):
    s = _slide(prs)
    _fill_bg(s, MIDNIGHT)
    _rect(s, MARGIN, MARGIN, 0.75, 0.055, fill=ACCENT)
    _text(s, MARGIN, MARGIN + 0.12, 6, 0.4, "DISCOTECH", 15, PALE, bold=True, spacing=2.0)
    _text(s, MARGIN, PAGE_H / 2 - 0.9, 11, 1.0, "Performance Report", 46, WHITE, bold=True)
    _text(s, MARGIN, PAGE_H / 2 + 0.1, 11, 0.5, "Search & Content Readiness", 20, COOL)
    _rect(s, MARGIN, PAGE_H - MARGIN - 0.9, 0.4, 0.03, fill=ACCENT)
    line = meta["brand_name"]
    if meta.get("period_label"):
        line += f"  ·  {meta['period_label']}"
    _text(s, MARGIN, PAGE_H - MARGIN - 0.75, 11, 0.4, line, 16, WHITE, bold=True)
    _text(s, MARGIN, PAGE_H - MARGIN - 0.38, 11, 0.3, f"Generated {meta['generated_at']}",
          10, SLATE)


def _agenda_slide(prs, has_data):
    s = _slide(prs)
    _fill_bg(s, WHITE)
    _heading(s, "What's Inside")
    rows = [("01", "Summary", "Headline KPIs and this period's highlights")]
    if has_data:
        rows.append(("02", "Product Discovery", "Search ranking and share of digital shelf"))
    rows.append((f"{len(rows) + 1:02d}", "Content Readiness",
                 "Primary content quality, scored per product"))
    rows.append((f"{len(rows) + 1:02d}", "Ratings & Reviews",
                 "Star ratings and review volume by product"))
    rows.append((f"{len(rows) + 1:02d}", "Action Plan",
                 "Prioritized recommendations and next steps"))
    # Row type ~20% larger than the headline agenda default (the slide heading is
    # unchanged), with the row pitch grown in step to keep its breathing room.
    y = 2.0
    for num, title, desc in rows:
        _text(s, MARGIN, y, 0.9, 0.5, num, 26, ACCENT, bold=True)
        _text(s, MARGIN + 0.82, y, 9, 0.4, title, 20, INK, bold=True)
        _text(s, MARGIN + 0.82, y + 0.37, 9, 0.3, desc, 13, SLATE)
        y += 1.02


def _kpi_card(s, x, y, w, h, label, card):
    _rect(s, x, y, w, h, fill=CARD_BG, line=BORDER)
    _label(s, x + 0.22, y + 0.2, label, w=w - 0.4)
    value = card.get("value") if card.get("available") else "—"
    _text(s, x + 0.2, y + 0.55, w - 0.4, 0.8, value or "—", 40, INK if card.get("available") else COOL, bold=True)
    delta = card.get("delta") or {}
    if delta.get("display"):
        _text(s, x + 0.22, y + h - 0.72, w - 0.4, 0.3, delta["display"], 10,
              _TONE.get(delta.get("dir"), COOL), bold=True)
    _text(s, x + 0.22, y + h - 0.42, w - 0.4, 0.3, card.get("caption", ""), 9, SLATE)


def _reverse_value_axis(chart):
    """Flip a chart's value axis so a smaller number sits higher — used for rank,
    where a better position is a lower number. python-pptx has no high-level toggle,
    so we set the ``c:orientation`` on the axis scaling directly."""
    scaling = chart.value_axis._element.find(qn("c:scaling"))
    orientation = scaling.find(qn("c:orientation"))
    if orientation is None:
        orientation = scaling.makeelement(qn("c:orientation"), {})
        scaling.insert(0, orientation)
    orientation.set("val", "maxMin")


def _line_chart(s, x, y, w, h, labels, name, values, color, *,
                reverse_y=False, number_format=None):
    """A native (fully editable in PowerPoint) line chart of one trend series.

    Drawn as line-with-markers in the brand blue over major gridlines, matching the
    on-screen trend charts; ``reverse_y`` flips the axis for rank, and
    ``number_format`` (e.g. ``'0"%"'``) labels the value axis. The caller guards the
    two-point minimum — a thinner series just isn't drawn."""
    cd = CategoryChartData()
    cd.categories = labels
    cd.add_series(name, tuple(values))
    gf = s.shapes.add_chart(XL_CHART_TYPE.LINE_MARKERS, Inches(x), Inches(y),
                            Inches(w), Inches(h), cd)
    chart = gf.chart
    chart.has_title = False
    chart.has_legend = False
    ser = chart.plots[0].series[0]
    ser.smooth = False
    ser.format.line.color.rgb = color
    ser.format.line.width = Pt(1.75)
    va = chart.value_axis
    va.has_major_gridlines = True
    va.tick_labels.font.size = Pt(9)
    va.tick_labels.font.color.rgb = SLATE
    if number_format:
        va.tick_labels.number_format = number_format
        va.tick_labels.number_format_is_linked = False
    if reverse_y:
        _reverse_value_axis(chart)
    ca = chart.category_axis
    ca.tick_labels.font.size = Pt(9)
    ca.tick_labels.font.color.rgb = SLATE
    return chart


def _driver_panel(s, x, top, w, card_h, title, tiles, trend, *,
                  number_format=None):
    """One Summary group: a bordered container with its KPI tile(s) across the top
    and the headline metric's trend line beneath — Discovery (2 tiles) or Conversion
    (1 tile). Mirrors the PDF Summary slide's two-panel layout."""
    pad = 0.22
    _rect(s, x, top, w, card_h, fill=WHITE, line=BORDER)
    _label(s, x + pad, top + 0.16, title, color=ACCENT, size=10, w=w - 2 * pad)
    inner_w = w - 2 * pad
    tile_y = top + 0.52
    tile_h = 1.5
    if len(tiles) == 2:
        tw = (inner_w - 0.2) / 2
        _kpi_card(s, x + pad, tile_y, tw, tile_h, tiles[0][0], tiles[0][1])
        _kpi_card(s, x + pad + tw + 0.2, tile_y, tw, tile_h, tiles[1][0], tiles[1][1])
    else:
        _kpi_card(s, x + pad, tile_y, inner_w, tile_h, tiles[0][0], tiles[0][1])
    chart_y = tile_y + tile_h + 0.12
    chart_h = (top + card_h) - chart_y - 0.15
    if len(trend["values"]) >= 2:
        _line_chart(s, x + pad, chart_y, inner_w, chart_h, trend["dates"],
                    title, trend["values"], ACCENT, number_format=number_format)


def _summary_slide(prs, data):
    """Summary — Discovery Drivers (Avg Rank + Share KPIs) and Conversion Drivers
    (Content Readiness + Reviews & Ratings KPIs). The PPTX charts are native and
    editable; each panel plots its primary metric's trend (Share, Readiness) as a
    single-series line — the second KPI rides in its tile, since a shared native axis
    would squash the mismatched scale (rank, star rating). The PDF deck overlays the
    second series on a secondary axis."""
    s = _slide(prs)
    _fill_bg(s, WHITE)
    _heading(s, "Summary", "Overall KPI health")
    cards = data["cards"]
    usable = PAGE_W - 2 * MARGIN
    group_gap = 0.4
    disc_w = (usable - group_gap) / 2      # equal-width Discovery / Conversion panels
    conv_w = usable - group_gap - disc_w
    top = 1.75
    card_h = PAGE_H - top - MARGIN
    _driver_panel(s, MARGIN, top, disc_w, card_h, "Discovery Drivers",
                  [("Avg Search Rank", cards["avg_rank"]),
                   ("Share of Page 1", cards["shelf_share"])],
                  cards["shelf_share"]["trend"], number_format='0"%"')
    _driver_panel(s, MARGIN + disc_w + group_gap, top, conv_w, card_h,
                  "Conversion Drivers",
                  [("Content Readiness", cards["content_readiness"]),
                   ("Reviews & Ratings", cards["reviews_ratings"])],
                  cards["content_readiness"]["trend"])


def _highlights_slide(prs, data):
    s = _slide(prs)
    _fill_bg(s, WHITE)
    y = _heading(s, "Highlights")
    hl = data["highlights"]
    usable = PAGE_W - 2 * MARGIN
    total_h = PAGE_H - y - MARGIN
    box_h = (total_h - 0.25) / 2
    _bullets(s, MARGIN, y, usable, box_h, "WINS", GREEN, GREEN_BG, hl["wins"])
    _bullets(s, MARGIN, y + box_h + 0.25, usable, box_h, "ATTENTION NEEDED",
             AMBER, AMBER_BG, hl["attention"])


def _section_slide(prs, num, title, desc):
    s = _slide(prs)
    _fill_bg(s, MIDNIGHT)
    _text(s, MARGIN, PAGE_H / 2 - 0.95, 8, 0.3, f"SECTION {num}", 12, ACCENT, bold=True, spacing=2.0)
    _text(s, MARGIN, PAGE_H / 2 - 0.55, 11, 0.8, title, 40, WHITE, bold=True)
    if desc:
        _text(s, MARGIN, PAGE_H / 2 + 0.3, 11, 0.4, desc, 13, COOL)


def _table(slide, x, y, w, header, rows, col_fracs, *, max_rows=12, row_h=0.3,
           right_cols=()):
    """A compact data table, top-anchored at (x, y).

    A cell is either a plain string (rendered in the default color — INK for the first
    column, SLATE otherwise) or a ``(text, color, bold)`` tuple for per-cell styling
    (used by the Search Rank slide to color-code each product's avg rank). ``row_h``
    (inches) is set by the caller so a longer list still fits its panel, and
    ``right_cols`` right-aligns the named column indices (header included)."""
    rows = rows[:max_rows]
    nrows = len(rows) + 1
    gf = slide.shapes.add_table(nrows, len(header), Inches(x), Inches(y),
                                Inches(w), Inches(row_h * nrows))
    tbl = gf.table
    tbl.first_row = False
    tbl.horz_banding = False
    for ci, frac in enumerate(col_fracs):
        tbl.columns[ci].width = Inches(w * frac)
    for ci, htext in enumerate(header):
        cell = tbl.cell(0, ci)
        _fill_cell(cell, CARD_BG)
        _cell_text(cell, htext, 8.5, SLATE, bold=True,
                   align=PP_ALIGN.RIGHT if ci in right_cols else PP_ALIGN.LEFT)
    for ri, row in enumerate(rows, start=1):
        for ci, val in enumerate(row):
            cell = tbl.cell(ri, ci)
            _fill_cell(cell, WHITE)
            if isinstance(val, tuple):
                text, color, bold = val
            else:
                text, color, bold = val, (INK if ci == 0 else SLATE), False
            _cell_text(cell, str(text), 9, color, bold=bold,
                       align=PP_ALIGN.RIGHT if ci in right_cols else PP_ALIGN.LEFT)
    return gf


def _fill_cell(cell, color):
    cell.fill.solid()
    cell.fill.fore_color.rgb = color
    cell.margin_left = cell.margin_right = Inches(0.08)
    cell.margin_top = cell.margin_bottom = Inches(0.03)
    cell.vertical_anchor = MSO_ANCHOR.MIDDLE


def _cell_text(cell, text, size, color, *, bold=False, align=PP_ALIGN.LEFT):
    cell.text = ""
    p = cell.text_frame.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.name = FONT
    run.font.color.rgb = color


def _rank_like_slide(prs, data, *, heading, sub, kpi_label, card_key, trend_title,
                     reverse_y):
    """Shared Performance-style slide: a headline KPI card + trend chart across the
    top, then the brand's Tracked Products (per-SKU avg rank, color-coded) and Tracked
    Keywords tables below (native, editable in PowerPoint). Parameterized so Search
    Rank and Share of Digital Shelf render from one layout, differing only in the
    headline card and trend series (rank reverses the axis — lower is better)."""
    s = _slide(prs)
    _fill_bg(s, WHITE)
    y = _heading(s, heading, sub)
    disc = data["discovery"]
    card = data["cards"][card_key]
    usable = PAGE_W - 2 * MARGIN
    top = y
    row1_h = 2.15
    gap = 0.3
    kpi_w = usable * 0.25
    trend_w = usable - kpi_w - gap

    # ── KPI card (top-left) — the headline, matching the Summary slide's figure.
    _rect(s, MARGIN, top, kpi_w, row1_h, fill=CARD_BG, line=BORDER)
    _text(s, MARGIN + 0.25, top + 0.24, kpi_w - 0.5, 0.35, kpi_label, 13, SLATE)
    val = card["value"] if card["available"] else "—"
    _text(s, MARGIN + 0.22, top + 0.66, kpi_w - 0.44, 1.0, val, 44,
          INK if card["available"] else COOL, bold=True)
    delta = card.get("delta") or {}
    if delta.get("display"):
        _text(s, MARGIN + 0.25, top + 1.62, kpi_w - 0.5, 0.35, delta["display"], 14,
              _TONE.get(delta.get("dir"), COOL), bold=True)

    # ── Trend chart (top-right).
    tx = MARGIN + kpi_w + gap
    _rect(s, tx, top, trend_w, row1_h, fill=CARD_BG, line=BORDER)
    _text(s, tx + 0.25, top + 0.2, trend_w - 0.5, 0.35, trend_title, 13, INK, bold=True)
    tr = card["trend"]
    if len(tr["values"]) >= 2:
        _line_chart(s, tx + 0.2, top + 0.64, trend_w - 0.4, row1_h - 0.82, tr["dates"],
                    trend_title, tr["values"], ACCENT, reverse_y=reverse_y)

    # ── Tracked Products + Tracked Keywords (bottom row).
    row2_top = top + row1_h + 0.3
    row2_h = PAGE_H - MARGIN - row2_top
    tbl_gap = 0.3
    tbl_w = (usable - tbl_gap) / 2

    prod_rows = []
    for i, p in enumerate(disc.get("tracked_products", []), 1):
        if p["avg_rank"] is None:
            rank_cell = ("—", COOL, False)
        else:
            rank_cell = (f"{p['avg_rank']:g}",
                         GREEN if p["avg_rank"] <= RANK_STRONG_MAX else AMBER, True)
        prod_rows.append([(str(i), SLATE, False), (p["name"], INK, True), rank_cell])
    prod_rows = prod_rows or [[("—", COOL, False), ("No tracked products", COOL, False),
                               ("", COOL, False)]]
    kw_rows = [[(str(i), SLATE, False), (k, INK, False)]
               for i, k in enumerate(disc.get("tracked_keywords", []), 1)]
    kw_rows = kw_rows or [[("—", COOL, False), ("No tracked keywords", COOL, False)]]

    # One row height for both tables, sized so the taller list still fits its panel.
    body_top = row2_top + 0.6
    avail_h = (row2_top + row2_h) - body_top - 0.12
    n_rows = min(max(len(prod_rows), len(kw_rows)), 14) + 1  # + header
    row_h = min(0.3, max(0.26, avail_h / n_rows))

    _rect(s, MARGIN, row2_top, tbl_w, row2_h, fill=WHITE, line=BORDER)
    _text(s, MARGIN + 0.25, row2_top + 0.18, tbl_w - 0.5, 0.35, "Tracked Products", 13, INK, bold=True)
    _table(s, MARGIN + 0.2, body_top, tbl_w - 0.4, ["#", "Product", "Avg Rank"], prod_rows,
           [0.1, 0.68, 0.22], max_rows=14, row_h=row_h, right_cols={2})

    kx = MARGIN + tbl_w + tbl_gap
    _rect(s, kx, row2_top, tbl_w, row2_h, fill=WHITE, line=BORDER)
    _text(s, kx + 0.25, row2_top + 0.18, tbl_w - 0.5, 0.35, "Tracked Keywords", 13, INK, bold=True)
    _table(s, kx + 0.2, body_top, tbl_w - 0.4, ["#", "Keyword"], kw_rows,
           [0.1, 0.9], max_rows=14, row_h=row_h)


def _rank_slide(prs, data):
    """Search Rank — Average Search Rank KPI + inverted trend over the tracked
    products/keywords tables (the on-screen Performance view)."""
    _rank_like_slide(prs, data, heading="Search Rank",
                     sub="Average page-1 position across tracked keywords",
                     kpi_label="Average Search Rank", card_key="avg_rank",
                     trend_title="Search Rank Trend", reverse_y=True)


def _brand_rank_slide(prs, data):
    """Average Search Rank Of Brand — a 48-slot page-1 placement grid with YOUR BRAND
    marked at the brand's average rank, beside a left column of title + brand image.
    Cells are native shapes so the slide stays fully editable in PowerPoint."""
    s = _slide(prs)
    _fill_bg(s, WHITE)
    card = data["cards"]["avg_rank"]
    meta = data["meta"]
    usable = PAGE_W - 2 * MARGIN
    left_w = usable * 0.30
    gap = 0.4

    # ── Left column: title, subtitle, brand image (or a lettered placeholder).
    _text(s, MARGIN, MARGIN, left_w, 1.6, "Average Search Rank Of Brand", 28, ACCENT, bold=True)
    _text(s, MARGIN, MARGIN + 1.7, left_w, 0.8,
          "Placement across all item-keyword combinations (organic + paid)", 12.5, SLATE)
    img_top = MARGIN + 2.7
    side = min(left_w, PAGE_H - MARGIN - img_top)
    img_path = meta.get("brand_image")
    placed = False
    if img_path:
        try:  # a corrupt/unsupported cache file must not sink the whole deck
            s.shapes.add_picture(img_path, Inches(MARGIN), Inches(img_top), height=Inches(side))
            placed = True
        except Exception:  # degrade to the placeholder on any image error, never crash
            logger.warning("Brand image failed to render: %s", img_path, exc_info=True)
    if not placed:
        _rect(s, MARGIN, img_top, side, side, fill=CARD_BG, line=BORDER)
        letter = (meta.get("brand_name") or "?").strip()[:1].upper()
        _text(s, MARGIN, img_top, side, side, letter, min(110, side * 36), ACCENT,
              bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    # ── Right column: the 4×12 placement grid.
    gx = MARGIN + left_w + gap
    gw = usable - left_w - gap
    gh = PAGE_H - 2 * MARGIN
    cols, rows, cgap = 4, 12, 0.08
    cw = (gw - (cols - 1) * cgap) / cols
    ch = (gh - (rows - 1) * cgap) / rows
    pos = None
    if card["available"]:
        try:
            pos = max(1, min(48, int(float(card["value"]) + 0.5)))
        except (TypeError, ValueError):
            pos = None
    for p in range(1, 49):
        col, row = (p - 1) % cols, (p - 1) // cols
        cx = gx + col * (cw + cgap)
        cy = MARGIN + row * (ch + cgap)
        if p == pos:
            _rect(s, cx, cy, cw, ch, fill=ACCENT, line=ACCENT)
            _text(s, cx + 0.14, cy, cw * 0.58, ch, "YOUR BRAND", 9, WHITE, bold=True,
                  anchor=MSO_ANCHOR.MIDDLE)
            bw, bh = 0.52, 0.26
            bx, by = cx + cw - 0.14 - bw, cy + (ch - bh) / 2
            _rect(s, bx, by, bw, bh, fill=GOLD, line=GOLD)
            _text(s, bx, by, bw, bh, card["value"], 9, INK, bold=True,
                  align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        else:
            _rect(s, cx, cy, cw, ch, fill=CARD_BG, line=BORDER)
            _text(s, cx, cy, cw, ch, str(p), 10, SLATE, align=PP_ALIGN.CENTER,
                  anchor=MSO_ANCHOR.MIDDLE)


def _oval(slide, x, y, w, h, fill):
    """A filled, borderless ellipse (the gold average-rank badge). Inches."""
    shp = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(y), Inches(w), Inches(h))
    shp.shadow.inherit = False
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill
    shp.line.fill.background()
    return shp


def _item_grid(s, x, top, w, h, product):
    """One tracked product's header (thumbnail + title) over its 48-slot placement
    grid, with the product's average rank marked. Native shapes keep the slide fully
    editable in PowerPoint. Mirrors ``report_pdf._item_grid``."""
    img_side = 0.6
    img_path = product.get("image_path")
    placed = False
    if img_path:
        try:  # a corrupt/unsupported cache file must not sink the whole deck
            s.shapes.add_picture(img_path, Inches(x), Inches(top), height=Inches(img_side))
            placed = True
        except Exception:  # degrade to the lettered placeholder on any image error
            logger.warning("Item image failed to render: %s", img_path, exc_info=True)
    if not placed:
        _rect(s, x, top, img_side, img_side, fill=CARD_BG, line=BORDER)
        letter = (product.get("name") or "?").strip()[:1].upper()
        _text(s, x, top, img_side, img_side, letter, 22, ACCENT, bold=True,
              align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    _text(s, x + img_side + 0.15, top, w - img_side - 0.15, img_side,
          product.get("name") or "—", 13, INK, bold=True, anchor=MSO_ANCHOR.MIDDLE)

    # ── 48-slot grid below the header (4 columns × 12 rows). ──
    grid_top = top + img_side + 0.22
    grid_h = h - img_side - 0.22
    cols, rows, cgap = 4, 12, 0.07
    cw = (w - (cols - 1) * cgap) / cols
    ch = (grid_h - (rows - 1) * cgap) / rows
    pos = product.get("slot")
    badge = f"{product['avg_rank']:g}" if product.get("avg_rank") is not None else ""
    for p in range(1, 49):
        col, row = (p - 1) % cols, (p - 1) // cols
        cx = x + col * (cw + cgap)
        cy = grid_top + row * (ch + cgap)
        if p == pos:
            _rect(s, cx, cy, cw, ch, fill=ACCENT, line=ACCENT)
            # A centered gold badge carrying the item's own average rank.
            d = min(cw, ch) * 0.66
            _oval(s, cx + (cw - d) / 2, cy + (ch - d) / 2, d, d, GOLD)
            _text(s, cx, cy, cw, ch, badge, 9, INK, bold=True,
                  align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        else:
            _rect(s, cx, cy, cw, ch, fill=CARD_BG, line=BORDER)
            _text(s, cx, cy, cw, ch, str(p), 10, SLATE, align=PP_ALIGN.CENTER,
                  anchor=MSO_ANCHOR.MIDDLE)


def _item_placement_slide(prs, products):
    """Average Search Rank — up to two tracked products side by side, each a 48-slot
    placement grid marking that product's average rank (the per-SKU placement view).
    Uses the standard content-slide heading (the brand slide keeps its larger title)."""
    s = _slide(prs)
    _fill_bg(s, WHITE)
    content_top = _heading(s, "Average Search Rank By Product",
                           sub="Average page-1 position across tracked keywords")
    usable = PAGE_W - 2 * MARGIN
    col_gap = 0.5
    col_w = (usable - col_gap) / 2
    content_h = PAGE_H - MARGIN - content_top
    for i, product in enumerate(products[:2]):
        _item_grid(s, MARGIN + i * (col_w + col_gap), content_top, col_w, content_h, product)
    if len(products) > 1:  # a thin rule separating the two product grids
        dx = MARGIN + col_w + col_gap / 2
        _rect(s, dx - 0.005, content_top, 0.01, content_h, fill=BORDER, line=BORDER)


def _item_placement_pages(data):
    """Ranked tracked products chunked two-per-slide for the placement grids; unranked
    items (no slot to mark) are dropped. Mirrors ``report_pdf._item_placement_pages``."""
    ranked = [p for p in data["discovery"].get("tracked_products", [])
              if p.get("slot") is not None]
    return [ranked[i:i + 2] for i in range(0, len(ranked), 2)]


def _share_count_card(s, x, y, w, h, label, count, color, *, light_text):
    """A labelled Organic/Paid card: a title, a filled count circle, and a
    'placements' caption. ``light_text`` draws the count white (on the blue circle)
    vs. ink (on the gold). Native shapes stay editable in PowerPoint."""
    _rect(s, x, y, w, h, fill=CARD_BG, line=BORDER)
    _text(s, x, y + 0.12, w, 0.25, label, 9, SLATE, bold=True, align=PP_ALIGN.CENTER)
    d = min(h * 0.46, w * 0.5)
    cx = x + (w - d) / 2
    cy = y + 0.44
    _oval(s, cx, cy, d, d, color)
    _text(s, cx, cy, d, d, str(count), 16, WHITE if light_text else INK, bold=True,
          align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    _text(s, x, y + h - 0.3, w, 0.25, "placements", 8, COOL, align=PP_ALIGN.CENTER)


def _share_card_column(s, x, w, top, h, item):
    """One tracked product's Share of Page 1 column: a thumbnail, a blue share card,
    and Organic / Paid placement-count cards. Mirrors ``report_pdf._share_card_column``."""
    thumb = min(w * 0.55, 1.0)
    tx = x + (w - thumb) / 2
    img_path = item.get("image_path")
    placed = False
    if img_path:
        try:  # a corrupt/unsupported cache file must not sink the whole deck
            s.shapes.add_picture(img_path, Inches(tx), Inches(top), height=Inches(thumb))
            placed = True
        except Exception:  # degrade to the lettered placeholder on any image error
            logger.warning("Share item image failed to render: %s", img_path, exc_info=True)
    if not placed:
        _rect(s, tx, top, thumb, thumb, fill=CARD_BG, line=BORDER)
        letter = (item.get("name") or "?").strip()[:1].upper()
        _text(s, tx, top, thumb, thumb, letter, 24, ACCENT, bold=True,
              align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    # ── Blue SHARE OF PAGE 1 card. ──
    y = top + thumb + 0.18
    share_h = 0.62
    _rect(s, x, y, w, share_h, fill=ACCENT, line=ACCENT)
    _text(s, x, y + 0.1, w, 0.22, "SHARE OF PAGE 1", 8, WHITE, bold=True, align=PP_ALIGN.CENTER)
    share_txt = f"{item['share']:.2f}%" if item.get("share") is not None else "—"
    _text(s, x, y + 0.3, w, 0.3, share_txt, 18, WHITE, bold=True, align=PP_ALIGN.CENTER)

    # ── Organic + Paid placement-count cards fill the rest of the column. ──
    y += share_h + 0.14
    card_h = ((top + h) - y - 0.14) / 2
    _share_count_card(s, x, y, w, card_h, "ORGANIC", item.get("organic", 0), ACCENT,
                      light_text=True)
    _share_count_card(s, x, y + card_h + 0.14, w, card_h, "PAID", item.get("paid", 0), GOLD,
                      light_text=False)


def _item_share_slide(prs, items):
    """Share of Page 1 By Product — up to five tracked products side by side, each with
    its total page-1 share and organic/paid placement counts."""
    s = _slide(prs)
    _fill_bg(s, WHITE)
    top = _heading(s, "Share of Page 1 By Product",
                   "Organic and paid page-1 placements per tracked product")
    usable = PAGE_W - 2 * MARGIN
    gap = 0.25
    col_w = (usable - 4 * gap) / 5  # always size for five columns so widths align across slides
    content_h = PAGE_H - MARGIN - top
    for i, item in enumerate(items[:5]):
        _share_card_column(s, MARGIN + i * (col_w + gap), col_w, top, content_h, item)


def _item_share_pages(data):
    """Tracked products chunked five-per-slide for the per-product share grid."""
    items = data["discovery"].get("item_shares", [])
    return [items[i:i + 5] for i in range(0, len(items), 5)]


def _shelf_slide(prs, data):
    """Share of Digital Shelf — Share of Page 1 KPI + trend over the same tracked
    products/keywords tables as Search Rank (higher share is better, not inverted)."""
    _rank_like_slide(prs, data, heading="Share of Digital Shelf",
                     sub="Your share of page-1 placements across tracked keywords",
                     kpi_label="Share of Page 1", card_key="shelf_share",
                     trend_title="Share of Page 1 Trend", reverse_y=False)


def _mix_slide(prs, data):
    s = _slide(prs)
    _fill_bg(s, WHITE)
    y = _heading(s, "Organic vs. Paid Placement Mix")
    mix = data["discovery"]["mix"]
    usable = PAGE_W - 2 * MARGIN
    cw, ch = (usable - 0.3) / 2, 2.0
    specs = [("Organic Placements", mix["organic_pct"], mix["organic_share"],
              "Primary discovery channel"),
             ("Sponsored Placements", mix["sponsored_pct"], mix["sponsored_share"],
              "Paid search results")]
    for i, (label, pct, share, note) in enumerate(specs):
        x = MARGIN + i * (cw + 0.3)
        _rect(s, x, y, cw, ch, fill=CARD_BG, line=BORDER)
        _label(s, x + 0.22, y + 0.2, label, w=cw - 0.4)
        _text(s, x + 0.2, y + 0.55, cw - 0.4, 0.9, f"{pct}%", 44, INK, bold=True)
        _text(s, x + 0.22, y + ch - 0.7, cw - 0.4, 0.3, note, 10, SLATE)
        _text(s, x + 0.22, y + ch - 0.42, cw - 0.4, 0.3, f"{share}% share of page 1",
              10, ACCENT, bold=True)

    # ── Stacked Organic/Paid Share-of-Page-1 trend below the cards. ──
    trend = mix.get("trend", {})
    if trend.get("dates"):
        cy = y + ch + 0.3
        cd = CategoryChartData()
        cd.categories = trend["dates"]
        cd.add_series("Organic SOV %", tuple(trend["organic"]))
        cd.add_series("Paid SOV %", tuple(trend["paid"]))
        gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_STACKED, Inches(MARGIN), Inches(cy),
                                Inches(usable), Inches(PAGE_H - MARGIN - cy), cd)
        chart = gf.chart
        chart.has_title = False
        chart.has_legend = True
        chart.legend.position = XL_LEGEND_POSITION.TOP
        chart.legend.include_in_layout = False
        chart.plots[0].series[0].format.fill.solid()
        chart.plots[0].series[0].format.fill.fore_color.rgb = ACCENT  # organic (blue)
        chart.plots[0].series[1].format.fill.solid()
        chart.plots[0].series[1].format.fill.fore_color.rgb = GOLD    # paid (gold)


def _callout(slide, x, y, w, tone, headline, body):
    """An insight card: a light panel with a colored left accent bar, a bold tinted
    headline and body. Height is estimated from the body length (python-pptx can't
    measure wrapped text). Returns the card height in inches."""
    color = _TONE.get(tone, ACCENT)
    lines = max(1, -(-len(body) // 105))  # ceil: ~105 chars per wrapped line at this width
    h = 0.72 + lines * 0.26
    _rect(slide, x, y, w, h, fill=CARD_BG, line=BORDER)
    _rect(slide, x + 0.04, y + 0.06, 0.08, h - 0.12, fill=color, line=color)
    _text(slide, x + 0.3, y + 0.16, w - 0.55, 0.35, headline, 15, color, bold=True)
    _text(slide, x + 0.3, y + 0.56, w - 0.55, h - 0.68, body, 12, INK)
    return h


def _insights_slide(prs, data):
    s = _slide(prs)
    _fill_bg(s, WHITE)
    y = _heading(s, "Discovery Key Insights")
    usable = PAGE_W - 2 * MARGIN
    for ins in data["discovery"]["insights"]:
        used = _callout(s, MARGIN, y, usable, ins["tone"], ins["headline"], ins["body"])
        y += used + 0.1
        if y > PAGE_H - MARGIN:
            break


def _section_header(slide, x, y, w, text):
    """Uppercase accent label with a hairline rule to the block's right edge —
    the on-screen Content Scores section header. Returns the y below it."""
    _text(slide, x, y, 3.4, 0.3, text.upper(), 12, ACCENT, bold=True, spacing=1.2)
    # The one section ("Primary Content") is short; start the rule past a width
    # that clears it rather than measuring (python-pptx can't size text).
    rule_x = x + 1.9
    _rect(slide, rule_x, y + 0.17, x + w - rule_x, 0.014, fill=BORDER)
    return y + 0.46


def _grade_pill(slide, right, cy, text, color):
    """A filled stadium status badge (centered white text), right edge at ``right``
    and vertically centered on ``cy`` — the on-screen grade chip. Width is estimated
    from the character count (python-pptx can't measure rendered text), with enough
    slack that the longest grade, "Needs Attention", clears the stadium caps."""
    h = 0.3
    # Padding clears the stadium caps (radius h/2); width grows with the label.
    w = 0.42 + len(text) * 0.086
    x = right - w
    _round_rect(slide, x, cy - h / 2, w, h, fill=color, radius=0.5)
    _text(slide, x, cy - h / 2, w, h, text, 9, WHITE, bold=True,
          align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)


def _readiness_slide(prs, data):
    s = _slide(prs)
    _fill_bg(s, WHITE)
    r = data["readiness"]
    sub = (f"Overall {r['overall']}/100 across {r['scored_count']} product"
           f"{'' if r['scored_count'] == 1 else 's'}" if r["available"]
           else "No products scored yet")
    y = _heading(s, "Content Readiness Scorecard", sub)
    usable = PAGE_W - 2 * MARGIN

    if not r["dimensions"]:
        _text(s, MARGIN, y + 0.1, usable, 0.3,
              "Score this brand's products to populate the scorecard.", 11, SLATE)
        return

    y = _section_header(s, MARGIN, y + 0.05, usable, "Primary Content")
    panel_right = MARGIN + usable - 0.22   # inner right edge pills anchor to
    bar_x = MARGIN + 2.1
    score_right = panel_right - 1.72       # right edge of the score column
    bar_w = score_right - 0.55 - bar_x
    panel_h, gap = 0.7, 0.18
    for d in r["dimensions"]:
        scored = d["avg"] is not None
        tone_color = _TONE.get(d["grade"]["tone"], COOL) if scored else COOL
        cy = y + panel_h / 2
        # Panel + border, with a left accent bracket in the grade tone.
        _round_rect(s, MARGIN, y, usable, panel_h, fill=CARD_BG, line=BORDER, radius=0.1)
        _round_rect(s, MARGIN + 0.09, y + 0.12, 0.055, panel_h - 0.24,
                    fill=tone_color, radius=0.5)
        # Dimension label.
        _text(s, MARGIN + 0.3, y, 1.7, panel_h, d["label"], 13, INK, bold=True,
              anchor=MSO_ANCHOR.MIDDLE)
        # Score bar: stadium track + tone-colored fill.
        th = 0.14
        by = cy - th / 2
        _round_rect(s, bar_x, by, bar_w, th, fill=TRACK, radius=0.5)
        if d["avg"]:
            _round_rect(s, bar_x, by, bar_w * min(d["avg"], 100) / 100, th,
                        fill=tone_color, radius=0.5)
        # Score number + grade pill.
        _text(s, score_right - 0.9, y, 0.9, panel_h,
              f"{d['avg']}" if scored else "n/a", 20, tone_color, bold=True,
              align=PP_ALIGN.RIGHT, anchor=MSO_ANCHOR.MIDDLE)
        _grade_pill(s, panel_right, cy, d["grade"]["label"], tone_color)
        y += panel_h + gap


def _item_scores_slide(prs, data):
    """Per-item Content Scores table (shapes, not a native table, so each cell can
    carry a score + a sub-metric line): name, Overall score + letter grade, then each
    primary dimension color-coded with a cheap sub-metric beneath where available."""
    s = _slide(prs)
    _fill_bg(s, WHITE)
    y = _heading(s, "Content Scores by Item")
    rows = data["readiness"]["items"]
    usable = PAGE_W - 2 * MARGIN
    header_h, row_h, max_rows = 0.42, 0.62, 7
    shown = rows[:max_rows]
    widths = [usable * f for f in _SCORE_FRACS]
    xs, acc = [], MARGIN
    for wd in widths:
        xs.append(acc)
        acc += wd
    total_h = header_h + row_h * max(len(shown), 1)

    # Card + header band (the card's subtle rounding sits under the square band).
    _round_rect(s, MARGIN, y, usable, total_h, fill=WHITE, line=BORDER, radius=0.03)
    _rect(s, MARGIN, y, usable, header_h, fill=CARD_BG)
    for i, (label, xx, wd) in enumerate(zip(_SCORE_COLS, xs, widths)):
        _text(s, xx + (0.14 if i == 0 else 0), y, wd - (0.14 if i == 0 else 0),
              header_h, label, 9, SLATE, bold=True,
              align=PP_ALIGN.LEFT if i == 0 else PP_ALIGN.CENTER,
              anchor=MSO_ANCHOR.MIDDLE)

    if not shown:
        _text(s, MARGIN + 0.14, y + header_h + 0.1, usable, 0.3,
              "No products scored yet.", 11, SLATE)
        return

    for idx, row in enumerate(shown):
        ry = y + header_h + idx * row_h
        if idx:
            _rect(s, MARGIN + 0.08, ry, usable - 0.16, 0.008, fill=DIVIDER)
        # Item name (left, char-estimate ellipsis since python-pptx can't measure).
        name = row["title"] or row["item_id"]
        max_chars = int((widths[0] - 0.3) / 0.082)
        if len(name) > max_chars:
            name = name[:max_chars - 1] + "…"
        _text(s, xs[0] + 0.14, ry, widths[0] - 0.2, row_h, name, 11, INK, bold=True,
              anchor=MSO_ANCHOR.MIDDLE)
        # Overall score + letter grade on one line.
        tone = _TONE.get(row["letter"]["tone"], COOL)
        _multi_text(s, xs[1], ry, widths[1], row_h,
                    [[(f"{row['score']}", 16, tone, True),
                      (" " + row["letter"]["label"], 10, SLATE, True)]])
        # Dimension cells: score (tone) + optional sub-metric below.
        for ci, cell in enumerate(row["cells"], start=2):
            if cell["score"] is None:
                _multi_text(s, xs[ci], ry, widths[ci], row_h, [[("—", 13, COOL, True)]])
                continue
            dtone = _TONE.get(cell["tone"], COOL)
            paras = [[(f"{cell['score']}", 13, dtone, True)]]
            if cell["sub"]:
                paras.append([(cell["sub"], 8, COOL, False)])
            _multi_text(s, xs[ci], ry, widths[ci], row_h, paras)


def _reviews_column_chart(s, x, y, w, h, items):
    """A native (editable) clustered-column chart of each product's review count, each
    bar colored by that product's star-rating tone, with value labels atop the bars.
    Categories are blank (the By Item table, in the same order, names the products).
    Draws an empty-state note when nothing is rated."""
    vals = [it.get("review_count") or 0 for it in items]
    if not items or max(vals, default=0) == 0:
        _text(s, x, y + h / 2 - 0.15, w, 0.3, "No review data captured yet.", 11, COOL)
        return
    cd = CategoryChartData()
    cd.categories = [""] * len(items)
    cd.add_series("Reviews", tuple(vals))
    gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(x), Inches(y),
                            Inches(w), Inches(h), cd)
    chart = gf.chart
    chart.has_title = False
    chart.has_legend = False
    plot = chart.plots[0]
    plot.gap_width = 60
    ser = plot.series[0]
    for i, it in enumerate(items):
        pt = ser.points[i]
        pt.format.fill.solid()
        pt.format.fill.fore_color.rgb = _TONE.get(it.get("tone"), COOL)
    plot.has_data_labels = True
    dl = plot.data_labels
    dl.number_format = "#,##0"
    dl.number_format_is_linked = False
    dl.position = XL_LABEL_POSITION.OUTSIDE_END
    dl.font.size = Pt(8)
    dl.font.bold = True
    dl.font.color.rgb = SLATE
    va = chart.value_axis
    va.has_major_gridlines = True
    va.tick_labels.font.size = Pt(9)
    va.tick_labels.font.color.rgb = SLATE
    ca = chart.category_axis
    ca.tick_labels.font.size = Pt(9)
    ca.tick_labels.font.color.rgb = SLATE


def _ratings_slide(prs, data):
    """Ratings & Reviews Health — Avg Star Rating + Total Reviews KPI cards, a native
    reviews-by-item column chart (left) and a per-item rating/review table (right).
    Degrades to a dashes / empty state when no product carries a rating yet."""
    s = _slide(prs)
    _fill_bg(s, WHITE)
    y = _heading(s, "Ratings & Reviews Health")
    r = data["ratings"]
    usable = PAGE_W - 2 * MARGIN
    gap, card_h = 0.3, 1.5
    card_w = (usable - gap) / 2
    top = y + 0.05
    _kpi_card(s, MARGIN, top, card_w, card_h, "Avg Star Rating", r["avg_card"])
    _kpi_card(s, MARGIN + card_w + gap, top, card_w, card_h, "Total Reviews", r["reviews_card"])

    label_y = top + card_h + 0.28
    content_top = label_y + 0.32
    content_bottom = PAGE_H - MARGIN
    chart_w = usable * 0.52
    table_x = MARGIN + chart_w + 0.35
    table_w = PAGE_W - MARGIN - table_x

    _label(s, MARGIN, label_y, "Reviews by Item")
    _reviews_column_chart(s, MARGIN, content_top, chart_w, content_bottom - content_top,
                          r["items"])

    _label(s, table_x, label_y, "By Item")
    header = ["Item", "Rating", "Reviews"]
    rows = [[(it["title"] or it["item_id"], INK, True),
             (f"{it['rating']:g}" if it["rating"] is not None else "—", SLATE, False),
             (f"{it['review_count']:,}" if it["review_count"] is not None else "—",
              SLATE, False)]
            for it in r["items"]]
    _table(s, table_x, content_top, table_w, header, rows, [0.56, 0.22, 0.22],
           max_rows=7, row_h=0.4, right_cols=(1, 2))


def _fixes_slide(prs, data):
    s = _slide(prs)
    _fill_bg(s, WHITE)
    y = _heading(s, "Listing Readiness Priority Fixes")
    fixes = data["priority_fixes"]
    if fixes:
        # Impact cell is color-coded High=red, Medium=amber, Low=muted; the rest ink.
        rows = [[f["item"], f["issue"],
                 (f["impact"], _IMPACT.get(f["impact"], SLATE), True), f["action"]]
                for f in fixes]
        _table(s, MARGIN, y, PAGE_W - 2 * MARGIN,
               ["Item", "Issue", "Impact", "Action required"], rows,
               [0.23, 0.29, 0.10, 0.38], max_rows=13)
    else:
        _text(s, MARGIN, y + 0.3, PAGE_W - 2 * MARGIN, 0.4,
              "No content gaps flagged — all scored products meet target.", 12, SLATE)


def _recs_slide(prs, data):
    s = _slide(prs)
    _fill_bg(s, WHITE)
    y = _heading(s, "Strategic Recommendations")
    usable = PAGE_W - 2 * MARGIN
    for rec in data["recommendations"]:
        color = _IMPACT.get(rec["priority"], SLATE)
        # Priority pill grown to fit the larger label; title + body ~20% above the old
        # 13/10pt so each recommendation reads clearly. Heading is unchanged.
        _rect(s, MARGIN, y, 0.85, 0.26, fill=color)
        _text(s, MARGIN + 0.12, y + 0.03, 0.7, 0.2, rec["priority"].upper(), 10, WHITE, bold=True)
        _text(s, MARGIN + 1.0, y - 0.02, usable - 1.0, 0.3, rec["title"], 16, INK, bold=True)
        _text(s, MARGIN + 1.0, y + 0.33, usable - 1.0, 0.7, rec["body"], 12, SLATE)
        y += 1.2
        if y > PAGE_H - MARGIN:
            break


def _close_slide(prs, meta):
    """Closing slide — a bookend of the cover (same Midnight field, DISCOTECH label,
    accent tick and brand/period footer), signing off with "That's a wrap." rather than
    an "Any questions?" prompt."""
    s = _slide(prs)
    _fill_bg(s, MIDNIGHT)
    _rect(s, MARGIN, MARGIN, 0.75, 0.055, fill=ACCENT)
    _text(s, MARGIN, MARGIN + 0.12, 6, 0.4, "DISCOTECH", 15, PALE, bold=True, spacing=2.0)
    _text(s, MARGIN, PAGE_H / 2 - 0.9, 11, 1.0, "That's a wrap.", 46, WHITE, bold=True)
    _text(s, MARGIN, PAGE_H / 2 + 0.1, 11, 0.5, "Search & content readiness, covered.",
          20, COOL)
    # Same brand + period footer block as the cover, so the deck opens and closes alike.
    _rect(s, MARGIN, PAGE_H - MARGIN - 0.9, 0.4, 0.03, fill=ACCENT)
    line = meta["brand_name"]
    if meta.get("period_label"):
        line += f"  ·  {meta['period_label']}"
    _text(s, MARGIN, PAGE_H - MARGIN - 0.75, 11, 0.4, line, 16, WHITE, bold=True)
    _text(s, MARGIN, PAGE_H - MARGIN - 0.38, 11, 0.3, f"Generated {meta['generated_at']}",
          10, SLATE)


def build_business_report_pptx(data: dict) -> bytes:
    """Render the assembled report dict to a PPTX deck; return the bytes.

    Same adaptive slide set as the PDF: the Product Discovery section appears only
    when CI monitoring has a completed period. Every slide handles empty inputs,
    so a thin-data brand still produces a complete, editable deck.
    """
    meta = data["meta"]
    has_data = meta["has_data"]
    prs = Presentation()
    prs.slide_width = Inches(PAGE_W)
    prs.slide_height = Inches(PAGE_H)

    _title_slide(prs, meta)
    _agenda_slide(prs, has_data)
    _summary_slide(prs, data)
    _highlights_slide(prs, data)
    sec = 1
    if has_data:
        _section_slide(prs, f"{sec:02d}", "Product Discovery",
                       "Search ranking and share of digital shelf")
        _rank_slide(prs, data)
        _brand_rank_slide(prs, data)
        # Per-product placement slides (two ranked items each) follow the brand view.
        for page in _item_placement_pages(data):
            _item_placement_slide(prs, page)
        _shelf_slide(prs, data)
        # Per-product Share of Page 1 slides (five tracked items each) follow the shelf.
        for page in _item_share_pages(data):
            _item_share_slide(prs, page)
        _mix_slide(prs, data)
        _insights_slide(prs, data)
        sec += 1
    _section_slide(prs, f"{sec:02d}", "Content Readiness",
                   "Primary content quality, scored per product")
    _readiness_slide(prs, data)
    _item_scores_slide(prs, data)
    _fixes_slide(prs, data)
    sec += 1
    _section_slide(prs, f"{sec:02d}", "Ratings & Reviews",
                   "Star ratings and review volume by product")
    _ratings_slide(prs, data)
    sec += 1
    _section_slide(prs, f"{sec:02d}", "Action Plan",
                   "Prioritized recommendations and next steps")
    _recs_slide(prs, data)
    _close_slide(prs, meta)

    buffer = io.BytesIO()
    prs.save(buffer)
    logger.info("Built business report PPTX: brand=%s period=%s slides=%d",
                meta["brand_label"], meta["period"], len(prs.slides._sldIdLst))
    return buffer.getvalue()
