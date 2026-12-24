# Contributing

**Precedence.** `CLAUDE.md` wins over this page; fix this page if they disagree.

| Step | Where |
|---|---|
| An idea | [Discussions: Ideas](https://github.com/Colorado-Startups/brand/discussions/categories/ideas) |
| A bug | [Issue forms](https://github.com/Colorado-Startups/brand/issues/new/choose) |
| A pull request | Run `bash tools/verify.sh`; sign off each commit (`git commit -s`, the DCO); Paul approves outside PRs (decision 34) |

Autonomous AI agents make every logo, mark, template and asset (decision 5). You use the brand, report what looks wrong, and suggest changes by issue or pull request. Paul approves every outside pull request before it merges (decision 34).

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#EBF5FE","primaryTextColor":"#001970","primaryBorderColor":"#001970","lineColor":"#001970","textColor":"#001970"}}}%%
flowchart TD
  Q{What do you need?}
  Q -->|Use it in another repo| R[Pin a tag in brand.lock.json<br/>and verify sha256]
  Q -->|Make something for an event| T[Start from a template<br/>in templates/]
  Q -->|Reuse it| M[LICENSING.md: CC0 1.0, code CC0 or 0BSD,<br/>nothing reserved]
  Q -->|Something looks off| I[Open an issue]
  Q -->|Change the brand| S[Open an issue with your reason]
  S --> D[The autonomous executor decides<br/>and logs it in decisions.md]
  D --> N[A release ships it]
```

## A good issue

- **Where:** the URL, file path or screenshot.
- **What:** what you saw and what you expected.
- **Rule:** the rubric rule it breaks, if one fits (`governance/audit/rubric.yaml`: `logo-variant`, `palette`, `type`, `voice-lint`, `clear-space`, `contrast`, `naming`, `register`).

## Pull requests

Typo and docs fixes are welcome as pull requests. Anything that changes how the brand looks or sounds starts as an issue, because the autonomous executor makes and logs that call.

## Regions and volunteers

Keep the name as the lockup writes it ("Colorado Startups · Golden") and start from a template. Never redraw the logo, recolor it or pick new fonts. Ask in an issue and an autonomous agent makes what you need.

## Never

- Ship anything that borrows a name, emblem, script or picture from a game or film franchise.
- Show a keeper without saying it is a Hero Agent.
