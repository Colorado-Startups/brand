// Tests for the Co-brand tab collector. Run with: node --test quality/collectors/co-brand.test.mjs
import assert from "node:assert/strict";
import { mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { test } from "node:test";
import { fileURLToPath } from "node:url";

import { area, collect, settingsOf } from "./co-brand.mjs";

const ISSUES = "co-brand.lockup_issues";
const SPEED = "co-brand.check_seconds";
const BYTES = "co-brand.lockups_bytes";
const ROOT = fileURLToPath(new URL("../../", import.meta.url));
const NOW = () => "2026-12-23T00:00:00.000Z";
const read = (rel) => JSON.parse(readFileSync(fileURLToPath(new URL(rel, import.meta.url)), "utf8"));

function makeFixture({ bad = false } = {}) {
  const dir = mkdtempSync(join(tmpdir(), "co-brand-collector-"));
  mkdirSync(join(dir, "dist/lockups"), { recursive: true });
  writeFileSync(join(dir, "dist/lockups/co-host.png"), Buffer.alloc(1024));
  writeFileSync(join(dir, "dist/lockups/example.png"), Buffer.alloc(2048));
  writeFileSync(join(dir, "dist/lockups/slots.json"), JSON.stringify({
    files: {
      "co-host.png": {
        kind: "co-host",
        size: [2000, 400],
        clear_space_px: bad ? 0 : 100,
        x_px: bad ? 0 : 200,
        slots: [{ logo_box: bad ? [10, 10, 500, 200] : [110, 110, 300, 200], plate: [100, 100, 400, 300] }],
      },
      "example.png": { kind: "example", size: [1920, 1080] },
    },
  }));
  return dir;
}

test("clean fixture reports zero issues, speed, and PNG bytes", async () => {
  const dir = makeFixture();
  try {
    const got = await collect({
      root: dir,
      run: () => ({ status: 0, stdout: "ok\n", stderr: "", error: null, seconds: 0.9 }),
      now: NOW,
    });
    assert.equal(got[ISSUES].value, 0);
    assert.equal(got[SPEED].value, 0.9);
    assert.equal(got[BYTES].value, 3072);
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});

test("bad fixture reports issues and exit 3 returns could_not_check", async () => {
  const dir = makeFixture({ bad: true });
  try {
    const got = await collect({
      root: dir,
      run: () => ({ status: 3, stdout: "PIL missing\n", stderr: "", error: null, seconds: 0.1 }),
      now: NOW,
    });
    assert.equal(got[ISSUES].value, 3);
    assert.match(got[SPEED].could_not_check, /exited 3/);
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});

test("missing slots.json returns could_not_check, never 0", async () => {
  const dir = mkdtempSync(join(tmpdir(), "co-brand-empty-"));
  try {
    const got = await collect({ root: dir, run: () => ({ status: 3, stdout: "no deps", stderr: "", error: null, seconds: 0 }), now: NOW });
    assert.match(got[ISSUES].could_not_check, /ENOENT/);
    assert.match(got[BYTES].could_not_check, /ENOENT/);
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});

test("targets, ideal, sample, and config agree on the tab", () => {
  const targets = read("../targets/co-brand.json");
  assert.ok(targets.every((m) => m.tab === area && m.id.startsWith(`${area}.`) && m.goal_source && m.means.length <= 120));
  assert.deepEqual(targets.map((m) => m.kind), ["quality", "speed", "consumption"]);
  assert.deepEqual(settingsOf(targets[0].params), settingsOf({}));
  const ideal = read("../ideals/co-brand.json");
  assert.ok(ideal.ideal && ideal.quality && ideal.speed && ideal.consumption && ideal.sources.length);
  assert.deepEqual(Object.keys(read("./co-brand.sample.json")).sort(), targets.map((m) => m.id).sort());
  const config = read("../config.json");
  assert.ok(config.tabs.some((t) => Array.isArray(t) && t[0] === area));
});

test("reads the real checkout lockups cleanly", async () => {
  const got = await collect({ root: ROOT });
  assert.equal(got[ISSUES].value, 0, JSON.stringify(got[ISSUES]));
  assert.ok(Number.isInteger(got[BYTES].value) && got[BYTES].value > 0 && got[BYTES].value < 1572864);
});
