// Tests for the Symbols tab collector. Run with: node --test quality/collectors/symbols.test.mjs
import assert from "node:assert/strict";
import { mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { test } from "node:test";
import { fileURLToPath } from "node:url";

import { area, collect, settingsOf } from "./symbols.mjs";

const ISSUES = "symbols.manifest_issues";
const SPEED = "symbols.check_seconds";
const BYTES = "symbols.max_emoji_bytes";
const ROOT = fileURLToPath(new URL("../../", import.meta.url));
const NOW = () => "2026-12-23T00:00:00.000Z";
const read = (rel) => JSON.parse(readFileSync(fileURLToPath(new URL(rel, import.meta.url)), "utf8"));

function makeFixture({ bad = false } = {}) {
  const dir = mkdtempSync(join(tmpdir(), "symbols-collector-"));
  mkdirSync(join(dir, "dist/emoji"), { recursive: true });
  mkdirSync(join(dir, "dist/channels"), { recursive: true });
  mkdirSync(join(dir, "dist/favicons/alpha"), { recursive: true });
  writeFileSync(join(dir, "dist/emoji/alpha.png"), Buffer.alloc(4096));
  writeFileSync(join(dir, "dist/channels/alpha-avatar-512.png"), Buffer.alloc(1024));
  for (const f of ["favicon.ico", "icon-192.png", "icon-512.png", "apple-touch-icon.png"]) {
    if (!(bad && f === "icon-512.png")) writeFileSync(join(dir, "dist/favicons/alpha", f), Buffer.alloc(256));
  }
  writeFileSync(join(dir, "dist/emoji/emoji.json"), JSON.stringify({
    crests: [{ id: "alpha", file: bad ? "emoji/missing.png" : "emoji/alpha.png" }],
    use: [{ emoji: bad ? "X" : "A" }],
    pillars: [{ id: "p", emoji: bad ? "X" : "B" }],
    never: [{ emoji: "X" }],
  }));
  writeFileSync(join(dir, "dist/channels/channels.json"), JSON.stringify({ regions: { alpha: {} } }));
  return dir;
}

test("clean fixture returns zero issues, speed from runner, and largest emoji size", async () => {
  const dir = makeFixture();
  try {
    const got = await collect({
      root: dir,
      run: () => ({ status: 0, stdout: "ok\n", stderr: "", error: null, seconds: 1.234 }),
      now: NOW,
    });
    assert.equal(got[ISSUES].value, 0);
    assert.deepEqual(got[ISSUES].detail, []);
    assert.equal(got[SPEED].value, 1.234);
    assert.equal(got[BYTES].value, 4096);
    assert.equal(got[BYTES].detail[0].label, "alpha.png");
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});

test("detects banned/duplicate crest stand-ins and U+FE0F variants", async () => {
  const dir = makeFixture();
  try {
    writeFileSync(join(dir, "dist/emoji/emoji.json"), JSON.stringify({
      crests: [{ id: "alpha", file: "emoji/alpha.png", stand_in: "\u{1F3D4}\uFE0F" }],
      use: [{ emoji: "\u{1F3D4}" }],
      pillars: [{ id: "p", emoji: "\u26AB\uFE0F" }],
      never: [{ emoji: "\u26AB" }],
    }));
    const got = await collect({
      root: dir,
      run: () => ({ status: 0, stdout: "ok\n", stderr: "", error: null, seconds: 0.2 }),
      now: NOW,
    });
    assert.equal(got[ISSUES].value, 2);
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});

test("detects banned, duplicate, missing emoji and missing favicon, and turns exit 3 into could_not_check", async () => {
  const dir = makeFixture({ bad: true });
  try {
    const got = await collect({
      root: dir,
      run: () => ({ status: 3, stdout: "needs Pillow\n", stderr: "", error: null, seconds: 0.1 }),
      now: NOW,
    });
    assert.equal(got[ISSUES].value, 5);
    assert.equal(got[SPEED].value, undefined);
    assert.match(got[SPEED].could_not_check, /exited 3/);
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});

test("missing manifests return could_not_check, never 0", async () => {
  const dir = mkdtempSync(join(tmpdir(), "symbols-empty-"));
  try {
    const got = await collect({ root: dir, run: () => ({ status: 3, stdout: "no deps", stderr: "", error: null, seconds: 0 }), now: NOW });
    assert.match(got[ISSUES].could_not_check, /ENOENT/);
    assert.match(got[BYTES].could_not_check, /ENOENT/);
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});

test("targets, ideal, sample, and config agree on the tab", () => {
  const targets = read("../targets/symbols.json");
  assert.ok(targets.every((m) => m.tab === area && m.id.startsWith(`${area}.`) && m.goal_source && m.means.length <= 120));
  assert.deepEqual(targets.map((m) => m.kind), ["quality", "speed", "consumption"]);
  assert.deepEqual(settingsOf(targets[0].params), settingsOf({}));
  const ideal = read("../ideals/symbols.json");
  assert.ok(ideal.ideal && ideal.quality && ideal.speed && ideal.consumption && ideal.sources.length);
  assert.deepEqual(Object.keys(read("./symbols.sample.json")).sort(), targets.map((m) => m.id).sort());
  const config = read("../config.json");
  assert.ok(config.tabs.some((t) => Array.isArray(t) && t[0] === area));
});

test("reads the real checkout manifests cleanly", async () => {
  const got = await collect({ root: ROOT });
  assert.equal(got[ISSUES].value, 0, JSON.stringify(got[ISSUES]));
  assert.ok(Number.isInteger(got[BYTES].value) && got[BYTES].value > 0 && got[BYTES].value <= 131072);
});
