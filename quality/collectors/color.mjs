// The brand's own collector for the Color tab (Git Crafter quality/collectors/README.md, the contract).
// Three readings, one per kind, all of the repo as checked out, all read now:
//   quality      color.navy_floor_violations  the findings tools/check_ink.py prints in its default mode
//   speed        color.token_build_seconds    the median time of tools/build_guide_data.py --check
//   consumption  color.tokens_css_bytes       the size of dist/tokens.css
// Paths and the interpreter come from params (quality/targets/color.json); the defaults here equal them.
// Nothing throws: a read that fails is could_not_check with its reason, never 0.
import { spawnSync } from "node:child_process";
import { readFileSync } from "node:fs";
import { join } from "node:path";
import { gzipSync } from "node:zlib";

export const area = "color";

const NAVY = "color.navy_floor_violations";
const SPEED = "color.token_build_seconds";
const BYTES = "color.tokens_css_bytes";
// A run that takes longer than this is stopped and could not check.
const TIMEOUT_MS = 120_000;

/** The settings, each defaulted: the interpreter, the lint, the token build, the token file, runs and detail rows. */
export function settingsOf(params = {}) {
  const whole = (v, d) => (Number.isInteger(Number(v)) && Number(v) > 0 ? Number(v) : d);
  return {
    python: params.python || "python3",
    lint: params.lint || "tools/check_ink.py",
    build: params.build || "tools/build_guide_data.py",
    tokens_css: params.tokens_css || "dist/tokens.css",
    runs: whole(params.runs, 3),
    rows: whole(params.rows, 10),
  };
}

// Runs one command in root and times it. Never throws: a spawn failure comes back as `error`.
function runOnce(cmd, args, cwd) {
  const started = process.hrtime.bigint();
  const r = spawnSync(cmd, args, { cwd, encoding: "utf8", timeout: TIMEOUT_MS, maxBuffer: 64 * 1024 * 1024 });
  const seconds = Number(process.hrtime.bigint() - started) / 1e9;
  return { status: r.status, stdout: r.stdout ?? "", stderr: r.stderr ?? "", error: r.error ?? null, seconds };
}

const SUMMARY = /^check_ink: (\d+) finding\(s\) in (\d+) file\(s\), (\d+) exempt, (\d+) file\(s\) not checked/m;
const PER_FILE = /^\s+(\d+) {2}(\S.*)$/;

/** The lint's summary and its per-file counts, from its printed report, or null when the report has no summary line. */
export function parseLint(stdout) {
  const m = SUMMARY.exec(stdout);
  if (!m) return null;
  const [findings, files, exempt, unchecked] = m.slice(1, 5).map(Number);
  const lines = stdout.split("\n");
  const start = lines.indexOf("check_ink: findings per file");
  const perFile = [];
  for (const line of start < 0 ? [] : lines.slice(start + 1)) {
    const row = PER_FILE.exec(line);
    if (!row) break;
    perFile.push({ path: row[2], count: Number(row[1]) });
  }
  return { findings, files, exempt, unchecked, perFile };
}

// The last line a command printed, for a could_not_check reason.
const lastLine = (r) => (r.stdout.trim() || r.stderr.trim()).split("\n").pop() || "no output";
const failed = (r, what) => (r.error ? `${what} did not run: ${r.error.code ?? r.error.message}` : `${what} exited ${r.status ?? "on a signal"}: ${lastLine(r)}`);
const unread = (id, reason, source) => ({ [id]: { could_not_check: reason, source } });

/** The navy floor: the lint's findings in its default mode, with the files that hold the most. */
function navyFloor(cfg, root, run, now) {
  const what = `${cfg.python} -I ${cfg.lint}`;
  const source = `${what}, default mode: the shipped folders as git lists them, less the exception list`;
  const r = run(cfg.python, ["-I", cfg.lint], root);
  const got = r.error ? null : parseLint(r.stdout);
  // 0 is warn mode and 1 is block mode; both print the full report. 2 and 3 are usage and could not check.
  if (!got || ![0, 1].includes(r.status)) return unread(NAVY, failed(r, what), source);
  const detail = [...got.perFile].sort((a, b) => b.count - a.count || a.path.localeCompare(b.path)).slice(0, cfg.rows).map((f) => ({ label: f.path, value: f.count, unit: "findings" }));
  return { [NAVY]: { value: got.findings, detail, source: `${source}; ${got.files} file(s), ${got.exempt} exempt, ${got.unchecked} not checked`, read_at: now() } };
}

/** The token build's median seconds over cfg.runs runs, and the token file's size unless the build says it is stale. */
function tokens(cfg, root, run, now) {
  const what = `${cfg.python} -I ${cfg.build} --check`;
  const speedSource = `median seconds of ${cfg.runs} run(s) of ${what}, each timed from start to exit`;
  const bytesSource = `size of ${cfg.tokens_css} as checked out, with its gzip size`;
  const runs = [];
  for (let i = 0; i < cfg.runs; i++) {
    const r = run(cfg.python, ["-I", cfg.build, "--check"], root);
    runs.push(r);
    if (r.error || ![0, 1].includes(r.status)) break;
  }
  const bad = runs.find((r) => r.error || ![0, 1].includes(r.status));
  const out = {};
  if (bad) Object.assign(out, unread(SPEED, failed(bad, what), speedSource));
  else {
    const times = runs.map((r) => r.seconds).sort((a, b) => a - b);
    const median = (times[Math.floor((times.length - 1) / 2)] + times[Math.ceil((times.length - 1) / 2)]) / 2;
    const detail = runs.map((r, i) => ({ label: `run ${i + 1}`, value: round(r.seconds, 3), unit: "s" }));
    out[SPEED] = { value: round(median, 3), detail, source: speedSource, read_at: now() };
  }
  // Exit 1 says a built file is stale or a token rule fails, so the file on disk is not today's build.
  const stale = runs.find((r) => r.status === 1);
  if (stale) return { ...out, ...unread(BYTES, `${what} exited 1, so ${cfg.tokens_css} may be stale: ${lastLine(stale)}`, bytesSource) };
  try {
    const bytes = readFileSync(join(root, cfg.tokens_css));
    const detail = [{ label: "raw", value: bytes.length, unit: "bytes" }, { label: "gzip", value: gzipSync(bytes).length, unit: "bytes" }];
    return { ...out, [BYTES]: { value: bytes.length, detail, source: bytesSource, read_at: now() } };
  } catch (err) {
    return { ...out, ...unread(BYTES, `could not read ${cfg.tokens_css}: ${err.code ?? err.message}`, bytesSource) };
  }
}

const round = (x, places) => Math.round(x * 10 ** places) / 10 ** places;

/** The Color tab's three readings. run and now are seams for the tests. */
export async function collect({ root = process.cwd(), params = {}, run = runOnce, now = () => new Date().toISOString() } = {}) {
  const cfg = settingsOf(params);
  const guard = (fn, ids) => {
    try {
      return fn();
    } catch (err) {
      return Object.fromEntries(ids.map((id) => [id, { could_not_check: `color collector: ${err?.name ?? "Error"}: ${err?.message ?? err}`, source: "quality/collectors/color.mjs" }]));
    }
  };
  return { ...guard(() => navyFloor(cfg, root, run, now), [NAVY]), ...guard(() => tokens(cfg, root, run, now), [SPEED, BYTES]) };
}
