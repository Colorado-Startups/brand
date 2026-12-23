// The brand's own collector for the Brand skill tab (Git Crafter quality/collectors/README.md, the contract).
//   quality      brand-skill.parity_issues  byte parity, line cap, CLAUDE-block, and plugin/marketplace JSON checks
//   speed        brand-skill.check_seconds  median seconds of python3 -I tools/build_skill.py --check (exit 3 -> unread)
//   consumption  brand-skill.skill_lines    line count of plugin/skills/colorado-startups-brand/SKILL.md
import { spawnSync } from "node:child_process";
import { existsSync, readFileSync } from "node:fs";
import { join } from "node:path";

export const area = "brand-skill";

const ISSUES = "brand-skill.parity_issues";
const SPEED = "brand-skill.check_seconds";
const LINES = "brand-skill.skill_lines";
const TIMEOUT_MS = 120_000;

/** Settings with defaults matching quality/targets/brand-skill.json. */
export function settingsOf(params = {}) {
  const whole = (v, d) => (Number.isInteger(Number(v)) && Number(v) > 0 ? Number(v) : d);
  return {
    python: params.python || "python3",
    script: params.script || "tools/build_skill.py",
    skill_dist: params.skill_dist || "dist/skill/colorado-startups-brand/SKILL.md",
    skill_plugin: params.skill_plugin || "plugin/skills/colorado-startups-brand/SKILL.md",
    claude_block: params.claude_block || "dist/skill/CLAUDE-block.md",
    plugin_json: params.plugin_json || "plugin/.claude-plugin/plugin.json",
    market_json: params.market_json || ".claude-plugin/marketplace.json",
    max_lines: whole(params.max_lines, 400),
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
const countLines = (buf) => buf.toString("utf8").split("\n").length - (buf.length > 0 && buf[buf.length - 1] === 0x0a ? 1 : 0);

function checkParityAndLines(cfg, root, now) {
  const issuesSource = `parity and manifest check of ${cfg.skill_dist}, ${cfg.skill_plugin}, ${cfg.claude_block}, ${cfg.plugin_json}, and ${cfg.market_json}`;
  const linesSource = `line count of ${cfg.skill_plugin} as checked out`;
  const findings = [];

  const distPath = join(root, cfg.skill_dist);
  const pluginPath = join(root, cfg.skill_plugin);
  const blockPath = join(root, cfg.claude_block);
  const pjPath = join(root, cfg.plugin_json);
  const mjPath = join(root, cfg.market_json);

  if (!existsSync(distPath) && !existsSync(pluginPath)) {
    return { ...unread(ISSUES, `missing ${cfg.skill_dist} and ${cfg.skill_plugin}`, issuesSource), ...unread(LINES, `could not read ${cfg.skill_plugin}: ENOENT`, linesSource) };
  }

  let linesOut;
  let pluginBuf = null;
  let distBuf = null;
  if (!existsSync(distPath)) findings.push(`missing ${cfg.skill_dist}`);
  else distBuf = readFileSync(distPath);
  if (!existsSync(pluginPath)) {
    findings.push(`missing ${cfg.skill_plugin}`);
    linesOut = unread(LINES, `could not read ${cfg.skill_plugin}: ENOENT`, linesSource);
  } else {
    pluginBuf = readFileSync(pluginPath);
    const skillLines = countLines(pluginBuf);
    if (skillLines > cfg.max_lines) findings.push(`skill over ${cfg.max_lines} lines (${skillLines})`);
    const detail = [
      { label: "SKILL.md lines", value: skillLines, unit: "lines" },
      { label: "SKILL.md bytes", value: pluginBuf.length, unit: "bytes" },
    ];
    if (existsSync(blockPath)) {
      const b = readFileSync(blockPath);
      detail.push({ label: "CLAUDE-block.md lines", value: countLines(b), unit: "lines" });
      detail.push({ label: "CLAUDE-block.md bytes", value: b.length, unit: "bytes" });
    }
    linesOut = { [LINES]: { value: skillLines, detail, source: linesSource, read_at: now() } };
  }
  if (distBuf && pluginBuf && !distBuf.equals(pluginBuf)) findings.push("dist and plugin SKILL.md differ");

  if (!existsSync(blockPath) || readFileSync(blockPath).length === 0) findings.push(`missing or empty ${cfg.claude_block}`);

  for (const [label, p] of [["plugin.json", pjPath], ["marketplace.json", mjPath]]) {
    if (!existsSync(p)) {
      findings.push(`missing ${label}`);
      continue;
    }
    try {
      const parsed = JSON.parse(readFileSync(p, "utf8"));
      if (label === "plugin.json") {
        if (parsed?.name !== "colorado-startups-brand") findings.push("plugin.json name must be colorado-startups-brand");
      } else {
        const hasPlugin = Array.isArray(parsed?.plugins)
          && parsed.plugins.some((entry) => entry?.name === "colorado-startups-brand" && typeof entry?.source === "string" && entry.source.trim().length > 0);
        if (!hasPlugin) findings.push("marketplace.json missing colorado-startups-brand plugin entry");
      }
    } catch {
      findings.push(`invalid JSON in ${label}`);
    }
  }

  const detail = findings.map((label) => ({ label, value: 1, unit: "issue" }));
  return { [ISSUES]: { value: findings.length, detail, source: issuesSource, read_at: now() }, ...linesOut };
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

/** The Brand skill tab's three readings. run and now are seams for the tests. */
export async function collect({ root = process.cwd(), params = {}, run = runOnce, now = () => new Date().toISOString() } = {}) {
  const cfg = settingsOf(params);
  const guard = (fn, ids) => {
    try {
      return fn();
    } catch (err) {
      return Object.fromEntries(ids.map((id) => [id, { could_not_check: `brand-skill collector: ${err?.name ?? "Error"}: ${err?.message ?? err}`, source: "quality/collectors/brand-skill.mjs" }]));
    }
  };
  return { ...guard(() => checkParityAndLines(cfg, root, now), [ISSUES, LINES]), ...guard(() => checkSpeed(cfg, root, run, now), [SPEED]) };
}
