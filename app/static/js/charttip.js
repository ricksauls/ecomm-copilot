/* Shared chart hover tooltips — dependency-free and CSP-safe.
 *
 * Gives every chart surface the same hover-value tooltip the Performance trend
 * charts got in S61 (performance.js), reusing the existing `.perf-tip` (line
 * charts) and `.ci-spark-tip` (sparklines) styles so the whole app reads the same.
 * The app's CSP is `script-src 'self'`, so this is an external file with no inline
 * handlers. Everything here is pure enhancement: each chart is rendered by the
 * server (dashboard cards + sparklines) or by its own drawer (competitive.js), and
 * still reads fine with JS disabled.
 *
 * Three entry points:
 *   1. self-wires server-rendered dashboard card trends (`.ds-chart[data-points]`)
 *   2. self-wires server-rendered sparkline hit targets  (`.ci-spark-hit[data-value]`)
 *   3. `window.ChartTip.wireLineHover(host, svg, cfg)` for a JS-drawn line chart
 *      (competitive.js's multi-brand trend), so it needn't duplicate the logic.
 */
(function () {
  "use strict";

  var SVGNS = "http://www.w3.org/2000/svg";
  var MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
                "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];

  function svgEl(name, attrs) {
    var n = document.createElementNS(SVGNS, name);
    for (var k in attrs) { n.setAttribute(k, attrs[k]); }
    return n;
  }

  // "2026-08-24" -> "Aug 24"; a non-ISO label (period strings like "Q2 2026" or a
  // weekly "Aug 17-23") passes through unchanged. Parsed by hand (not new Date) so
  // a UTC date string never slips a day in the viewer's local timezone.
  function shortDate(d) {
    var m = /^(\d{4})-(\d{2})-(\d{2})/.exec(d || "");
    return m ? MONTHS[parseInt(m[2], 10) - 1] + " " + parseInt(m[3], 10) : (d || "");
  }

  // ── Line-chart tooltip (reuses .perf-tip, hosted on the chart's card) ─────────
  // Models performance.js's wireHover, generalized to N series. `cfg`:
  //   W, H            viewBox dimensions (to map a point's coords to host pixels)
  //   n               number of x positions
  //   xs              [viewBox x per index] (used to map the pointer to an index)
  //   dates           [x-axis label per index]
  //   rows(i)         -> [[key, value, swatchColor|null], ...] tooltip rows at i
  //   dotAt(i)        -> {x, y} where to place the highlight dot / guide (viewBox)
  //   guide, dot      inert SVG nodes moved to the active point (either may be null)
  //   hit             the transparent SVG node capturing the pointer
  function wireLineHover(host, svg, cfg) {
    var n = cfg.n;
    if (!n || !cfg.hit) { return; }
    // The tip is absolutely positioned inside the host card; give it a positioning
    // context if the card isn't already one (performance.js's .chart-card is).
    if (getComputedStyle(host).position === "static") { host.style.position = "relative"; }
    // Drop a stale tip from a previous draw (the SVG is rebuilt on redraw, but the
    // host card persists, so an old tip would otherwise linger).
    var old = host.querySelector(".perf-tip");
    if (old) { old.remove(); }
    var tip = document.createElement("div");
    tip.className = "perf-tip";
    tip.hidden = true;
    host.appendChild(tip);

    function fillTip(i) {
      tip.textContent = "";
      var d = document.createElement("div");
      d.className = "perf-tip-date";
      d.textContent = shortDate(cfg.dates[i] || "");
      tip.appendChild(d);
      cfg.rows(i).forEach(function (r) {
        var row = document.createElement("div");
        row.className = "perf-tip-row";
        if (r[2]) {
          var sw = document.createElement("span");
          sw.className = "perf-tip-dot";
          sw.style.background = r[2];
          row.appendChild(sw);
        }
        var k = document.createElement("span");
        k.className = "perf-tip-k";
        k.textContent = r[0];
        var v = document.createElement("span");
        v.className = "perf-tip-v";
        v.textContent = r[1];
        row.appendChild(k);
        row.appendChild(v);
        tip.appendChild(row);
      });
    }

    function show(i) {
      var at = cfg.dotAt(i);
      if (cfg.guide) {
        cfg.guide.setAttribute("x1", at.x.toFixed(1));
        cfg.guide.setAttribute("x2", at.x.toFixed(1));
        cfg.guide.style.display = "";
      }
      if (cfg.dot) {
        cfg.dot.setAttribute("cx", at.x.toFixed(1));
        cfg.dot.setAttribute("cy", at.y.toFixed(1));
        cfg.dot.style.display = "";
      }
      fillTip(i);
      tip.hidden = false;
      // Map the point's viewBox coords to host pixels (the SVG fills the chart
      // width; height follows the viewBox ratio). Flip the tip left/right near an
      // edge and below a near-the-top point so it never leaves the card.
      var r = svg.getBoundingClientRect(), hr = host.getBoundingClientRect();
      var px = (r.left - hr.left) + (at.x / cfg.W) * r.width;
      var py = (r.top - hr.top) + (at.y / cfg.H) * r.height;
      var tx = px < 60 ? "0" : (px > hr.width - 60 ? "-100%" : "-50%");
      var ty = py < 96 ? "10px" : "calc(-100% - 10px)";
      tip.style.left = px + "px";
      tip.style.top = py + "px";
      tip.style.transform = "translate(" + tx + ", " + ty + ")";
    }

    function hide() {
      tip.hidden = true;
      if (cfg.guide) { cfg.guide.style.display = "none"; }
      if (cfg.dot) { cfg.dot.style.display = "none"; }
    }

    cfg.hit.addEventListener("mousemove", function (ev) {
      var r = svg.getBoundingClientRect();
      var x0 = cfg.xs[0], x1 = cfg.xs[n - 1];
      var plotLeft = r.left + (x0 / cfg.W) * r.width;
      var plotWpx = ((x1 - x0) / cfg.W) * r.width;
      var frac = plotWpx > 0 ? (ev.clientX - plotLeft) / plotWpx : 0;
      var i = Math.max(0, Math.min(n - 1, Math.round(frac * (n - 1))));
      show(i);
    });
    cfg.hit.addEventListener("mouseleave", hide);
  }

  // ── Server-rendered dashboard card trend (.ds-chart[data-points]) ─────────────
  // The server (_card_chart) already computed each point's viewBox coords, period
  // label and formatted value; we only overlay the hover plumbing.
  function wireCardChart(svg) {
    var raw = svg.getAttribute("data-points");
    if (!raw) { return; }
    var pts;
    try { pts = JSON.parse(raw); } catch (e) { return; }
    if (pts.length < 1) { return; }

    var vb = svg.viewBox.baseVal;
    var W = vb.width, H = vb.height;
    var host = svg.closest(".briefing-card") || svg.parentNode;
    var x0 = pts[0].x, x1 = pts[pts.length - 1].x;

    // Inert guide + highlight dot, then a transparent hit rect over the plot on top
    // (a transparent FILL still receives events, so pointer-events:all is enough).
    var guide = svgEl("line", { x1: x0, x2: x0, y1: 0, y2: H, stroke: "#cbd5e1",
      "stroke-width": 1, "stroke-dasharray": "3 3", "pointer-events": "none" });
    guide.style.display = "none";
    var dot = svgEl("circle", { r: 3.4, fill: "#356dff", stroke: "#ffffff",
      "stroke-width": 1.5, "pointer-events": "none" });
    dot.style.display = "none";
    var hit = svgEl("rect", { x: x0, y: 0, width: (x1 - x0) || 1, height: H,
      fill: "transparent", "pointer-events": "all" });
    svg.appendChild(guide);
    svg.appendChild(dot);
    svg.appendChild(hit);

    wireLineHover(host, svg, {
      W: W, H: H, n: pts.length,
      xs: pts.map(function (p) { return p.x; }),
      dates: pts.map(function (p) { return p.date || ""; }),
      rows: function (i) { return [["", pts[i].value, null]]; },
      dotAt: function (i) { return { x: pts[i].x, y: pts[i].y }; },
      guide: guide, dot: dot, hit: hit
    });
  }

  // ── Server-rendered sparkline hit targets (.ci-spark-hit[data-value]) ─────────
  // One shared tooltip element on <body>, centred over the hovered point — the same
  // behaviour as the CI-screen sparklines (ci_charts.js), so the two match exactly.
  var sparkTip;
  function sparkTipEl() {
    if (!sparkTip) {
      sparkTip = document.createElement("div");
      sparkTip.className = "ci-spark-tip";
      sparkTip.hidden = true;
      document.body.appendChild(sparkTip);
    }
    return sparkTip;
  }
  function wireSparkHits(root) {
    (root || document).querySelectorAll(".ci-spark-hit[data-value]").forEach(function (hit) {
      hit.addEventListener("mouseenter", function () {
        var t = sparkTipEl();
        t.textContent = hit.getAttribute("data-value") || "";
        t.hidden = false;
        var r = hit.getBoundingClientRect();
        t.style.left = (r.left + r.width / 2 + window.scrollX) + "px";
        t.style.top = (r.top + window.scrollY) + "px";
      });
      hit.addEventListener("mouseleave", function () {
        if (sparkTip) { sparkTip.hidden = true; }
      });
    });
  }

  window.ChartTip = { wireLineHover: wireLineHover, wireSparkHits: wireSparkHits };

  function init() {
    document.querySelectorAll(".ds-chart[data-points]").forEach(wireCardChart);
    wireSparkHits(document);
  }
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
