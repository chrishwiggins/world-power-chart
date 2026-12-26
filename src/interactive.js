// Redraws the chart in the browser when the weights of the measures or
// the span of years change. Inlined into world-power-split.html by
// render_split.py, which puts in the per-measure shares,
// the labels and the events.
const D = __DATA__;
const S = D.S, left = D.X0 / S, width = (D.X1 - D.X0) / S;
const T0 = -3000, T1 = 2024;
const rows = [];
for (let y = D.Y0 + 2; y < D.Y1 - 1; y += 2) rows.push(y);
const kern = [];
{
  let s = 0;
  for (let i = -7; i <= 7; i++) { const v = Math.exp(-0.5 * (i / 2.5) ** 2); kern.push(v); s += v; }
  for (let i = 0; i < kern.length; i++) kern[i] /= s;
}
let tab = null, mix = null;
// the span of years shown: null is the whole chart on the original's
// stretched axis; [from, to] is that span on an even axis
let span = null;

function interp(x, xs, ys) {
  if (x <= xs[0]) return ys[0];
  const n = xs.length;
  if (x >= xs[n - 1]) return ys[n - 1];
  let i = 1;
  while (xs[i] < x) i++;
  return ys[i - 1] + (x - xs[i - 1]) / (xs[i] - xs[i - 1]) * (ys[i] - ys[i - 1]);
}
const AY = D.anchors.map(a => a[0]), AP = D.anchors.map(a => a[1]);
// pixel row of a year, and the year at a pixel row
function px(year) {
  return span ? D.Y0 + (year - span[0]) / (span[1] - span[0]) * (D.Y1 - D.Y0)
              : interp(year, AY, AP);
}
function yearAt(p) {
  return span ? span[0] + (p - D.Y0) / (D.Y1 - D.Y0) * (span[1] - span[0])
              : interp(p, AP, AY);
}
const yv = year => px(year) / S;                 // in view units
const shown = year => !span || (year >= span[0] && year <= span[1]);

// one row of band shares per sample year, under weights w = [gdp, land, cities, people]
function combine(w) {
  return D.years.map((year, i) => {
    const g = D.gdp[i];
    if (year >= 1850 || !D.ter[i]) return g;
    const ms = [[g, w[0], 1], [D.ter[i], w[1], 1], [D.cit[i], w[2], 1],
                [D.pop[i], w[3], 0]]
      .filter(m => m[0] && m[0].some(v => v > 0));
    let tot = ms.reduce((a, m) => a + m[1], 0);
    if (tot <= 0) {   // nothing chosen: the original's three, equally
      ms.forEach(m => { m[1] = m[2]; });
      tot = ms.reduce((a, m) => a + m[1], 0);
    }
    const avg = g.map((_, j) => ms.reduce((a, m) => a + m[1] * m[0][j], 0) / tot);
    if (year <= 1800) return avg;
    const t = (year - 1800) / 50;
    return avg.map((v, j) => (1 - t) * v + t * g[j]);
  });
}

// band shares at a year, straight from the samples
function sharesAt(year, out) {
  const Y = D.years, n = Y.length;
  let i = 0;
  if (year >= Y[n - 1]) i = n - 2;
  else if (year > Y[0]) { let lo = 0, hi = n - 1; while (hi - lo > 1) { const m = (lo + hi) >> 1; if (Y[m] <= year) lo = m; else hi = m; } i = lo; }
  const f = Math.max(0, Math.min(1, (year - Y[i]) / (Y[i + 1] - Y[i])));
  for (let j = 0; j < D.K; j++) out[j] = mix[i][j] + f * (mix[i + 1][j] - mix[i][j]);
  return out;
}

// resample to pixel rows, smooth, renormalize
function build() {
  const n = rows.length, K = D.K, raw = new Array(n);
  for (let r = 0; r < n; r++) raw[r] = sharesAt(yearAt(rows[r]), new Float64Array(K));
  tab = new Array(n);
  for (let r = 0; r < n; r++) {
    const row = new Float64Array(K);
    let sum = 0;
    for (let j = 0; j < K; j++) {
      let v = 0;
      for (let k = -7; k <= 7; k++) v += kern[k + 7] * raw[Math.max(0, Math.min(n - 1, r + k))][j];
      row[j] = v; sum += v;
    }
    for (let j = 0; j < K; j++) row[j] /= sum;
    tab[r] = row;
  }
}

// band edges, in view units, at a height given in view units
function cum(y) {
  const p = Math.max(0, Math.min(rows.length - 1, (y * S - rows[0]) / 2));
  const i = Math.min(rows.length - 2, Math.floor(p)), f = p - i;
  const e = [left];
  let acc = 0;
  for (let j = 0; j < D.K; j++) {
    acc += tab[i][j] + f * (tab[i + 1][j] - tab[i][j]);
    e.push(left + width * acc);
  }
  return e;
}
function room(lo, hi, y) { const e = cum(y); return [e[lo], e[hi + 1]]; }
function esc(s) { return s.replace(/&/g, "&amp;").replace(/</g, "&lt;"); }
function link(svg, name) {
  // a name with a Wikipedia article opens it in a new tab
  return D.wiki[name] ? `<a href="${D.wiki[name]}" target="_blank" rel="noopener">${svg}</a>` : svg;
}
function txt(x, y, size, s, fill, anchor, bold, extra, name) {
  return link(`<text x="${(x * S).toFixed(1)}" y="${(y * S).toFixed(1)}" ` +
    `font-size="${(size * S).toFixed(1)}" fill="${fill}" ` +
    `text-anchor="${anchor || "middle"}"${bold ? ' font-weight="bold"' : ""}` +
    `${extra || ""}>${esc(s)}</text>`, name === undefined ? s : name);
}
function seg(x1, y1, x2, y2, stroke, w, op) {
  return `<line x1="${x1.toFixed(1)}" y1="${y1.toFixed(1)}" x2="${x2.toFixed(1)}" ` +
    `y2="${y2.toFixed(1)}" stroke="${stroke}" stroke-width="${w}" stroke-opacity="${op}"/>`;
}

function drawBands() {
  const n = rows.length, K = D.K, W = D.X1 - D.X0;
  const E = [];
  for (let r = 0; r < n; r++) {
    const e = new Float64Array(K + 1);
    let acc = D.X0;
    e[0] = acc;
    for (let j = 0; j < K; j++) { acc += tab[r][j] * W; e[j + 1] = Math.min(acc, D.X1); }
    E.push(e);
  }
  const ys = [D.Y0, ...rows, D.Y1], EE = [E[0], ...E, E[n - 1]];
  for (let j = 0; j < K; j++) {
    const right = [], back = [];
    for (let i = 0; i < EE.length; i++) {
      right.push(EE[i][j + 1].toFixed(1) + " " + ys[i]);
      back.push(EE[i][j].toFixed(1) + " " + ys[i]);
    }
    document.getElementById("b" + j).setAttribute(
      "d", "M" + right.concat(back.reverse()).join("L") + "Z");
    if (j === K - 1) continue;
    let d = "", pen = false;
    for (let i = 0; i < EE.length; i++) {
      const x = EE[i][j + 1];
      if (x - EE[i][j] > 1.5 && EE[i][j + 2] - x > 1.5) {
        d += (pen ? "L" : "M") + x.toFixed(1) + " " + ys[i];
        pen = true;
      } else pen = false;
    }
    document.getElementById("h" + j).setAttribute("d", d);
  }
}

// Band colours change with the era (Mesopotamia turns from brown to teal),
// so each gradient stop is tied to a year and follows the zoom.
const stops = [];
document.querySelectorAll("linearGradient stop").forEach(s => {
  const p = D.Y0 + parseFloat(s.getAttribute("offset")) * (D.Y1 - D.Y0);
  stops.push([s, interp(p, AP, AY)]);
});
function drawColours() {
  for (const [s, year] of stops) {
    s.setAttribute("offset", Math.max(0, Math.min(1, (px(year) - D.Y0) / (D.Y1 - D.Y0))).toFixed(4));
  }
}

const yearName = y => y < 0 ? `${(-y).toLocaleString("en-US")} BC` : y === 0 ? "AD 1" : String(y);

// gridlines and the year labels on the left
function drawGrid() {
  let h = "", step = 100, years = [];
  if (!span) {
    for (let y = -3000; y <= 2000; y += 100) years.push(y);
    years.push(2024);
  } else {
    step = [1, 2, 5, 10, 25, 50, 100, 250, 500].find(s => (span[1] - span[0]) / s <= 40) || 500;
    for (let y = Math.ceil(span[0] / step) * step; y <= span[1]; y += step) years.push(y);
  }
  for (const year of years) {
    const y = yv(year || 1), major = year % (step * 5) === 0;
    h += seg(D.X0 - 10, y * S, D.X1, y * S, "#fff", major ? 3 : 1.3, major ? 0.85 : 0.5);
    h += txt(102, y + 4, major ? 13.5 : 10.5, yearName(year), major ? "#222" : "#666",
             "end", major, "", null);
  }
  return h;
}

// the events column on the right; texts that would touch are pushed down
function drawEvents() {
  let h = "", last = -1e9;
  for (const e of D.events) {
    if (!shown(e.yr)) continue;
    const y = yv(e.yr), ty = Math.max(y, last + 14);
    last = ty;
    h += seg(D.X1, y * S, 1323 * S, y * S, "#555", 2, 1);
    h += seg(1323 * S, y * S, 1332 * S, ty * S, "#555", 2, 1);
    h += txt(1334, ty + 5, 13.5, e.label + "  " + e.s, "#333", "start", false, "", e.s);
  }
  return h;
}

function drawLabels() {
  let h = drawGrid() + drawEvents();
  if (shown(1970)) {   // GDP changes from purchasing power to market rates
    const y = (yv(1970) * S).toFixed(1);
    h += `<line x1="${D.X0}" y1="${y}" x2="${D.X1}" y2="${y}" stroke="#1d1d1b" ` +
      'stroke-width="3" stroke-dasharray="12 8"/>';
  }
  // Larger titles are placed first; a label that would print over one
  // already placed is left out.
  const placed = [];
  const box = (x, y, size, s) => [x - 0.27 * s.length * size, y - size / 2,
                                  x + 0.27 * s.length * size, y + size / 2];
  const hits = (b, p) => b[0] < p[2] && p[0] < b[2] && b[1] < p[3] && p[1] < b[3];
  const clash = b => placed.some(p => hits(b, p));
  // the bar at Alexander's death, and its text when there is room for it
  const bar = [];
  if (shown(D.bar.yr)) {
    const y = yv(D.bar.yr), [a, b] = room(D.bar.band, D.bar.band, y);
    if (b - a > 0) bar.push([a, y - 1.5, b, y + 1.5]);
    if (b - a > 110) bar.push(box((a + b) / 2, y - 12.5, 10.5, D.bar.s));
  }
  for (const t of [...D.titles].sort((p, q) => q.size - p.size)) {
    if (!shown(t.yr)) continue;
    const y0 = yv(t.yr);
    let [a, b] = room(t.lo, t.hi, y0), dy = 0;
    if (b - a - 4 < 0.6 * t.s.length * t.size) {
      // too wide here: move to the band's widest height nearby
      let best = -1;
      for (let d = -25; d <= 25; d++) {
        const [p, q] = room(t.lo, t.hi, y0 + d), wd = q - p;
        if (wd > best + 1e-9 || (Math.abs(wd - best) <= 1e-9 && Math.abs(d) < Math.abs(dy))) {
          best = wd; dy = d;
        }
      }
      [a, b] = room(t.lo, t.hi, y0 + dy);
    }
    const fit = Math.min(t.size, (b - a - 4) / (0.6 * t.s.length));
    if (fit < 8.5) continue;
    const mid = (a + b) / 2, fill = t.dark ? "#1d1d1b" : "#fff";
    const boxes = [box(mid, y0 + dy, fit, t.s)];
    let sub = "", suby = 0;
    if (t.sub && shown(t.sub.year)) {
      const row = mix[D.years.indexOf(t.sub.year)];
      let v = 0;
      for (let j = t.lo; j <= t.hi; j++) v += row[j];
      sub = (100 * v).toFixed(0) + "% share" + t.sub.rest;
      suby = y0 + dy + t.sub.dy;
      const under = box(mid, suby, t.sub.size, sub);
      if (bar.some(p => hits(under, p))) sub = "";   // the name stays, the share goes
      else boxes.push(under);
    }
    if (boxes.some(clash) || bar.some(p => hits(boxes[0], p))) continue;
    placed.push(...boxes);
    h += txt(mid, y0 + dy + fit * 0.35, fit, t.s, fill, "middle", true);
    if (sub) h += txt(mid, suby + t.sub.size * 0.35, t.sub.size, sub, fill, "middle", false);
  }
  for (const p of D.pills) {
    if (!shown(p.yr)) continue;
    const y = yv(p.yr), [a, b] = room(p.lo, p.lo, y);
    if (b - a < 0.004 * width) continue;
    const x = Math.max(left + p.w / 2, Math.min(left + width - p.w / 2, (a + b) / 2));
    h += `<rect x="${((x - p.w / 2) * S).toFixed(1)}" y="${((y - 9) * S).toFixed(1)}" ` +
      `width="${(p.w * S).toFixed(1)}" height="${(18 * S).toFixed(1)}" rx="10" ` +
      `fill="#fff" fill-opacity="0.92" stroke="${p.border}" stroke-width="3"/>`;
    h += txt(x, y + 4, 12, p.s, "#222", "middle", true);
  }
  if (shown(D.bar.yr)) {
    const yb = yv(D.bar.yr), [a, b] = room(D.bar.band, D.bar.band, yb);
    h += seg(a * S, yb * S, b * S, yb * S, "#fff", 7, 1) + seg(a * S, yb * S, b * S, yb * S, "#1d1d1b", 3, 1);
    if (b - a > 110) h += txt((a + b) / 2, yb - 9, 10.5, D.bar.s, "#fff", "middle", true);
  }
  for (const f of D.founders) {
    if (!shown(f.yr)) continue;
    const y = yv(f.yr), [a, b] = room(f.band, f.band, y), x = a + f.across * (b - a);
    h += `<circle cx="${(x * S).toFixed(1)}" cy="${(y * S).toFixed(1)}" r="${(4.5 * S).toFixed(1)}" ` +
      'fill="#fff" stroke="#1d1d1b" stroke-width="3"/>';
    h += txt(x + (f.anchor === "start" ? 8 : -8), y + 4, 11.5, f.s, "#fff", f.anchor, true,
      ' font-style="italic" stroke="#1d1d1b" stroke-width="5" paint-order="stroke" stroke-linejoin="round"');
  }
  document.getElementById("dyn").innerHTML = h;
}

// ---- minimap: all 5,000 years on an even scale, with the shown span ----
const mini = document.getElementById("mini");
const MW = 64, MPAD = 8;
let MH = 100;
const my = year => MPAD + (year - T0) / (T1 - T0) * (MH - 2 * MPAD);
const myear = y => T0 + (y - MPAD) / (MH - 2 * MPAD) * (T1 - T0);
function drawMini() {
  MH = Math.max(200, mini.clientHeight);
  const n = 160, K = D.K, x0 = 22, w = MW - x0 - 3, out = new Float64Array(K);
  const edges = [];
  for (let i = 0; i <= n; i++) {
    sharesAt(T0 + i / n * (T1 - T0), out);
    const e = [x0];
    let acc = 0;
    for (let j = 0; j < K; j++) { acc += out[j]; e.push(x0 + w * Math.min(1, acc)); }
    edges.push(e);
  }
  const yy = i => (MPAD + i / n * (MH - 2 * MPAD)).toFixed(1);
  let h = "";
  for (let j = 0; j < K; j++) {
    let d = "";
    for (let i = 0; i <= n; i++) d += (i ? "L" : "M") + edges[i][j + 1].toFixed(1) + " " + yy(i);
    for (let i = n; i >= 0; i--) d += "L" + edges[i][j].toFixed(1) + " " + yy(i);
    h += `<path d="${d}Z" fill="${D.colors[j]}"/>`;
  }
  for (let y = -3000; y <= 2000; y += 500) {
    h += `<text x="${x0 - 3}" y="${(my(y || 1) + 3).toFixed(1)}" font-size="8.5" fill="#444" ` +
      `text-anchor="end">${y < 0 ? -y : y === 0 ? 1 : y}</text>`;
  }
  const a = my(span ? span[0] : T0), b = my(span ? span[1] : T1);
  h += `<rect x="${x0 - 1}" y="${MPAD}" width="${w + 2}" height="${Math.max(0, a - MPAD).toFixed(1)}" fill="#f8f8f4" fill-opacity="0.72"/>`;
  h += `<rect x="${x0 - 1}" y="${b.toFixed(1)}" width="${w + 2}" height="${Math.max(0, MH - MPAD - b).toFixed(1)}" fill="#f8f8f4" fill-opacity="0.72"/>`;
  h += `<rect x="${x0 - 1.5}" y="${a.toFixed(1)}" width="${w + 3}" height="${(b - a).toFixed(1)}" fill="none" stroke="#111" stroke-width="2"/>`;
  h += `<rect x="${x0 + w / 2 - 7}" y="${(a - 2.5).toFixed(1)}" width="14" height="5" rx="2" fill="#111"/>`;
  h += `<rect x="${x0 + w / 2 - 7}" y="${(b - 2.5).toFixed(1)}" width="14" height="5" rx="2" fill="#111"/>`;
  mini.setAttribute("viewBox", `0 0 ${MW} ${MH}`);
  mini.innerHTML = h;
}

// ---- state, redraw and controls ----
const sliders = ["wg", "wt", "wc", "wp"].map(id => document.getElementById(id));
let pending = false;
function redraw() {
  pending = false;
  const w = sliders.map(s => +s.value), tot = w.reduce((a, v) => a + v, 0);
  sliders.forEach((s, i) => {
    document.getElementById(s.id + "v").textContent =
      (tot > 0 ? Math.round(100 * w[i] / tot) : (i < 3 ? 33 : 0)) + "%";
  });
  // the subtitle and footnote state the weights in use
  const eff = tot > 0 ? w : [1, 1, 1, 0], sum = eff.reduce((a, v) => a + v, 0);
  const on = (names) => names.filter((_, i) => eff[i] > 0);
  const list = a => a.length > 1 ? a.slice(0, -1).join(", ") + " and " + a[a.length - 1] : a[0];
  document.getElementById("sub").textContent =
    "Width = each power's share of the world's " +
    list(on(["economy", "state-held land", "cities", "people"])) + "*";
  const pct = ["GDP", "land under any state", "city population", "population"]
    .map((n, i) => eff[i] > 0 ? `${n} (${Math.round(100 * eff[i] / sum)}%)` : null)
    .filter(Boolean);
  document.getElementById("foot").textContent =
    "*Before 1800: " + (pct.length > 1 ? "weighted average of shares of world " : "share of world ") +
    list(pct) + ". 1800 to 1850: a blend. Since 1850: share of world GDP (at market exchange rates since 1970).";
  document.getElementById("scale").textContent = span
    ? `Showing ${yearName(Math.round(span[0]))} to ${yearName(Math.round(span[1]))} on an even time scale` +
      (span[0] < 1800 && span[1] - span[0] < 300 ? ". Before 1800 the data has one point every 25 years" : "")
    : "A line every 100 years: the time scale stretches toward the present";
  document.getElementById("phonesub").textContent =
    document.getElementById("sub").textContent.replace("*", ". ") +
    document.getElementById("scale").textContent + ".";
  document.querySelectorAll("#eras button").forEach(b => {
    const s = b.dataset.t ? b.dataset.t.split(",").map(Number) : null;
    b.classList.toggle("on", s ? !!span && s[0] === span[0] && s[1] === span[1] : !span);
  });
  const hash = "#w=" + w.join(",") + (span ? "&t=" + span.map(Math.round).join(",") : "");
  if (location.hash !== hash) history.replaceState(null, "", hash);
  mix = combine(w);
  build();
  drawColours();
  drawBands();
  drawLabels();
  drawMini();
}
function ask() { if (!pending) { pending = true; requestAnimationFrame(redraw); } }
function setSpan(a, b) {
  if (a === null) { span = null; ask(); return; }
  const least = (a + b) / 2 >= 1800 ? 50 : 100;      // the data has nothing finer
  if (b - a < least) { const m = (a + b) / 2; a = m - least / 2; b = m + least / 2; }
  if (a < T0) { b += T0 - a; a = T0; }
  if (b > T1) { a -= b - T1; b = T1; }
  span = [Math.max(T0, a), Math.min(T1, b)];
  ask();
}
sliders.forEach(s => s.addEventListener("input", ask));
document.getElementById("wreset").addEventListener("click", () => {
  sliders.forEach((s, i) => { s.value = i < 3 ? 50 : 0; });
  redraw();
});
document.querySelectorAll("#eras button").forEach(b => b.addEventListener("click", () => {
  if (b.dataset.t) { const s = b.dataset.t.split(",").map(Number); setSpan(s[0], s[1]); } else setSpan(null);
  window.scrollTo({ top: 0 });
}));

// minimap: drag the window to pan, its ends to resize, click elsewhere to jump
{
  let grab = null;
  const at = e => myear((e.clientY - mini.getBoundingClientRect().top) * MH / mini.getBoundingClientRect().height);
  mini.addEventListener("pointerdown", e => {
    const yr = at(e), cur = span || [T0, T1], edge = 7 * (T1 - T0) / (MH - 2 * MPAD);
    if (Math.abs(yr - cur[0]) < edge) grab = { kind: "top" };
    else if (Math.abs(yr - cur[1]) < edge) grab = { kind: "bottom" };
    else if (span && yr > cur[0] && yr < cur[1]) grab = { kind: "move", off: yr - cur[0], len: cur[1] - cur[0] };
    else { const len = span ? cur[1] - cur[0] : 500; setSpan(yr - len / 2, yr + len / 2); grab = { kind: "move", off: len / 2, len }; }
    mini.setPointerCapture(e.pointerId);
    e.preventDefault();
  });
  mini.addEventListener("pointermove", e => {
    if (!grab) return;
    const yr = Math.max(T0, Math.min(T1, at(e))), cur = span || [T0, T1];
    if (grab.kind === "top") setSpan(Math.min(yr, cur[1] - 50), cur[1]);
    else if (grab.kind === "bottom") setSpan(cur[0], Math.max(yr, cur[0] + 50));
    else setSpan(yr - grab.off, yr - grab.off + grab.len);
  });
  const drop = () => { grab = null; };
  mini.addEventListener("pointerup", drop);
  mini.addEventListener("pointercancel", drop);
  window.addEventListener("resize", ask);
}

// chart: drag down across a stretch of years to zoom to it; double-click for all
{
  const svg = document.querySelector("svg[viewBox='0 0 2730 4096']");
  const sel = document.getElementById("sel");
  const toPx = e => { const r = svg.getBoundingClientRect(); return (e.clientY - r.top) * 4096 / r.height; };
  const inPlot = e => { const r = svg.getBoundingClientRect(), x = (e.clientX - r.left) * 2730 / r.width; return x >= D.X0 && x <= D.X1; };
  let from = null;
  svg.addEventListener("pointerdown", e => {
    if (e.button !== 0 || !inPlot(e)) return;
    from = Math.max(D.Y0, Math.min(D.Y1, toPx(e)));
  });
  svg.addEventListener("pointermove", e => {
    if (from === null) return;
    const to = Math.max(D.Y0, Math.min(D.Y1, toPx(e)));
    if (Math.abs(to - from) < 25) { sel.setAttribute("height", 0); return; }
    sel.setAttribute("y", Math.min(from, to));
    sel.setAttribute("height", Math.abs(to - from));
  });
  const end = e => {
    if (from === null) return;
    const to = Math.max(D.Y0, Math.min(D.Y1, toPx(e))), a = from;
    from = null;
    sel.setAttribute("height", 0);
    if (Math.abs(to - a) < 25) return;                 // a click, not a drag
    const y0 = yearAt(Math.min(a, to)), y1 = yearAt(Math.max(a, to));
    setSpan(y0, y1);
    // a drag must not also follow the link under the pointer
    const stop = ev => { ev.preventDefault(); ev.stopPropagation(); };
    svg.addEventListener("click", stop, { capture: true, once: true });
    setTimeout(() => svg.removeEventListener("click", stop, { capture: true }), 50);
  };
  svg.addEventListener("pointerup", end);
  svg.addEventListener("pointerleave", () => { from = null; sel.setAttribute("height", 0); });
  svg.addEventListener("dragstart", e => e.preventDefault());   // names are links
  svg.addEventListener("dblclick", () => setSpan(null));
}

// weights and span can be preset in the address, e.g.
// ...html#w=50,50,50,0&t=-600,-200
{
  const m = /w=(\d+),(\d+),(\d+)(?:,(\d+))?/.exec(location.hash);
  if (m) sliders.forEach((s, i) => { s.value = m[i + 1] || 0; });
  const t = /t=(-?\d+),(-?\d+)/.exec(location.hash);
  if (t) span = [Math.max(T0, +t[1]), Math.min(T1, +t[2])];
}
redraw();

// ---- WebMCP: tools an AI agent in the browser can call ----
// Chrome's origin trial has document.modelContext; the December 2026 draft
// of the specification has window.toolManager, with the description and
// schemas in a sub-object. Without either, nothing here runs.
{
  const round = v => Math.round(10 * v) / 10;
  const view = () => {
    redraw();            // now, not at the next frame: a hidden tab has none
    const w = sliders.map(s => +s.value), eff = w.some(v => v > 0) ? w : [1, 1, 1, 0];
    const sum = eff.reduce((a, v) => a + v, 0);
    const pct = eff.map(v => round(100 * v / sum));
    return {
      from_year: span ? Math.round(span[0]) : T0, to_year: span ? Math.round(span[1]) : T1,
      weights_percent: { economy: pct[0], land: pct[1], cities: pct[2], people: pct[3] },
      url: location.href,
    };
  };
  const yearArg = (v, name) => {
    if (!Number.isFinite(v) || v < T0 || v > T1) {
      throw new RangeError(`${name} must be a number from ${T0} to ${T1}; BC years are negative`);
    }
    return v === 0 ? 1 : v;
  };
  const number = description => ({ type: "number", description });
  const percents = { type: "object", additionalProperties: { type: "number" } };
  const viewSchema = {
    type: "object",
    properties: { from_year: { type: "number" }, to_year: { type: "number" },
                  weights_percent: percents, url: { type: "string" } },
    required: ["from_year", "to_year", "weights_percent", "url"],
  };
  const tools = [{
    name: "get_power_shares",
    title: "Shares of world power in a year",
    description: "Returns each region's or power's estimated share of world power, in percent, " +
      "in a given year from 3000 BC to 2024, largest first, under the weights now set on the page. " +
      "Values between sampled years are interpolated. From 1850 on the share is GDP alone. " +
      "The figures are an independent rebuild from public datasets, and early ones are rough.",
    readOnly: true,
    input: { type: "object", required: ["year"],
             properties: { year: number("Year, -3000 to 2024; BC years are negative, so 323 BC is -323") } },
    output: { type: "object", required: ["year", "shares_percent"],
              properties: { year: { type: "number" }, shares_percent: percents } },
    run({ year }) {
      const y = yearArg(year, "year");
      redraw();
      const out = Array.from(sharesAt(y, new Float64Array(D.K)));
      return { year: y, shares_percent: Object.fromEntries(
        out.map((v, j) => [D.bands[j], round(100 * v)]).sort((a, b) => b[1] - a[1])) };
    },
  }, {
    name: "set_weights",
    title: "Set the weights of the measures",
    description: "Redraws the chart with new relative weights for the four measures that make up " +
      "a share of world power before 1850. A measure left out keeps its weight. Only ratios " +
      "matter; fractions are rounded to about 1%. All zeros means economy, land and cities equally, as in the original chart. " +
      "From 1850 on the chart is GDP alone and does not change.",
    readOnly: false,
    input: { type: "object", properties: Object.fromEntries(
      [["economy", "GDP"], ["land", "land under any state"], ["cities", "city population"], ["people", "total population"]]
        .map(([k, what]) => [k, { type: "number", minimum: 0, maximum: 100, description: `Weight of ${what}, 0 to 100` }])) },
    output: viewSchema,
    run(input) {
      const given = ["economy", "land", "cities", "people"].map(k => input[k]);
      for (const v of given) {
        if (v !== undefined && !(Number.isFinite(v) && v >= 0 && v <= 100)) {
          throw new RangeError("weights must be numbers from 0 to 100");
        }
      }
      // the sliders take whole numbers, so fractions are scaled up first
      const w = given.map((v, i) => v === undefined ? +sliders[i].value : v);
      const k = w.every(Number.isInteger) ? 1 : 100 / Math.max(...w);
      w.forEach((v, i) => { sliders[i].value = Math.round(v * k); });
      return view();
    },
  }, {
    name: "set_year_range",
    title: "Zoom to a span of years",
    description: "Zooms the chart to a span of years, or shows all of 3000 BC to 2024 when both " +
      "years are left out. A span shorter than the data supports (100 years, or 50 from 1800 on) " +
      "is widened; the result gives the span shown.",
    readOnly: false,
    input: { type: "object", properties: {
      from_year: number("First year, -3000 to 2024; BC years are negative"),
      to_year: number("Last year, later than from_year") } },
    output: viewSchema,
    run({ from_year, to_year }) {
      if (from_year === undefined && to_year === undefined) setSpan(null);
      else {
        const a = yearArg(from_year, "from_year"), b = yearArg(to_year, "to_year");
        if (a >= b) throw new RangeError("from_year must be earlier than to_year");
        setSpan(a, b);
      }
      return view();
    },
  }];
  const register = t => {
    const execute = async input => t.run(input || {});
    const words = { title: t.title, description: t.description,
                    inputSchema: t.input, outputSchema: t.output };
    if (window.toolManager) {
      return window.toolManager.registerTool({ name: t.name, execute, naturalLanguageProperties: {
        ...words, annotations: { effectHint: t.readOnly ? "none" : "modifies",
                                 outputTrustHint: "trusted", audienceHint: "user" } } });
    }
    return document.modelContext.registerTool({ name: t.name, execute, ...words,
      annotations: { readOnlyHint: t.readOnly } });
  };
  if (window.toolManager || document.modelContext) {
    for (const t of tools) {
      (async () => register(t))().catch(e => console.warn("WebMCP:", t.name, e));
    }
  }
}
