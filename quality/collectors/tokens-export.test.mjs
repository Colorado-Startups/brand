// Tests for the Tokens export tab's collector: it must name every metric of its targets file as not measured,
// each with a reason, and never a number. Run with: node --test quality/collectors/tokens-export.test.mjs
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { fileURLToPath } from "node:url";

import { area, collect, REASONS } from "./tokens-export.mjs";

const read = (rel) => JSON.parse(readFileSync(fileURLToPath(new URL(rel, import.meta.url)), "utf8"));

test("every metric of the targets file is not measured, with a reason and a source", async () => {
  const got = await collect();
  const ids = read("../targets/tokens-export.json").map((m) => m.id).sort();
  assert.deepEqual(Object.keys(got).sort(), ids);
  for (const [id, r] of Object.entries(got)) {
    assert.match(r.could_not_check, /^not measured: .{20,}/, id);
    assert.ok(r.source, id);
    assert.equal("value" in r, false, `${id} must not carry a value`);
  }
  assert.deepEqual(Object.keys(REASONS).sort(), ids);
});

test("the targets, the ideal, the sample and the config agree on the tab", () => {
  const targets = read("../targets/tokens-export.json");
  assert.ok(targets.every((m) => m.tab === area && m.id.startsWith(`${area}.`) && m.goal_source));
  assert.deepEqual(targets.map((m) => m.kind).sort(), ["consumption", "quality", "speed"]);
  const ideal = read("../ideals/tokens-export.json");
  assert.ok(ideal.ideal && ideal.quality && ideal.speed && ideal.consumption && ideal.sources.length);
  assert.deepEqual(Object.keys(read("./tokens-export.sample.json")).sort(), targets.map((m) => m.id).sort());
  const config = read("../config.json");
  assert.ok(config.tabs.some((t) => Array.isArray(t) && t[0] === area));
  assert.equal(config.tokens_css, "dist/quality-tokens.css");
});
