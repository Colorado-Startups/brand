// The brand's own collector for the Motion and 3D tab (Git Crafter quality/collectors/README.md, the contract).
//   quality      motion-3d.asset_issues   GLB header/size/poster, clip metadata/size, Rive magic/poster checks
//   speed        motion-3d.check_seconds  median seconds of python3 -I tools/check_glb.py (exit 3 -> unread)
//   consumption  motion-3d.max_glb_bytes  largest dist/3d/*.glb byte size (8 MiB MAX_BYTES goal)
import { spawnSync } from "node:child_process";
import { existsSync, readdirSync, readFileSync, statSync } from "node:fs";
import { join } from "node:path";

export const area = "motion-3d";

const ISSUES = "motion-3d.asset_issues";
const SPEED = "motion-3d.check_seconds";
const BYTES = "motion-3d.max_glb_bytes";
const TIMEOUT_MS = 120_000;

/** Settings with defaults matching quality/targets/motion-3d.json. */
export function settingsOf(params = {}) {
  const whole = (v, d) => (Number.isInteger(Number(v)) && Number(v) > 0 ? Number(v) : d);
  return {
    python: params.python || "python3",
    script: params.script || "tools/check_glb.py",
    dir_3d: params.dir_3d || "dist/3d",
    dir_clips: params.dir_clips || "dist/clips",
    dir_rive: params.dir_rive || "dist/rive",
    max_glb_bytes: whole(params.max_glb_bytes, 8388608),
    max_clip_bytes: whole(params.max_clip_bytes, 1572864),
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

/** Minimal glTF 2.0 binary header and chunk alignment validator. */
export function checkGlbBuffer(buf) {
  if (buf.length < 20 || buf.subarray(0, 4).toString("ascii") !== "glTF") return "bad glTF magic";
  if (buf.readUInt32LE(4) !== 2) return "glTF version not 2";
  if (buf.readUInt32LE(8) !== buf.length) return "header length mismatch";
  let at = 12;
  let doc = null;
  while (at < buf.length) {
    if (at + 8 > buf.length) return "truncated chunk header";
    const clen = buf.readUInt32LE(at);
    const ctype = buf.readUInt32LE(at + 4);
    if (clen % 4 !== 0 || at + 8 + clen > buf.length) return "unaligned or truncated chunk";
    if (ctype === 0x4e4f534a) {
      try {
        doc = JSON.parse(buf.subarray(at + 8, at + 8 + clen).toString("utf8"));
      } catch {
        return "invalid JSON chunk";
      }
    }
    at += 8 + clen;
  }
  if (!doc || String(doc.asset?.version) !== "2.0") return "asset.version is not 2.0";
  return null;
}

function checkAssets(cfg, root, now) {
  const source = `structural check of ${cfg.dir_3d}, ${cfg.dir_clips}, and ${cfg.dir_rive} as checked out`;
  const findings = [];
  let glbs;
  try {
    glbs = readdirSync(join(root, cfg.dir_3d)).filter((f) => f.endsWith(".glb")).sort();
  } catch (err) {
    return unread(ISSUES, `could not read ${cfg.dir_3d}: ${err.code ?? err.message}`, source);
  }
  for (const f of glbs) {
    const buf = readFileSync(join(root, cfg.dir_3d, f));
    const err = checkGlbBuffer(buf);
    if (err) findings.push(`${f}: ${err}`);
    if (buf.length > cfg.max_glb_bytes) findings.push(`${f}: over max GLB bytes`);
    const stem = f.slice(0, -4);
    if (!existsSync(join(root, cfg.dir_3d, `${stem}-poster.jpg`))) findings.push(`${f}: missing poster`);
  }

  let clips;
  try {
    clips = readdirSync(join(root, cfg.dir_clips)).filter((f) => f.endsWith(".mp4") || f.endsWith(".webm")).sort();
  } catch (err) {
    return unread(ISSUES, `could not read ${cfg.dir_clips}: ${err.code ?? err.message}`, source);
  }
  for (const f of clips) {
    const abs = join(root, cfg.dir_clips, f);
    const stem = f.replace(/\.(mp4|webm)$/, "");
    if (statSync(abs).size > cfg.max_clip_bytes) findings.push(`${f}: over max clip bytes`);
    if (!existsSync(join(root, cfg.dir_clips, `${stem}.json`))) findings.push(`${f}: missing metadata json`);
    if (stem.startsWith("crest-") && !existsSync(join(root, cfg.dir_clips, `${stem}-poster.jpg`))) {
      findings.push(`${f}: missing poster`);
    }
  }

  let rivs;
  try {
    rivs = readdirSync(join(root, cfg.dir_rive)).filter((f) => f.endsWith(".riv")).sort();
  } catch (err) {
    return unread(ISSUES, `could not read ${cfg.dir_rive}: ${err.code ?? err.message}`, source);
  }
  for (const f of rivs) {
    const buf = readFileSync(join(root, cfg.dir_rive, f));
    if (buf.length < 4 || buf.subarray(0, 4).toString("ascii") !== "RIVE") findings.push(`${f}: bad RIVE magic`);
    const stem = f.slice(0, -4);
    if (!existsSync(join(root, cfg.dir_rive, `${stem}-poster.jpg`))) findings.push(`${f}: missing poster`);
    const sidePath = join(root, cfg.dir_rive, `${stem}.json`);
    if (!existsSync(sidePath)) {
      findings.push(`${f}: missing sidecar json`);
    } else {
      try {
        const sc = JSON.parse(readFileSync(sidePath, "utf8"));
        if (!sc?.artboard?.name || !sc?.state_machine?.name) findings.push(`${f}: sidecar missing artboard or state_machine`);
      } catch {
        findings.push(`${f}: invalid sidecar json`);
      }
    }
  }

  const detail = findings.slice(0, cfg.rows).map((label) => ({ label, value: 1, unit: "issue" }));
  return { [ISSUES]: { value: findings.length, detail, source, read_at: now() } };
}

function checkSpeed(cfg, root, run, now) {
  const what = `${cfg.python} -I ${cfg.script}`;
  const source = `median seconds of ${cfg.runs} run(s) of ${what}`;
  const runs = [];
  for (let i = 0; i < cfg.runs; i++) {
    const r = run(cfg.python, ["-I", cfg.script], root);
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

function checkMaxGlb(cfg, root, now) {
  const source = `largest .glb in ${cfg.dir_3d}/ as checked out`;
  try {
    const dir = join(root, cfg.dir_3d);
    const glbs = readdirSync(dir)
      .filter((f) => f.endsWith(".glb"))
      .map((f) => ({ label: f, value: statSync(join(dir, f)).size, unit: "bytes" }))
      .sort((a, b) => b.value - a.value || a.label.localeCompare(b.label));
    if (!glbs.length) return unread(BYTES, `no GLB files found in ${cfg.dir_3d}`, source);
    return { [BYTES]: { value: glbs[0].value, detail: glbs.slice(0, cfg.rows), source, read_at: now() } };
  } catch (err) {
    return unread(BYTES, `could not read ${cfg.dir_3d}: ${err.code ?? err.message}`, source);
  }
}

/** The Motion and 3D tab's three readings. run and now are seams for the tests. */
export async function collect({ root = process.cwd(), params = {}, run = runOnce, now = () => new Date().toISOString() } = {}) {
  const cfg = settingsOf(params);
  const guard = (fn, id) => {
    try {
      return fn();
    } catch (err) {
      return unread(id, `motion-3d collector: ${err?.name ?? "Error"}: ${err?.message ?? err}`, "quality/collectors/motion-3d.mjs");
    }
  };
  return { ...guard(() => checkAssets(cfg, root, now), ISSUES), ...guard(() => checkSpeed(cfg, root, run, now), SPEED), ...guard(() => checkMaxGlb(cfg, root, now), BYTES) };
}
