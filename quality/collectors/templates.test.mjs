// Tests for the Templates tab collector. Run with: node --test quality/collectors/templates.test.mjs
import assert from "node:assert/strict";
import { mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { test } from "node:test";
import { fileURLToPath } from "node:url";

import { area, collect, settingsOf } from "./templates.mjs";

const ISSUES = "templates.slot_manifest_issues";
const SPEED = "templates.qr_selftest_seconds";
const BYTES = "templates.total_bytes";
const ROOT = fileURLToPath(new URL("../../", import.meta.url));
const NOW = () => "2026-12-23T00:00:00.000Z";
const read = (rel) => JSON.parse(readFileSync(fileURLToPath(new URL(rel, import.meta.url)), "utf8"));

function makeFixture({ bad = false } = {}) {
  const dir = mkdtempSync(join(tmpdir(), "templates-collector-"));
  mkdirSync(join(dir, "dist/templates"), { recursive: true });
  mkdirSync(join(dir, "dist/logo"), { recursive: true });
  writeFileSync(join(dir, "dist/logo/emblem.png"), Buffer.alloc(100));
  if (!bad) writeFileSync(join(dir, "dist/templates/card.png"), Buffer.alloc(2000));
  writeFileSync(join(dir, "dist/templates/qr.png"), Buffer.alloc(500));
  writeFileSync(join(dir, "dist/templates/slots.json"), JSON.stringify({
    files: {
      "card.png": {
        size: [1000, 500],
        crest: [{ source: bad ? "dist/logo/missing.png" : "dist/logo/emblem.png" }],
        slots: {
          title: { box: bad ? [10, 10, 1200, 100] : [10, 10, 400, 100] },
          _joint_line: "ignored metadata",
        },
      },
      "qr.png": { template: "qr" },
    },
  }));
  return dir;
}

test("clean fixture ignores _joint_line and entries without size", async () => {
  const dir = makeFixture();
  try {
    const got = await collect({
      root: dir,
      run: () => ({ status: 0, stdout: "ok\n", stderr: "", error: null, seconds: 0.04 }),
      now: NOW,
    });
    assert.equal(got[ISSUES].value, 0);
    assert.equal(got[SPEED].value, 0.04);
    assert.ok(got[BYTES].value > 2500);
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});

test("bad fixture catches missing file, missing source art, and out-of-bounds box", async () => {
  const dir = makeFixture({ bad: true });
  try {
    const got = await collect({
      root: dir,
      run: () => ({ status: 3, stdout: "err\n", stderr: "", error: null, seconds: 0.1 }),
      now: NOW,
    });
    assert.equal(got[ISSUES].value, 3);
    assert.match(got[SPEED].could_not_check, /exited 3/);
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});

test("missing slots.json returns could_not_check, never 0", async () => {
  const dir = mkdtempSync(join(tmpdir(), "templates-empty-"));
  try {
    const got = await collect({ root: dir, run: () => ({ status: 0, stdout: "ok", stderr: "", error: null, seconds: 0.02 }), now: NOW });
    assert.match(got[ISSUES].could_not_check, /ENOENT/);
    assert.match(got[BYTES].could_not_check, /ENOENT/);
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});

test("targets, ideal, sample, and config agree on the tab", () => {
  const targets = read("../targets/templates.json");
  assert.ok(targets.every((m) => m.tab === area && m.id.startsWith(`${area}.`) && m.goal_source && m.means.length <= 120));
  assert.deepEqual(targets.map((m) => m.kind), ["quality", "speed", "consumption"]);
  assert.deepEqual(settingsOf(targets[0].params), settingsOf({}));
  const ideal = read("../ideals/templates.json");
  assert.ok(ideal.ideal && ideal.quality && ideal.speed && ideal.consumption && ideal.sources.length);
  assert.deepEqual(Object.keys(read("./templates.sample.json")).sort(), targets.map((m) => m.id).sort());
  const config = read("../config.json");
  assert.ok(config.tabs.some((t) => Array.isArray(t) && t[0] === area));
});

test("reads the real checkout templates cleanly", async () => {
  const got = await collect({ root: ROOT, params: { runs: 1 } });
  assert.equal(got[ISSUES].value, 0, JSON.stringify(got[ISSUES]));
  assert.ok(Number.isInteger(got[BYTES].value) && got[BYTES].value > 0);
});
