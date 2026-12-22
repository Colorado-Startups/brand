# Owners: Who does what

Part 1 of 2 of [`owners.md`](../owners.md).

## Who does what

| Role | Who | Owns | Never |
|---|---|---|---|
| Vision and community | Paul | Where the brand is going, the community, money, sign-ins, irreversible actions, outside contributor PR approvals (decision 34), and Paul's queue | Writes code, picks routine colors, or reviews routine PRs (decision 4; `delegation.md`) |
| Autonomous AI agents | Worktree builder and orchestrator sessions operating under [`AGENTS.md`](../../AGENTS.md) | Code, design, data, documentation, `dist/` and `plugin/` rebuilds, decision log appends, tags, releases, and PRs | Approves its own PR, widens its own authority, or merges without independent review |
| Fresh independent AI reviewers | Independent reviewer session or subagent (ideally a different model family from the author) | Fresh review at the pinned head SHA: checks diff against rules, runs checks, and reports blocking findings | Merges, or edits the branch it reviews |

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#EBF5FE","primaryTextColor":"#001970","primaryBorderColor":"#001970","lineColor":"#001970","textColor":"#001970"}}}%%
flowchart LR
  P["Paul<br/>vision and community"] -->|direction| A["Autonomous AI agents<br/>plan, edit, rebuild dist/"]
  A -->|pull request| R["Independent AI reviewer<br/>fresh review at head SHA"]
  R -->|findings| M["Squash merge<br/>green CI + pinned SHA"]
  A -->|queue item with default| P
```

## Rights

Everything Colorado Startups made here is CC0 1.0, its code is CC0 1.0 or 0BSD, and nothing is enforced, the name, marks and keepers included (`LICENSING.md`, `TRADEMARKS.md`, decisions 65 and 124). Third-party material keeps its own licence. Anything that ships publicly still passes the franchise gate and trademark law.

## Sub-brands

The brand sets no fixed relationship rule for Photon Mountain, Space Peak, Fusion Canyon, or any other region/sub-brand (decision 21). Executing agents record relationship calls case by case in `decisions.md`.

## How a pull request merges

Every pull request follows [`AGENTS.md`](../../AGENTS.md): run `bash tools/verify.sh` locally, wait for required CI (`ci / ci-ok`) to turn green, obtain one fresh independent AI review at the pinned head SHA with no blocking finding, and squash-merge with `--match-head-commit <sha>`. Outside contributor PRs wait for Paul's yes, quoted in the PR (decision 34); `dependabot[bot]` gets normal review (decision 36).
