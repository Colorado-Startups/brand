#!/usr/bin/env node
// The Tailwind exports compile (unit U11, decision 95). dist/tokens.tailwind.css goes through Tailwind v4 and
// dist/tailwind.preset.js through Tailwind v3, each pinned in package.json. A page that uses every brand color as
// bg-, text- and border- classes must compile to those exact values; Tailwind's default black and dark greys must not
// compile at all; and each [data-region] block must set the region colors.
//
//   node check.mjs     compile both, check, write out/ (the sample page, both inputs and outputs, summary.json)
//
// The names and values come from the two built files, so this adds no second list. Exit: 0 pass, 1 a finding, 3 could
// not run (packages missing: run npm install here first). Cloud only (decision 16): gh workflow run cloud-test.yml
// --ref <branch> -f script=tailwind-exports, which runs npm install first (.github/cloud-test.json).
import { spawnSync } from "node:child_process";
import fs from "node:fs";
import { createRequire } from "node:module";
import path from "node:path";
import { fileURLToPath } from "node:url";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(HERE, "..", "..");
const OUT = path.join(HERE, "out");
const V4_FILE = path.join(ROOT, "dist", "tokens.tailwind.css");
const V3_FILE = path.join(ROOT, "dist", "tailwind.preset.js");
const require = createRequire(import.meta.url);
// Built from parts, so this file never holds a class tools/check_ink.py bans.
const BANNED = ["black", "gray-900", "slate-950", "zinc-800", "neutral-900"].flatMap((c) => ["bg-" + c, "text-" + c]);
const findings = [];
const find = (msg) => findings.push(msg);

function bin(pkg, name) {
  const dir = path.join(HERE, "node_modules", pkg);
  const meta = JSON.parse(fs.readFileSync(path.join(dir, "package.json"), "utf8"));
  const rel = typeof meta.bin === "string" ? meta.bin : meta.bin[name];
  return { file: path.join(dir, rel), version: meta.version };
}

function run(label, file, args) {
  const r = spawnSync(process.execPath, [file, ...args], { cwd: HERE, encoding: "utf8" });
  if (r.status !== 0) find(`${label} exited ${r.status}: ${(r.stderr || "").trim().slice(0, 600)}`);
  return r;
}

const cssEscape = (cls) => cls.replace(/[/.:]/g, (c) => "\\" + c); // the selector as Tailwind writes it
const reEscape = (s) => s.replace(/[.*+?^${}()|[\]\\/]/g, "\\$&");
// The declarations of one class's rule in the output, or null when the class did not compile.
const rule = (css, cls) => {
  const m = css.match(new RegExp("\\." + reEscape(cssEscape(cls)) + "\\s*\\{([^}]*)\\}"));
  return m ? m[1] : null;
};
const rgb = (hex) => [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16)).join(" ");

function main() {
  let v4bin, v3bin;
  try {
    v4bin = bin("@tailwindcss/cli", "tailwindcss");
    v3bin = bin("tailwindcss3", "tailwindcss");
  } catch (err) {
    console.error(`tailwind-check: packages missing (${err.message}); run npm install in tools/tailwind-check`);
    return 3;
  }
  fs.rmSync(OUT, { recursive: true, force: true });
  fs.mkdirSync(path.join(OUT, "sample"), { recursive: true });
  fs.mkdirSync(path.join(OUT, "css"), { recursive: true });

  // The names and values, read from the built files.
  const v4src = fs.readFileSync(V4_FILE, "utf8");
  const theme = v4src.match(/^@theme \{\n([\s\S]*?)^\}/m)[1];
  const v4colors = Object.fromEntries([...theme.matchAll(/^ {2}--color-([a-z0-9-]+): (#[0-9A-F]{6});$/gm)].map((m) => [m[1], m[2]]));
  const regions = Object.fromEntries([...v4src.matchAll(/^\[data-region="([a-z-]+)"\] \{\n([\s\S]*?)^\}/gm)].map((m) => [m[1], m[2]]));
  const preset = require(V3_FILE);
  const v3colors = {};
  for (const [k, v] of Object.entries(preset.theme.colors)) {
    if (typeof v === "string") v3colors[k] = v;
    else for (const [s, hx] of Object.entries(v)) v3colors[`${k}-${s}`] = hx;
  }
  const names = [...new Set([...Object.keys(v4colors), ...Object.keys(v3colors)])];
  const classes = names.flatMap((n) => [`bg-${n}`, `text-${n}`, `border-${n}`]).concat(["bg-navy/50", "text-link/75"]);
  fs.writeFileSync(path.join(OUT, "sample", "sample.html"),
    `<!doctype html><title>Tailwind sample</title>\n<div class="${classes.join(" ")}"></div>\n<div class="${BANNED.join(" ")}"></div>\n` +
    Object.keys(regions).map((r) => `<section data-region="${r}" class="bg-region-fill text-on-region-fill"></section>`).join("\n") + "\n");

  // Tailwind v4: the brand file after the framework, sources from the sample only.
  const v4in = path.join(OUT, "css", "v4.in.css");
  fs.writeFileSync(v4in, `@import "tailwindcss" source(none);\n@import "${path.relative(path.dirname(v4in), V4_FILE)}";\n` +
    `@source "${path.relative(path.dirname(v4in), path.join(OUT, "sample"))}";\n`);
  run("Tailwind v4", v4bin.file, ["-i", v4in, "-o", path.join(OUT, "css", "v4.css")]);
  const v4 = fs.existsSync(path.join(OUT, "css", "v4.css")) ? fs.readFileSync(path.join(OUT, "css", "v4.css"), "utf8") : "";
  let v4ok = 0;
  for (const [n, hx] of Object.entries(v4colors)) {
    const body = rule(v4, `bg-${n}`);
    const value = new RegExp(`--color-${n}:\\s*${hx}\\b`, "i").test(v4);
    if (!body || !body.includes(`var(--color-${n})`) || !value) find(`v4: bg-${n} did not compile to ${hx}`);
    else v4ok += 1;
  }
  for (const cls of BANNED) if (rule(v4, cls) !== null) find(`v4: ${cls} compiled; the default palette should be gone`);
  for (const [r, block] of Object.entries(regions)) {
    if (!v4.includes(`[data-region="${r}"]`)) find(`v4: the ${r} block is missing from the output`);
    for (const m of block.matchAll(/--color-([a-z-]+): (#[0-9A-F]{6});/g)) {
      if (!new RegExp(`\\[data-region="${r}"\\]\\s*\\{[^}]*--color-${m[1]}:\\s*${m[2]}`, "i").test(v4)) find(`v4: ${r} does not set --color-${m[1]} to ${m[2]}`);
    }
  }
  if (rule(v4, "bg-navy/50") === null) find("v4: the opacity modifier bg-navy/50 did not compile");

  // Tailwind v3: the preset in a config that reads the sample only.
  const config = path.join(OUT, "css", "tailwind.config.cjs");
  fs.writeFileSync(config, `module.exports = { presets: [require(${JSON.stringify(V3_FILE)})], ` +
    `content: [${JSON.stringify(path.join(OUT, "sample", "sample.html"))}] };\n`);
  const v3in = path.join(OUT, "css", "v3.in.css");
  fs.writeFileSync(v3in, "@tailwind base;\n@tailwind components;\n@tailwind utilities;\n");
  run("Tailwind v3", v3bin.file, ["-c", config, "-i", v3in, "-o", path.join(OUT, "css", "v3.css")]);
  const v3 = fs.existsSync(path.join(OUT, "css", "v3.css")) ? fs.readFileSync(path.join(OUT, "css", "v3.css"), "utf8") : "";
  let v3ok = 0;
  for (const [n, value] of Object.entries(v3colors)) {
    const body = rule(v3, `bg-${n}`);
    const want = /^#[0-9A-F]{6}$/.test(value) ? rgb(value) : value;
    if (!body || !body.includes(want)) find(`v3: bg-${n} did not compile to ${value}`);
    else v3ok += 1;
  }
  for (const cls of BANNED) if (rule(v3, cls) !== null) find(`v3: ${cls} compiled; the default palette should be gone`);
  for (const [sel, vars] of Object.entries(preset.plugins ? requireBase(preset) : {})) {
    for (const [k, hx] of Object.entries(vars)) {
      if (!new RegExp(`${reEscape(sel)}\\s*\\{[^}]*${reEscape(k)}:\\s*${reEscape(hx)}`, "i").test(v3)) find(`v3: ${sel} does not set ${k} to ${hx}`);
    }
  }
  if (!(rule(v3, "bg-navy/50") || "").includes("0 25 112")) find("v3: the opacity modifier bg-navy/50 did not compile");

  // No lockfile is committed (tools/README.md says why), so out/ keeps the one this run resolved.
  const lock = path.join(HERE, "package-lock.json");
  if (fs.existsSync(lock)) fs.copyFileSync(lock, path.join(OUT, "package-lock.json"));
  const summary = {
    tailwind_v4: v4bin.version, tailwind_v3: v3bin.version,
    v4: { colors: Object.keys(v4colors).length, compiled: v4ok, bytes: v4.length },
    v3: { colors: Object.keys(v3colors).length, compiled: v3ok, bytes: v3.length },
    regions: Object.keys(regions), banned_checked: BANNED.length, findings,
  };
  fs.writeFileSync(path.join(OUT, "summary.json"), JSON.stringify(summary, null, 2) + "\n");
  console.log(`tailwind-check: Tailwind ${v4bin.version}: ${v4ok} of ${Object.keys(v4colors).length} colors compiled; ` +
    `Tailwind ${v3bin.version}: ${v3ok} of ${Object.keys(v3colors).length}; ${BANNED.length} banned classes checked; ` +
    `${Object.keys(regions).length} region blocks`);
  for (const f of findings) console.log("tailwind-check:", f);
  console.log("tailwind-check:", findings.length ? `FAIL (${findings.length})` : "pass");
  return findings.length ? 1 : 0;
}

// The preset's plugin sets its region blocks through addBase; call it with a stand-in to read what it adds.
function requireBase(preset) {
  const base = {};
  for (const plugin of preset.plugins) plugin({ addBase: (obj) => Object.assign(base, obj) });
  return base;
}

process.exit(main());
