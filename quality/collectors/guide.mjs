// The brand's own collector for the Guide tab (Git Crafter quality/collectors/README.md, the contract).
//   quality      guide.core_issues             required shell files, manifest/brand.json validity, no dark scheme
//   speed        guide.judge_selftest_seconds  median seconds of python3 -I tools/render-audit/judge.py --self-test
//   consumption  guide.shell_bytes             raw bytes of core shell files under guide/public/
import { spawnSync } from "node:child_process";
import { existsSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { gzipSync } from "node:zlib";

export const area = "guide";

const ISSUES = "guide.core_issues";
const SPEED = "guide.judge_selftest_seconds";
const BYTES = "guide.shell_bytes";
const TIMEOUT_MS = 120_000;
const REQUIRED_FILES = ["index.html", "404.html", "guide.css", "guide.js", "turntable.js", "manifest.webmanifest"];
const SHELL_FILES = ["index.html", "guide.css", "guide.js", "turntable.js", "manifest.webmanifest"];
const REQUIRED_BRAND_KEYS = ["color", "type", "voice", "words", "downloads"];

/** Settings with defaults matching quality/targets/guide.json. */
export function settingsOf(params = {}) {
  const whole = (v, d) => (Number.isInteger(Number(v)) && Number(v) > 0 ? Number(v) : d);
  return {
    python: params.python || "python3",
    script: params.script || "tools/render-audit/judge.py",
    guide_dir: params.guide_dir || "guide/public",
    brand_json: params.brand_json || "dist/brand.json",
    runs: whole(params.runs, 3),
  };
}

function runOnce(cmd, args, cwd) {
  const started = process.hrtime.bigint();
  const r = spawnSync(cmd, args, { cwd, encoding: "utf8", timeout: TIMEOUT_MS, maxBuffer: 16 * 1024 * 1024 });
  const seconds = Number(process.hrtime.bigint() - started) / 1e9;
  return { status: r.status, stdout: r.stdout ?? "", stderr: r.stderr ?? "", error: r.error ?? null, seconds };
}

const round = (x, places) => Math.round(x * 10 ** places) / 10 ** places;
const lastLine = (r) => (r.stdout.trim() || r.stderr.trim()).split("\n").pop() || "no output";
const failed = (r, what) => (r.error ? `${what} did not run: ${r.error.code ?? r.error.message}` : `${what} exited ${r.status ?? "on a signal"}: ${lastLine(r)}`);
const unread = (id, reason, source) => ({ [id]: { could_not_check: reason, source } });

function checkCore(cfg, root, now) {
  const source = `check of ${cfg.guide_dir}/ and ${cfg.brand_json} as checked out`;
  if (!existsSync(join(root, cfg.guide_dir))) return unread(ISSUES, `could not read ${cfg.guide_dir}: ENOENT`, source);

  const findings = [];
  for (const f of REQUIRED_FILES) {
    if (!existsSync(join(root, cfg.guide_dir, f))) findings.push(`missing ${f}`);
  }

  const manifestPath = join(root, cfg.guide_dir, "manifest.webmanifest");
  if (existsSync(manifestPath)) {
    try {
      const m = JSON.parse(readFileSync(manifestPath, "utf8"));
      if (!m?.name || !Array.isArray(m?.icons) || !m.icons.length) findings.push("invalid manifest.webmanifest");
    } catch {
      findings.push("unparseable manifest.webmanifest");
    }
  }

  const brandPath = join(root, cfg.brand_json);
  if (!existsSync(brandPath)) {
    findings.push(`missing ${cfg.brand_json}`);
  } else {
    try {
      const b = JSON.parse(readFileSync(brandPath, "utf8"));
      for (const k of REQUIRED_BRAND_KEYS) {
        if (!(k in (b ?? {}))) findings.push(`brand.json missing ${k}`);
      }
    } catch {
      findings.push("unparseable brand.json");
    }
  }

  for (const f of ["guide.css", "index.html"]) {
    const abs = join(root, cfg.guide_dir, f);
    if (existsSync(abs)) {
      const text = readFileSync(abs, "utf8");
      if (/prefers-color-scheme\s*:\s*dark/i.test(text)) findings.push(`dark media query in ${f}`);
    }
  }

  const detail = findings.map((label) => ({ label, value: 1, unit: "issue" }));
  return { [ISSUES]: { value: findings.length, detail, source, read_at: now() } };
}

function checkSpeed(cfg, root, run, now) {
  const what = `${cfg.python} -I ${cfg.script} --self-test`;
  const source = `median seconds of ${cfg.runs} run(s) of ${what}`;
  const runs = [];
  for (let i = 0; i < cfg.runs; i++) {
    const r = run(cfg.python, ["-I", cfg.script, "--self-test"], root);
    runs.push(r);
    if (r.error || ![0, 1].includes(r.status)) break;
  }
  const bad = runs.find((r) => r.error || ![0, 1].includes(r.status));
  if (bad) return unread(SPEED, failed(bad, what), source);
  const times = runs.map((r) => r.seconds).sort((a, b) => a - b);
  const median = (times[Math.floor((times.length - 1) / 2)] + times[Math.ceil((times.length - 1) / 2)]) / 2;
  const detail = runs.map((r, i) => ({ label: `run ${i + 1}`, value: round(r.seconds, 3), unit: "s" }));
  return { [SPEED]: { value: round(median, 3), detail, source, read_at: now() } };
}

function checkShellBytes(cfg, root, now) {
  const source = `raw bytes of five core shell files in ${cfg.guide_dir}/ as checked out`;
  let total = 0;
  const detail = [];
  for (const f of SHELL_FILES) {
    try {
      const buf = readFileSync(join(root, cfg.guide_dir, f));
      total += buf.length;
      detail.push({ label: `${f} (raw / ${gzipSync(buf).length} B gzip)`, value: buf.length, unit: "bytes" });
    } catch (err) {
      return unread(BYTES, `could not read ${cfg.guide_dir}/${f}: ${err.code ?? err.message}`, source);
    }
  }
  return { [BYTES]: { value: total, detail, source, read_at: now() } };
}

/** The Guide tab's three readings. run and now are seams for the tests. */
export async function collect({ root = process.cwd(), params = {}, run = runOnce, now = () => new Date().toISOString() } = {}) {
  const cfg = settingsOf(params);
  const guard = (fn, id) => {
    try {
      return fn();
    } catch (err) {
      return unread(id, `guide collector: ${err?.name ?? "Error"}: ${err?.message ?? err}`, "quality/collectors/guide.mjs");
    }
  };
  return { ...guard(() => checkCore(cfg, root, now), ISSUES), ...guard(() => checkSpeed(cfg, root, run, now), SPEED), ...guard(() => checkShellBytes(cfg, root, now), BYTES) };
}
