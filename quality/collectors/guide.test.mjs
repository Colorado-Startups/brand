// Tests for the Guide tab collector. Run with: node --test quality/collectors/guide.test.mjs
import assert from "node:assert/strict";
import { mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { test } from "node:test";
import { fileURLToPath } from "node:url";

import { area, collect, settingsOf } from "./guide.mjs";

const ISSUES = "guide.core_issues";
const SPEED = "guide.judge_selftest_seconds";
const BYTES = "guide.shell_bytes";
const ROOT = fileURLToPath(new URL("../../", import.meta.url));
const NOW = () => "2026-12-23T00:00:00.000Z";
const read = (rel) => JSON.parse(readFileSync(fileURLToPath(new URL(rel, import.meta.url)), "utf8"));

function makeFixture({ bad = false } = {}) {
  const dir = mkdtempSync(join(tmpdir(), "guide-collector-"));
  mkdirSync(join(dir, "guide/public"), { recursive: true });
  mkdirSync(join(dir, "dist"), { recursive: true });
  writeFileSync(join(dir, "guide/public/index.html"), "<html></html>");
  if (!bad) writeFileSync(join(dir, "guide/public/404.html"), "<html></html>");
  writeFileSync(join(dir, "guide/public/guide.css"), bad ? "@media (prefers-color-scheme: dark) {}" : "body{}");
  writeFileSync(join(dir, "guide/public/guide.js"), "console.log(1);");
  writeFileSync(join(dir, "guide/public/turntable.js"), "console.log(2);");
  writeFileSync(join(dir, "guide/public/manifest.webmanifest"), JSON.stringify(bad ? {} : { name: "Brand", icons: [{ src: "a.png" }] }));
  writeFileSync(join(dir, "dist/brand.json"), JSON.stringify(bad ? { color: {} } : { color: {}, type: {}, voice: {}, words: {}, downloads: [] }));
  return dir;
}

test("clean fixture reports zero issues, judge time, and shell bytes", async () => {
  const dir = makeFixture();
  try {
    const got = await collect({
      root: dir,
      run: () => ({ status: 0, stdout: "ok\n", stderr: "", error: null, seconds: 0.03 }),
      now: NOW,
    });
    assert.equal(got[ISSUES].value, 0);
    assert.equal(got[SPEED].value, 0.03);
    assert.ok(got[BYTES].value > 0);
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});

test("bad fixture detects missing file, dark media query, bad manifest, and incomplete brand.json", async () => {
  const dir = makeFixture({ bad: true });
  try {
    const got = await collect({
      root: dir,
      run: () => ({ status: 3, stdout: "err", stderr: "", error: null, seconds: 0.1 }),
      now: NOW,
    });
    assert.ok(got[ISSUES].value >= 6);
    assert.match(got[SPEED].could_not_check, /exited 3/);
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});

test("missing guide folder returns could_not_check, never 0", async () => {
  const dir = mkdtempSync(join(tmpdir(), "guide-empty-"));
  try {
    const got = await collect({ root: dir, run: () => ({ status: 0, stdout: "ok", stderr: "", error: null, seconds: 0.02 }), now: NOW });
    assert.match(got[ISSUES].could_not_check, /ENOENT/);
    assert.match(got[BYTES].could_not_check, /ENOENT/);
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});

test("targets, ideal, sample, and config agree on the tab", () => {
  const targets = read("../targets/guide.json");
  assert.ok(targets.every((m) => m.tab === area && m.id.startsWith(`${area}.`) && m.goal_source && m.means.length <= 120));
  assert.deepEqual(targets.map((m) => m.kind), ["quality", "speed", "consumption"]);
  assert.deepEqual(settingsOf(targets[0].params), settingsOf({}));
  const ideal = read("../ideals/guide.json");
  assert.ok(ideal.ideal && ideal.quality && ideal.speed && ideal.consumption && ideal.sources.length);
  assert.deepEqual(Object.keys(read("./guide.sample.json")).sort(), targets.map((m) => m.id).sort());
  const config = read("../config.json");
  assert.ok(config.tabs.some((t) => Array.isArray(t) && t[0] === area));
});

test("reads the real checkout guide cleanly", async () => {
  const got = await collect({ root: ROOT, params: { runs: 1 } });
  assert.equal(got[ISSUES].value, 0, JSON.stringify(got[ISSUES]));
  assert.ok(Number.isInteger(got[BYTES].value) && got[BYTES].value < 153600);
});
