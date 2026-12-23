// The brand's own collector for the Tokens export tab (Git Crafter quality/collectors/README.md, the contract).
// Unit U11 built the exports; unit U40 reads dist/quality-tokens.css directly while leaving the two metrics that
// need Tailwind npm installs or duplicate color.token_build_seconds as honest could_not_check reasons.
import { readFileSync } from "node:fs";
import { join } from "node:path";
import { gzipSync } from "node:zlib";

export const area = "tokens-export";

const SOURCE = "quality/collectors/tokens-export.mjs";
const BYTES = "tokens-export.quality_tokens_css_bytes";

// metric id -> why it is not measured here
export const REASONS = {
  "tokens-export.tailwind_colors_failed":
    "the Tailwind compile needs Tailwind 3 and 4 from npm, which this collector does not install; it runs in cloud-test tailwind-exports only",
  "tokens-export.build_seconds":
    "the export build runs inside the token build that color.token_build_seconds already times; a second reading would count one run twice",
};

/** Settings with defaults: the Quality page tokens CSS path. */
export function settingsOf(params = {}) {
  return {
    quality_tokens_css: params.quality_tokens_css || "dist/quality-tokens.css",
  };
}

/** The Tokens export tab's three readings: two stated reasons and the live size of dist/quality-tokens.css. */
export async function collect({ root = process.cwd(), params = {}, now = () => new Date().toISOString() } = {}) {
  const cfg = settingsOf(params);
  const out = Object.fromEntries(Object.entries(REASONS).map(([id, why]) => [id, { could_not_check: `not measured: ${why}`, source: SOURCE }]));
  const bytesSource = `size of ${cfg.quality_tokens_css} as checked out, with its gzip size`;
  try {
    const bytes = readFileSync(join(root, cfg.quality_tokens_css));
    out[BYTES] = {
      value: bytes.length,
      detail: [
        { label: "raw", value: bytes.length, unit: "bytes" },
        { label: "gzip", value: gzipSync(bytes).length, unit: "bytes" },
      ],
      source: bytesSource,
      read_at: now(),
    };
  } catch (err) {
    out[BYTES] = {
      could_not_check: `could not read ${cfg.quality_tokens_css}: ${err.code ?? err.message}`,
      source: bytesSource,
    };
  }
  return out;
}
