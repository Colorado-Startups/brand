# U{id}: {unit name}

Decision {n}. Plan section {n} in [`plan-r4.md`](../plan-r4.md). PR #{n} at `{sha}`.

## Proof

| Done when (plan section 12) | Command | Result |
|---|---|---|
| {the unit's done-when cell} | `bash tools/verify.sh` | exit 0 |
| {one row per check} | `{command}` | {count, figure or run link} |

## Sheet

One contact sheet or screenshot in `U{id}-sheets/`, under 4 MB so `tools/vendor/export_scan.py` reads it (U20):

`![{what it shows}](U{id}-sheets/{file}.png)`

## Links

| What | Where |
|---|---|
| Issue | #{n} |
| CI or cloud-test run | {run URL} |
| Decision | `decisions.md` {n} |
| Before and after | {sheet or path} |

<!-- At most 150 words of prose (a goal): numbers and commands go in the tables. No em dash. Delete this comment. -->
