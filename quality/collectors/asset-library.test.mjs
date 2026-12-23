// Tests for the Asset library tab collector. Run with: node --test quality/collectors/asset-library.test.mjs
import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { test } from "node:test";
import { fileURLToPath } from "node:url";

import { area, collect, settingsOf } from "./asset-library.mjs";

const MISMATCH = "asset-library.manifest_mismatches";
const SPEED = "asset-library.kits_selftest_seconds";
const BYTES = "asset-library.dist_bytes";
const ROOT = fileURLToPath(new URL("../../", import.meta.url));
const NOW = () => "2026-12-23T00:00:00.000Z";
const read = (rel) => JSON.parse(readFileSync(fileURLToPath(new URL(rel, import.meta.url)), "utf8"));

function makeFixture({ bad = false } = {}) {
  const dir = mkdtempSync(join(tmpdir(), "asset-library-collector-"));
  mkdirSync(join(dir, "dist/logo"), { recursive: true });
  const data = Buffer.from("brand-logo-bytes");
  const sha = createHash("sha256").update(data).digest("hex");
  writeFileSync(join(dir, "dist/logo/a.png"), data);
  writeFileSync(join(dir, "dist/brand.json"), JSON.stringify({
    downloads: [
      { file: "logo/a.png", bytes: data.length, sha256: bad ? "0".repeat(64) : sha },
      ...(bad ? [{ file: "logo/missing.png", bytes: 10, sha256: "f".repeat(64) }] : []),
    ],
  }));
  return dir;
}

test("clean fixture reports zero mismatches, kit self-test time, and total bytes", async () => {
  const dir = makeFixture();
  try {
    const got = await collect({
      root: dir,
      run: () => ({ status: 0, stdout: "pass\n", stderr: "", error: null, seconds: 0.4 }),
      now: NOW,
    });
    assert.equal(got[MISMATCH].value, 0);
    assert.equal(got[SPEED].value, 0.4);
    assert.equal(got[BYTES].value, 16);
    assert.equal(got[BYTES].detail[0].label, "logo");
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});

test("bad fixture catches hash mismatch and missing file", async () => {
  const dir = makeFixture({ bad: true });
  try {
    const got = await collect({
      root: dir,
      run: () => ({ status: 3, stdout: "err", stderr: "", error: null, seconds: 0.1 }),
      now: NOW,
    });
    assert.equal(got[MISMATCH].value, 2);
    assert.match(got[SPEED].could_not_check, /exited 3/);
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});

test("missing brand.json returns could_not_check, never 0", async () => {
  const dir = mkdtempSync(join(tmpdir(), "asset-library-empty-"));
  try {
    const got = await collect({ root: dir, run: () => ({ status: 0, stdout: "ok", stderr: "", error: null, seconds: 0.2 }), now: NOW });
    assert.match(got[MISMATCH].could_not_check, /ENOENT/);
    assert.match(got[BYTES].could_not_check, /ENOENT/);
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});

test("targets, ideal, sample, and config agree on the tab", () => {
  const targets = read("../targets/asset-library.json");
  assert.ok(targets.every((m) => m.tab === area && m.id.startsWith(`${area}.`) && m.goal_source && m.means.length <= 120));
  assert.deepEqual(targets.map((m) => m.kind), ["quality", "speed", "consumption"]);
  assert.deepEqual(settingsOf(targets[0].params), settingsOf({}));
  const ideal = read("../ideals/asset-library.json");
  assert.ok(ideal.ideal && ideal.quality && ideal.speed && ideal.consumption && ideal.sources.length);
  assert.deepEqual(Object.keys(read("./asset-library.sample.json")).sort(), targets.map((m) => m.id).sort());
  const config = read("../config.json");
  assert.ok(config.tabs.some((t) => Array.isArray(t) && t[0] === area));
});

test("reads the real dist/brand.json downloads cleanly", async () => {
  const got = await collect({ root: ROOT, params: { runs: 1 } });
  assert.equal(got[MISMATCH].value, 0, JSON.stringify(got[MISMATCH]));
  assert.ok(Number.isInteger(got[BYTES].value) && got[BYTES].value > 0 && got[BYTES].value < 157286400);
});
