// Tests for the Tokens export tab's collector: two metrics remain not measured with stated reasons,
// while quality_tokens_css_bytes reads the real file size or returns could_not_check when missing.
// Run with: node --test quality/collectors/tokens-export.test.mjs
import assert from "node:assert/strict";
import { mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { test } from "node:test";
import { fileURLToPath } from "node:url";

import { area, collect, REASONS, settingsOf } from "./tokens-export.mjs";

const BYTES = "tokens-export.quality_tokens_css_bytes";
const ROOT = fileURLToPath(new URL("../../", import.meta.url));
const NOW = () => "2026-12-23T00:00:00.000Z";
const read = (rel) => JSON.parse(readFileSync(fileURLToPath(new URL(rel, import.meta.url)), "utf8"));

test("unmeasured metrics carry reasons, and quality_tokens_css_bytes reads the fixture file size", async () => {
  const dir = mkdtempSync(join(tmpdir(), "tokens-export-"));
  try {
    mkdirSync(join(dir, "dist"));
    writeFileSync(join(dir, "dist", "quality-tokens.css"), ":root{--c-text:#001970;}".padEnd(500, " "));
    const got = await collect({ root: dir, now: NOW });
    const ids = read("../targets/tokens-export.json").map((m) => m.id).sort();
    assert.deepEqual(Object.keys(got).sort(), ids);
    for (const id of Object.keys(REASONS)) {
      assert.match(got[id].could_not_check, /^not measured: .{20,}/, id);
      assert.ok(got[id].source, id);
      assert.equal("value" in got[id], false, `${id} must not carry a value`);
    }
    assert.equal(got[BYTES].value, 500);
    assert.equal(got[BYTES].detail[0].value, 500);
    assert.ok(got[BYTES].detail[1].value < 500);
    assert.equal(got[BYTES].read_at, NOW());
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});

test("a missing quality-tokens.css returns could_not_check, never 0", async () => {
  const dir = mkdtempSync(join(tmpdir(), "tokens-export-missing-"));
  try {
    const got = await collect({ root: dir, now: NOW });
    assert.equal(got[BYTES].value, undefined);
    assert.match(got[BYTES].could_not_check, /could not read dist\/quality-tokens\.css: ENOENT/);
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});

test("the targets, the ideal, the sample and the config agree on the tab", () => {
  const targets = read("../targets/tokens-export.json");
  assert.ok(targets.every((m) => m.tab === area && m.id.startsWith(`${area}.`) && m.goal_source && m.means.length <= 120));
  assert.deepEqual(targets.map((m) => m.kind).sort(), ["consumption", "quality", "speed"]);
  assert.deepEqual(settingsOf(targets[0].params), settingsOf({}));
  const ideal = read("../ideals/tokens-export.json");
  assert.ok(ideal.ideal && ideal.quality && ideal.speed && ideal.consumption && ideal.sources.length);
  assert.deepEqual(Object.keys(read("./tokens-export.sample.json")).sort(), targets.map((m) => m.id).sort());
  const config = read("../config.json");
  assert.ok(config.tabs.some((t) => Array.isArray(t) && t[0] === area));
  assert.equal(config.tokens_css, "dist/quality-tokens.css");
});

test("reads the real dist/quality-tokens.css on this checkout", async () => {
  const got = await collect({ root: ROOT });
  assert.ok(Number.isInteger(got[BYTES].value) && got[BYTES].value > 0);
  assert.ok(got[BYTES].value < 14000);
});
