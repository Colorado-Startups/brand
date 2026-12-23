// The brand's own collector for the Voice tab (Git Crafter quality/collectors/README.md, the contract).
//   quality      voice.franchise_findings  count reported by python3 -I tools/franchise_gate.py
//   speed        voice.gate_seconds        median seconds of python3 -I tools/franchise_gate.py
//   consumption  voice.data_bytes          raw bytes of data/voice.yaml + data/words.yaml
import { spawnSync } from "node:child_process";
import { readFileSync } from "node:fs";
import { join } from "node:path";
import { gzipSync } from "node:zlib";

export const area = "voice";

const FINDINGS = "voice.franchise_findings";
const SPEED = "voice.gate_seconds";
const BYTES = "voice.data_bytes";
const TIMEOUT_MS = 120_000;
const SUMMARY = /^franchise_gate: (\d+) finding\(s\)/m;

/** Settings with defaults matching quality/targets/voice.json. */
export function settingsOf(params = {}) {
  const whole = (v, d) => (Number.isInteger(Number(v)) && Number(v) > 0 ? Number(v) : d);
  return {
    python: params.python || "python3",
    script: params.script || "tools/franchise_gate.py",
    voice_yaml: params.voice_yaml || "data/voice.yaml",
    words_yaml: params.words_yaml || "data/words.yaml",
    runs: whole(params.runs, 3),
  };
}

/** Parses finding count from franchise_gate.py output, or null when missing. */
export function parseGate(stdout) {
  const m = SUMMARY.exec(stdout);
  return m ? Number(m[1]) : null;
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

function checkGate(cfg, root, run, now) {
  const what = `${cfg.python} -I ${cfg.script}`;
  const findingsSource = `${what}, default scan of shipped folders`;
  const speedSource = `median seconds of ${cfg.runs} run(s) of ${what}`;
  const runs = [];
  for (let i = 0; i < cfg.runs; i++) {
    const r = run(cfg.python, ["-I", cfg.script], root);
    runs.push(r);
    if (r.error || ![0, 1].includes(r.status)) break;
  }
  const bad = runs.find((r) => r.error || ![0, 1].includes(r.status));
  if (bad) {
    const msg = failed(bad, what);
    return { ...unread(FINDINGS, msg, findingsSource), ...unread(SPEED, msg, speedSource) };
  }
  const count = parseGate(runs[0].stdout);
  const out = {};
  if (count === null) {
    Object.assign(out, unread(FINDINGS, `could not parse output: ${lastLine(runs[0])}`, findingsSource));
  } else {
    out[FINDINGS] = { value: count, detail: [], source: findingsSource, read_at: now() };
  }
  const times = runs.map((r) => r.seconds).sort((a, b) => a - b);
  const median = (times[Math.floor((times.length - 1) / 2)] + times[Math.ceil((times.length - 1) / 2)]) / 2;
  const detail = runs.map((r, i) => ({ label: `run ${i + 1}`, value: round(r.seconds, 3), unit: "s" }));
  out[SPEED] = { value: round(median, 3), detail, source: speedSource, read_at: now() };
  return out;
}

function checkDataBytes(cfg, root, now) {
  const source = `raw bytes of ${cfg.voice_yaml} and ${cfg.words_yaml} as checked out`;
  let total = 0;
  const detail = [];
  for (const rel of [cfg.voice_yaml, cfg.words_yaml]) {
    try {
      const buf = readFileSync(join(root, rel));
      total += buf.length;
      detail.push({ label: `${rel} (raw / ${gzipSync(buf).length} B gzip)`, value: buf.length, unit: "bytes" });
    } catch (err) {
      return unread(BYTES, `could not read ${rel}: ${err.code ?? err.message}`, source);
    }
  }
  return { [BYTES]: { value: total, detail, source, read_at: now() } };
}

/** The Voice tab's three readings. run and now are seams for the tests. */
export async function collect({ root = process.cwd(), params = {}, run = runOnce, now = () => new Date().toISOString() } = {}) {
  const cfg = settingsOf(params);
  const guard = (fn, ids) => {
    try {
      return fn();
    } catch (err) {
      return Object.fromEntries(ids.map((id) => [id, { could_not_check: `voice collector: ${err?.name ?? "Error"}: ${err?.message ?? err}`, source: "quality/collectors/voice.mjs" }]));
    }
  };
  return { ...guard(() => checkGate(cfg, root, run, now), [FINDINGS, SPEED]), ...guard(() => checkDataBytes(cfg, root, now), [BYTES]) };
}
