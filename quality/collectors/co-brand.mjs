// The brand's own collector for the Co-brand tab (Git Crafter quality/collectors/README.md, the contract).
//   quality      co-brand.lockup_issues   checks dist/lockups/slots.json PNGs, clear space, x_px, and plates
//   speed        co-brand.check_seconds   median seconds of python3 -I templates/lockups.py --check (exit 3 -> unread)
//   consumption  co-brand.lockups_bytes   total bytes of dist/lockups/*.png
import { spawnSync } from "node:child_process";
import { existsSync, readdirSync, readFileSync, statSync } from "node:fs";
import { join } from "node:path";

export const area = "co-brand";

const ISSUES = "co-brand.lockup_issues";
const SPEED = "co-brand.check_seconds";
const BYTES = "co-brand.lockups_bytes";
const TIMEOUT_MS = 120_000;

/** Settings with defaults matching quality/targets/co-brand.json. */
export function settingsOf(params = {}) {
  const whole = (v, d) => (Number.isInteger(Number(v)) && Number(v) > 0 ? Number(v) : d);
  return {
    python: params.python || "python3",
    script: params.script || "templates/lockups.py",
    lockups_dir: params.lockups_dir || "dist/lockups",
    slots_json: params.slots_json || "dist/lockups/slots.json",
    runs: whole(params.runs, 1),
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

function checkLockups(cfg, root, now) {
  const source = `check of ${cfg.slots_json} and ${cfg.lockups_dir}/ as checked out`;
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
    const abs = join(root, cfg.lockups_dir, name);
    if (!existsSync(abs) || statSync(abs).size === 0) findings.push(`missing or empty ${name}`);
    const sz = meta?.size;
    if (!Array.isArray(sz) || sz.length !== 2 || sz[0] <= 0 || sz[1] <= 0) {
      findings.push(`${name}: invalid size`);
      continue;
    }
    if (meta.kind === "example") continue;
    if (!(meta.clear_space_px > 0)) findings.push(`${name}: missing clear_space_px`);
    if (!(meta.x_px > 0)) findings.push(`${name}: missing x_px`);
    const slots = Array.isArray(meta.slots) ? meta.slots : [];
    if (!slots.length) findings.push(`${name}: no partner slots`);
    for (const [idx, s] of slots.entries()) {
      const lb = s?.logo_box;
      const pl = s?.plate;
      const ok = Array.isArray(lb) && lb.length === 4 && Array.isArray(pl) && pl.length === 4
        && lb.every((n) => typeof n === "number" && Number.isFinite(n))
        && pl.every((n) => typeof n === "number" && Number.isFinite(n))
        && lb[0] >= pl[0] && lb[1] >= pl[1] && lb[2] <= pl[2] && lb[3] <= pl[3]
        && lb[2] > lb[0] && lb[3] > lb[1];
      if (!ok) findings.push(`${name}: slot ${idx} box outside plate`);
    }
  }
  const detail = findings.slice(0, cfg.rows).map((label) => ({ label, value: 1, unit: "issue" }));
  return { [ISSUES]: { value: findings.length, detail, source, read_at: now() } };
}

function checkSpeed(cfg, root, run, now) {
  const what = `${cfg.python} -I ${cfg.script} --check`;
  const source = `median seconds of ${cfg.runs} run(s) of ${what}`;
  const runs = [];
  for (let i = 0; i < cfg.runs; i++) {
    const r = run(cfg.python, ["-I", cfg.script, "--check"], root);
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

function checkBytes(cfg, root, now) {
  const source = `sum of PNG bytes in ${cfg.lockups_dir}/ as checked out`;
  try {
    const dir = join(root, cfg.lockups_dir);
    const pngs = readdirSync(dir)
      .filter((f) => f.endsWith(".png"))
      .map((f) => ({ label: f, value: statSync(join(dir, f)).size, unit: "bytes" }))
      .sort((a, b) => b.value - a.value || a.label.localeCompare(b.label));
    if (!pngs.length) return unread(BYTES, `no PNG files found in ${cfg.lockups_dir}`, source);
    const total = pngs.reduce((sum, x) => sum + x.value, 0);
    return { [BYTES]: { value: total, detail: pngs.slice(0, cfg.rows), source, read_at: now() } };
  } catch (err) {
    return unread(BYTES, `could not read ${cfg.lockups_dir}: ${err.code ?? err.message}`, source);
  }
}

/** The Co-brand tab's three readings. run and now are seams for the tests. */
export async function collect({ root = process.cwd(), params = {}, run = runOnce, now = () => new Date().toISOString() } = {}) {
  const cfg = settingsOf(params);
  const guard = (fn, id) => {
    try {
      return fn();
    } catch (err) {
      return unread(id, `co-brand collector: ${err?.name ?? "Error"}: ${err?.message ?? err}`, "quality/collectors/co-brand.mjs");
    }
  };
  return { ...guard(() => checkLockups(cfg, root, now), ISSUES), ...guard(() => checkSpeed(cfg, root, run, now), SPEED), ...guard(() => checkBytes(cfg, root, now), BYTES) };
}
