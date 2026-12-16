/* Competitive Intelligence — multi-brand trend charts + CSP-safe controls.
 *
 * The app's CSP is `script-src 'self'` (no inline handlers), so this external
 * file does two things:
 *   1. Draw each [data-ci-chart] as a dependency-free inline-SVG line chart from
 *      its data-ci-chart JSON ({labels, unit, series:[{name, mine, color, values}]}).
 *      unit "rank" inverts the y-axis (lower position is better); null values in a
 *      series are gaps (the line breaks rather than dropping to zero). The mine
 *      brand's line is drawn last (on top) in the app's near-black "mine" color.
 *   2. Auto-submit the Brand <select> on change (the "Go" button is the no-JS
 *      fallback, hidden once this runs).
 */
(function () {
  var SVG_NS = "http://www.w3.org/2000/svg";
  var W = 560, H = 210, PAD_L = 40, PAD_R = 14, PAD_T = 12, PAD_B = 26;

  function el(name, attrs) {
    var e = document.createElementNS(SVG_NS, name);
    for (var k in attrs) { e.setAttribute(k, attrs[k]); }
    return e;
  }

  // Per-chart counter so each SVG's area-gradient gets a unique id.
  var gradSeq = 0;

  // Vertical gradient (soft at the line → transparent at the baseline) for the
  // own-brand area fill — the same treatment as the dashboard's .ds-area
  // (dashboard.css ds-grad-a/ds-grad-b: 0.18 → 0). Returns the defs node to
  // append and the paint url to reference it.
  function makeAreaGradient(color) {
    var id = "ci-grad-" + (++gradSeq);
    var defs = el("defs", {});
    var grad = el("linearGradient", { id: id, x1: "0", y1: "0", x2: "0", y2: "1" });
    grad.appendChild(el("stop", { offset: "0%", "stop-color": color, "stop-opacity": "0.18" }));
    grad.appendChild(el("stop", { offset: "100%", "stop-color": color, "stop-opacity": "0" }));
    defs.appendChild(grad);
    return { defs: defs, fill: "url(#" + id + ")" };
  }

  // Every non-null value across all series, for the y-domain.
  function allValues(series) {
    var out = [];
    series.forEach(function (s) {
      (s.values || []).forEach(function (v) { if (v !== null && v !== undefined) { out.push(v); } });
    });
    return out;
  }

  function drawChart(container) {
    var data;
    try { data = JSON.parse(container.getAttribute("data-ci-chart") || "{}"); }
    catch (e) { return; }
    var series = data.series || [];
    var labels = data.labels || [];
    var vals = allValues(series);
    if (labels.length < 2 || vals.length === 0) {
      container.innerHTML =
        '<p class="ci-section-hint">Not enough completed periods yet for a trend line.</p>';
      return;
    }

    var isRank = data.unit === "rank";   // lower is better → invert the axis
    var isPct = data.unit === "share";
    var lo = Math.min.apply(null, vals), hi = Math.max.apply(null, vals);
    var span = (hi - lo) || 1;
    lo -= span * 0.12; hi += span * 0.12;

    var n = labels.length;
    var plotW = W - PAD_L - PAD_R, plotH = H - PAD_T - PAD_B;
    function x(i) { return PAD_L + (i / (n - 1)) * plotW; }
    function y(v) {
      var t = (v - lo) / (hi - lo);
      return isRank ? PAD_T + t * plotH : PAD_T + (1 - t) * plotH;
    }

    var svg = el("svg", { viewBox: "0 0 " + W + " " + H, "class": "ci-trend-svg",
      role: "img", "aria-label": (isRank ? "Search rank" : "Share of shelf") + " trend" });

    // Gridlines + y labels (3 ticks).
    for (var g = 0; g <= 2; g++) {
      var val = lo + (g / 2) * (hi - lo);
      var gy = y(val);
      svg.appendChild(el("line", { x1: PAD_L, y1: gy, x2: W - PAD_R, y2: gy,
        stroke: "#e2e8f0", "stroke-width": 1, "stroke-dasharray": "2 4" }));
      var lab = isPct ? val.toFixed(0) + "%" : "#" + val.toFixed(1);
      var tx = el("text", { x: PAD_L - 6, y: gy + 3, "text-anchor": "end",
        "font-size": 9, fill: "#94a3b8" });
      tx.textContent = lab;
      svg.appendChild(tx);
    }

    // X labels — thin to ~6 so they don't collide on a narrow chart. The first and
    // last labels anchor inward (start/end) so an end label never clips at the SVG
    // edge; interior labels stay centered on their point.
    var step = Math.ceil(n / 6);
    labels.forEach(function (d, i) {
      if (i % step !== 0 && i !== n - 1) { return; }
      var anchor = i === 0 ? "start" : (i === n - 1 ? "end" : "middle");
      var tx = el("text", { x: x(i), y: H - 8, "text-anchor": anchor,
        "font-size": 9, fill: "#94a3b8" });
      tx.textContent = d;
      svg.appendChild(tx);
    });

    // Gradient area fill under the OWN-brand line only (echoes the dashboard's
    // filled trend; competitor lines stay as plain reference lines on top). Drawn
    // first so the lines render over it. Skipped when the own-brand series has
    // gaps, so the fill never bridges a missing period.
    var mine = series.filter(function (s) { return s.mine; })[0];
    if (mine) {
      var mv = mine.values || [];
      var contiguous = mv.length >= 2 &&
        mv.every(function (v) { return v !== null && v !== undefined; });
      if (contiguous) {
        var area = makeAreaGradient(mine.color);
        svg.appendChild(area.defs);
        var base = PAD_T + plotH;
        var d = "M" + x(0).toFixed(1) + " " + base.toFixed(1);
        mv.forEach(function (v, i) { d += " L" + x(i).toFixed(1) + " " + y(v).toFixed(1); });
        d += " L" + x(mv.length - 1).toFixed(1) + " " + base.toFixed(1) + " Z";
        svg.appendChild(el("path", { d: d, fill: area.fill, stroke: "none" }));
      }
    }

    // Series: one polyline per unbroken run of non-null points, plus an endpoint dot.
    series.forEach(function (s) {
      var w = s.mine ? 2.4 : 1.6;
      var col = s.color;
      var run = [];
      var lastIdx = -1, lastVal = null;
      function flush() {
        if (run.length >= 2) {
          svg.appendChild(el("polyline", { points: run.join(" "), fill: "none",
            stroke: col, "stroke-width": w, "stroke-linejoin": "round",
            "stroke-linecap": "round" }));
        } else if (run.length === 1) {
          var p = run[0].split(",");
          svg.appendChild(el("circle", { cx: p[0], cy: p[1], r: w, fill: col }));
        }
        run = [];
      }
      (s.values || []).forEach(function (v, i) {
        if (v === null || v === undefined) { flush(); return; }
        run.push(x(i).toFixed(1) + "," + y(v).toFixed(1));
        lastIdx = i; lastVal = v;
      });
      flush();
      if (lastIdx >= 0) {
        svg.appendChild(el("circle", { cx: x(lastIdx), cy: y(lastVal), r: w + 1.2, fill: col }));
      }
    });

    // Hover-value tooltip: a vertical guide + highlight dot driven by a transparent
    // hit rect over the plot, with a .perf-tip listing each brand's value at the
    // nearest period. Delegated to the shared ChartTip helper (charttip.js, loaded
    // first) so this file doesn't duplicate the positioning logic; the chart still
    // draws fine if that script is somehow absent. Appended last so the hit rect
    // sits on top; the guide/dot are inert.
    var host = container.closest(".chart-card") || container;
    if (window.ChartTip && n >= 1) {
      var guide = el("line", { x1: PAD_L, x2: PAD_L, y1: PAD_T, y2: PAD_T + plotH,
        stroke: "#cbd5e1", "stroke-width": 1, "stroke-dasharray": "3 3",
        "pointer-events": "none" });
      guide.style.display = "none";
      var hoverDot = el("circle", { r: 4, fill: (mine && mine.color) || "#356dff",
        stroke: "#ffffff", "stroke-width": 2, "pointer-events": "none" });
      hoverDot.style.display = "none";
      var hit = el("rect", { x: PAD_L, y: PAD_T, width: plotW, height: plotH,
        fill: "transparent", "pointer-events": "all" });
      svg.appendChild(guide);
      svg.appendChild(hoverDot);
      svg.appendChild(hit);

      // The brand whose point anchors the guide dot at index i: the own-brand line
      // when it has a reading there, else the first series that does.
      function anchorAt(i) {
        if (mine && (mine.values || [])[i] != null) { return mine; }
        for (var j = 0; j < series.length; j++) {
          if ((series[j].values || [])[i] != null) { return series[j]; }
        }
        return null;
      }
      function fmtVal(v) {
        return isRank ? "#" + v : (isPct ? v + "%" : "" + v);
      }

      window.ChartTip.wireLineHover(host, svg, {
        W: W, H: H, n: n,
        xs: labels.map(function (_, i) { return x(i); }),
        dates: labels,
        rows: function (i) {
          var out = [];
          series.forEach(function (s) {
            var v = (s.values || [])[i];
            if (v == null) { return; }  // null/undefined = a gap in that brand's line
            out.push([s.name + (s.mine ? " (you)" : ""), fmtVal(v), s.color]);
          });
          return out;
        },
        dotAt: function (i) {
          var a = anchorAt(i);
          var v = a ? (a.values || [])[i] : null;
          return { x: x(i), y: v != null ? y(v) : PAD_T };
        },
        guide: guide, dot: hoverDot, hit: hit
      });
    }

    container.innerHTML = "";
    container.appendChild(svg);
  }

  function wireControls() {
    var form = document.querySelector(".perf-controls-form");
    if (!form) { return; }
    var brand = form.querySelector(".ci-brand-select");
    if (brand) {
      brand.addEventListener("change", function () { form.submit(); });
    }
    var go = form.querySelector(".perf-go");
    if (go) { go.hidden = true; }  // JS handles switching; Go is the no-JS fallback
  }

  function init() {
    document.querySelectorAll("[data-ci-chart]").forEach(drawChart);
    wireControls();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
