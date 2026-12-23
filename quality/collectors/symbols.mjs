// The brand's own collector for the Symbols tab (Git Crafter quality/collectors/README.md, the contract).
//   quality      symbols.manifest_issues  missing emoji PNGs, banned/duplicate emoji, missing region avatars/favicons
//   speed        symbols.check_seconds    median seconds of python3 -I templates/symbols.py --check (exit 3 -> unread)
//   consumption  symbols.max_emoji_bytes  largest PNG byte size in dist/emoji/ (Slack 128 KB limit)
import { spawnSync } from "node:child_process";
import { existsSync, readdirSync, readFileSync, statSync } from "node:fs";
import { join } from "node:path";

export const area = "symbols";

const ISSUES = "symbols.manifest_issues";
const SPEED = "symbols.check_seconds";
const BYTES = "symbols.max_emoji_bytes";
const TIMEOUT_MS = 120_000;
const REQUIRED_FAVICONS = ["favicon.ico", "icon-192.png", "icon-512.png", "apple-touch-icon.png"];

/** Settings with defaults matching quality/targets/symbols.json. */
export function settingsOf(params = {}) {
  const whole = (v, d) => (Number.isInteger(Number(v)) && Number(v) > 0 ? Number(v) : d);
  return {
    python: params.python || "python3",
    script: params.script || "templates/symbols.py",
    emoji_json: params.emoji_json || "dist/emoji/emoji.json",
    channels_json: params.channels_json || "dist/channels/channels.json",
    emoji_dir: params.emoji_dir || "dist/emoji",
    channels_dir: params.channels_dir || "dist/channels",
    favicons_dir: params.favicons_dir || "dist/favicons",
    dist_dir: params.dist_dir || "dist",
    max_emoji_bytes: whole(params.max_emoji_bytes, 131072),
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

function checkManifests(cfg, root, now) {
  const source = `check of ${cfg.emoji_json}, ${cfg.channels_json}, and ${cfg.favicons_dir}/ as checked out`;
  let emojiDoc, channelsDoc;
  try {
    emojiDoc = JSON.parse(readFileSync(join(root, cfg.emoji_json), "utf8"));
  } catch (err) {
    return unread(ISSUES, `could not read ${cfg.emoji_json}: ${err.code ?? err.message}`, source);
  }
  try {
    channelsDoc = JSON.parse(readFileSync(join(root, cfg.channels_json), "utf8"));
  } catch (err) {
    return unread(ISSUES, `could not read ${cfg.channels_json}: ${err.code ?? err.message}`, source);
  }

  const findings = [];
  const norm = (g) => String(g ?? "").replace(/\uFE0F/g, "");
  const never = new Set((emojiDoc.never ?? []).map((n) => norm(n.emoji)));
  const seen = new Set();
  const entries = [
    ...(emojiDoc.crests ?? []).filter((c) => c?.stand_in).map((c) => ({ where: "crests", id: c.id, glyph: norm(c.stand_in) })),
    ...(emojiDoc.use ?? []).map((u) => ({ where: "use", id: u.id, glyph: norm(u.emoji) })),
    ...(emojiDoc.pillars ?? []).map((p) => ({ where: "pillars", id: p.id, glyph: norm(p.emoji) })),
  ];
  for (const item of entries) {
    if (never.has(item.glyph)) findings.push(`${item.where} uses banned emoji ${item.id ?? item.glyph}`);
    if (seen.has(item.glyph)) findings.push(`${item.where} duplicates emoji ${item.id ?? item.glyph}`);
    seen.add(item.glyph);
  }
  for (const crest of emojiDoc.crests ?? []) {
    const rel = join(cfg.dist_dir, crest.file || "");
    const abs = join(root, rel);
    if (!crest.file || !existsSync(abs)) findings.push(`missing ${rel}`);
    else if (statSync(abs).size > cfg.max_emoji_bytes) findings.push(`oversize ${rel}`);
  }

  const regions = Array.isArray(channelsDoc.regions)
    ? channelsDoc.regions.map((r) => r.id).filter(Boolean)
    : Object.keys(channelsDoc.regions ?? {});
  for (const region of regions) {
    const avatar = join(root, cfg.channels_dir, `${region}-avatar-512.png`);
    if (!existsSync(avatar)) findings.push(`missing avatar ${region}`);
    for (const fav of REQUIRED_FAVICONS) {
      if (!existsSync(join(root, cfg.favicons_dir, region, fav))) findings.push(`missing ${region}/${fav}`);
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

function checkMaxEmoji(cfg, root, now) {
  const source = `largest PNG in ${cfg.emoji_dir}/ as checked out`;
  try {
    const dir = join(root, cfg.emoji_dir);
    const pngs = readdirSync(dir)
      .filter((f) => f.endsWith(".png"))
      .map((f) => ({ label: f, value: statSync(join(dir, f)).size, unit: "bytes" }))
      .sort((a, b) => b.value - a.value || a.label.localeCompare(b.label));
    if (!pngs.length) return unread(BYTES, `no PNG files found in ${cfg.emoji_dir}`, source);
    return { [BYTES]: { value: pngs[0].value, detail: pngs.slice(0, cfg.rows), source, read_at: now() } };
  } catch (err) {
    return unread(BYTES, `could not read ${cfg.emoji_dir}: ${err.code ?? err.message}`, source);
  }
}

/** The Symbols tab's three readings. run and now are seams for the tests. */
export async function collect({ root = process.cwd(), params = {}, run = runOnce, now = () => new Date().toISOString() } = {}) {
  const cfg = settingsOf(params);
  const guard = (fn, id) => {
    try {
      return fn();
    } catch (err) {
      return unread(id, `symbols collector: ${err?.name ?? "Error"}: ${err?.message ?? err}`, "quality/collectors/symbols.mjs");
    }
  };
  return { ...guard(() => checkManifests(cfg, root, now), ISSUES), ...guard(() => checkSpeed(cfg, root, run, now), SPEED), ...guard(() => checkMaxEmoji(cfg, root, now), BYTES) };
}
