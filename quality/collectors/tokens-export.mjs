// The brand's own collector for the Tokens export tab (Git Crafter quality/collectors/README.md, the contract).
// Unit U11 built the exports; this tab ships its targets and ideal first, so every metric is not measured, each with
// its reason. Nothing throws and nothing scores 0: a reading that does not exist is could_not_check, never a number.
// A later unit replaces each reason with a reading, one metric at a time.

export const area = "tokens-export";

const SOURCE = "quality/collectors/tokens-export.mjs";

// metric id -> why it is not measured here
export const REASONS = {
  "tokens-export.tailwind_colors_failed":
    "the Tailwind compile needs Tailwind 3 and 4 from npm, which this collector does not install; it runs in cloud-test tailwind-exports only",
  "tokens-export.build_seconds":
    "the export build runs inside the token build that color.token_build_seconds already times; a second reading would count one run twice",
  "tokens-export.quality_tokens_css_bytes":
    "this first version reads no file; the size of dist/quality-tokens.css comes with the tab's first reading",
};

/** Every metric of this tab as not measured, with its reason. */
export async function collect() {
  return Object.fromEntries(Object.entries(REASONS).map(([id, why]) => [id, { could_not_check: `not measured: ${why}`, source: SOURCE }]));
}
