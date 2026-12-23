// The brand's own collector for the Templates tab (Git Crafter quality/collectors/README.md, the contract).
//   quality      templates.slot_manifest_issues  checks dist/templates/slots.json files, sources, and slot boxes
//   speed        templates.qr_selftest_seconds   median seconds of python3 -I templates/qr.py --self-test
//   consumption  templates.total_bytes           sum of raw bytes across all files in dist/templates/
import { spawnSync } from "node:child_process";
import { existsSync, readdirSync, readFileSync, statSync } from "node:fs";
import { join } from "node:path";

export const area = "templates";

const ISSUES = "templates.slot_manifest_issues";
const SPEED = "templates.qr_selftest_seconds";
const BYTES = "templates.total_bytes";
const TIMEOUT_MS = 120_000;

/** Settings with defaults matching quality/targets/templates.json. */
export function settingsOf(params = {}) {
  const whole = (v, d) => (Number.isInteger(Number(v)) && Number(v) > 0 ? Number(v) : d);
  return {
    python: params.python || "python3",
    script: params.script || "templates/qr.py",
    templates_dir: params.templates_dir || "dist/templates",
    slots_json: params.slots_json || "dist/templates/slots.json",
    runs: whole(params.runs, 3),
    rows: whole(params.rows, 10),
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

function checkManifest(cfg, root, now) {
  const source = `check of ${cfg.slots_json} and ${cfg.templates_dir}/ as checked out`;
  let doc;
  try {
    doc = JSON.parse(readFileSync(join(root, cfg.slots_json), "utf8"));
  } catch (err) {
    return unread(ISSUES, `could not read ${cfg.slots_json}: ${err.code ?? err.message}`, source);
  }
  const files = doc?.files;
  if (!files || typeof files !== "object") return unread(ISSUES, `${cfg.slots_json} has no files object`, source);

  const findings = [];
  for (const [name, meta] of Object.entries(files)) {
    const abs = join(root, cfg.templates_dir, name);
    if (!existsSync(abs) || statSync(abs).size === 0) findings.push(`missing or empty ${name}`);
    for (const refList of [meta?.art, meta?.crest]) {
      for (const item of Array.isArray(refList) ? refList : []) {
        if (item?.source && !existsSync(join(root, item.source))) findings.push(`${name}: missing source ${item.source}`);
      }
    }
    const sz = meta?.size;
    if (Array.isArray(sz) && sz.length === 2 && sz[0] > 0 && sz[1] > 0) {
      const [w, h] = sz;
      for (const [slotName, slot] of Object.entries(meta?.slots ?? {})) {
        if (!slot || typeof slot !== "object" || !("box" in slot)) continue;
        const box = slot.box;
        const ok = Array.isArray(box) && box.length === 4 && box.every((n) => typeof n === "number")
          && box[0] >= 0 && box[1] >= 0 && box[2] <= w && box[3] <= h && box[2] > box[0] && box[3] > box[1];
        if (!ok) findings.push(`${name}: bad box ${slotName}`);
      }
    }
  }
  const detail = findings.slice(0, cfg.rows).map((label) => ({ label, value: 1, unit: "issue" }));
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

function checkTotalBytes(cfg, root, now) {
  const source = `sum of raw file bytes in ${cfg.templates_dir}/ as checked out`;
  try {
    const dir = join(root, cfg.templates_dir);
    const items = readdirSync(dir)
      .map((f) => ({ label: f, st: statSync(join(dir, f)) }))
      .filter((x) => x.st.isFile())
      .map((x) => ({ label: x.label, value: x.st.size, unit: "bytes" }))
      .sort((a, b) => b.value - a.value || a.label.localeCompare(b.label));
    if (!items.length) return unread(BYTES, `no files found in ${cfg.templates_dir}`, source);
    const total = items.reduce((sum, x) => sum + x.value, 0);
    return { [BYTES]: { value: total, detail: items.slice(0, cfg.rows), source, read_at: now() } };
  } catch (err) {
    return unread(BYTES, `could not read ${cfg.templates_dir}: ${err.code ?? err.message}`, source);
  }
}

/** The Templates tab's three readings. run and now are seams for the tests. */
export async function collect({ root = process.cwd(), params = {}, run = runOnce, now = () => new Date().toISOString() } = {}) {
  const cfg = settingsOf(params);
  const guard = (fn, id) => {
    try {
      return fn();
    } catch (err) {
      return unread(id, `templates collector: ${err?.name ?? "Error"}: ${err?.message ?? err}`, "quality/collectors/templates.mjs");
    }
  };
  return { ...guard(() => checkManifest(cfg, root, now), ISSUES), ...guard(() => checkSpeed(cfg, root, run, now), SPEED), ...guard(() => checkTotalBytes(cfg, root, now), BYTES) };
}
