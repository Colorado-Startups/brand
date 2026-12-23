// Tests for the Brand skill tab collector. Run with: node --test quality/collectors/brand-skill.test.mjs
import assert from "node:assert/strict";
import { mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { test } from "node:test";
import { fileURLToPath } from "node:url";

import { area, collect, settingsOf } from "./brand-skill.mjs";

const ISSUES = "brand-skill.parity_issues";
const SPEED = "brand-skill.check_seconds";
const LINES = "brand-skill.skill_lines";
const ROOT = fileURLToPath(new URL("../../", import.meta.url));
const NOW = () => "2026-12-23T00:00:00.000Z";
const read = (rel) => JSON.parse(readFileSync(fileURLToPath(new URL(rel, import.meta.url)), "utf8"));

function makeFixture({ bad = false } = {}) {
  const dir = mkdtempSync(join(tmpdir(), "brand-skill-collector-"));
  for (const d of [
    "dist/skill/colorado-startups-brand",
    "plugin/skills/colorado-startups-brand",
    "plugin/.claude-plugin",
    ".claude-plugin",
  ]) mkdirSync(join(dir, d), { recursive: true });
  const text = "line 1\nline 2\nline 3\n";
  writeFileSync(join(dir, "dist/skill/colorado-startups-brand/SKILL.md"), text);
  writeFileSync(join(dir, "plugin/skills/colorado-startups-brand/SKILL.md"), bad ? "drift\n" : text);
  if (!bad) writeFileSync(join(dir, "dist/skill/CLAUDE-block.md"), "# block\n");
  writeFileSync(join(dir, "plugin/.claude-plugin/plugin.json"), bad ? "{bad" : JSON.stringify({ name: "colorado-startups-brand" }));
  writeFileSync(join(dir, ".claude-plugin/marketplace.json"), JSON.stringify(
    bad
      ? { name: "colorado-startups-brand", plugins: [] }
      : { name: "colorado-startups-brand", plugins: [{ name: "colorado-startups-brand", source: "./plugin" }] },
  ));
  return dir;
}

test("clean fixture reports zero issues, speed, and skill line count", async () => {
  const dir = makeFixture();
  try {
    const got = await collect({
      root: dir,
      run: () => ({ status: 0, stdout: "fresh\n", stderr: "", error: null, seconds: 0.15 }),
      now: NOW,
    });
    assert.equal(got[ISSUES].value, 0);
    assert.equal(got[SPEED].value, 0.15);
    assert.equal(got[LINES].value, 3);
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});

test("bad fixture detects drift, missing block, bad JSON, and missing marketplace plugin entry", async () => {
  const dir = makeFixture({ bad: true });
  try {
    const got = await collect({
      root: dir,
      run: () => ({ status: 3, stdout: "PyYAML missing\n", stderr: "", error: null, seconds: 0.1 }),
      now: NOW,
    });
    assert.equal(got[ISSUES].value, 4);
    assert.match(got[SPEED].could_not_check, /exited 3/);
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});

test("missing skill files return could_not_check, never 0", async () => {
  const dir = mkdtempSync(join(tmpdir(), "brand-skill-empty-"));
  try {
    const got = await collect({ root: dir, run: () => ({ status: 3, stdout: "no deps", stderr: "", error: null, seconds: 0 }), now: NOW });
    assert.match(got[ISSUES].could_not_check, /missing/);
    assert.match(got[LINES].could_not_check, /ENOENT/);
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});

test("targets, ideal, sample, and config agree on the tab", () => {
  const targets = read("../targets/brand-skill.json");
  assert.ok(targets.every((m) => m.tab === area && m.id.startsWith(`${area}.`) && m.goal_source && m.means.length <= 120));
  assert.deepEqual(targets.map((m) => m.kind), ["quality", "speed", "consumption"]);
  assert.deepEqual(settingsOf(targets[0].params), settingsOf({}));
  const ideal = read("../ideals/brand-skill.json");
  assert.ok(ideal.ideal && ideal.quality && ideal.speed && ideal.consumption && ideal.sources.length);
  assert.deepEqual(Object.keys(read("./brand-skill.sample.json")).sort(), targets.map((m) => m.id).sort());
  const config = read("../config.json");
  assert.ok(config.tabs.some((t) => Array.isArray(t) && t[0] === area));
});

test("reads the real checkout brand skill cleanly", async () => {
  const got = await collect({ root: ROOT, params: { runs: 1 } });
  assert.equal(got[ISSUES].value, 0, JSON.stringify(got[ISSUES]));
  assert.ok(Number.isInteger(got[LINES].value) && got[LINES].value > 0 && got[LINES].value <= 400);
});
