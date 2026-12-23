// Tests for the Motion and 3D tab collector. Run with: node --test quality/collectors/motion-3d.test.mjs
import assert from "node:assert/strict";
import { mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { test } from "node:test";
import { fileURLToPath } from "node:url";

import { area, checkGlbBuffer, collect, settingsOf } from "./motion-3d.mjs";

const ISSUES = "motion-3d.asset_issues";
const SPEED = "motion-3d.check_seconds";
const BYTES = "motion-3d.max_glb_bytes";
const ROOT = fileURLToPath(new URL("../../", import.meta.url));
const NOW = () => "2026-12-23T00:00:00.000Z";
const read = (rel) => JSON.parse(readFileSync(fileURLToPath(new URL(rel, import.meta.url)), "utf8"));

function makeGlb() {
  const json = Buffer.from(JSON.stringify({ asset: { version: "2.0" } }));
  const pad = (4 - (json.length % 4)) % 4;
  const chunk = Buffer.concat([json, Buffer.alloc(pad, 0x20)]);
  const header = Buffer.alloc(20);
  header.write("glTF", 0, "ascii");
  header.writeUInt32LE(2, 4);
  header.writeUInt32LE(20 + chunk.length, 8);
  header.writeUInt32LE(chunk.length, 12);
  header.writeUInt32LE(0x4e4f534a, 16);
  return Buffer.concat([header, chunk]);
}

function makeFixture({ bad = false } = {}) {
  const dir = mkdtempSync(join(tmpdir(), "motion-3d-collector-"));
  for (const d of ["dist/3d", "dist/clips", "dist/rive"]) mkdirSync(join(dir, d), { recursive: true });
  writeFileSync(join(dir, "dist/3d/a.glb"), bad ? Buffer.from("nope") : makeGlb());
  if (!bad) writeFileSync(join(dir, "dist/3d/a-poster.jpg"), Buffer.alloc(10));
  writeFileSync(join(dir, "dist/clips/crest-a.mp4"), Buffer.alloc(100));
  if (!bad) {
    writeFileSync(join(dir, "dist/clips/crest-a.json"), "{}");
    writeFileSync(join(dir, "dist/clips/crest-a-poster.jpg"), Buffer.alloc(10));
  }
  writeFileSync(join(dir, "dist/rive/hero.riv"), bad ? Buffer.from("BAD!") : Buffer.from("RIVE1234"));
  if (!bad) {
    writeFileSync(join(dir, "dist/rive/hero-poster.jpg"), Buffer.alloc(10));
    writeFileSync(join(dir, "dist/rive/hero.json"), JSON.stringify({ artboard: { name: "Hero" }, state_machine: { name: "Idle" } }));
  }
  return dir;
}

test("checkGlbBuffer accepts valid glTF 2.0 binary and rejects corrupt bytes", () => {
  assert.equal(checkGlbBuffer(makeGlb()), null);
  assert.equal(checkGlbBuffer(Buffer.from("nope")), "bad glTF magic");
});

test("clean fixture reports zero issues, speed, and largest GLB bytes", async () => {
  const dir = makeFixture();
  try {
    const got = await collect({
      root: dir,
      run: () => ({ status: 0, stdout: "ok\n", stderr: "", error: null, seconds: 0.55 }),
      now: NOW,
    });
    assert.equal(got[ISSUES].value, 0);
    assert.equal(got[SPEED].value, 0.55);
    assert.equal(got[BYTES].value, makeGlb().length);
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});

test("missing or incomplete Rive sidecar json counts as an asset issue", async () => {
  const dir = makeFixture();
  try {
    rmSync(join(dir, "dist/rive/hero.json"));
    const missing = await collect({
      root: dir,
      run: () => ({ status: 0, stdout: "ok\n", stderr: "", error: null, seconds: 0.2 }),
      now: NOW,
    });
    assert.equal(missing[ISSUES].value, 1);
    assert.match(missing[ISSUES].detail[0].label, /missing sidecar json/);
    writeFileSync(join(dir, "dist/rive/hero.json"), JSON.stringify({ artboard: { name: "Hero" } }));
    const incomplete = await collect({
      root: dir,
      run: () => ({ status: 0, stdout: "ok\n", stderr: "", error: null, seconds: 0.2 }),
      now: NOW,
    });
    assert.equal(incomplete[ISSUES].value, 1);
    assert.match(incomplete[ISSUES].detail[0].label, /missing artboard or state_machine/);
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});

test("broken fixture reports every issue and exit 3 returns could_not_check", async () => {
  const dir = makeFixture({ bad: true });
  try {
    const got = await collect({
      root: dir,
      run: () => ({ status: 3, stdout: "needs Pillow\n", stderr: "", error: null, seconds: 0.1 }),
      now: NOW,
    });
    assert.ok(got[ISSUES].value >= 5);
    assert.match(got[SPEED].could_not_check, /exited 3/);
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});

test("missing folders return could_not_check, never 0", async () => {
  const dir = mkdtempSync(join(tmpdir(), "motion-3d-empty-"));
  try {
    const got = await collect({ root: dir, run: () => ({ status: 3, stdout: "no deps", stderr: "", error: null, seconds: 0 }), now: NOW });
    assert.match(got[ISSUES].could_not_check, /ENOENT/);
    assert.match(got[BYTES].could_not_check, /ENOENT/);
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});

test("targets, ideal, sample, and config agree on the tab", () => {
  const targets = read("../targets/motion-3d.json");
  assert.ok(targets.every((m) => m.tab === area && m.id.startsWith(`${area}.`) && m.goal_source && m.means.length <= 120));
  assert.deepEqual(targets.map((m) => m.kind), ["quality", "speed", "consumption"]);
  assert.deepEqual(settingsOf(targets[0].params), settingsOf({}));
  const ideal = read("../ideals/motion-3d.json");
  assert.ok(ideal.ideal && ideal.quality && ideal.speed && ideal.consumption && ideal.sources.length);
  assert.deepEqual(Object.keys(read("./motion-3d.sample.json")).sort(), targets.map((m) => m.id).sort());
  const config = read("../config.json");
  assert.ok(config.tabs.some((t) => Array.isArray(t) && t[0] === area));
});

test("reads the real checkout assets cleanly", async () => {
  const got = await collect({ root: ROOT });
  assert.equal(got[ISSUES].value, 0, JSON.stringify(got[ISSUES]));
  assert.ok(Number.isInteger(got[BYTES].value) && got[BYTES].value > 0 && got[BYTES].value <= 8388608);
});
