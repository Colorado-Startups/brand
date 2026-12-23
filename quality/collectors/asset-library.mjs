// The brand's own collector for the Asset library tab (Git Crafter quality/collectors/README.md, the contract).
//   quality      asset-library.manifest_mismatches    checks dist/brand.json downloads size and SHA-256
//   speed        asset-library.kits_selftest_seconds  median seconds of python3 -I tools/build_kits.py --self-test
//   consumption  asset-library.dist_bytes             total bytes across all downloads rows
import { spawnSync } from "node:child_process";
import { createHash } from "node:crypto";
import { existsSync, readFileSync } from "node:fs";
import { join } from "node:path";

export const area = "asset-library";

const MISMATCH = "asset-library.manifest_mismatches";
const SPEED = "asset-library.kits_selftest_seconds";
const BYTES = "asset-library.dist_bytes";
const TIMEOUT_MS = 120_000;

/** Settings with defaults matching quality/targets/asset-library.json. */
export function settingsOf(params = {}) {
  const whole = (v, d) => (Number.isInteger(Number(v)) && Number(v) > 0 ? Number(v) : d);
  return {
    python: params.python || "python3",
    script: params.script || "tools/build_kits.py",
    brand_json: params.brand_json || "dist/brand.json",
    dist_dir: params.dist_dir || "dist",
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

function checkManifest(cfg, root, now) {
  const mismatchSource = `size and SHA-256 check of downloads rows in ${cfg.brand_json}`;
  const bytesSource = `sum of bytes across downloads rows in ${cfg.brand_json}`;
  let doc;
  try {
    doc = JSON.parse(readFileSync(join(root, cfg.brand_json), "utf8"));
  } catch (err) {
    const msg = `could not read ${cfg.brand_json}: ${err.code ?? err.message}`;
    return { ...unread(MISMATCH, msg, mismatchSource), ...unread(BYTES, msg, bytesSource) };
  }
  const rows = doc?.downloads;
  if (!Array.isArray(rows)) {
    const msg = `${cfg.brand_json} has no downloads array`;
    return { ...unread(MISMATCH, msg, mismatchSource), ...unread(BYTES, msg, bytesSource) };
  }

  const findings = [];
  const byFolder = new Map();
  let totalBytes = 0;
  for (const row of rows) {
    const rel = String(row?.file ?? "");
    const abs = join(root, cfg.dist_dir, rel);
    const bytes = Number(row?.bytes ?? 0);
    totalBytes += Number.isFinite(bytes) ? bytes : 0;
    const folder = rel.includes("/") ? rel.split("/")[0] : "(root)";
    byFolder.set(folder, (byFolder.get(folder) ?? 0) + (Number.isFinite(bytes) ? bytes : 0));

    if (!rel || !existsSync(abs)) {
      findings.push(`missing ${rel || "(empty)"}`);
      continue;
    }
    const buf = readFileSync(abs);
    if (buf.length !== row.bytes) {
      findings.push(`size mismatch ${rel}`);
      continue;
    }
    const sha = createHash("sha256").update(buf).digest("hex");
    if (sha !== row.sha256) findings.push(`sha256 mismatch ${rel}`);
  }

  const folderDetail = [...byFolder.entries()]
    .map(([label, value]) => ({ label, value, unit: "bytes" }))
    .sort((a, b) => b.value - a.value || a.label.localeCompare(b.label))
    .slice(0, cfg.rows);
  const mismatchDetail = findings.slice(0, cfg.rows).map((label) => ({ label, value: 1, unit: "file" }));
  return {
    [MISMATCH]: { value: findings.length, detail: mismatchDetail, source: mismatchSource, read_at: now() },
    [BYTES]: { value: totalBytes, detail: folderDetail, source: bytesSource, read_at: now() },
  };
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

/** The Asset library tab's three readings. run and now are seams for the tests. */
export async function collect({ root = process.cwd(), params = {}, run = runOnce, now = () => new Date().toISOString() } = {}) {
  const cfg = settingsOf(params);
  const guard = (fn, ids) => {
    try {
      return fn();
    } catch (err) {
      return Object.fromEntries(ids.map((id) => [id, { could_not_check: `asset-library collector: ${err?.name ?? "Error"}: ${err?.message ?? err}`, source: "quality/collectors/asset-library.mjs" }]));
    }
  };
  return { ...guard(() => checkManifest(cfg, root, now), [MISMATCH, BYTES]), ...guard(() => checkSpeed(cfg, root, run, now), [SPEED]) };
}
