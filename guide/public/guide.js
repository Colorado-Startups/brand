// The brand guide, rendered from dist/brand.json (tools/build_guide_data.py builds it from data/). No libraries.
"use strict";
const $ = (s) => document.querySelector(s);
const NS = "http://www.w3.org/2000/svg";

function make(doc, tag, props, kids) {
  const n = doc(tag);
  for (const [k, v] of Object.entries(props || {})) {
    if (k === "on") for (const [ev, fn] of Object.entries(v)) n.addEventListener(ev, fn);
    else if (k === "text") n.textContent = v;
    else if (v !== false && v != null) n.setAttribute(k, v === true ? "" : v);
  }
  n.append(...kids.flat().filter((x) => x != null && x !== false));
  return n;
}
const el = (tag, props, ...kids) => make((t) => document.createElement(t), tag, props, kids);
const sv = (tag, props, ...kids) => make((t) => document.createElementNS(NS, t), tag, props, kids);

function toast(msg) {
  const t = el("div", { class: "toast", role: "status", text: msg });
  document.body.append(t);
  setTimeout(() => t.remove(), 1600);
}
function copy(text, label) {
  const done = () => toast(`Copied ${label || text}`);
  if (navigator.clipboard) navigator.clipboard.writeText(text).then(done, () => toast("Copy blocked; select the text instead"));
  else toast("Copy blocked; select the text instead");
}
// One pressed button per group; every control here is a button, so keyboard and screen readers work without extra code.
function press(group, btn, attr = "aria-pressed") {
  group.querySelectorAll(`[${attr}]`).forEach((b) => b.setAttribute(attr, "false"));
  btn.setAttribute(attr, "true");
}
// An SVG shape that acts as a button: focusable, Enter or Space activates it.
function hit(node, label, fn) {
  node.setAttribute("tabindex", "0");
  node.setAttribute("role", "button");
  node.setAttribute("aria-label", label);
  node.classList.add("hit");
  node.addEventListener("click", fn);
  node.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); fn(); } });
  return node;
}
function chips(box, items, label, onPick, attr = "aria-pressed", pick = true) {
  box.replaceChildren(...items.map((it, i) => el("button", { class: "chip", type: "button", [attr]: "false",
    role: attr === "aria-selected" ? "tab" : null, text: label(it), on: { click: (e) => { press(box, e.currentTarget, attr); onPick(it, i); } } })));
  if (pick) box.firstChild.click();
}
// Tabs written in the page: each tab's aria-controls names its panel, one panel shows, arrow keys move along the row.
function tabs(list) {
  const btns = [...list.querySelectorAll('[role="tab"]')];
  const show = (b) => btns.forEach((x) => { const on = x === b; x.setAttribute("aria-selected", String(on)); x.tabIndex = on ? 0 : -1;
    document.getElementById(x.getAttribute("aria-controls")).hidden = !on; });
  btns.forEach((b, i) => {
    b.addEventListener("click", () => show(b));
    b.addEventListener("keydown", (e) => { const step = { ArrowRight: 1, ArrowLeft: -1 }[e.key];
      if (step) { const n = btns[(i + step + btns.length) % btns.length]; e.preventDefault(); show(n); n.focus(); } });
  });
  show(btns.find((b) => b.getAttribute("aria-selected") === "true") || btns[0]);
}

// A file path from dist/brand.json as the built site serves it: paths are relative to dist/, which pages.yml serves at dist/.
const href = (f) => (/^(https?:|\/|dist\/)/.test(f) ? f : `dist/${f}`);
const filesOf = (x) => [].concat(x.files || x.file || []).map((f) => (typeof f === "string" ? f : f && f.file)).filter(Boolean);
// The rows of a key a later package adds (logo, templates), read defensively: a list, a map keyed by id,
// or either one under a wrapper key such as "tiers" or "items". Anything else reads as no rows.
function rowsOf(v, wrappers = []) {
  if (!v || typeof v !== "object") return [];
  const w = !Array.isArray(v) && wrappers.find((k) => v[k] && typeof v[k] === "object");
  if (w) v = v[w];
  return Array.isArray(v) ? v.filter((r) => r && typeof r === "object")
    : Object.entries(v).filter(([, r]) => r && typeof r === "object" && !Array.isArray(r)).map(([id, r]) => ({ id, ...r }));
}
const sizeOf = (r) => { const s = r.size; return s && typeof s === "object" ? [s.width, s.height].filter(Boolean).join(" × ") : s || (r.width && r.height ? `${r.width} × ${r.height}` : ""); };

// WCAG 2.2 relative luminance and contrast ratio.
function lum(hex) {
  const c = [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16) / 255).map((v) => (v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4));
  return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2];
}
function ratio(a, b) { const [x, y] = [lum(a), lum(b)].sort((m, n) => n - m); return (x + 0.05) / (y + 0.05); }
const end = (s) => (/[.!?]$/.test(s) ? s : s + ".");
const cap1 = (s) => s.charAt(0).toUpperCase() + s.slice(1);
const grade = (r) => (r >= 4.5 ? "AA" : r >= 3 ? "AA large" : "Below AA");

function why(d) {
  const svg = $("#pyramid"), out = $("#why-detail");
  const colors = ["#001970", "#35647E", "#245D38", "#7A853B", "#6D3A5D", "#C3002F"];
  const n = d.pyramid.length, h = 56, gap = 4, base = 580, peak = 120;
  const width = (i) => base - (i * (base - peak)) / n;
  d.pyramid.forEach((layer, i) => {
    const yb = 370 - i * (h + gap), yt = yb - h, wb = width(i), wt = width(i + 1);
    const g = sv("g", {}, sv("polygon", { points: `${300 - wb / 2},${yb} ${300 + wb / 2},${yb} ${300 + wt / 2},${yt} ${300 - wt / 2},${yt}`, fill: colors[i % colors.length], stroke: "rgba(255,255,255,.35)", "stroke-width": 1 }),
      sv("text", { x: 300, y: yt + h / 2 + 7, "text-anchor": "middle", fill: "#fff", "font-size": 19, "font-weight": 700, text: layer.label }));
    svg.append(hit(g, layer.label, () => {
      svg.querySelectorAll("polygon").forEach((p) => { p.setAttribute("stroke", "rgba(255,255,255,.35)"); p.setAttribute("stroke-width", "1"); });
      g.firstChild.setAttribute("stroke", "#FFD100"); g.firstChild.setAttribute("stroke-width", "5");
      out.replaceChildren(el("h3", { text: layer.label }), el("p", { text: layer.statement }),
        layer.items ? el("ul", { class: "list" }, layer.items.map((v) => el("li", {}, el("b", { text: v.name + ". " }), v.means))) :
          layer.proof.length ? el("p", { class: "cap", text: "Proof: " + layer.proof[0] }) : null);
    }));
  });
  svg.querySelector("g").dispatchEvent(new Event("click"));
}

function who(d) {
  const svg = $("#rings"), out = $("#who-detail"), rings = d.audiences.rings;
  const radius = [62, 112, 162], fill = ["#001970", "#35647E", "#7A853B"];
  [...rings].reverse().forEach((r) => {
    const i = r.ring - 1;
    const g = sv("g", {}, sv("circle", { cx: 170, cy: 170, r: radius[i], fill: fill[i] }),
      sv("text", { x: 170, y: i === 0 ? 176 : 170 - radius[i] + 30, "text-anchor": "middle", fill: "#fff", "font-size": i === 0 ? 18 : 14, "font-weight": 700, text: i === 0 ? r.label : r.segments.join(" · ") }));
    svg.append(hit(g, r.label, () => out.replaceChildren(el("h3", { text: `Ring ${r.ring}: ${r.label}` }), el("p", { text: r.segments.join(", ") }))));
  });
  chips($("#personas"), d.audiences.personas, (p) => p.label, (p) => out.replaceChildren(el("h3", { text: p.label }),
    el("p", { text: p.need }), el("p", { class: "cap", text: `Door: ${p.door}. Best channel: ${p.channel}.` }), el("p", { class: "cap", text: p.proof })),
    "aria-pressed", false);
}

function where(d) {
  const p = d.positioning, svg = $("#map"), out = $("#where-detail");
  $("#positioning").textContent = p.statement;
  const X = (v) => 60 + v * 5.2, Y = (v) => 390 - v * 3.6, short = (s) => s.split(":")[0];
  svg.append(sv("line", { x1: X(50), y1: Y(0), x2: X(50), y2: Y(100), stroke: "currentColor", "stroke-opacity": 0.3 }),
    sv("line", { x1: X(0), y1: Y(50), x2: X(100), y2: Y(50), stroke: "currentColor", "stroke-opacity": 0.3 }),
    sv("text", { x: X(0), y: 425, fill: "currentColor", "font-size": 13, text: "← " + short(p.axes.x.low) }),
    sv("text", { x: X(100), y: 425, fill: "currentColor", "font-size": 13, "text-anchor": "end", text: short(p.axes.x.high) + " →" }),
    sv("text", { x: 14, y: Y(100) + 4, fill: "currentColor", "font-size": 13, text: "↑ " + short(p.axes.y.high) }),
    sv("text", { x: 14, y: Y(0), fill: "currentColor", "font-size": 13, text: "↓ " + short(p.axes.y.low) }));
  const show = (o) => out.replaceChildren(el("h3", { text: o.name }), el("p", { class: "cap", text: o.kind }), el("p", { text: o.why }),
    o.url ? el("a", { href: o.url, text: "Source" }) : null);
  p.organizations.forEach((o) => {
    const dot = sv("circle", { cx: X(o.x), cy: Y(o.y), r: o.self ? 11 : 7, fill: o.self ? "#C3002F" : "#35647E", stroke: "#fff", "stroke-width": 2 });
    svg.append(hit(dot, o.name, () => show(o)));
    if (o.self) svg.append(sv("text", { x: X(o.x) - 14, y: Y(o.y) - 16, "text-anchor": "end", fill: "currentColor", "font-size": 14, "font-weight": 700, text: o.name }));
  });
  out.textContent = "Pick a dot.";
}

// The logo's tiers (decisions 48, 50, 88, 100). A `logo` key in dist/brand.json wins when present.
// Until then the tiers come from dist/logo/, listed only when `downloads` confirms the file exists.
const TIERS = ["wordmark", "icon", "emblem", "banner"];
const SHIPPED = {
  wordmark: { files: ["logo/wordmark-blue.png"], use: "Primary lockup for decks, banners, sponsors, State and press pieces on light grounds" },
  icon: { files: ["logo/icon-512.png"], use: "Flat navy winged mark for banners, slides, favicons, app icons and tiny avatars" },
  emblem: { files: ["logo/emblem-512.png"], use: "Transparent winged crest (white RGB behind zero alpha) for website cards and light overlays; use opaque white-ground templates/square-512.png for LinkedIn, GitHub and Slack avatars" },
  banner: { files: ["logo/banner-480x600.png"], use: "Legacy ceremonial vertical banner (kept for compatibility; use Solarpunk Frontier templates for covers and banners)" },
};
function logoTiers(d) {
  const keyed = rowsOf(d.logo, ["tiers"]).map((t) => ({ id: String(t.id || t.tier || "").toLowerCase(), use: t.use, size: sizeOf(t), files: filesOf(t) }));
  const have = new Set((d.downloads || []).map((f) => f.file));
  const shipped = TIERS.map((id) => ({ id, use: SHIPPED[id].use, size: "", files: SHIPPED[id].files.filter((f) => have.has(f)) }));
  return (keyed.length ? keyed : shipped).map((t) => ({ ...t, name: cap1(t.id) })).filter((t) => TIERS.includes(t.id) && t.files.length)
    .sort((a, b) => TIERS.indexOf(a.id) - TIERS.indexOf(b.id));
}

function name(d) {
  const spec = $("#specimen"), detail = $("#tier-detail"), typeset = [...spec.childNodes], tiers = logoTiers(d);
  const grounds = [{ label: "White", bg: "#FFFFFF", ink: "#001970" }, { label: "Mist", bg: "#EBF5FE", ink: "#001970" }, { label: "On art", bg: "url(dist/places/boulder.jpg)", ink: "#001970" }];
  let ground = grounds[0], tier = null;
  const draw = () => {
    spec.style.background = ground.bg; spec.style.backgroundSize = "cover"; spec.style.color = ground.ink;
    spec.classList.toggle("on-art", ground.label === "On art"); // type and tiered marks on art sit on a light plate or mist wash
    spec.classList.toggle("tiered", !!tier);
    if (!tier) return spec.replaceChildren(...typeset);
    const art = tier.files.filter((f) => !/\.ico$/i.test(f));
    const file = art.find((f) => /blue|colou?r/i.test(f)) || art[0] || tier.files[0], src = href(file.includes("/") ? file : `logo/${file}`);
    spec.replaceChildren(...(tier.id === "icon" ? [64, 32, 16] : [0]).map((px) => {
      const img = el("img", { src, class: `tier-${tier.id}`, width: px || null, height: px || null,
        alt: px ? `The Colorado Startups icon at ${px} px` : `The Colorado Startups ${tier.id}` });
      // A file the site does not serve yet: fall back to the type.
      img.addEventListener("error", () => { spec.replaceChildren(...typeset); spec.classList.remove("tiered");
        detail.textContent = `${file} is not on this site yet.`; });
      return img;
    }));
  };
  if (tiers.length) {
    $("#name-cap").textContent = "Light-ground marks: navy icon, Aileron wordmark and winged crest. No tagline.";
    $("#name-tiers").hidden = false;
    chips($("#name-tiers"), tiers, (t) => t.name, (t) => { tier = t; detail.textContent = [t.use, t.size].filter(Boolean).map((s) => end(cap1(String(s)))).join(" "); draw(); },
      "aria-pressed", true);
  } else detail.textContent = "Emblem and icon: in the works.";
  chips($("#name-grounds"), grounds, (g) => g.label, (g) => { ground = g; draw(); });
  $("#name-rules").replaceChildren(...d.words.style.filter((r) => /Colorado Startups|Startupers|"Colorado"/.test(r)).map((r) => el("li", { text: r })));
}

function color(d) {
  const pal = d.color.primary, white = { name: "White", hex: "#FFFFFF" }, mist = { name: "Bluebird mist", hex: "#EBF5FE" }, box = $("#swatches"), spec = $("#swatch-detail");
  // The swatch shows name and hex; a pick copies the hex and shows the print values below.
  box.replaceChildren(...pal.map((c) => el("button", { class: "swatch", type: "button", "aria-pressed": "false",
    "aria-label": `Copy ${c.name} ${c.hex}, PMS ${c.pms}, RGB ${c.rgb.join(" ")}, CMYK ${c.cmyk.join(" ")}`,
    on: { click: (e) => { press(box, e.currentTarget); copy(c.hex, `${c.name} ${c.hex}`);
      spec.textContent = `${c.name} ${c.hex} · PMS ${c.pms} · RGB ${c.rgb.join(" ")} · CMYK ${c.cmyk.join(" ")}`; } } },
    el("i", { style: `background:${c.hex}` }), el("span", {}, el("b", { text: c.name }), el("br"), c.hex))));
  const grounds = [white, mist, pal.find((c) => c.name === "Yellow")];
  const inks = [...pal], prev = $("#contrast-preview");
  const table = $("#contrast");
  table.replaceChildren(el("tr", {}, el("th", { text: "" }), grounds.map((g) => el("th", { scope: "col", text: g.name }))),
    ...inks.map((ink) => el("tr", {}, el("th", { scope: "row", text: ink.name }), grounds.map((g) => {
      if (g.hex === ink.hex) return el("td", { text: "" });
      const r = ratio(ink.hex, g.hex);
      // The grade is drawn, not written: dashed passes for large text only, struck through fails. The preview and label name it.
      return el("td", {}, el("button", { type: "button", class: r >= 4.5 ? "aa" : r >= 3 ? "large" : "fail", style: `background:${g.hex};color:${ink.hex}`,
        "aria-label": `${ink.name} on ${g.name}, ${r.toFixed(1)} to 1, ${grade(r)}`,
        on: { click: () => { prev.style.background = g.hex; prev.style.color = ink.hex;
          prev.textContent = `${ink.name} on ${g.name}: ${r.toFixed(1)}:1, ${grade(r)}. Founders building in Colorado.`; } } },
        `${r.toFixed(1)}:1`));
    }))));
  table.querySelector("td button").click();
  $("#vision").addEventListener("change", (e) => {
    const f = e.target.value ? `url(#cv-${e.target.value})` : "";
    ["#swatches", "#contrast", "#contrast-preview", "#open-state-panel"].forEach((s) => { $(s).style.filter = f; });
  });
  $("#color-never").replaceChildren(...d.color.never.map((t) => el("li", { text: `Never ${t}.` })));
}

function openState(d) {
  const os = d.open_state;
  if (!os) return;
  $("#open-state-anchor").textContent = os.anchor;
  const sides = [
    {
      id: "light",
      ...os.light_side,
      swatches: [
        { name: "Light", hex: "#FFFFFF" },
        { name: "Aspen Gold mist", hex: "#FAF3DD" },
        { name: "Aspen Gold glow", hex: "#FFD100" },
        { name: "State Blue", hex: "#001970" },
        { name: "Bluebird ink", hex: "#0568A4" },
      ],
    },
    {
      id: "dark",
      ...os.dark_side,
      swatches: [
        { name: "Red Rocks ink", hex: "#C3002F" },
        { name: "Red Rocks mark", hex: "#DE565D" },
        { name: "Red Rocks mist", hex: "#FEEFEF" },
        { name: "State Blue body ink", hex: "#001970" },
      ],
    },
  ];
  const panel = $("#open-state-panel");
  chips($("#open-state-tabs"), sides, (s) => s.name, (s) => {
    panel.dataset.side = s.id;
    const body = [
      el("span", { class: "open-state-chip", text: s.compact_chip }),
      el("h3", { text: s.short_label }),
      el("p", { class: "open-state-full", text: s.full_label }),
    ];
    if (s.nudge) {
      body.push(el("blockquote", { class: "open-state-nudge", text: s.nudge }));
    }
    body.push(
      el(
        "div",
        { class: "open-state-swatches" },
        ...s.swatches.map((sw) =>
          el(
            "button",
            {
              class: "open-state-swatch",
              type: "button",
              "aria-label": `Copy ${sw.name} ${sw.hex}`,
              on: { click: () => copy(sw.hex, `${sw.name} ${sw.hex}`) },
            },
            el("i", { style: `background:${sw.hex}` }),
            el("span", {}, el("b", { text: sw.name }), el("br"), sw.hex),
          ),
        ),
      ),
    );
    const children = [el("div", { class: "open-state-card" }, ...body)];
    if (s.mascot) {
      children.unshift(
        el(
          "figure",
          { class: "open-state-mascot" },
          el("img", {
            src: `dist/${s.mascot.image}`,
            alt: s.mascot.alt,
            width: "120",
            height: "120",
            loading: "lazy",
          }),
          el("figcaption", {}, el("b", { text: s.mascot.name }), el("br"), s.mascot.title),
        ),
      );
    }
    panel.replaceChildren(el("div", { class: "open-state-layout" }, ...children));
  });
  $("#open-state-rules").textContent = `${os.classification_rule} Excluded on legal pages: ${os.legal_exclusion.join(", ")}.`;
}

function type(d) {
  const box = $("#type-specimens"), input = $("#headline");
  const face = (t) => (t.role === "display" ? "var(--name);font-size:2.2rem" : `"${t.family}", var(--text);font-size:1.15rem`);
  const render = () => box.replaceChildren(...d.type.map((t) => el("div", {}, el("small", { class: "cap", text: `${cap1(t.role)} · ${t.family}` }),
    el("p", { style: `font-family:${face(t)}`, text: input.value || "Colorado Startups" }),
    el("small", { class: "cap", text: `${end(t.use)} ${end(t.licence)}` }))));
  input.addEventListener("input", render);
  render();
}

function voice(d) {
  const v = d.voice, body = $("#pairs tbody"), means = el("p", { class: "cap" }), more = $("#pairs-more");
  $("#traits").after(means);
  // Two pairs per trait show; the rest open with the button under the table.
  let trait = null;
  const pairs = () => {
    const rows = v.pairs.filter((p) => p.trait === trait.id), all = more.getAttribute("aria-expanded") === "true";
    body.replaceChildren(...(all ? rows : rows.slice(0, 2)).map((p) => el("tr", {}, el("td", { text: p.do }), el("td", { text: p.dont }))));
    more.hidden = rows.length <= 2;
    more.textContent = all ? "Fewer examples" : `${rows.length - 2} more examples`;
  };
  more.addEventListener("click", () => { more.setAttribute("aria-expanded", String(more.getAttribute("aria-expanded") !== "true")); pairs(); });
  chips($("#traits"), v.traits, (t) => t.name, (t) => { trait = t; means.textContent = t.means; more.setAttribute("aria-expanded", "false"); pairs(); });
  const sel = $("#channel"), dials = $("#dials");
  sel.replaceChildren(...v.channels.map((c, i) => el("option", { value: i, text: c.label })));
  const show = () => { const c = v.channels[sel.value];
    dials.replaceChildren(...v.traits.map((t) => el("div", { class: "dial" }, el("span", { text: t.name }),
      el("b", {}, el("i", { style: `width:${c[t.id]}%` })), el("span", { text: String(c[t.id]) }))),
      el("p", { class: "cap", text: `${c.register === "community" ? "Community" : "Plain"} register. ${c.note || ""}` })); };
  sel.addEventListener("change", show);
  show();
}

function words(d) {
  const w = d.words, text = $("#boiler");
  chips($("#boiler-tabs"), w.boilerplates, (b) => b.id[0].toUpperCase() + b.id.slice(1), (b) => {
    text.textContent = b.text; $("#boiler-count").textContent = `${b.text.split(/\s+/).length} words`; }, "aria-selected");
  $("#boiler-copy").addEventListener("click", () => copy(text.textContent, "the boilerplate"));
  $("#greeting").textContent = `Newsletters open with "${d.voice.greeting}" Big moments close with "${d.voice.closing}"`;
  $("#style").replaceChildren(...w.style.map((r) => el("li", { text: r })));
  const q = $("#gloss-q"), list = $("#glossary");
  const show = () => { const s = q.value.trim().toLowerCase();
    const hits = w.glossary.filter((g) => !s || g.term.toLowerCase().includes(s) || g.means.toLowerCase().includes(s)).slice(0, s ? 8 : 0);
    list.replaceChildren(...hits.flatMap((g) => [el("dt", { text: g.term }), el("dd", { text: g.means })])); };
  q.addEventListener("input", show);
  show();
}

// ---- Crests, regions, cities, photos, templates (unit U30, decision 115) ----
// Every image here is found in dist/brand.json's downloads by its path, so a file that lands in dist/ shows with no
// edit to the guide. A file not there yet shows as a dashed slot naming the unit making it.
const slug = (s) => String(s).toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");
const IMG = /\.(png|jpe?g|webp)$/i;
function shelf(d) {
  const list = (d.downloads || []).map((f) => f.file), have = new Set(list);
  return { has: (f) => have.has(f), first: (...c) => c.find((f) => have.has(f)) || null, find: (re) => list.filter((f) => re.test(f)) };
}
// The regions: an optional `regions` key wins when the builder adds one (rows with id, name, plain_label, symbol,
// craft); until then the brand tree's region-* nodes, in their order.
function regionsOf(d) {
  const keyed = rowsOf(d.regions, ["list", "items"]).filter((r) => r.id && r.name)
    .map((r) => ({ id: String(r.id).replace(/^region-/, ""), name: r.name, plain: r.plain || r.plain_label || "", symbol: r.symbol, craft: r.craft }));
  if (keyed.length) return keyed;
  return d.architecture.nodes.filter((n) => n.parent === "regions" && /^region-/.test(n.id))
    .map((n) => ({ id: n.id.replace(/^region-/, ""), name: n.name, plain: n.plain }));
}
// The region's hues as tokens.css sets them on [data-region]; custom properties compute with var() resolved.
function huesOf(node) {
  const cs = getComputedStyle(node), v = (k) => cs.getPropertyValue(k).trim().toUpperCase();
  return { fill: v("--cs-region-fill"), ink: v("--cs-region-ink"), mist: v("--cs-region-ground") };
}
const isHex = (h) => /^#[0-9A-F]{6}$/.test(h);
// A dashed placeholder for a file still in work: what it is and which unit makes it.
const slot = (what, unit, extra) => el("div", { class: "slot", "data-unit": unit }, el("b", { text: what }), el("span", { text: `In work: ${unit}` }), extra || null);
const pic = (f, alt, w, h, cls) => el("img", { src: href(f), alt, width: w || null, height: h || null, loading: "lazy", decoding: "async", class: cls || null });
// One file per asset, the 512 px one when it ships in sizes, so boulder-512.png and boulder-1024.png show once.
const SIZE = /-(16|32|48|64|96|128|192|256|512|1024)(?=\.\w+$)/;
const oneEach = (files) => Object.values(files.reduce((m, f) => { const k = f.replace(SIZE, ""); if (!m[k] || /-512\./.test(f)) m[k] = f; return m; }, {}));
const stemName = (f) => f.split("/").pop().replace(SIZE, "").replace(/\.\w+$/, "").split("-").map(cap1).join(" ");

// The crest family: the master crest and each region's, read at the size picked, on white or its own mist.
const SLOTS = [
  { what: "Seals", unit: "U22", re: /^(logo|crests|seals)\/[^/]*seal[^/]*\.(png|webp)$/i, show: "img" },
  { what: "Ascent badges", unit: "D131", re: /^crests\/ascent\/l[0-5]-[^/]+\.svg$/i, show: "img" },
  { what: "Icons", unit: "U22", re: /^icons\/[^/]+\.(png|webp)$/i, show: "icon" },
  { what: "Town bands", unit: "U22", re: /^(crests\/towns|crests|bands|towns)\/(boulder|denver|golden|fort-collins|colorado-springs)[-.][^/]*\.(png|webp)$/i, show: "img" },
  { what: "Crest loops", unit: "U25", re: /^clips\/[^/]*crest[^/]*\.(webm|mp4)$/i, show: "video" },
  { what: "Crests in Rive", unit: "U25", re: /^rive\/crest-[^/]+\.riv$/i, show: "rive" },
  { what: "Keepers and the Golden hero in Rive", unit: "U25", re: /^rive\/(keeper|hero)-[^/]+\.riv$/i, show: "rive" },
  { what: "3D crests", unit: "U24", re: /^3d\/[^/]+\.glb$/i, show: "glb" },
];
const still = () => window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;
// Runs `go` once the figure is near the screen, so what it loads is fetched only by a reader who scrolls here.
function near(fig, go) {
  if (!("IntersectionObserver" in window)) return;
  new IntersectionObserver((es, io) => {
    if (!es.some((e) => e.isIntersecting)) return;
    io.disconnect();
    go();
  }, { rootMargin: "200px" }).observe(fig);
}
function crestFamily(d) {
  const s = shelf(d);
  const master = { id: "", name: d.name, files: ["logo/emblem-512.png", "logo/emblem-1024.png"].filter(s.has) };
  return [master, ...regionsOf(d).map((r) => ({ ...r, files: [`crests/${r.id}-512.png`, `crests/${r.id}-1024.png`].filter(s.has) }))];
}
function loops(files, s) {
  // One player per clip name, its WebM and MP4 as sources, and its frame 0 as the poster (decision 121), so the box
  // shows the crest on white before a byte of video loads. No autoplay: the reader starts and stops it (decision 14).
  // The guide's own button replaces the browser's controls, whose bar is darker than navy.
  const stems = [...new Set(files.map((f) => f.replace(/\.(webm|mp4)$/i, "")))];
  return stems.map((st) => {
    const name = stemName(st), poster = `${st}-poster.jpg`;
    const v = el("video", { muted: true, loop: true, playsinline: true, preload: "none", width: 240, height: 240,
      poster: s.has(poster) ? href(poster) : null, "aria-label": `${name}, a looping clip, AI-made` },
    files.filter((f) => f.startsWith(st + ".")).map((f) => el("source", { src: href(f), type: `video/${f.split(".").pop()}` })));
    const btn = el("button", { type: "button", class: "chip", "aria-label": `Play ${name}`, text: "Play" });
    const flip = () => (v.paused ? v.play().catch((e) => { console.warn(`Loop: ${name}`, e); btn.textContent = "Could not play"; }) : v.pause());
    btn.addEventListener("click", flip);
    v.addEventListener("click", flip);
    v.addEventListener("play", () => { btn.textContent = "Pause"; btn.setAttribute("aria-label", `Pause ${name}`); });
    v.addEventListener("pause", () => { btn.textContent = "Play"; btn.setAttribute("aria-label", `Play ${name}`); });
    const file = files.find((f) => f === `${st}.mp4`) || files.find((f) => f.startsWith(st + "."));
    return el("figure", { class: "loop" }, v, el("figcaption", {}, btn, " ", el("a", { href: href(file), download: "", text: name })));
  });
}
// A Rive scene (U25, decisions 117 and 121): its first frame as the poster, then Rive's own web runtime, vendored in
// rive/ by guide/rive_runtime.py, draws the .riv over it once the figure is near the screen. Idle plays once, 4 s,
// and holds; under reduced motion nothing starts and Golden's `paused` is set. The sidecar's view model gives the
// buttons: a trigger fires once, a boolean toggles. The pointer drives hover and the eyes by itself.
let riveLib;
const loadRive = () => riveLib || (riveLib = new Promise((ok, no) => {
  document.head.append(el("script", { src: "rive/rive.js", on: {
    load: () => {
      const L = window.rive && window.rive.RuntimeLoader;
      if (!L) { riveLib = null; no(new Error("rive.js")); return; }
      L.setWasmUrl(new URL("rive/rive.wasm", document.baseURI).href); // this site's copy; never a CDN
      if (L.setWasmFallbackUrl) L.setWasmFallbackUrl(null);
      if (L.setWasmThreadsUrl) L.setWasmThreadsUrl(null);
      ok(window.rive);
    },
    error: () => { riveLib = null; no(new Error("rive.js")); } } }));
}));
function scene(f, s) {
  const name = stemName(f), poster = f.replace(/\.riv$/i, "-poster.jpg"), side = f.replace(/\.riv$/i, ".json");
  const note = el("span", { role: "status" }), acts = el("span", { class: "acts" });
  const canvas = el("canvas", { role: "img", "aria-label": `${name}, moving in Rive` });
  const fig = el("figure", { class: "scene", "data-scene": f.split("/").pop().replace(/\.riv$/i, "") },
    el("div", { class: "stage" }, s.has(poster) ? pic(poster, `${name}: its first frame, AI-made art`) : null, canvas),
    el("figcaption", {}, el("a", { href: href(f), download: "", text: `${name}, RIV` }), " ", note, acts));
  const fail = () => { note.textContent = "The scene could not load here. Download the RIV instead."; };
  near(fig, () => Promise.all([loadRive(), fetch(href(side)).then((r) => (r.ok ? r.json() : Promise.reject(new Error(side))))])
    .then(([R, sc]) => new Promise((ok, no) => {
      const r = new R.Rive({ src: href(f), canvas, artboard: sc.artboard.name, stateMachine: sc.state_machine.name, autoplay: !still(),
        autoBind: true, layout: new R.Layout({ fit: R.Fit.Contain }), onLoad: () => ok([r, sc]), onLoadError: () => no(new Error(f)) });
    }))
    .then(([r, sc]) => {
      r.resizeDrawingSurfaceToCanvas();
      const vm = r.viewModelInstance, props = (sc.view_model && sc.view_model.properties) || [];
      if (still() && vm && props.some((p) => p.name === "paused")) vm.boolean("paused").value = true;
      if (!r.isPlaying) r.drawFrame();
      fig.classList.add("live");
      fig.riveScene = r; // for the rendered checks and the RC1 evidence
      const go = () => { if (!r.isPlaying) r.play(); }, now = () => r.viewModelInstance;
      const sync = () => acts.querySelectorAll("[data-prop]").forEach((b) => b.setAttribute("aria-pressed", String(!!now().boolean(b.dataset.prop).value)));
      let started = still() ? 0 : performance.now();
      const replay = () => {
        const vmi = now(), paused = props.some((p) => p.name === "paused" && p.type === "boolean") ? vmi.boolean("paused") : null;
        if (paused && paused.value) { paused.value = false; sync(); }
        if (!started && !paused) { go(); started = performance.now(); return; }
        if (started && performance.now() - started < 4100) {
          const saved = props.filter((p) => p.type === "boolean" && p.name !== "paused" && p.name !== "pointer")
            .map((p) => [p.name, !!vmi.boolean(p.name).value]);
          r.reset({ artboard: sc.artboard.name, stateMachine: sc.state_machine.name, autoplay: true, autoBind: true });
          saved.forEach(([k, val]) => { now().boolean(k).value = val; });
          sync();
        } else {
          go(); vmi.trigger("replay").trigger();
        }
        started = performance.now();
      };
      acts.replaceChildren(...(vm ? props : []).filter((p) => p.name !== "pointer").map((p) => {
        if (p.type === "trigger") return el("button", { type: "button", class: "chip", text: cap1(p.name),
          on: { click: () => (p.name === "replay" ? replay() : (go(), now().trigger(p.name).trigger())) } });
        const b = el("button", { type: "button", class: "chip", "data-prop": p.name, "aria-pressed": String(!!vm.boolean(p.name).value), text: cap1(p.name) });
        b.addEventListener("click", () => { go(); now().boolean(p.name).value = !now().boolean(p.name).value; sync(); });
        return b;
      }));
      window.addEventListener("resize", () => r.resizeDrawingSurfaceToCanvas());
    })
    .catch((e) => { console.warn(`Rive: ${f}`, e); fig.classList.remove("live"); fail(); }));
  return fig;
}
// A 3D crest (U24, decision 92): its poster, then the turntable over it once the figure is near the screen. The
// viewer's script and the GLB load only then, so a reader who never scrolls here fetches neither.
let viewer;
const loadViewer = () => viewer || (viewer = new Promise((ok, no) => {
  document.head.append(el("script", { src: "turntable.js", on: { load: ok, error: () => { viewer = null; no(new Error("turntable.js")); } } }));
}));
function model(f, s) {
  const name = stemName(f), poster = f.replace(/\.glb$/i, "-poster.jpg"), note = el("span", { role: "status" });
  const canvas = el("canvas", { role: "img", "aria-label": `${name}, a 3D model, turning. Drag to turn it.` });
  const fig = el("figure", { class: "model" },
    s.has(poster) ? pic(poster, `${name}: the statue the model was made from, AI-made`, 512, 512) : null, canvas,
    el("figcaption", {}, el("a", { href: href(f), download: "", text: `${name}, GLB` }), " ", note));
  const fail = () => { note.textContent = "The model could not load here. Download the GLB instead."; };
  near(fig, () => loadViewer().then(() => window.csTurntable(canvas, href(f), (t) => { note.textContent = t; }))
    .then((tt) => { if (tt) fig.classList.add("live"); }, fail));
  return fig;
}
function crests(d) {
  const row = $("#crest-row"), detail = $("#crest-detail"), s = shelf(d), fam = crestFamily(d);
  let size = 128, ground = "white";
  row.replaceChildren(...fam.map((c) => {
    const body = c.files.length ? el("img", { src: href(c.files[0]), alt: "", width: 512, height: 512, loading: "lazy", decoding: "async" })
      : slot("Crest", "U21b");
    return el("button", { type: "button", class: "crest", "data-region": c.id || null, "aria-pressed": "false", "aria-label": `${c.name} crest`,
      on: { click: (e) => { press(row, e.currentTarget);
        detail.replaceChildren(`${c.name} crest. `, ...c.files.flatMap((f, i) => [i ? ", " : "", el("a", { href: href(f), download: "", text: `${f.match(/(\d+)\.png$/)[1]} px` })]),
          c.files.length ? "." : "In work."); } } }, body, el("span", { text: c.name }));
  }));
  const draw = () => { row.style.setProperty("--crest", `${size}px`); row.classList.toggle("on-mist", ground === "mist"); };
  chips($("#crest-sizes"), [256, 128, 48, 32], (n) => `${n} px`, (n) => { size = n; draw(); }, "aria-pressed", false);
  $("#crest-sizes").children[1].click();
  chips($("#crest-grounds"), ["white", "mist"], (g) => (g === "white" ? "White" : "Own mist"), (g) => { ground = g; draw(); });
  // What the next units add. Each slot fills itself once its files are in dist/.
  $("#crest-slots").replaceChildren(...SLOTS.map((k) => {
    const files = s.find(k.re);
    if (!files.length) return slot(k.what, k.unit);
    const shown = k.show === "video" ? loops(files, s)
      : k.show === "rive" ? files.map((f) => scene(f, s))
      : k.show === "glb" ? files.map((f) => model(f, s))
      : k.show === "link" ? files.map((f) => el("a", { href: href(f), download: "", text: f.split("/").pop() }))
        : oneEach(files).slice(0, 24).map((f) => pic(f, stemName(f), k.show === "icon" ? 48 : 96, k.show === "icon" ? 48 : 96));
    return el("div", { class: `filled ${k.show}` }, el("b", { text: k.what }), el("div", {}, shown));
  }));
}

// The region atlas: pick a crest; the panel takes that region's mist, fill and ink from tokens.css, with its
// painting, crest and hues. A pick copies a hue.
function regions(d) {
  const s = shelf(d), picks = $("#region-picks"), panel = $("#region-panel"), list = regionsOf(d);
  const show = (r) => {
    panel.dataset.region = r.id;
    const crest = s.first(`crests/${r.id}-512.png`), art = s.first(`regions/${r.id}.jpg`, `regions/${r.id}.png`, `regions/${r.id}.webp`);
    const h = huesOf(panel), navy = "#001970";
    const hue = (label, hex, note) => isHex(hex) ? el("button", { type: "button", class: "hue", "aria-label": `Copy ${r.name} ${label} ${hex}`,
      on: { click: () => copy(hex, `${r.name} ${label} ${hex}`) } }, el("i", { style: `background:${hex}` }), el("span", {}, el("b", { text: label }), el("br"), hex, note ? el("small", { text: ` ${note}` }) : null)) : null;
    panel.replaceChildren(
      el("figure", { class: "atlas-art" }, art ? pic(art, `${r.name}: the region's painting, AI-made.`, 1440, 720) : slot("Painting", "U23")),
      el("div", { class: "atlas-id" },
        crest ? pic(crest, `The ${r.name} crest`, 512, 512, "atlas-crest") : slot("Crest", "U21b"),
        el("div", {}, el("h3", { text: r.name }), el("p", { text: end(cap1(r.plain || "")) }),
          r.symbol || r.craft ? el("p", { class: "cap", text: [r.symbol && cap1(r.symbol), r.craft && `Craft: ${r.craft}`].filter(Boolean).map(end).join(" ") }) : null,
          el("div", { class: "hues" }, hue("Fill", h.fill, isHex(h.fill) ? `navy ${ratio(navy, h.fill).toFixed(1)}:1` : ""),
            hue("Ink", h.ink, isHex(h.ink) ? `on white ${ratio(h.ink, "#FFFFFF").toFixed(1)}:1` : ""), hue("Mist", h.mist)))));
  };
  picks.replaceChildren(...list.map((r) => el("button", { type: "button", class: "crest-pick", "data-region": r.id, "aria-pressed": "false",
    on: { click: (e) => { press(picks, e.currentTarget); show(r); } } },
    s.has(`crests/${r.id}-512.png`) ? el("img", { src: href(`crests/${r.id}-512.png`), alt: "", width: 512, height: 512, decoding: "async" }) : el("span", { class: "crest-gap" }),
    el("span", { text: r.name }))));
  if (picks.firstChild) picks.firstChild.click();
}

// The photo rows, from dist/photos/credits.json when brand.json lists it. One fetch, shared by Cities and Photos.
let photoRows = null;
function photosOf(d) {
  if (!photoRows) photoRows = shelf(d).has("photos/credits.json")
    ? fetch(href("photos/credits.json")).then((r) => { if (!r.ok) throw new Error(`HTTP ${r.status}`); return r.json(); })
      .then((c) => rowsOf(c, ["photos"]).filter((p) => p.file && p.credit_line))
      .catch((e) => { console.error("photos/credits.json", e); return []; })
    : Promise.resolve([]);
  return photoRows;
}
const photoSrc = (p) => (p.file.includes("/") ? p.file : `photos/${p.file}`);
function credit(p) {
  return el("span", {}, p.credit_line, ". ", p.licence_url ? el("a", { href: p.licence_url, text: "Licence" }) : null,
    p.licence_url && p.source_page ? ", " : "", p.source_page ? el("a", { href: p.source_page, text: "Source" }) : null);
}

// Each city: its Solarpunk painting beside its real photos (same region, the town named in the photo's place),
// and its town band once U22 ships it.
function places(d) {
  const box = $("#city"), s = shelf(d);
  const pics = photosOf(d);
  let picked = null;
  chips($("#place-picks"), d.places, (p) => p.town, (p) => {
    picked = p;
    const town = slug(p.town), region = slug(p.region || "");
    const band = oneEach(s.find(new RegExp(`^(crests/towns|crests|bands|towns)/${town}[-.][^/]*\\.(png|webp)$`, "i")))[0];
    const side = el("div", { class: "city-side" });
    box.replaceChildren(
      el("figure", { class: "city-art", "data-region": region || null }, pic(p.file, `${p.town}: ${p.caption}. AI-made painting.`, 1440, 720),
        el("figcaption", {}, el("b", { text: "AI-made painting. " }), end(p.credit),
          el("dl", { class: "kin" }, [["People", p.people], ["Mount", p.mount]].filter(([, x]) => x)
            .map(([k, x]) => el("div", {}, el("dt", { text: k }), el("dd", { text: cap1(x) })))))),
      side);
    const word = new RegExp(`\\b${p.town.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")}\\b`);
    pics.then((rows) => {
      if (picked !== p) return; // another city was picked while the credits loaded
      const mine = rows.filter((r) => slug(r.region || "") === region && word.test(r.place || ""));
      side.replaceChildren(...(mine.length ? mine.map((r) => el("figure", { class: "city-photo" }, pic(photoSrc(r), `${r.place}. Photo.`, r.width, r.height),
        el("figcaption", {}, credit(r)))) : [slot("Photo", "U29")]),
        band ? el("figure", { class: "city-band" }, pic(band, `The ${p.town} town band`, 256, 256), el("figcaption", { text: "Town band" })) : slot("Town band", "U22"));
    }).catch((e) => console.error("places", e));
  });
}

// The photo set: filter by region, pick one to see it large with its credit.
function photos(d) {
  const picks = $("#photo-picks"), big = $("#photo-big"), grid = $("#photo-grid"), names = Object.fromEntries(regionsOf(d).map((r) => [r.id, r.name]));
  photosOf(d).then((rows) => {
    if (!rows.length) { big.replaceChildren(slot("Photos", "U29")); return; }
    const feature = (p, btn) => { press(grid, btn);
      big.replaceChildren(el("img", { src: href(photoSrc(p)), alt: `${p.place}. Photo.`, width: p.width, height: p.height, decoding: "async" }),
        el("figcaption", {}, el("b", { text: `${p.place}. ` }), credit(p))); };
    const groups = ["", ...new Set(rows.map((p) => p.region || "statewide"))];
    chips(picks, groups, (g) => (g ? names[g] || cap1(g.replace(/-/g, " ")) : "All"), (g) => {
      const mine = rows.filter((p) => !g || (p.region || "statewide") === g);
      grid.replaceChildren(...mine.map((p) => el("button", { type: "button", class: "thumb", "aria-pressed": "false", "aria-label": p.place,
        on: { click: (e) => feature(p, e.currentTarget) } }, pic(photoSrc(p), "", p.width, p.height))));
      grid.firstChild.click();
    });
  }).catch((e) => console.error("photos", e));
}

// Templates: each kit row, statewide or a region's version. A region's file is the statewide name with the
// region's id before the size, so a version that lands in dist/ shows here even before kit.yaml lists it.
function templates(d) {
  const s = shelf(d), regs = regionsOf(d), stage = $("#tpl-stage"), detail = $("#tpl-detail"), rbox = $("#tpl-regions");
  const regionOf = (f) => (regs.find((r) => f.includes(`-${r.id}-`) || f.includes(`-${r.id}.`)) || {}).id || "";
  const rows = templateRows(d.templates).map((t) => {
    const imgs = t.files.filter((f) => IMG.test(f) && s.has(f)), extra = [];
    imgs.filter((f) => !regionOf(f)).forEach((f) => { const m = f.match(/^(.*)-(\d+x\d+|\d+)\.(png|jpe?g|webp)$/i);
      if (m) regs.forEach((r) => { const v = `${m[1]}-${r.id}-${m[2]}.${m[3]}`; if (s.has(v) && !imgs.includes(v)) extra.push(v); }); });
    return { ...t, imgs: [...imgs, ...extra] };
  }).filter((t) => t.imgs.length);
  let tpl = null, region = "";
  const draw = () => {
    const mine = tpl.imgs.filter((f) => regionOf(f) === region), name = region ? regs.find((r) => r.id === region).name : "Statewide";
    stage.dataset.region = region;
    stage.replaceChildren(...(mine.length ? mine.map((f) => el("a", { href: href(f), class: "tpl" }, el("img", { src: href(f),
      alt: `${tpl.name}, ${name}${mine.length > 1 ? `: ${f.split("/").pop()}` : ""}`, decoding: "async" }))) : [slot(`${name} ${tpl.name.toLowerCase()}`, "U26b")]));
    stage.classList.toggle("many", mine.length > 1);
    detail.textContent = [tpl.size, tpl.use && cap1(String(tpl.use))].filter(Boolean).map(end).join(" ");
  };
  chips($("#tpl-picks"), rows, (t) => t.name, (t) => {
    tpl = t;
    // The region row shows when the template has a region version; a region without one shows its slot.
    const has = new Set(t.imgs.map(regionOf)), all = [{ id: "", name: "Statewide" }, ...regs];
    rbox.hidden = ![...has].some(Boolean);
    if (!has.has(region)) region = has.has("") ? "" : [...has][0];
    chips(rbox, all, (r) => r.name, (r) => { region = r.id; draw(); }, "aria-pressed", false);
    press(rbox, rbox.children[all.findIndex((r) => r.id === region)]);
    draw();
  });
  const edWrap = $("#tpl-editable-wrap"), ed = $("#tpl-editable"), items = d.editable_templates || [];
  if (edWrap && ed && items.length) {
    ed.replaceChildren(...items.map((x) => el("a", { class: "chip", href: x.url, target: "_blank", rel: "noopener" }, `${x.name} (${x.format})`)));
    edWrap.hidden = false;
  }
}

function world(d) {
  const reg = d.architecture.registers, demo = $("#register-demo");
  chips($("#registers"), ["core", "community"], (k) => (k === "core" ? "Plain" : "Community"), (k) => {
    demo.className = `register ${k}`;
    demo.style.backgroundImage = k === "community" ? "url(dist/places/denver.jpg)" : "none";
    demo.replaceChildren(el("strong", { text: d.name }), el("small", { text: `${cap1(reg[k].holds)}. For ${reg[k].serves.join(", ")}.` }));
  });
}

function characters(d) {
  $("#cards").replaceChildren(...d.characters.map((c) => el("figure", {}, el("img", { src: `dist/${c.card}`, alt: `${c.name}, ${c.what.toLowerCase()}. AI-made image.`, loading: "lazy", width: 1280, height: 640 }),
    el("figcaption", {}, el("b", { text: c.name }), `. ${c.what}. `, el("a", { href: `https://github.com/${c.repo}`, text: c.repo.split("/")[1] })))));
  const out = $("#keeper-detail");
  out.textContent = "Pick a keeper.";
  chips($("#keepers"), d.keepers, (k) => k.name, (k) => {
    const scope = k.id === "communitas" ? " (hosted site and Slack keeper, unified with the Guildalf project engine above)" : "";
    out.textContent = `${k.name}${scope}, ${k.title}. ${end(k.role)} ${k.disclosure}`;
  }, "aria-pressed", false);
}

function family(d) {
  const a = d.architecture, nodes = a.nodes, out = $("#family-detail"), tree = $("#tree");
  const kids = (id) => nodes.filter((n) => n.parent === id);
  // A region's crest (decision 60) shows only when dist/brand.json lists it; node id region-<name> -> crests/<name>-512.png.
  const have = new Set((d.downloads || []).map((f) => f.file));
  const crestOf = (id) => { const f = `crests/${id.replace(/^region-/, "")}-512.png`; return id.startsWith("region-") && have.has(f) ? f : null; };
  const crestImg = (f, cls) => el("img", { class: cls, src: `dist/${f}`, alt: "", width: 512, height: 512, loading: "lazy" });
  // The master and its first branches show; a deeper branch opens with the toggle beside its name.
  const branch = (n, depth) => {
    const sub = kids(n.id), open = depth === 0;
    const list = sub.length ? el("ul", { id: `branch-${n.id}`, hidden: !open }, sub.map((k) => branch(k, depth + 1))) : null;
    const toggle = sub.length && !open ? el("button", { type: "button", class: "twist", "aria-expanded": "false", "aria-controls": `branch-${n.id}`,
      "aria-label": `Branches under ${n.name}`, on: { click: (e) => { const now = e.currentTarget.getAttribute("aria-expanded") !== "true";
        e.currentTarget.setAttribute("aria-expanded", String(now)); list.hidden = !now; } } }) : null;
    const crest = crestOf(n.id);
    return el("li", { class: toggle ? "has-kids" : null }, toggle, el("button", { type: "button", class: "node", "aria-pressed": "false",
      on: { click: (e) => { press(tree, e.currentTarget); out.replaceChildren(el("b", { text: n.name }), `: ${n.plain}.`); } } },
      crest ? crestImg(crest, "tree-crest") : null, n.name), list);
  };
  tree.replaceChildren(...kids(null).map((n) => branch(n, 0)));
  tree.querySelector(".node").click();
  // The two lockups as type specimens. The region lockup leads with a region's crest (the example's Golden is in Photon
  // Mountain) when the files exist, and with the red rule otherwise.
  const [lead, ...place] = a.region.split(" · ");
  const lockCrest = crestOf("region-photon-mountain");
  $("#lockup-region").replaceChildren(lockCrest ? crestImg(lockCrest, "lockup-crest") : el("span", { class: "rule", "aria-hidden": "true" }),
    el("span", { class: "lockup-line" }, lead, place.length ? el("span", { class: "place" }, el("span", { class: "sep", text: " · " }), place.join(" · ")) : null));
  const project = nodes.find((n) => n.parent === "projects");
  $("#lockup-endorse").replaceChildren(project ? el("b", { text: project.name }) : null, el("small", { text: a.endorsement }));
  const rule = "lockups/partner-lockup-rule-1920x1080.png", sheet = $("#lockup-sheet");
  if (sheet && have.has(rule)) {
    const pngs = (d.downloads || []).map((f) => f.file).filter((f) => /^lockups\/[^/]+\.png$/i.test(f));
    sheet.replaceChildren(el("figure", {},
      pic(rule, "Partner and sponsor lockup rule: clear space, divider and box sizes.", 1920, 1080),
      el("figcaption", {}, pngs.map((f) => el("a", { href: href(f), download: "", text: stemName(f) })))),
      el("details", {}, el("summary", { text: "Lockup measures" }), el("ul", { class: "list" }, ...[
        "Order: Colorado Startups, divider (width x/32, height x), partner logo as sent on white.",
        "Clear space: 1/2x on every side and 1/2x on each side of the divider, where x is the crest height.",
        "Sponsor logo boxes: presenting 3/4x by 2 1/4x; supporting 0.6x by 1.8x; community 1/2x by 1 1/2x (row of 4).",
        "Co-host logo box: x by 4 1/2x.",
      ].map((t) => el("li", { text: t })))));
  }
}

function use(d) {
  $("#use-fine").replaceChildren(...d.use.fine.map((t) => el("li", { text: t })));
  $("#use-ask").replaceChildren(...d.use.ask.map((t) => el("li", { text: t })));
  tabs($("#use-tabs"));
}

// Files by folder. The `templates` key's rows (name, size, use, files) feed the Templates section above.
const FOLDERS = { social: "Cards", places: "Cities", templates: "Templates", regions: "Region art", "3d": "3D" };
function templateRows(t) {
  return rowsOf(t, ["items", "list", "templates"]).map((r) => ({ name: r.name || r.label || r.title || r.id, use: r.use, size: sizeOf(r), files: filesOf(r) }))
    .filter((r) => r.name);
}

function files(d) {
  const body = $("#files tbody");
  const folder = (f) => (f.includes("/") ? f.split("/")[0] : "");
  const rows = d.downloads.map((f) => [folder(f.file), el("tr", {}, el("td", {}, el("a", { href: `dist/${f.file}`, download: "", text: f.file })),
    el("td", { text: `${Math.round(f.bytes / 1024)} KB` }),
    el("td", {}, el("button", { type: "button", title: f.sha256, "aria-label": `Copy the sha256 of ${f.file}`, on: { click: () => copy(f.sha256, "the sha256") } }, el("code", { text: f.sha256.slice(0, 16) + "…" }))))]);
  const groups = [...new Set(rows.map(([g]) => g))].map((g) => ({ id: g, label: FOLDERS[g] || (g ? cap1(g) : "Data") }));
  chips($("#file-picks"), groups, (g) => g.label, (g) => body.replaceChildren(...rows.filter(([id]) => id === g.id).map(([, tr]) => tr)));
}

function sources(d) {
  document.querySelectorAll("a.src").forEach((a) => { a.href = `${d.repo}/blob/main/${a.dataset.src}`; });
}

fetch("dist/brand.json").then((r) => { if (!r.ok) throw new Error(r.status); return r.json(); }).then((d) => {
  [sources, why, who, where, name, crests, color, openState, type, voice, words, regions, places, photos, world, characters, family, templates, use, files].forEach((fn) => {
    try { fn(d); } catch (e) { console.error("Guide section failed:", fn.name, e); }
  });
  const target = location.hash && document.querySelector(location.hash);
  if (target) target.scrollIntoView({ behavior: "instant" });
}).catch((e) => { $("#start").append(el("p", { class: "panel", text: `The guide's data did not load (${e.message}). The source is on GitHub.` })); });
