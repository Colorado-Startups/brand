// Tests for the Color tab's collector. Every command is a stand-in except the last test, which runs the
// real lint on this checkout so a change to its report shows here first.
// Run with: node --test quality/collectors/color.test.mjs
import assert from "node:assert/strict";
import { mkdtempSync, readFileSync, rmSync, writeFileSync, mkdirSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { test } from "node:test";
import { fileURLToPath } from "node:url";

import { collect, parseLint, settingsOf } from "./color.mjs";

const NAVY = "color.navy_floor_violations";
const SPEED = "color.token_build_seconds";
const BYTES = "color.tokens_css_bytes";
const ROOT = fileURLToPath(new URL("../../", import.meta.url));
const NOW = () => "2026-11-28T00:00:00.000Z";

// The lint's report as it prints it in warn mode: findings, then the per-file counts, then the summary.
const REPORT = [
  // A finding line, its color left out so this file stays clean under the lint's --dir mode.
  "dist/tokens.css:12: floor: (a night value) (L 0.171 C 0.083 Y 0.0046)",
  "check_ink: findings per file",
  "      2  dist/README.md",
  "     25  dist/tokens.css",
  "     13  tokens/brand_tokens.yaml",
  "check_ink: 40 finding(s) in 3 file(s), 4 exempt, 1 file(s) not checked (warn mode, exit 0)",
  "",
].join("\n");
const CLEAN = "check_ink: 0 finding(s) in 0 file(s), 0 exempt, 0 file(s) not checked (warn mode, exit 0)\n";

// A run stand-in: the lint answers `lint`, each build check the next of `builds`; every call is logged.
function fakeRun({ lint = { status: 0, stdout: REPORT }, builds = [{ status: 0, seconds: 0.3 }] } = {}, calls = []) {
  let b = 0;
  return (cmd, args) => {
    calls.push([cmd, ...args].join(" "));
    const base = { stdout: "", stderr: "", error: null, seconds: 0.1 };
    if (args.includes("--check")) return { ...base, stdout: "build_guide_data: dist/tokens.css is fresh\n", ...builds[Math.min(b++, builds.length - 1)] };
    return { ...base, ...lint };
  };
}

// A repo folder holding only a token file of `bytes` bytes.
function repoWith(bytes) {
  const dir = mkdtempSync(join(tmpdir(), "color-collector-"));
  mkdirSync(join(dir, "dist"));
  writeFileSync(join(dir, "dist", "tokens.css"), ":root{}".padEnd(bytes, " "));
  return dir;
}

test("parseLint reads the summary and each file's count, and refuses a report with no summary", () => {
  assert.deepEqual(parseLint(REPORT), {
    findings: 40, files: 3, exempt: 4, unchecked: 1,
    perFile: [{ path: "dist/README.md", count: 2 }, { path: "dist/tokens.css", count: 25 }, { path: "tokens/brand_tokens.yaml", count: 13 }],
  });
  assert.deepEqual(parseLint(CLEAN), { findings: 0, files: 0, exempt: 0, unchecked: 0, perFile: [] });
  assert.equal(parseLint("check_ink: could not read navy: no Blue hex\n"), null);
});

test("a good read: the findings, the files with the most first, the median build time and the file's size", async () => {
  const dir = repoWith(5136);
  try {
    const calls = [];
    const builds = [{ status: 0, seconds: 0.4 }, { status: 0, seconds: 0.2 }, { status: 0, seconds: 0.9 }];
    const got = await collect({ root: dir, params: { runs: 3, rows: 2 }, run: fakeRun({ builds }, calls), now: NOW });
    assert.equal(got[NAVY].value, 40);
    assert.deepEqual(got[NAVY].detail, [{ label: "dist/tokens.css", value: 25, unit: "findings" }, { label: "tokens/brand_tokens.yaml", value: 13, unit: "findings" }], "rows: 2 keeps the two largest");
    assert.match(got[NAVY].source, /3 file\(s\), 4 exempt, 1 not checked$/);
    assert.equal(got[SPEED].value, 0.4, "0.2, 0.4, 0.9: the median is 0.4, so one slow run does not set it");
    assert.equal(got[SPEED].detail.length, 3);
    assert.equal(got[BYTES].value, 5136);
    assert.equal(got[BYTES].detail[0].value, 5136);
    assert.ok(got[BYTES].detail[1].value < 5136, "the gzip row is smaller than the raw file");
    assert.deepEqual(calls, ["python3 -I tools/check_ink.py", ...Array(3).fill("python3 -I tools/build_guide_data.py --check")]);
    for (const id of [NAVY, SPEED, BYTES]) assert.equal(got[id].read_at, NOW());
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});

test("block mode's exit 1 still counts; an even number of runs reads the mean of the middle two", async () => {
  const dir = repoWith(100);
  try {
    const got = await collect({ root: dir, params: { runs: 2 }, run: fakeRun({ lint: { status: 1, stdout: CLEAN }, builds: [{ status: 0, seconds: 0.2 }, { status: 0, seconds: 0.4 }] }), now: NOW });
    assert.equal(got[NAVY].value, 0);
    assert.deepEqual(got[NAVY].detail, []);
    assert.equal(got[SPEED].value, 0.3);
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});

test("a lint that could not check, or no python, is could_not_check with the reason, never 0", async () => {
  const dir = repoWith(100);
  try {
    const three = await collect({ root: dir, run: fakeRun({ lint: { status: 3, stdout: "check_ink: could not read navy: no Blue hex\n" } }), now: NOW });
    assert.equal(three[NAVY].value, undefined);
    assert.match(three[NAVY].could_not_check, /exited 3: check_ink: could not read navy/);
    const noPython = { status: null, stdout: "", stderr: "", error: Object.assign(new Error("spawn python3 ENOENT"), { code: "ENOENT" }), seconds: 0 };
    const none = await collect({ root: dir, run: () => noPython, now: NOW });
    for (const id of [NAVY, SPEED]) assert.match(none[id].could_not_check, /did not run: ENOENT/);
    assert.equal(none[BYTES].value, 100, "the file's size needs no python");
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});

test("no PyYAML leaves the time not measured; a stale build leaves the size not measured; a missing file too", async () => {
  const dir = repoWith(100);
  try {
    const noYaml = await collect({ root: dir, run: fakeRun({ builds: [{ status: 3, stdout: "build_guide_data: PyYAML is missing; could not build or check\n" }] }), now: NOW });
    assert.match(noYaml[SPEED].could_not_check, /exited 3: build_guide_data: PyYAML is missing/);
    assert.equal(noYaml[BYTES].value, 100);
    const stale = await collect({ root: dir, run: fakeRun({ builds: [{ status: 1, stdout: "build_guide_data: dist/tokens.css is stale\n" }] }), now: NOW });
    assert.equal(typeof stale[SPEED].value, "number", "a stale check still ran its whole build");
    assert.match(stale[BYTES].could_not_check, /exited 1, so dist\/tokens\.css may be stale/);
    const gone = await collect({ root: dir, params: { tokens_css: "dist/none.css" }, run: fakeRun(), now: NOW });
    assert.match(gone[BYTES].could_not_check, /could not read dist\/none\.css: ENOENT/);
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});

test("its targets: one metric of each kind on the color tab, every field the page needs, params the defaults", () => {
  const targets = JSON.parse(readFileSync(new URL("../targets/color.json", import.meta.url), "utf8"));
  assert.deepEqual(targets.map((t) => t.id), [NAVY, SPEED, BYTES]);
  assert.deepEqual(targets.map((t) => t.kind), ["quality", "speed", "consumption"]);
  for (const t of targets) {
    for (const field of ["id", "tab", "kind", "label", "means", "unit", "goal", "near", "direction", "goal_source", "source", "defined"]) assert.ok(t[field] !== undefined && t[field] !== "", `${t.id} has ${field}`);
    assert.equal(t.tab, "color");
    assert.equal(t.direction, "lower");
    assert.ok(t.near > t.goal, `${t.id}: near sits on the worse side of goal`);
    assert.ok(t.means.length <= 120, `${t.id}: means fits the page's 120 characters (Git Crafter quality/score.mjs TEXT_FIELDS)`);
    assert.match(t.goal_source, /20\d\d-\d\d-\d\d/, `${t.id}: goal_source is dated`);
  }
  assert.equal(targets[0].goal, 0, "the navy floor's goal is the rule itself");
  assert.deepEqual(settingsOf(targets[0].params), settingsOf({}), "the targets' params are the defaults");
  const sample = JSON.parse(readFileSync(new URL("./color.sample.json", import.meta.url), "utf8"));
  assert.deepEqual(Object.keys(sample), [NAVY, SPEED, BYTES], "the sample holds the three ids");
  for (const e of Object.values(sample)) assert.ok(Number.isFinite(e.value) && e.source && e.read_at);
});

test("the real lint on this checkout prints a report the parser reads", async () => {
  const navy = (await collect({ root: ROOT, params: { runs: 1 } }))[NAVY];
  // Only a machine with no python3 may answer with a reason: the lint itself needs nothing past the standard library.
  if (/did not run: ENOENT/.test(navy.could_not_check ?? "")) return;
  assert.ok(Number.isInteger(navy.value), `the lint's report changed shape, or it could not check: ${JSON.stringify(navy)}`);
  const rows = navy.detail.reduce((sum, d) => sum + d.value, 0);
  assert.ok(rows <= navy.value && (navy.value === 0) === (navy.detail.length === 0), "the per-file rows add up to at most the total");
});
