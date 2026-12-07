#!/usr/bin/env node
// The rendered audit (unit U14; plan section 6, "Rendered pages"). It catches black that source text never shows:
// browser-default text, SVG-default fill, dialog backdrops, form-control system colors, canvas and WebGL clear
// colors, web manifest colors and video posters. This file only collects. judge.py, beside it, judges every color
// with tools/check_ink.py's own functions, so the navy floor keeps one definition (decision 79).
//
//   node audit.mjs                build quality/dist/ and assemble the site as pages.yml does, audit every page,
//                                 write out/
//   node audit.mjs --site DIR     audit a site built elsewhere instead (a consumer repo's build)
//   node audit.mjs --base PATH    the path the site is served under (default /brand/, as on GitHub Pages)
//   node audit.mjs --block        exit 1 on any finding; the default is warn mode, exit 0
//   node audit.mjs --self-test    audit fixtures/: each known-bad sample must be caught, the clean page must be clean
//
// Each page loads from a local static server at 375 and 1280 px. Every visible element's computed text,
// background, border, outline, fill, stroke, shadow, gradient and pseudo-element colors are read with light and
// with dark preferred; then each focusable element focused, each button and tab clicked (at 1280 px), each dialog
// and popover opened for its ::backdrop, the theme-color and manifest colors read, and each canvas's WebGL clear
// color. Each iframe's document, nested ones too, is walked light and dark, focused, and has its dialogs and canvases
// read. out/colors.json holds every color with its selector, out/findings.json the judged findings, out/shots/ the
// full-page screenshots, in strips of at most 8000 px. When check_ink.py gains raster mode (unit U13), judge.py runs
// it on the screenshots; until then it says "raster not checked". Requests to other hosts are refused and listed,
// except the site's own public address, which is served from the build. What stays out of reach is listed in
// tools/README.md, "What the rendered audit does not cover".
//
// Exit: 0 ran (warn mode) or clean, 1 a finding under --block or a self-test failure, 2 usage, 3 could not check,
// which includes a page that did not load or a walk pass that failed, in the page or a frame.
// Cloud only (decision 16: no Playwright browsers on the Mac): gh workflow run cloud-test.yml --ref <branch>
// -f script=rendered-audit, which runs npm ci, the Chromium install and the self-test first (.github/cloud-test.json).
import { spawnSync } from "node:child_process";
import fs from "node:fs";
import http from "node:http";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(HERE, "..", "..");
const PAGES_YML = path.join(ROOT, ".github", "workflows", "pages.yml");
const STEP = "Assemble the site";
const BASE = "/brand/"; // GitHub Pages serves this repo under its name (CLAUDE.md)
const PROD = "https://colorado-startups.github.io/brand/";
const WIDTHS = [375, 1280];
const HEIGHT = 900;
const STRIP = 8000;
const MAX_FOCUS = 400;
const MAX_CLICKS = 200;
const USAGE = "usage: audit.mjs [--site DIR] [--base PATH] [--out DIR] [--port N] [--block] | --self-test";

class Usage extends Error {}
class Infra extends Error {}

function parseArgs(argv) {
  const o = { block: false, selfTest: false, site: null, base: BASE, out: path.join(HERE, "out"), port: 0 };
  const a = [...argv];
  while (a.length) {
    const x = a.shift();
    if (x === "--block") o.block = true;
    else if (x === "--self-test") o.selfTest = true;
    else if (x === "--site" && a.length) o.site = path.resolve(a.shift());
    else if (x === "--out" && a.length) o.out = path.resolve(a.shift());
    else if (x === "--base" && /^\/([\w.-]+\/)*$/.test(a[0] || "")) o.base = a.shift();
    else if (x === "--port" && /^\d{1,5}$/.test(a[0] || "")) o.port = Number(a.shift());
    else throw new Usage(USAGE);
  }
  return o;
}

// The site, built by the very commands pages.yml runs in its "Assemble the site" step, read from that file so the
// two cannot drift. They run in a scratch folder whose entries link to the repo's, so nothing is written in the repo
// but quality/ (below).
function assembleBlock() {
  const lines = fs.readFileSync(PAGES_YML, "utf8").split("\n");
  const indent = (l) => l.length - l.trimStart().length;
  const start = lines.findIndex((l) => l.trim() === `- name: ${STEP}`);
  if (start < 0) throw new Infra(`${path.relative(ROOT, PAGES_YML)} has no "${STEP}" step`);
  const step = indent(lines[start]);
  let at = start + 1;
  for (; at < lines.length; at++) {
    if (lines[at].trim() && indent(lines[at]) <= step) at = lines.length;
    else if (/^\s*run:\s*\|\s*$/.test(lines[at])) break;
  }
  if (at >= lines.length) throw new Infra(`the "${STEP}" step in pages.yml has no "run: |" block`);
  const key = indent(lines[at]);
  const body = [];
  for (let k = at + 1; k < lines.length && (!lines[k].trim() || indent(lines[k]) > key); k++) body.push(lines[k]);
  const cut = Math.min(...body.filter((l) => l.trim()).map(indent));
  const text = body.map((l) => l.slice(cut)).join("\n").trim();
  if (!text || text.includes("${{")) throw new Infra(`the "${STEP}" block is empty or uses an Actions expression`);
  return text;
}

// pages.yml's Git Crafter pages step: the action's repo and pinned commit, and its plain inputs (pages, config,
// quality-config), wherever uses: and with: sit in the step. A value may be quoted. An input set by an Actions
// expression, such as admin-read-token, is left out. pages is checked as the action checks it, so a value this reader
// cannot take (a block scalar, an unknown page) stops the audit instead of building the wrong pages.
const PAGES_ACTION = /^\s*(?:-\s+)?uses:\s*([\w.-]+\/[\w.-]+)\/actions\/pages@([0-9a-f]{40})\b/;

function gitCrafterStep() {
  const lines = fs.readFileSync(PAGES_YML, "utf8").split("\n");
  const indent = (l) => l.length - l.trimStart().length;
  const at = lines.findIndex((l) => PAGES_ACTION.test(l));
  if (at < 0) throw new Infra(`${path.relative(ROOT, PAGES_YML)} has no Git Crafter pages step (uses: OWNER/REPO/actions/pages@SHA)`);
  const [, repo, sha] = lines[at].match(PAGES_ACTION);
  const key = lines[at].indexOf("uses:"); // the step's keys sit at this column
  let start = at;
  while (start > 0 && !(/^\s*- /.test(lines[start]) && indent(lines[start]) < key)) start--;
  const inputs = {};
  let w = -1;
  for (let k = start; k < lines.length && (k === start || !lines[k].trim() || indent(lines[k]) >= key); k++) {
    if (/^\s*(?:-\s+)?with:\s*$/.test(lines[k])) w = key;
    else if (w >= 0 && indent(lines[k]) > w) {
      const m = lines[k].match(/^\s*([\w-]+):\s*(?:"([^"]*)"|'([^']*)'|([^#]*?))\s*(?:#.*)?$/);
      const v = m && (m[2] ?? m[3] ?? m[4]);
      if (v && !v.includes("${{")) inputs[m[1]] = v;
    } else if (lines[k].trim() && indent(lines[k]) <= key) w = -1;
  }
  const pages = (inputs.pages ?? "process").split(/[\s,]+/).filter(Boolean); // the action's default
  const bad = pages.filter((p) => !["process", "quality"].includes(p));
  if (!pages.length || bad.length) throw new Infra(`pages.yml's Git Crafter pages step: pages takes process and quality, not "${inputs.pages}"`);
  return { repo, sha, inputs, want: new Set(pages) };
}

// quality/dist/, built as pages.yml builds it: the Git Crafter pages action in mode all, its own steps
// (actions/pages/action.yml at the pinned commit) with the inputs pages.yml gives it, both read from pages.yml so they
// cannot drift (#130). The action's code and packs go to a scratch folder. Its steps run in the repo, as in CI, and
// write quality/data/, quality/dist/ and quality/process/data/; returns the ones that were not there before, for
// main to remove. A hosted cloud-test run has no token, so the metrics that read GitHub's API read "could not check";
// GH_TOKEN, when set, reaches the collectors as in CI. The pages still draw every panel the audit reads.
function buildQuality(notes) {
  const { repo, sha, inputs, want } = gitCrafterStep();
  const made = ["quality/data", "quality/dist", "quality/process/data"].filter((p) => !fs.existsSync(path.join(ROOT, p)));
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "render-audit-gc-"));
  const gc = path.join(tmp, "git-crafter");
  const env = { ...process.env, CODE_OS_PACKS: path.join(tmp, "packs") };
  const tail = (s) => (s || "").trim().split("\n").slice(-12).join("\n");
  const run = (what, args, ok = [0]) => {
    const r = spawnSync(args[0], args.slice(1), { cwd: ROOT, env, encoding: "utf8", maxBuffer: 256 << 20 });
    console.log(`render-audit: quality: ${what}: exit ${r.status}`);
    if (!ok.includes(r.status)) throw new Infra(`quality/dist/ not built: ${what} failed (exit ${r.status}):\n${tail(r.stderr)}\n${tail(r.stdout)}`);
    return r;
  };
  const checkout = (what, slug, commit, dir) => {
    run(`${what}: git init`, ["git", "init", "-q", dir]);
    run(`${what}: fetch ${slug}@${commit}`, ["git", "-C", dir, "fetch", "-q", "--depth", "1", `https://github.com/${slug}`, commit]);
    run(`${what}: checkout`, ["git", "-C", dir, "checkout", "-q", "--detach", "FETCH_HEAD"]);
  };
  try {
    checkout("Git Crafter", repo, sha, gc);
    run("install Git Crafter's packages", ["npm", "ci", "--prefix", gc, "--ignore-scripts", "--no-audit", "--no-fund", "--loglevel=error"]);
    const qconfig = inputs["quality-config"] ? ["--config", inputs["quality-config"]] : [];
    const fields = run("list the packs", ["node", path.join(gc, "quality", "pack-checkouts.mjs"), ...qconfig]).stdout.split("\0");
    for (let i = 0; i + 2 < fields.length; i += 3) {
      const [slug, commit, dir] = fields.slice(i, i + 3);
      if (!/^[\w.-]+\/[\w.-]+$/.test(slug) || !/^[0-9a-f]{40}$/.test(commit)) throw new Infra(`quality/dist/ not built: pack ${slug}@${commit} is not owner/repo at a full SHA`);
      checkout("pack", slug, commit, dir);
    }
    if (want.has("quality")) {
      // Exit 3: the run is written, but a gate metric missed its goal. The action builds the page, then fails a pull request.
      if (run("collect the Quality data", ["node", path.join(gc, "quality", "collect.mjs"), ...qconfig], [0, 3]).status === 3) {
        notes.push("Git Crafter's quality collect: a gate metric missed its goal (pages.yml fails a pull request on it); the page is audited as built");
      }
      run("build the Quality page", ["node", path.join(gc, "quality", "build.mjs"), ...qconfig]);
    }
    if (want.has("process")) {
      if (!inputs.config) throw new Infra("quality/dist/ not built: pages.yml's Git Crafter pages step builds the Process page with no config");
      run("collect the Process data", ["node", path.join(gc, "tools", "collect_org.mjs"), "--config", inputs.config]);
      run("build the Process page", ["node", path.join(gc, "pages", "build.mjs"), "--config", inputs.config]);
    }
  } catch (err) {
    removeMade(made);
    throw err;
  } finally {
    fs.rmSync(tmp, { recursive: true, force: true });
  }
  console.log(`render-audit: quality/dist/ built by ${repo}/actions/pages@${sha.slice(0, 12)} (pages: ${[...want].join(" ")})`);
  return made;
}

// Only the fixed folders buildQuality made, so nothing else in the repo can be reached.
function removeMade(made) {
  for (const p of made) fs.rmSync(path.join(ROOT, p), { recursive: true, force: true });
}

function assemble(notes) {
  const block = assembleBlock();
  const made = fs.existsSync(path.join(ROOT, "quality", "dist")) ? [] : buildQuality(notes);
  try {
    const work = fs.mkdtempSync(path.join(os.tmpdir(), "render-audit-"));
    for (const name of fs.readdirSync(ROOT)) {
      if (![".git", "node_modules", "site"].includes(name)) fs.symlinkSync(path.join(ROOT, name), path.join(work, name));
    }
    const run = spawnSync("bash", ["--noprofile", "--norc", "-eo", "pipefail", "-c", block], { cwd: work, encoding: "utf8" });
    if (run.status !== 0) throw new Infra(`pages.yml "${STEP}" failed (exit ${run.status}): ${(run.stderr || "").trim()}`);
    console.log(`render-audit: site assembled by pages.yml "${STEP}":\n${block.replace(/^/gm, "  ")}`);
    return { site: path.join(work, "site"), work, made };
  } catch (err) {
    removeMade(made);
    throw err;
  }
}

const TYPES = {
  ".html": "text/html; charset=utf-8", ".css": "text/css; charset=utf-8", ".js": "text/javascript; charset=utf-8",
  ".mjs": "text/javascript; charset=utf-8", ".json": "application/json", ".webmanifest": "application/manifest+json",
  ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".gif": "image/gif", ".webp": "image/webp",
  ".avif": "image/avif", ".svg": "image/svg+xml", ".ico": "image/x-icon", ".mp4": "video/mp4", ".webm": "video/webm",
  ".otf": "font/otf", ".ttf": "font/ttf", ".woff": "font/woff", ".woff2": "font/woff2", ".txt": "text/plain; charset=utf-8",
  ".md": "text/markdown; charset=utf-8", ".glb": "model/gltf-binary", ".zip": "application/zip", ".pdf": "application/pdf",
};

function fileFor(site, rel) {
  if (rel == null) return null;
  let file = path.resolve(site, "." + path.sep + rel);
  if (file !== site && !file.startsWith(site + path.sep)) return null;
  try {
    if (fs.statSync(file).isDirectory()) file = path.join(file, "index.html");
  } catch {
    return null;
  }
  return fs.existsSync(file) ? file : null;
}

// A static server on 127.0.0.1 only, on an OS-assigned port unless --port names one. A miss gets the site's 404.html
// with status 404, as GitHub Pages does.
function serve(site, base, port) {
  const server = http.createServer((req, res) => {
    let p;
    try {
      p = decodeURIComponent(new URL(req.url, "http://localhost").pathname);
    } catch {
      res.writeHead(400).end();
      return;
    }
    const file = p.startsWith(base) ? fileFor(site, p.slice(base.length)) : null;
    if (!file) {
      const nf = path.join(site, "404.html");
      res.writeHead(404, { "content-type": TYPES[".html"] });
      res.end(fs.existsSync(nf) ? fs.readFileSync(nf) : "not found");
      return;
    }
    res.writeHead(200, { "content-type": TYPES[path.extname(file).toLowerCase()] || "application/octet-stream" });
    fs.createReadStream(file).on("error", () => res.destroy()).pipe(res);
  });
  return new Promise((ok, bad) => {
    server.once("error", bad);
    server.listen(port, "127.0.0.1", () => ok(server));
  });
}

function listPages(site) {
  const out = [];
  (function walk(dir) {
    for (const d of fs.readdirSync(dir, { withFileTypes: true }).sort((a, b) => a.name.localeCompare(b.name))) {
      const full = path.join(dir, d.name);
      if (d.isDirectory() && d.name !== "node_modules") walk(full);
      else if (d.isFile() && /\.html?$/i.test(d.name)) out.push(path.relative(site, full).split(path.sep).join("/"));
    }
  })(site);
  return out.sort((a, b) => (a === "index.html" ? -1 : b === "index.html" ? 1 : a.localeCompare(b)));
}

// Runs in the page; self-contained, so it can be sent to the browser. One mode per call:
//   walk    every visible element of the document; focus: each focusable element, focused; click: each button,
//   tab and summary, clicked, then the whole page walked again; dialog: each closed dialog and popover, opened and
//   walked; meta: theme-color, color-scheme and manifest colors; media: video posters and WebGL clear colors.
async function inPage({ mode, where, max }) {
  const out = new Map();
  const notes = [];
  const extra = { videos: [], canvases: [] };
  const CONTROL = "a, button, input, select, textarea, summary, label, [role=button], [role=tab], [role=link], " +
    "[role=switch], [role=checkbox], [role=radio], [role=option], [role=menuitem]";
  const NATIVE = "input[type=checkbox], input[type=radio], input[type=range], progress, meter";
  const FOCUSABLE = "a[href], button, input, select, textarea, summary, [tabindex]:not([tabindex='-1']), [contenteditable=true]";
  const CLICKABLE = "button, [role=button], [role=tab], summary";
  const SHAPES = new Set(["path", "rect", "circle", "ellipse", "line", "polygon", "polyline", "text", "tspan", "textPath", "use"]);
  const SVG_NS = "http://www.w3.org/2000/svg";
  const TOKEN = /(?:rgba?|hsla?|hwb|lab|lch|oklab|oklch|color)\((?:[^()]|\([^()]*\))*\)|#[0-9a-fA-F]{3,8}\b/g;
  const RGB = /^rgba?\(\s*([\d.]+)[,\s]+([\d.]+)[,\s]+([\d.]+)\s*(?:[,/]\s*([\d.]+)(%?))?\s*\)$/;
  const SRGB = /^color\(srgb\s+(\S+)\s+(\S+)\s+(\S+)(?:\s*\/\s*(\S+))?\)$/;
  const probe = document.createElement("span");
  probe.setAttribute("data-render-audit", "");
  probe.style.cssText = "position:absolute;width:0;height:0;overflow:hidden";
  document.documentElement.append(probe);
  const cache = new Map();
  const byte = (n) => Math.round(Math.min(255, Math.max(0, n))).toString(16).padStart(2, "0").toUpperCase();

  // Any CSS color, as sRGB hex and alpha. Computed values are rgb() for legacy colors; others go through color-mix,
  // whose computed value is color(srgb ...).
  function norm(v) {
    v = String(v || "").trim();
    if (!v || /^(none|auto|currentcolor)$/i.test(v) || v.startsWith("url(")) return null;
    if (cache.has(v)) return cache.get(v);
    let r = null;
    let m = v.match(RGB);
    if (m) r = [+m[1], +m[2], +m[3], m[4] == null ? 1 : m[5] ? m[4] / 100 : +m[4]];
    else {
      probe.style.color = "";
      probe.style.color = `color-mix(in srgb, ${v} 100%, transparent)`;
      const c = probe.style.color ? getComputedStyle(probe).color : "";
      if ((m = c.match(SRGB))) r = [m[1] * 255, m[2] * 255, m[3] * 255, m[4] == null ? 1 : +m[4]];
      else if ((m = c.match(RGB))) r = [+m[1], +m[2], +m[3], m[4] == null ? 1 : m[5] ? m[4] / 100 : +m[4]];
    }
    const res = r && r.every(Number.isFinite) ? { hex: "#" + r.slice(0, 3).map(byte).join(""), alpha: Math.round(r[3] * 1000) / 1000 } : null;
    if (!res) notes.push(`unparsed color ${v}`);
    cache.set(v, res);
    return res;
  }
  function selector(e, pseudo, nth) {
    const parts = [];
    let n = e;
    for (let d = 0; n && n.nodeType === 1 && d < 5; d++) {
      let s = n.localName;
      if (n.id) {
        parts.unshift(`${s}#${CSS.escape(n.id)}`);
        break;
      }
      s += [...n.classList].slice(0, 2).map((c) => "." + CSS.escape(c)).join("");
      const p = n.parentElement;
      if (nth && p) {
        const same = [...p.children].filter((c) => c.localName === n.localName);
        if (same.length > 1) s += `:nth-of-type(${same.indexOf(n) + 1})`;
      }
      parts.unshift(s);
      const root = n.getRootNode();
      n = p || (root instanceof ShadowRoot ? root.host : null);
    }
    return parts.join(" > ") + (pseudo || "");
  }
  const is = (e, sel) => {
    try {
      return e.matches(sel);
    } catch {
      return false;
    }
  };
  const control = (e) => is(e, CONTROL);
  const elements = new Map(); // entry key -> the distinct elements it covers, so a repeated walk counts each once
  function entry(kind, e, pseudo, fields) {
    const group = selector(e, pseudo, false);
    const key = `${kind}|${fields.hex || fields.value}|${fields.alpha}|${group}`;
    let r = out.get(key);
    if (!r) {
      out.set(key, (r = { kind, ...fields, sel: selector(e, pseudo, true), group, n: 0, w: 0, h: 0, control: true, text: "", where }));
      elements.set(key, new Set());
    }
    elements.get(key).add(e);
    r.n = elements.get(key).size;
    return r;
  }
  function put(kind, value, e, pseudo, box, text) {
    const c = norm(value);
    if (!c || c.alpha === 0) return;
    const r = entry(kind, e, pseudo, { value: String(value), hex: c.hex, alpha: c.alpha });
    if (pseudo || !control(e)) {
      r.control = false;
      if (box) {
        r.w = Math.max(r.w, Math.round(box.width));
        r.h = Math.max(r.h, Math.round(box.height));
      }
    }
    if (!r.text && text) r.text = text;
  }
  function flag(kind, value, e, pseudo) {
    entry(kind, e, pseudo, { value: String(value), hex: null, alpha: null });
  }
  function tokens(kind, value, e, pseudo, box) {
    if (value && value !== "none") for (const t of value.match(TOKEN) || []) put(kind, t, e, pseudo, box);
  }
  function borders(e, cs, pseudo, box) {
    const seen = new Set();
    for (const s of ["top", "right", "bottom", "left"]) {
      const v = cs.getPropertyValue(`border-${s}-color`);
      if (parseFloat(cs.getPropertyValue(`border-${s}-width`)) > 0 && !/^(none|hidden)$/.test(cs.getPropertyValue(`border-${s}-style`)) && !seen.has(v)) {
        seen.add(v);
        put("border-color", v, e, pseudo, box);
      }
    }
  }
  function ownText(e) {
    for (const n of e.childNodes) if (n.nodeType === 3 && n.textContent.trim()) return n.textContent.trim().replace(/\s+/g, " ").slice(0, 40);
    return "";
  }
  function shown(e) {
    if (e === probe) return null;
    if (e.checkVisibility && !e.checkVisibility({ opacityProperty: true, visibilityProperty: true })) return null;
    const b = e.getBoundingClientRect();
    return b.width > 0 || b.height > 0 ? b : null;
  }
  function boxPaint(e, cs, pseudo, box, text) {
    put("background-color", cs.backgroundColor, e, pseudo, box, text);
    borders(e, cs, pseudo, box);
    if (cs.outlineStyle !== "none" && parseFloat(cs.outlineWidth) > 0) put("outline-color", cs.outlineColor, e, pseudo, box);
    tokens("box-shadow", cs.boxShadow, e, pseudo, box);
    if (text) tokens("text-shadow", cs.textShadow, e, pseudo, box);
    if (/drop-shadow/.test(cs.filter)) tokens("filter", cs.filter, e, pseudo, box);
    if (/gradient/.test(cs.backgroundImage)) tokens("background-image", cs.backgroundImage, e, pseudo, box);
  }
  function pseudoPaint(e, p) {
    const ps = getComputedStyle(e, p);
    if (!ps.content || /^(none|normal)$/.test(ps.content) || ps.display === "none" || ps.visibility === "hidden" || +ps.opacity === 0) return;
    const text = /^(""|'')$/.test(ps.content) ? "" : ps.content.replace(/^["']|["']$/g, "").slice(0, 40) || ps.content;
    const box = { width: parseFloat(ps.width) || 0, height: parseFloat(ps.height) || 0 };
    if (text) put("color", ps.color, e, p, box, text);
    boxPaint(e, ps, p, box, text);
  }
  function paint(e, box) {
    const cs = getComputedStyle(e);
    const svg = e instanceof SVGElement;
    const text = ownText(e);
    if (!svg && (text || is(e, "input, select, textarea, button"))) put("color", cs.color, e, "", box, text);
    boxPaint(e, cs, "", box, text);
    if (text && cs.textDecorationLine !== "none") put("text-decoration-color", cs.textDecorationColor, e, "", box);
    if (parseFloat(cs.getPropertyValue("-webkit-text-stroke-width")) > 0) put("-webkit-text-stroke-color", cs.getPropertyValue("-webkit-text-stroke-color"), e, "", box);
    if (cs.columnRuleStyle !== "none" && parseFloat(cs.columnRuleWidth) > 0) put("column-rule-color", cs.columnRuleColor, e, "", box);
    if (is(e, "input, textarea") || e.isContentEditable) put("caret-color", cs.caretColor, e, "", box);
    if (is(e, FOCUSABLE) || control(e)) put("-webkit-tap-highlight-color", cs.getPropertyValue("-webkit-tap-highlight-color"), e, "", box);
    if (svg && SHAPES.has(e.localName)) {
      if (e.localName !== "line" && !cs.fill.startsWith("url(") && parseFloat(cs.fillOpacity) > 0) put("fill", cs.fill, e, "", box, text);
      if (!cs.stroke.startsWith("url(") && parseFloat(cs.strokeWidth) > 0 && parseFloat(cs.strokeOpacity) > 0) put("stroke", cs.stroke, e, "", box);
    }
    if (is(e, NATIVE) && cs.appearance !== "none" && cs.accentColor === "auto") flag("accent-color", "auto", e, "");
    if (is(e, "input[placeholder], textarea[placeholder]") && !e.value) put("placeholder", getComputedStyle(e, "::placeholder").color, e, "::placeholder", box);
    if (cs.display === "list-item" && cs.listStyleType !== "none") put("marker", getComputedStyle(e, "::marker").color, e, "::marker", box);
    if (is(e, ":modal") || is(e, ":popover-open")) {
      const view = { width: innerWidth, height: innerHeight };
      put("backdrop", getComputedStyle(e, "::backdrop").backgroundColor, e, "::backdrop", view);
      tokens("backdrop", getComputedStyle(e, "::backdrop").backgroundImage, e, "::backdrop", view);
    }
    pseudoPaint(e, "::before");
    pseudoPaint(e, "::after");
  }
  function every(root) {
    const list = root.nodeType === 1 ? [root] : [];
    (function walk(r) {
      for (const e of r.querySelectorAll("*")) {
        list.push(e);
        if (e.shadowRoot) walk(e.shadowRoot);
      }
    })(root);
    return list;
  }
  function walk(root) {
    for (const e of every(root)) {
      const b = shown(e);
      if (b) paint(e, b);
    }
    // Paint servers draw only through the shapes that use them, so they count while their SVG shows.
    for (const [tag, kind, prop] of [["stop", "stop-color", "stopColor"], ["feFlood", "flood-color", "floodColor"],
      ["feDropShadow", "flood-color", "floodColor"], ["feDiffuseLighting", "lighting-color", "lightingColor"],
      ["feSpecularLighting", "lighting-color", "lightingColor"]]) {
      for (const s of (root.getElementsByTagNameNS ? root : document).getElementsByTagNameNS(SVG_NS, tag)) {
        if (s.ownerSVGElement && shown(s.ownerSVGElement)) put(kind, getComputedStyle(s)[prop], s, "", null);
      }
    }
  }
  const frame = () => new Promise((r) => requestAnimationFrame(() => setTimeout(r, 0)));

  if (mode === "walk") {
    walk(document);
    flag("color-scheme", getComputedStyle(document.documentElement).colorScheme || "normal", document.documentElement, "");
  } else if (mode === "focus") {
    const list = every(document).filter((e) => is(e, FOCUSABLE) && shown(e));
    if (list.length > max) notes.push(`focus pass: ${list.length} focusable elements, the first ${max} checked`);
    for (const e of list.slice(0, max)) {
      e.focus({ focusVisible: true, preventScroll: true });
      if (document.activeElement === e) paint(e, shown(e) || { width: 0, height: 0 });
    }
    document.activeElement?.blur?.();
  } else if (mode === "click") {
    const list = every(document).filter((e) => is(e, CLICKABLE) && !is(e, "[type=submit], [download], a") && shown(e));
    const stop = performance.now() + 60000;
    let done = 0;
    for (const e of list.slice(0, max)) {
      if (!e.isConnected || !shown(e)) continue;
      if (performance.now() > stop) {
        notes.push(`click pass: stopped after 60 s, ${done} of ${list.length} controls clicked`);
        break;
      }
      // An SVG shape acting as a button has no click(); a dispatched click reaches the same listeners.
      if (typeof e.click === "function") e.click();
      else e.dispatchEvent(new MouseEvent("click", { bubbles: true, cancelable: true, view: window }));
      done++;
      await frame();
      walk(document);
    }
    if (list.length > max) notes.push(`click pass: ${list.length} controls, the first ${max} clicked`);
  } else if (mode === "dialog") {
    for (const d of document.querySelectorAll("dialog")) {
      const opened = !d.open;
      try {
        if (opened) d.showModal();
        await frame();
        walk(d);
      } catch (err) {
        notes.push(`dialog ${selector(d, "", true)}: ${err.message}`);
      }
      if (opened) d.close();
    }
    for (const p of document.querySelectorAll("[popover]")) {
      const opened = !is(p, ":popover-open");
      try {
        if (opened) p.showPopover();
        await frame();
        walk(p);
      } catch (err) {
        notes.push(`popover ${selector(p, "", true)}: ${err.message}`);
      }
      if (opened) p.hidePopover();
    }
  } else if (mode === "meta") {
    for (const m of document.querySelectorAll("meta[name]")) {
      const name = m.name.toLowerCase();
      if (name === "theme-color" || name === "msapplication-tilecolor") put(name, m.content, m, m.media ? `[media="${m.media}"]` : "", null);
      if (name === "color-scheme") flag("meta color-scheme", m.content, m, "");
      if (name === "apple-mobile-web-app-status-bar-style") flag("apple-status-bar", m.content, m, "");
    }
    for (const link of document.querySelectorAll("link[rel~=manifest i]")) {
      try {
        const res = await fetch(link.href);
        const j = await res.json();
        for (const k of ["theme_color", "background_color"]) if (j[k]) put(`manifest ${k}`, j[k], link, "", null);
      } catch (err) {
        notes.push(`manifest ${link.getAttribute("href")}: ${err.message}`);
      }
    }
  } else if (mode === "media") {
    for (const v of document.querySelectorAll("video")) extra.videos.push({ sel: selector(v, "", true), poster: v.poster || "", src: v.currentSrc || v.src || "" });
    // Last on purpose: asking a fresh canvas for WebGL creates a context. A canvas that already holds a 2D one gives null.
    for (const c of document.querySelectorAll("canvas")) {
      let gl = null;
      try {
        gl = c.getContext("webgl2") || c.getContext("webgl");
      } catch {
        gl = null;
      }
      const row = { sel: selector(c, "", true), w: c.width, h: c.height, context: gl ? (gl instanceof WebGL2RenderingContext ? "webgl2" : "webgl") : "2d or none" };
      if (gl) {
        const [r, g, b, a] = gl.getParameter(gl.COLOR_CLEAR_VALUE);
        const alpha = gl.getContextAttributes().alpha ? a : 1;
        row.clear = [r, g, b, a];
        put("webgl-clear", `rgba(${r * 255}, ${g * 255}, ${b * 255}, ${alpha})`, c, "", c.getBoundingClientRect());
      }
      extra.canvases.push(row);
    }
  }
  probe.remove();
  return { entries: [...out.values()], notes: [...new Set(notes)], extra };
}

function safeDecode(s) {
  try {
    return decodeURIComponent(s);
  } catch {
    return null;
  }
}

async function settle(page, url) {
  await page.goto(url, { waitUntil: "load", timeout: 60000 });
  await page.waitForLoadState("networkidle", { timeout: 15000 }).catch(() => {});
  // Scroll through once so lazy images and observers fire, then back to the top.
  await page.evaluate(async () => {
    for (let y = 0; y < document.documentElement.scrollHeight; y += innerHeight) {
      scrollTo(0, y);
      await new Promise((r) => setTimeout(r, 60));
    }
    scrollTo(0, 0);
    const wait = [...document.images].filter((i) => !i.complete).map((i) => i.decode().catch(() => null));
    await Promise.race([Promise.all(wait), new Promise((r) => setTimeout(r, 10000))]);
    if (document.fonts) await document.fonts.ready;
  });
  await page.waitForLoadState("networkidle", { timeout: 15000 }).catch(() => {});
}

async function shoot(page, dir, name, width) {
  const [w, h] = await page.evaluate(() => [document.documentElement.scrollWidth, document.documentElement.scrollHeight]);
  const files = [];
  for (let y = 0, i = 1; y < h; y += STRIP, i++) {
    const file = path.join(dir, `${name}-${width}${h > STRIP ? `-${i}` : ""}.png`);
    await page.screenshot({ path: file, fullPage: true, animations: "disabled", caret: "hide",
      clip: { x: 0, y, width: Math.max(width, w), height: Math.min(STRIP, h - y) } });
    files.push(path.basename(file));
  }
  return { files, overflow: w > width ? w : 0 };
}

async function loadPlaywright() {
  try {
    return await import("playwright");
  } catch (err) {
    throw new Infra(`Playwright is not installed: run npm ci in tools/render-audit (${err.code || err.message})`);
  }
}

// Every page at every width; returns the path of colors.json.
async function audit({ site, base, out, port, notes, pages, label }) {
  const { chromium } = await loadPlaywright();
  const shots = path.join(out, "shots");
  fs.rmSync(shots, { recursive: true, force: true });
  fs.mkdirSync(shots, { recursive: true });
  const server = await serve(site, base, port);
  const origin = `http://127.0.0.1:${server.address().port}`;
  const browser = await chromium.launch();
  const merged = new Map();
  const records = [];
  const media = [];
  const refused = new Set();
  const unchecked = []; // a page or frame the audit could not read: never reported clean
  const add = (pageRel, result) => {
    for (const e of result.entries) {
      const key = `${pageRel}|${e.kind}|${e.hex || e.value}|${e.alpha}|${e.group}`;
      const m = merged.get(key);
      if (!m) merged.set(key, { page: pageRel, ...e, where: [e.where] });
      else {
        if (!m.where.includes(e.where)) m.where.push(e.where);
        m.n = Math.max(m.n, e.n);
        m.w = Math.max(m.w, e.w);
        m.h = Math.max(m.h, e.h);
        m.control = m.control && e.control;
        m.text = m.text || e.text;
      }
    }
    for (const n of result.notes) notes.push(`${pageRel}: ${n}`);
  };
  try {
    for (const rel of pages) {
      const url = origin + base + rel.split("/").map(encodeURIComponent).join("/");
      const rec = { page: rel, errors: [], missing: [], shots: [] };
      records.push(rec);
      for (const width of WIDTHS) {
        const context = await browser.newContext({ viewport: { width, height: HEIGHT }, deviceScaleFactor: 1, colorScheme: "light" });
        await context.route("**/*", (route) => {
          const u = route.request().url();
          if (u.startsWith(origin + "/")) return route.continue();
          if (u.startsWith(PROD)) {
            const file = fileFor(site, safeDecode(u.slice(PROD.length).split(/[?#]/)[0]));
            return file ? route.fulfill({ path: file }) : route.fulfill({ status: 404, body: "not found" });
          }
          refused.add(new URL(u).origin);
          return route.abort("blockedbyclient");
        });
        const page = await context.newPage();
        context.on("page", (p) => p !== page && p.close().catch(() => {}));
        page.on("console", (m) => m.type() === "error" && rec.errors.push(`${width} px: ${m.text()}`));
        page.on("pageerror", (e) => rec.errors.push(`${width} px: ${e.message}`));
        page.on("response", (r) => r.status() >= 400 && r.url().startsWith(origin) && rec.missing.push(`${r.status()} ${r.url().slice(origin.length)}`));
        page.on("dialog", (d) => d.dismiss().catch(() => {}));
        // One pass in the page, or in a frame with that frame named in front of each selector.
        const pass = async (args, frame = page.mainFrame(), label = "") => {
          try {
            const res = await frame.evaluate(inPage, { max: 0, ...args });
            if (label) for (const e of res.entries) [e.sel, e.group] = [`${label} ${e.sel}`, `${label} ${e.group}`];
            add(rel, res);
            return res;
          } catch (err) {
            notes.push(`${rel}: ${args.mode} pass${label ? ` in ${label}` : ""} at ${width} px failed: ${err.message.split("\n")[0]}`);
            if (args.mode === "walk") unchecked.push(`${rel}${label ? ` ${label}` : ""}: walk at ${args.where} failed`);
            if (page.url() !== url) await settle(page, url).catch(() => {});
            return null;
          }
        };
        // The frames pass (#98): every frame below the page, nested ones too, walked light and dark, focused, its
        // dialogs opened and its canvases read, as the page is. Clicks stay in the page, so a frame never navigates it.
        const frames = async () => {
          const list = page.frames().filter((f) => f !== page.mainFrame());
          for (const [i, f] of list.entries()) {
            const label = `iframe#${i + 1}(${f.name() || f.url().replace(origin + base, "")}) >>>`;
            await pass({ mode: "walk", where: `${width} light frame` }, f, label);
            await page.emulateMedia({ colorScheme: "dark" });
            await pass({ mode: "walk", where: `${width} dark frame` }, f, label);
            await page.emulateMedia({ colorScheme: "light" });
            await pass({ mode: "focus", where: `${width} focus frame`, max: MAX_FOCUS }, f, label);
            await pass({ mode: "dialog", where: `${width} dialog frame` }, f, label);
            await pass({ mode: "media", where: `${width} light frame` }, f, label);
          }
          return list.length;
        };
        try {
          await settle(page, url);
          try {
            const shot = await shoot(page, shots, rel.replace(/\.html?$/i, "").replace(/[^\w.-]+/g, "_"), width);
            rec.shots.push(...shot.files);
            if (shot.overflow) notes.push(`${rel}: ${shot.overflow} px wide at ${width} px (sideways scroll)`);
          } catch (err) {
            notes.push(`${rel}: no screenshot at ${width} px: ${err.message.split("\n")[0]}`);
          }
          await pass({ mode: "walk", where: `${width} light` });
          await page.emulateMedia({ colorScheme: "dark" });
          await pass({ mode: "walk", where: `${width} dark` });
          await page.emulateMedia({ colorScheme: "light" });
          await pass({ mode: "meta", where: `${width} light` });
          await pass({ mode: "focus", where: `${width} focus`, max: MAX_FOCUS });
          if (width === WIDTHS[WIDTHS.length - 1]) await pass({ mode: "click", where: `${width} click`, max: MAX_CLICKS });
          await pass({ mode: "dialog", where: `${width} dialog` });
          const m = await pass({ mode: "media", where: `${width} light` });
          if (m && width === WIDTHS[0]) media.push({ page: rel, ...m.extra });
          const n = await frames();
          if (n && width === WIDTHS[0]) console.log(`render-audit: ${rel}: ${n} frame(s) walked`);
        } catch (err) {
          notes.push(`${rel}: could not load at ${width} px: ${err.message.split("\n")[0]}`);
          unchecked.push(`${rel}: did not load at ${width} px`);
        }
        await context.close();
        console.log(`render-audit: ${rel} at ${width} px: ${merged.size} colors so far`);
      }
      rec.errors = [...new Set(rec.errors)];
      rec.missing = [...new Set(rec.missing)];
      for (const e of rec.errors) notes.push(`${rel}: console error: ${e}`);
      for (const e of rec.missing) notes.push(`${rel}: ${e}`);
    }
  } finally {
    await browser.close();
    server.close();
  }
  // Video posters are pictures the page shows before a clip plays: copy each beside the screenshots for the raster test.
  for (const m of media) {
    for (const v of m.videos) {
      if (!v.poster) {
        notes.push(`${m.page}: ${v.sel} has no poster`);
        continue;
      }
      const local = v.poster.startsWith(origin + base) ? v.poster.slice((origin + base).length) : v.poster.startsWith(PROD) ? v.poster.slice(PROD.length) : null;
      const file = local == null ? null : fileFor(site, safeDecode(local.split(/[?#]/)[0]));
      if (file) fs.copyFileSync(file, path.join(shots, `poster-${path.basename(file)}`));
      else notes.push(`${m.page}: ${v.sel} poster ${v.poster} is not in the site`);
    }
  }
  for (const o of refused) notes.push(`request to another host refused: ${o}`);
  const entries = [...merged.values()].sort((a, b) => `${a.page}|${a.kind}|${a.hex}|${a.group}`.localeCompare(`${b.page}|${b.kind}|${b.hex}|${b.group}`));
  const file = path.join(out, "colors.json");
  fs.writeFileSync(file, JSON.stringify({ version: 1, generated: new Date().toISOString(), site: label, base,
    widths: WIDTHS, pages: records, media, notes: [...new Set(notes)], entries }, null, 1) + "\n");
  console.log(`render-audit: ${entries.length} colors from ${pages.length} page(s) in ${path.relative(ROOT, file)}`);
  console.log(`render-audit: ${fs.readdirSync(shots).length} screenshot and poster file(s) in ${path.relative(ROOT, shots)}`);
  return { file, unchecked };
}

// Run judge.py; a page or frame the audit could not read makes the run "could not check" (3), whatever judge says.
function verdict({ file, unchecked }, block) {
  const rc = judge(file, block);
  for (const u of unchecked) console.log(`render-audit: could not check: ${u}`);
  return unchecked.length ? 3 : rc;
}

function judge(file, block) {
  const r = spawnSync("python3", ["-I", path.join(HERE, "judge.py"), file, ...(block ? ["--block"] : [])], { stdio: "inherit" });
  return r.status ?? 3;
}

// The self-test: each row is a sample in fixtures/bad.html and the rule the audit must raise for it.
const EXPECT = [
  ["color", "p#plain", ["black"], "browser-default text"],
  ["fill", "path#bare", ["black"], "SVG-default fill"],
  ["backdrop", "dialog#modal::backdrop", ["black"], "the browser's dialog backdrop"],
  ["color", "dialog#modal", ["black"], "dialog text, read only once the dialog opens"],
  ["color", "button#native", ["black"], "form-control system text"],
  ["background-color", "button#native", ["grey"], "form-control system face"],
  ["border-color", "hr#rule", ["grey"], "the browser's rule"],
  ["placeholder", "input#name::placeholder", ["grey", "black"], "the browser's placeholder"],
  ["accent-color", "input#tick", ["system"], "a native checkbox in system colors"],
  ["box-shadow", "div#shadow", ["black"], "a black shadow at 20%"],
  ["background-color", "div#band", ["ground"], "a mid-blue band as a ground"],
  ["color", "p#darkonly", ["floor"], "near-black only when dark is preferred"],
  ["background-color", "div#late", ["floor"], "near-black shown only after a click"],
  ["background-color", "div#late2", ["floor"], "near-black shown only after clicking an SVG shape"],
  ["theme-color", "meta", ["black"], "a black theme-color"],
  ["manifest background_color", "link", ["floor"], "a near-black manifest color"],
  ["color-scheme", "html", ["scheme"], "no color-scheme: only light"],
  ["color", "p#inframe", ["black"], "browser-default text inside an iframe, read by the frames pass"],
];

async function selfTest(opts) {
  const site = path.join(HERE, "fixtures");
  const out = path.join(opts.out, "self-test");
  fs.rmSync(out, { recursive: true, force: true });
  fs.mkdirSync(out, { recursive: true });
  const notes = [];
  const { file, unchecked } = await audit({ site, base: BASE, out, port: opts.port, notes, pages: ["bad.html", "clean.html"], label: "fixtures/" });
  const rc = verdict({ file, unchecked }, false);
  if (rc !== 0) return rc === 1 ? 1 : 3;
  const found = JSON.parse(fs.readFileSync(path.join(out, "findings.json"), "utf8")).findings;
  const colors = JSON.parse(fs.readFileSync(file, "utf8"));
  const errors = [];
  const rows = [...EXPECT];
  const gl = colors.media.find((m) => m.page === "bad.html")?.canvases.find((c) => c.sel === "canvas#gl");
  if (gl && gl.clear && gl.clear[3] === 1) rows.push(["webgl-clear", "canvas#gl", ["black"], "a WebGL canvas cleared to opaque black"]);
  else console.log("render-audit self-test: NOTE: no WebGL in this browser, so the clear-color sample was not checked");
  for (const [kind, sel, rules, why] of rows) {
    const hit = found.find((f) => f.page === "bad.html" && f.kind === kind && f.sel.includes(sel) && f.rules.some((r) => rules.includes(r)));
    console.log(`render-audit self-test: ${hit ? "caught" : "MISSED"}: ${why} (${kind} on ${sel})`);
    if (!hit) errors.push(why);
  }
  for (const f of found.filter((x) => x.page === "clean.html")) errors.push(`clean page raised ${f.rules.join(",")}: ${f.kind} ${f.hex || f.value} on ${f.sel}`);
  for (const e of errors) console.log(`render-audit self-test: ${e}`);
  console.log(`render-audit self-test: ${errors.length ? `FAIL (${errors.length})` : "pass"} (${rows.length} bad samples, 1 clean page)`);
  return errors.length ? 1 : 0;
}

async function main(argv) {
  let opts;
  try {
    opts = parseArgs(argv);
  } catch (err) {
    if (err instanceof Usage) {
      console.error(err.message);
      return 2;
    }
    throw err;
  }
  let work = null;
  let made = [];
  try {
    if (opts.selfTest) return await selfTest(opts);
    const notes = [];
    let site = opts.site;
    let label = site;
    if (!site) {
      ({ site, work, made } = assemble(notes));
      label = `pages.yml "${STEP}"`;
    } else if (!fs.existsSync(site)) throw new Usage(`no such site folder: ${site}`);
    const pages = listPages(site);
    if (!pages.length) throw new Infra(`no HTML pages in ${site}`);
    console.log(`render-audit: ${pages.length} page(s): ${pages.join(", ")}`);
    fs.mkdirSync(opts.out, { recursive: true });
    return verdict(await audit({ site: fs.realpathSync(site), base: opts.base, out: opts.out, port: opts.port, notes, pages, label }), opts.block);
  } catch (err) {
    if (err instanceof Usage) {
      console.error(err.message);
      return 2;
    }
    console.log(`render-audit: could not check: ${err instanceof Infra ? err.message : err.stack || err}`);
    return 3;
  } finally {
    if (work) {
      // Unlink the links into the repo first, so removing the scratch folder can never reach the repo's files.
      for (const name of fs.readdirSync(work)) if (fs.lstatSync(path.join(work, name)).isSymbolicLink()) fs.unlinkSync(path.join(work, name));
      fs.rmSync(work, { recursive: true, force: true });
    }
    removeMade(made);
  }
}

process.exitCode = await main(process.argv.slice(2));
setTimeout(() => process.exit(), 5000).unref(); // a stray socket must not hold the run open
