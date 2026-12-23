// Tests for the Voice tab collector. Run with: node --test quality/collectors/voice.test.mjs
import assert from "node:assert/strict";
import { mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { test } from "node:test";
import { fileURLToPath } from "node:url";

import { area, collect, parseGate, settingsOf } from "./voice.mjs";

const FINDINGS = "voice.franchise_findings";
const SPEED = "voice.gate_seconds";
const BYTES = "voice.data_bytes";
const ROOT = fileURLToPath(new URL("../../", import.meta.url));
const NOW = () => "2026-12-23T00:00:00.000Z";
const read = (rel) => JSON.parse(readFileSync(fileURLToPath(new URL(rel, import.meta.url)), "utf8"));

test("parseGate reads finding counts and rejects unrelated output", () => {
  assert.equal(parseGate("franchise_gate: 0 finding(s)\n"), 0);
  assert.equal(parseGate("franchise_gate: 4 finding(s) in 2 file(s)\n"), 4);
  assert.equal(parseGate("unexpected output"), null);
});

test("clean fixture reports findings, median speed, and data YAML bytes", async () => {
  const dir = mkdtempSync(join(tmpdir(), "voice-collector-"));
  try {
    mkdirSync(join(dir, "data"));
    writeFileSync(join(dir, "data/voice.yaml"), "voice: plain\n");
    writeFileSync(join(dir, "data/words.yaml"), "words: plain\n");
    let i = 0;
    const secs = [0.5, 0.2, 0.9];
    const got = await collect({
      root: dir,
      run: () => ({ status: 0, stdout: "franchise_gate: 0 finding(s)\n", stderr: "", error: null, seconds: secs[i++] }),
      now: NOW,
    });
    assert.equal(got[FINDINGS].value, 0);
    assert.equal(got[SPEED].value, 0.5);
    assert.equal(got[BYTES].value, 26);
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});

test("exit 3 and missing files return could_not_check, never 0", async () => {
  const dir = mkdtempSync(join(tmpdir(), "voice-empty-"));
  try {
    const got = await collect({
      root: dir,
      run: () => ({ status: 3, stdout: "could not check\n", stderr: "", error: null, seconds: 0.1 }),
      now: NOW,
    });
    assert.match(got[FINDINGS].could_not_check, /exited 3/);
    assert.match(got[SPEED].could_not_check, /exited 3/);
    assert.match(got[BYTES].could_not_check, /ENOENT/);
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});

test("targets, ideal, sample, and config agree on the tab", () => {
  const targets = read("../targets/voice.json");
  assert.ok(targets.every((m) => m.tab === area && m.id.startsWith(`${area}.`) && m.goal_source && m.means.length <= 120));
  assert.deepEqual(targets.map((m) => m.kind), ["quality", "speed", "consumption"]);
  assert.deepEqual(settingsOf(targets[0].params), settingsOf({}));
  const ideal = read("../ideals/voice.json");
  assert.ok(ideal.ideal && ideal.quality && ideal.speed && ideal.consumption && ideal.sources.length);
  assert.deepEqual(Object.keys(read("./voice.sample.json")).sort(), targets.map((m) => m.id).sort());
  const config = read("../config.json");
  assert.ok(config.tabs.some((t) => Array.isArray(t) && t[0] === area));
});

test("reads the real franchise gate and voice YAML on this checkout", async () => {
  const got = await collect({ root: ROOT, params: { runs: 1 } });
  assert.equal(got[FINDINGS].value, 0, JSON.stringify(got[FINDINGS]));
  assert.ok(Number.isInteger(got[BYTES].value) && got[BYTES].value > 0 && got[BYTES].value < 102400);
});
