# Colorado Startups brand update: the land of light and color

Plan of 2026-11-28, revision 4, after three independent reviews. Status: approved by Paul on 2026-11-28. Progress log: [`docs/brand-update/progress.md`](brand-update/progress.md).

## Review report

Three fresh reviewers who had seen none of the planning work checked this plan, in two rounds. In round one, one reviewer mapped the plan to the original prompt and hunted for better approaches, and another verified every repo, path, link, source, tool and ratio. Their findings and Paul's answers produced revision 3. In round two, a third fresh reviewer checked revision 3 and found more. Every finding from both rounds is fixed in this text. The round-two fixes were checked by the author's own scripts and reads, not by a fourth reviewer.

### Coverage of the original prompt

| Requirement | Where in this plan | Status |
|---|---|---|
| Core idea and the six "state of" lines | §1, §6 pillars | ✅ three proofs sourced now, three sourced in unit U15a |
| Color rule: light into color; no black in all 11 named places; navy darkest; light grounds | §6 | ✅ |
| Colorado first, theme second | §7 enforcement table | ✅ |
| Region table, every cell, and the three context bullets | §7 | ✅ |
| Every conflict with older lore listed | §13, 30 rows; three review rounds each added some, so more may surface in the build and will be logged the same way | ✅ |
| Only vision, billing and brand questions reach Paul; recommended option first | §3, §12 stops | ✅ one batch in planning; the rest came up in this review and were asked as they surfaced |
| Repos read; git-crafter-overlay not used | §10 source map | ✅ |
| Issues with duplicate search, templates, labels; cards linked to issues | §10 | ✅ |
| Quality, Speed and Consumption for each GitHub tab and each feature, Git Crafter's pattern | §10 | ✅ |
| No secrets committed | §12 rules | ✅ |
| Claude desktop app setup and Paul's hands-on list | §11 | ✅ |
| Tools: what is installed, what is used and why | §9 | ✅ |
| Visual standard: 3D, motion, interactive, charts; a visual plan | §8 rows 12 to 17, every section | ✅ |
| Writing rules: no em dashes, humor that lands, no self-deprecation | §8 row 19, §12 rules | ✅ |
| Save the plan, keep a progress log and task list, small commits by the templates | §12 | ✅ |
| Steps 1 to 3 (discover), 4 (research, cited), 5 (color research, WCAG AA), 6 (IP as a brand question) | §1, §4, §6, §3 | ✅ |
| Step 7: all twelve plan parts | §1 to §15 | ✅ |
| Steps 8 to 10: build, verify, report | §12, §15 | ✅ |

### What the review caught, and the fix

| Caught | Fix |
|---|---|
| The image regrade (screening with navy) would turn skin tones purple; its first replacement still shifted deep skin shadows and could not survive JPEG or video encoding | A toe curve that changes nothing at lightness 0.30 or above and leaves a 7-level margin for lossy files. Black hair does turn slate navy, which is stated plainly and shown to Paul first (§6) |
| Greys and brown-blacks slipped past the ban (`#595959`, `#3B1F0B`), and navy was not truly the darkest allowed color (`#06007E` beat it on white) | A luminance floor beside the lightness floor, plus two more tests: deep colors must be clearly colors, and nothing is a pure grey (§6) |
| The lint reads source text, so browser-default and SVG-default black were invisible to it | A rendered audit in CI walks computed styles and screenshots (§6, §15) |
| A 0.1% raster pass still allowed a solid black blob | A largest-connected-region test is added |
| The 3D route (TRELLIS.2) would still send images through a Bria cut-out model, and each model costs two GPU calls | Moot: Paul named Meshy for 3D (decision 73) |
| One State web color is darker than navy (`#001049`) | Dropped; every other kept color was run through the three tests (§6) |
| Minutes per render cited the wrong decision; the free credit is $1.72, not $2.00 | Corrected with the decisions that hold the numbers (§12) |
| Domain status was wrong twice: first all three `.co` domains were assumed live, then none. spacepeak.co went live during this review | §7 states it as checked at 11:24 MT; the Space Peak change is proven on a branch preview before it merges |
| Counts were off: 54 color names not 86, 25 night values not 24, eight repos not seven | Corrected |
| Sources that could not be opened (Cleave 2016, Justia, Westword) or did not say what the plan said | Removed or replaced with sources that were opened (§4, §16) |
| Chart and border colors failed 3:1 on tinted panels | A fourth "mark" step, gated on every ground (§6) |
| The Quality pages we publish use Git Crafter's default colors, whose text is near-black | `tokens_css` points at a brand file that keeps the names the page draws with (§10) |
| 12 lore conflicts were missing, including Photon Mountain's ban on flag gold and its Summit Sun rule against prisms | All listed in §13 |
| "Fort Collins only" could have deleted Loveland and Windsor from maps | They stay in data; only their fantasy branding is held (§7) |
| Units too large for one PR; a shared log file would conflict | Units split to 40, each with its inputs and owner; one evidence file per unit (§12) |
| Live sites would mix light pages with dark art for days | Regraded art ships in the first tag (§12) |
| Metric names collided with Git Crafter's own collector; the color tab landed after the fix | `color.*` ids in the repo's own collector, built in W0 so the drop is measured (§10) |
| "No trademarked word reaches a public file" contradicted the art prompts | Reworded to shipped files and sites (§7) |
| 3D from a flat crest gives a relief; the viewer's default shadow is black | Three-quarter statues as the 3D source; a navy shadow (§7) |
| The pixel test could not pass on JPEG or video: black landed exactly on navy with no margin | The regrade lifts to just above navy, leaving 7 levels a channel; files are tested as shipped, after encoding (§6) |
| Units lacked inputs or owners: brand had no feature issue form, no unit did the channel uploads, the final pin or the `CLAUDE.md` block, and the public guide would have broken between two merges | Each is added; the guide goes light before the tokens change (§12) |
| Rive's $17 a month was missing from the approval table | Added, with a cancel reminder (§3) |
| Dark art used as a ground escaped the grounds rule | A picture behind text must be light; darker art sits in a frame (§6) |
| The trademark source was misdescribed: a request for more time to oppose, not an opposition | Reworded (§13) |
| Decision 46 (no taglines) and decision 15 (two themes) were missing from the conflicts; `claudius-pro` was never mentioned | Added (§13, §10) |
| Gaps in another owner's repo were "request notes", not issues | Filed as issues in brand that link the lines; the house rule that bars filing them there is named (§10) |
| Two reviewers left files behind against their read-only briefs: 8 lists of file names in the session's temp folder, and one PDF that the fetch tool saved on its own | No repo or setting was touched; noted here for the record |

### Improvements applied (none changes vision, billing or meaning)

| Improvement | Where |
|---|---|
| Four steps per hue; glows evened in vividness | §6 |
| Three clear tests for "near-black", read from navy in the token file | §6 |
| Region mode: one set of names that each region fills, so one component works everywhere and maps to Figma modes | §6 |
| A generated contrast matrix (every ink and mark on every ground) and a color-vision check with the repo's own bar | §6 |
| Links move from State Red to Bluebird, so red means Fusion Canyon or danger, never a link | §6 |
| A role map from the 42 old roles to the new steps, built first | U10 |
| The Quality pattern written in exact file terms; process maps named | §10 |
| 40 units with needs and proof, gates per wave, a resume procedure, failure handling, backups | §12 |
| 3D, motion, interactive pieces, infographics and maps listed as deliverables of the main release | §8 |
| An inventory of what is installed, with what is used and what is not | §9 |

### Calls that were Paul's, and his answers (2026-11-28)

| Question | Recommended | Paul's answer |
|---|---|---|
| Palette tuning | Refined | Refined |
| Photon Mountain's three city paintings carry other themes | One theme per region | "Leave the specific city designs alone for now just focus on the regions." |
| Site marks (Summit Sun, two walls) and the creature crests | Crest for the family, site mark stays | Creature replaces the mark |
| Code and vector art beside decision 37 | Allow for UI pieces | Images come only from Meshy, FIBO 2.0, LTX-V 2.5 and Rive (animation only), to keep the style consistent |
| Meshy plan | Pro, one month, $20 | Pro, one month, $20 |
| A partner's black logo | Color version, else navy name | Their logo as sent |
| The Colorado Compute line | Supported by | "Built jointly by Colorado Startups and Colorado Compute." |
| Wording of the core idea | Light becomes color | Research it and pick the coolest wording: done in §4, pick in §6 |
| Where to record the Meshy approval, since this account's facts file lives in git-crafter-overlay | Record it there, one file | Paul asked why the overlay exists and why his own repos are not the home. Answered; then: record in `Colorado-Startups/compute` and `paul-co-startups/logins`, leave the overlay untouched |

### Still open (defaults apply; none blocks the start)

| Question | Default |
|---|---|
| Symbol finals, two rounds, with the art references named on each sheet | Everything else continues |
| Black hair turns slate navy when a portrait is regraded | The rule holds. Paul sees one graded portrait before any other portrait is touched |
| City paintings: the reading of "leave alone" is no redesign and no re-render, but tones darker than navy are still lifted | Regrade only. Say the word and they are skipped entirely |
| "Where light breaks into color." beside decision 46's "no taglines" | It is a line of copy for pages and posts. It never rides with the logo or on a card |
| "Southern Colorado" goes onto the live spacepeak.co now, while its map and town list wait | The label changes with the first pass; the map and towns wait for Paul's word (Pueblo, for one) |
| Does the no-black rule extend to Colorado Compute's own kit? | No. An issue in brand holds the gap for that account |
| Gaps in Git Crafter (near-black card ink, one hard-coded shadow) | Filed as issues in brand that link the lines. Say the word and they are filed in SoulCraft-Org/git-crafter instead |
| When do the city designs get their own pass? | Not in this plan; an issue holds the place |

## 1. One screen

| | |
|---|---|
| 💡 Core idea | Colorado is the land of light. Light makes color: no light, no color. "Colorado" is Spanish for "colored red" ([State Symbols USA](https://statesymbolsusa.org/symbol/colorado/name-origin/colorado-state-name-origin)). |
| ✨ Line of copy | "Where light breaks into color." Never a tagline locked to the logo (decision 46). |
| 🎨 Color | White grounds. Navy `#001970` is the darkest color anywhere. Seven hues named for Colorado, each in four steps: mist, glow, mark, ink. |
| 🚫 Black | Banned everywhere, in code and in every shipped pixel. A lint and a rendered audit enforce it. No dark mode, no dark grounds. One exception: a partner's own logo, shown as sent. |
| 🏔️ Regions | Photon Mountain 🐉 white and gold. Fusion Canyon 🐦‍🔥 red and orange. Space Peak 🦅 blue and violet. The creature crest is each region's logo. |
| 🧭 Balance | Real Colorado first: real places, people, industries. The fantasy theme sits on top. |
| 🖼️ Images | FIBO 2.0 for stills, LTX-V 2.5 for video, Meshy for 3D, Rive for animation. Nothing else draws an image. |
| 📦 Ships | Brand `v5.0.0-alpha.1` first (tokens, the lint, regraded art), so the sites go light at once. Symbols, 3D, motion, templates and the full kit follow to `v5.0.0`. |
| 📏 Size measured | Eight repos: brand plus seven consumers, and two record entries in the compute and logins repos. About 370 dark values in the five site repos, 25 night values and 7 night roles in brand, 15 dark rasters (discovery sweeps, 2026-11-28). |
| 🤖 How | 40 units an agent can finish and prove alone, in five waves, with a gate after each. |
| 💵 Money | $20: one month of Meshy Pro, approved by Paul. Rive Cadet at $17 a month, which he approved on 2026-11-16, starts when he subscribes. Everything else runs on free lanes. |

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#EBF5FE","primaryTextColor":"#001970","primaryBorderColor":"#001970","lineColor":"#001970","textColor":"#001970"}}}%%
flowchart LR
  L["☀️ White light"] --> P{{"Prism"}}
  P --> R["Red Rocks"] & O["Alpenglow"] & Y["Aspen Gold"] & G["Meadow"] & T["Hanging Lake"] & B["Bluebird"] & V["Columbine"]
  R & O --> FC["🐦‍🔥 Fusion Canyon"]
  Y --> PM["🐉 Photon Mountain"]
  B & V --> SP["🦅 Space Peak"]
  G & T --> CS["Colorado Startups, statewide"]
```

## 2. Context

Paul's brief of 2026-11-28 sets a new core idea and a hard color rule. The brand today leads with the State palette, a dwarven forge world, a dark mode and painted navy-to-black grounds. Three discovery sweeps, live research and three independent reviews found where the brand and its consumers conflict with the brief. This plan fixes those, writes the guidelines, and builds the assets and the systems that keep it true.

## 3. Paul's decisions and what approval authorizes

| # | Decision (all 2026-11-28) |
|---|---|
| 67 | Space Peak means "The peak of flight, the gateway to space." |
| 68 | Palette: the Prism on State anchors, refined (§6) |
| 69 | Light only. No dark mode |
| 70 | Theme IP: art prompts name the game, film or show every time. A trademarked word (hobbit, draenei) never appears on a website or in a shipped file; say halflings. Echo names such as Linken and Legallas are used always. Decisions 39, 40 and 44 stand |
| 71 | City designs stay as they are for now. The work focuses on the regions |
| 72 | The creature crest replaces each region site's own mark. Photon Mountain's Summit Sun and Fusion Canyon's two-walls mark retire |
| 73 | All images come from FIBO 2.0, LTX-V 2.5, Meshy (3D) and Rive (animation only), so the style stays consistent. Extends decision 37 |
| 74 | Meshy Pro for one month, $20 |
| 75 | A partner's logo is shown as sent, even when black. It is the one exception |
| 76 | The Colorado Compute line: "Built jointly by Colorado Startups and Colorado Compute." |
| 77 | Core wording: Claude researches how light creates color and picks (§4, §6) |
| 78 | The Meshy and Rive subscriptions are recorded in `Colorado-Startups/compute`, and the two vendor accounts in `paul-co-startups/logins`. The git-crafter-overlay stays untouched. One issue in the compute repo proposes that the house compute rule read its facts from there |

**Approving this plan gives exactly these. Nothing else is implied.**

| Item | Limit | Guard |
|---|---|---|
| One standing yes for renders on the ZeroGPU lane | FIBO 2.0: 120 calls. LTX-V 2.5: 12 calls. Decision 48's yes has 10 calls left | $0 billed. Billing page read before and after each batch. Plan 30 minutes a day, stop at 35 of the daily 40. Never recharge. The included credit read $1.72 at decision 57, and the account file records that it expires Dec 1, so no call runs past quota |
| Meshy Pro, one month | $20, 1,000 credits; the plan needs about 420 | Paul subscribes and cancels. Claude stops at the included credits and never buys more. Recorded with his words in the compute and logins repos (decision 78) and in brand's `decisions.md` |
| Work in GitHub | Issues, project cards, a Space Peak board, label recolors, PRs reviewed and squash-merged by their own thread | House delegation rule. No force-push, no push to `main`, no deletes |
| Live sites change | Merged consumer PRs deploy through each repo's own pipeline. Two production sites turn light: coloradostartups.org and spacepeak.co. Space Peak's label also changes to Southern Colorado on the live site | Each change is proven on its branch preview with the rendered audit before merge; each slice renders correctly on its own; before and after shots in every PR |
| Rive Cadet | $17 a month, one seat, recurring (decision 64; Paul's approval of 2026-11-16) | Paul subscribes. Claude reminds him to cancel when the rigs ship, and each month the seat goes unused |
| Region doctrine changes | Photon Mountain: the Summit Sun retires, Summit Night becomes navy, the ban on flag gold is lifted, white and gold lead. Fusion Canyon: the two-walls mark retires | Old doctrine kept as history in each repo |
| Private artifacts | A private Design System artifact, a private Figma library file, Canva and Express template copies, private Hugging Face Spaces | Private until Paul shares |
| Channel images | New crest and covers on LinkedIn, Slack, Luma and the GitHub org, after Paul picks the finals | His earlier "Claude uploads" call (decision 60) |
| Claude's calls under decision 4 | The tests for near-black, the toe-curve regrade, region mode names, the link color, flat seals, light plates, the headline | Each logged in `decisions.md` with its reversal |

Not included, each needs its own yes: any social post, email or Slack announcement; any change to a Luma event; any other paid plan; pointing a `.co` domain at a site.

## 4. What the research says and what the plan takes

Every source below was opened and read on 2026-11-28.

| Topic | Finding | Source | The plan takes |
|---|---|---|---|
| Master and sub-brand architecture | An endorsed model lets sub-brands keep their own identity while linked to the parent | [Endorsed brand strategies in cultural and creative places](https://visualcompublications.es/SAUC/article/download/5683/4020/23508) | Regions keep their own crest and slice under one master |
| Regional economic development brands | Regional brands work when one umbrella is adopted by many organizations | [DCI on unified place brands](https://aboutdci.com/blog/a-unified-approach-to-place-branding-whos-doing-it-well/) | Real places and industries lead; one kit every region group can use |
| Community brands with chapters | Each local event is named for its place and must state its link to the parent | [Techstars Startup Week licence](https://www.techstars.com/communities/startup-week/license-agreement) | "Colorado Startups · Photon Mountain"; a kit for region organizers |
| Open source brands | Logos live in a public repo in several layouts; a change needs two approvals; over-reaching trademark rules cost more than they protect | [CNCF artwork](https://github.com/cncf/artwork) · [Rust trademark policy](https://rustfoundation.org/policy/rust-trademark-policy/) · [openresource.dev](https://openresource.dev/guide/licensing/trademarks/) | Public CC0 kit; one plain "Brand use" page; a clear contribution path |
| Design tokens | DTCG 2025.10 is the first stable token format; Figma imports it natively, one file per mode | [W3C DTCG](https://www.w3.org/community/design-tokens/2025/10/28/design-tokens-specification-reaches-first-stable-version/) · [Supernova](https://www.supernova.io/blog/understanding-the-differences-between-figma-variables-and-design-tokens) | One source in YAML; CSS, DTCG JSON, Tailwind and Figma files built from it |
| Partner and sponsor co-branding | Lead brand first; logos at equal visual weight; clear space set by a logo part; partner logos used without alteration | [Red Hat co-branding](https://www.redhat.com/en/about/brand/standards/co-branding/red-hat-led) · [IFRC co-branding](https://brand.ifrc.org/ifrc-brand-system/basics/logo/co-branding) | Fixed order, equal optical height, marks never merged, partner logos as sent (decision 75) |
| Governance and member contribution | Two approvals on artwork; who holds the name, what is allowed, whom to ask, in one short file | [CNCF artwork](https://github.com/cncf/artwork) · [openresource.dev](https://openresource.dev/guide/licensing/trademarks/) | `CONTRIBUTING.md` path for members; outside PRs wait for Paul (decision 34) |
| How light creates color | Newton: "the rays to speak properly are not coloured"; they only "stir up a sensation of this or that Colour" | [Opticks, Book I Part II, the Newton Project](https://www.newtonproject.ox.ac.uk/view/texts/normalized/NATP00034) | Light is the source; color is what light does |
| | An object's color is what it absorbs and reflects. A blue object under pure red light looks black. Black is the absence of light | [College Physics 26.3](https://courses.lumenlearning.com/suny-physics/chapter/26-3-color-and-color-vision/) | "No light, no color." It is also why the brand has no black |
| | Dispersion is "the spreading of white light into its full spectrum"; violet bends most, red least | [College Physics 25.5](https://courses.lumenlearning.com/suny-physics/chapter/25-5-dispersion-the-rainbow-and-prisms/) | Seven hues in spectral order; white is the source, never one color among others |
| Even color steps | OKLCH gives lightness that is consistent to the eye across hues | [Evil Martians](https://evilmartians.com/chronicles/oklch-in-css-why-quit-rgb-hsl) | Every step generated in OKLCH, then gated by WCAG 2.2 ratios computed from the final hex |

## 5. Brand architecture

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#FAF3DD","primaryTextColor":"#001970","primaryBorderColor":"#001970","lineColor":"#001970","textColor":"#001970"}}}%%
flowchart TB
  CS["Colorado Startups<br/>master brand · full spectrum · winged crest"]
  CC["Colorado Compute<br/>separate organization · its own kit"]
  CS --> PM["🐉 Photon Mountain<br/>photonmountain.co<br/>Boulder · Golden · Denver corridor<br/>The mountain of light"]
  CS --> FC["🐦‍🔥 Fusion Canyon<br/>fusioncanyon.co<br/>Fort Collins<br/>The place of fusion energy, the place of stars"]
  CS --> SP["🦅 Space Peak<br/>spacepeak.co<br/>Southern Colorado<br/>The peak of flight, the gateway to space"]
  CC -. "Built jointly by Colorado Startups and Colorado Compute" .-> PM & FC & SP
  CS --> K["AI helpers: Communitas · Resourcus · Publicus"]
  CS --> PJ["Projects: Claudius · Linken · Legallas · Startup Credits"]
```

| Layer | Carries | Rule |
|---|---|---|
| Master | Winged crest, wordmark, full spectrum, navy | Leads every statewide surface |
| Region | Its creature crest as its logo, its slice of the spectrum, its own site and type | "Colorado Startups · Photon Mountain". Places are equals (decision 58). Each region keeps its own typefaces (decision 11) |
| Joint line | "Built jointly by Colorado Startups and Colorado Compute." | On all three region sites. Colorado Startups first, then Colorado Compute; type only; marks never merged (the existing `colorado-compute` lockup) |
| Partners | Their own logo, as sent | The one place black may appear (decision 75) |
| Theme | Dragon and angels · gnomes and halflings · dwarves, flying machines, griffins | Second to real Colorado. Never the headline |

The light story in one line each: light is made (Photon Mountain), stars burn (Fusion Canyon), light crosses space (Space Peak).

## 6. Color system: the Prism

### The idea in words (decision 77)

| Use | Line | Why this word |
|---|---|---|
| Core idea | "Colorado is the land of light." | Paul's line |
| Headline, as copy | "Where light breaks into color." | A prism breaks white light into its colors, and day breaks over the Front Range. One verb carries both. It is a line for pages and posts, never a tagline locked to the logo (decision 46) |
| Proof line | "Light makes color. No light, no color." | The physics in seven words: an object under the wrong light looks black (§4) |
| On black | "Black is where the light isn't. We leave it out." | States the rule as an idea, not a restriction |
| In the guide, once | "A prism disperses white light: violet bends most, red least." | The exact term, for the optics crowd |

Verbs weighed: disperses (exact, but cold), spreads (the textbook's word), splits, scatters (what the sky does), diffuses (what a matte surface does), breaks. Reversal: swap the headline in `data/strategy.yaml`.

### Four steps per hue

| Step | Job | Gate |
|---|---|---|
| Mist | Page and panel grounds | OKLCH lightness 0.95 or more; navy on it 13.6:1 or better |
| Glow | Fills, bands and cards with navy text on top | Navy on glow 4.5:1 or better |
| Mark | Chart marks, icons, borders, map marks, large text | 3:1 or better on white, on its mist and on both panel colors |
| Ink | Text | 4.5:1 or better on white, on its mist and on both panel colors |

### Palette (every ratio computed here with WCAG 2.2 relative luminance, 2026-11-28)

| Hue | Stem | Mist | Glow | Mark | Ink | Navy on glow | Mark on white / mist / darkest ground | Ink on white / mist / darkest ground |
|---|---|---|---|---|---|---|---|---|
| 🔴 Red Rocks | `red-rocks` | `#FEEFEF` | `#FD7276` | `#DE565D` | `#C3002F` State Red | 5.71 | 3.75 / 3.36 / 3.06 | 6.25 / 5.59 / 5.10 |
| 🟠 Alpenglow | `alpenglow` | `#FEF0E9` | `#FF9B5A` | `#D26600` | `#9A4901` | 7.35 | 3.72 / 3.34 / 3.04 | 6.31 / 5.67 / 5.15 |
| 🟡 Aspen Gold | `aspen-gold` | `#FAF3DD` | `#FFD100` State Yellow | `#9E8107` | `#786101` | 10.47 | 3.75 / 3.38 / 3.06 | 5.98 / 5.39 / 4.89 |
| 🟢 Meadow | `meadow` | `#E8F9E7` | `#75E07C` | `#269836` | `#03791F` | 9.26 | 3.73 / 3.40 / 3.05 | 5.59 / 5.09 / 4.56 |
| 🩵 Hanging Lake | `hanging-lake` | `#DDFAFA` | `#14DFE0` | `#059394` | `#067272` | 9.22 | 3.74 / 3.41 / 3.06 | 5.74 / 5.23 / 4.69 |
| 🔵 Bluebird | `bluebird` | `#EBF5FE` | `#71BFFF` | `#0689D7` | `#0568A4` | 7.72 | 3.77 / 3.42 / 3.08 | 5.96 / 5.40 / 4.87 |
| 🟣 Columbine | `columbine` | `#F4F1FF` | `#B296FF` | `#926FE3` | `#6D47B8` | 6.34 | 3.75 / 3.37 / 3.06 | 6.47 / 5.82 / 5.29 |
| ⚪ Light | `light` | `#FFFFFF` | | | | | | |
| 🔷 Navy | `navy` | | | | `#001970` State Blue | | | 15.29 on white; 12.49 on the darkest ground |

The darkest ground in use is `stone` `#E3E9ED`, a shade under the panel `surface-2` `#E6E8F1`; the third figure in each cell is measured on it. Every text pair clears WCAG AA (4.5:1) and every mark clears 3:1. This is the refined palette Paul chose: the glows were evened in vividness, and the mark values moved a few points after review so they clear 3:1 on the darkest ground. Inks and marks are as vivid as each hue allows inside its contrast gate, so they are not all equal. The token builder fails any pair under its minimum.

| More pairs | Ratio | Use |
|---|---|---|
| White on ink: Red Rocks / Columbine / Bluebird / Meadow | 6.25 / 6.47 / 5.96 / 5.59 | Buttons, chips |
| Text-dim `#384C8F` on white | 8.08 | Secondary text |
| Border `#6675A9` on white | 4.48 | Control borders (3:1 needed) |
| Link: Bluebird ink on white; visited: Columbine ink | 5.96; 6.47 | Links, always underlined |
| Glow on white: gold 1.46, the rest under 3 | fails 3:1 | So a glow is a fill under navy text or inside a navy keyline, never a lone mark |

### The navy floor: what "black and near-black" means

| Test, for every color in code and tokens | Rule | Catches |
|---|---|---|
| 1. The floor | Nothing darker than navy, by either measure: OKLCH lightness under navy's (0.277) or WCAG luminance under navy's (0.0187) is banned. The lint reads navy from the token file and allows 0.007 of lightness for rounding. The second measure closes a gap the review found: `#06007E` clears the lightness test yet is darker than navy on white (16.04:1 against 15.29) | `#000`, `#000A33`, `#131A33`, `#0d1117`, `#1a1a2e`, `#37000D`, `#2B1D12`, `#001049`, `#06007E` |
| 2. Deep colors are colors | Lightness under 0.32 needs chroma of 0.08 or more; from 0.32 to 0.40 it needs 0.05 or more (navy has 0.150) | `#3B1F0B`, `#2C2F36`, `#333`, `#444` |
| 3. Nothing is a pure grey | "Everything is a color": every color but white needs chroma of 0.004 or more, and under lightness 0.60 it needs 0.03 or more. The lightest kept tint, the panel `#F2F4F8`, has 0.0058 | `#555`, `#595959`, `#545B6B`, `#666`, `#888`, `#CCC`, `#EEE` |
| By name or alpha | `black`, `rgb(0 0 0 / a)`, `text-black`, `bg-gray-900` and kin | Shadows, overlays, Tailwind classes |

| Test, for pixels and pages | Rule |
|---|---|
| Rasters and video | Under-floor pixels are 0.1% or less of the image, and no connected under-floor patch is larger than 16 px. Tested on the file as shipped, after JPEG or video encoding. Only test 1 applies to pixels |
| Grounds | A page or section ground is white or a mist. A band or card may use a glow under navy text. Nothing darker than lightness 0.70 fills an area wider than a control (the darkest glow is 0.72) |
| Pictures | A picture is not a ground. An image used behind text must have a mean lightness of 0.70 or more; the raster tool measures it. Darker art, such as the regraded city and character paintings, sits in a frame on a light page with its text beside it |
| Rendered pages | A headless browser walks every visible element's computed text, background, border, fill, stroke and shadow color, and screenshots go through the raster test. This catches browser-default and SVG-default black that source text never shows. It also covers dialog backdrops, form-control system colors, the 3D viewer's clear color and model textures, Rive artboard colors, web manifest colors and video posters |

No palette color falls inside the ban: the lowest lightness among the 28 hue steps is 0.50, and navy is the floor itself (computed here). Existing colors checked (computed here): in `tokens/brand_tokens.yaml` the only failures are the night values and `#000A33`, which is also the light value of the `night` role and of `on-region-space-peak`; all of those go. In `research/color/state.yaml` only `--co-web-primary-darker` `#001049` fails, so it is dropped. Exceptions live in one short data list, each with its reason: history files, quoted audits, partner logos. A contract test keeps that list honest.

| Where black used to go | Now |
|---|---|
| Text, icons, strokes | Navy `#001970`, or a hue's ink or mark step. The base stylesheet sets text and SVG fill to navy, so nothing falls back to black |
| Backgrounds | White or a mist; glows for bands and cards. Navy and inks fill only controls: buttons, chips, badges, keylines |
| Shadows | Navy at 8 to 16% alpha, or a colored glow. Light casts color |
| Overlays on art | A light plate: white at 80 to 90% with navy text. Replaces the navy scrim and white names |
| Gradients | Mist to glow inside one hue, or the seven glows in spectral order |
| Photos, paintings, clips | The "navy point": a toe curve as the last step before encoding. A tone at lightness 0.30 or above is never changed. A darker tone is lifted to 0.30, a hair above navy, and takes on navy's hue the closer it was to black. That margin lets a JPEG or video frame lose 7 levels a channel and still clear the floor. Computed here on 5,832 sampled colors: 2.8% move, none ends under the floor, `#000000` becomes `#001D7D`, and skin tones such as `#A66A4C`, `#5C3A2A` and `#4A2E22` do not change. Black hair does change: `#1C1410` becomes `#252C45`, a deep slate navy. A set of test portraits is checked by eye, and Paul sees one graded portrait before the bulk regrade. Grayscale portraits become navy duotones |
| Code themes | "Colorado Light": white ground, navy text, seven inks for syntax |
| Favicons, app icons | Crest on a white tile |
| QR codes | Navy modules on white (15.29:1) |
| Merch and print | White, natural and sky garments; navy is the darkest. Navy prints as PMS 2748 C (`research/color/state.yaml`); never black ink alone |
| Diagrams | Mermaid blocks carry a brand init (navy lines and text, mist and glow fills), as the four in this plan do |
| Device dark mode | `color-scheme: only light`, so a browser never auto-darkens a page; email carries the matching meta tags |
| Emoji | No ⬛ 🖤 ◼️ or other black glyphs in brand copy |
| 3D viewer | A navy-tinted shadow or none; never the viewer's default |
| Pages another engine builds for us | The Quality pages read `tokens_css`; it points at `dist/quality-tokens.css`, which carries the brand roles plus the chart names that page draws with |
| The one exception | A partner's own logo, shown as sent on a white plate (decision 75) |
| Not ours | GitHub's, Slack's and Luma's own page chrome. What we upload or set there is ours: avatars, covers, label colors, social cards |

### Accessibility of the palette

| Rule | Why |
|---|---|
| Hue never carries meaning alone: pair it with a label, an icon or a pattern (WCAG 1.4.1) | Under simulated red-green color blindness the orange and gold inks become nearly identical (computed here, Machado 2009 matrices). Seven hues at one lightness cannot all stay apart |
| Colors that must be told apart differ in lightness too, and clear the repo's own bar of 0.110 (`data/world.yaml` `separation_check`) | The three region map marks sit on three lightness steps: gold glow in a navy keyline, Red Rocks mark `#DE565D`, Columbine ink `#6D47B8`. They are 0.130 apart at worst across normal vision, three kinds of color blindness and grayscale (computed here) |
| Status: danger is Red Rocks, success Meadow, warning Alpenglow, info Bluebird, each with an icon and a word | Same reason |
| Charts use a fixed series order with direct labels; neighboring series alternate the mark and ink steps and carry a pattern, gated at 0.110 apart (`dataviz` skill) | Marks clear 3:1 on every ground, but at one lightness they are only 0.023 apart at worst under red-green color blindness (third review) |
| A generated matrix checks every ink and mark on every ground on each build; `design:accessibility-review` runs on the guide | Contrast is computed, never eyeballed |

### Tokens

| Group | Names | Note |
|---|---|---|
| Spectrum | `--cs-<hue>-mist`, `-glow`, `-mark`, `-ink` (28), `--cs-light`, `--cs-navy` | New in v5. Each records its OKLCH lightness, chroma and hue |
| Roles | The 54 existing `--c-*` color names (42 roles and 12 aliases) keep working, as do the spacing, radius and type names | A role map from each old role to its new step is the first thing built (U10). `link` moves from State Red to Bluebird ink. `--c-accent` stays State Yellow |
| Region mode | `[data-region="photon-mountain"]` and kin set `--cs-region-fill`, `--cs-region-ink`, `--cs-region-ground`, `--cs-on-region-fill` | One component works in every region. In Figma: one collection with four modes. In DTCG: one file per mode |
| Night band | The 7 `--c-night*` names stay one major as deprecated roles with flipped values: `night` is a light band, `on-night` is navy, `gold-on-night` is gold ink | The website's token sync test requires these names. Removed in v6 once measured uses reach 0 |
| Night values | Removed outright: no `prefers-color-scheme: dark`, no `[data-theme="dark"]` | A mode cannot be aliased. Major bump, `v5.0.0` |
| State set | `--co-*` kept for State co-branded pages | Minus `--co-web-primary-darker` |

| Region mode | Fill (navy text on it) | Ink (text, map mark) | Ground | Accent |
|---|---|---|---|---|
| 🐉 Photon Mountain | Aspen Gold glow `#FFD100`, 10.47 | Aspen Gold ink `#786101`, 5.98 on white. On maps: the gold glow inside a navy keyline | Gold mist `#FAF3DD` | Alpenglow and Columbine, which carry its old Alpenglow and Laser Violet forward |
| 🐦‍🔥 Fusion Canyon | Alpenglow glow `#FF9B5A`, 7.35 | Red Rocks ink `#C3002F`, 6.25 on white. On maps: Red Rocks mark `#DE565D` | Alpenglow mist `#FEF0E9` | Hanging Lake for plasma, so its "teal, copper and canyon red" carries over |
| 🦅 Space Peak | Bluebird glow `#71BFFF`, 7.72 | Columbine ink `#6D47B8`, 6.47 on white, also its map mark | Columbine mist `#F4F1FF` | Aspen Gold for the eagle |
| Statewide | Navy, with white text, 15.29 | Navy | White | All seven; Meadow and Hanging Lake lead |

Tokens lead and the hues go into the crest prompts. This reverses decision 64's order, which read the token from the painted crest.

### The six "state of" pillars

| Pillar | Emoji | Hue | Real Colorado proof |
|---|---|---|---|
| The state of light | ☀️ | Aspen Gold | NIST's Boulder campus houses its primary standard atomic clock, and JILA, its joint institute with CU Boulder, researches optical and X-ray lasers ([NIST in Colorado](https://www.nist.gov/states/colorado)) |
| The state of open weight | ⚖️ | Columbine | Stated as an aim. Our own proof: this brand's art runs on open-weight models. Outside proof is sourced in U15a |
| The state of open source | 🔓 | Bluebird | This brand: CC0, public repo. Outside proof is sourced in U15a |
| The state of renewable energy, like solar | 🌞 | Meadow | Golden's national lab, renamed the National Laboratory of the Rockies on 2025-12-01 ([DOE](https://www.energy.gov/cmei/articles/energy-department-renames-nrel-national-lab-rockies)). A solar figure is sourced in U15a |
| The state of clean energy, like geothermal | ♨️ | Alpenglow | The Colorado Energy Office awarded $12.4 million to seven geothermal projects ([Renewable Energy Magazine, 2026-04-21](https://www.renewableenergymagazine.com/geothermal/polis-administration-awards-12-4-million-to-20260421)) |
| The state of star energy, like fusion | ⭐ | Red Rocks | CSU's laser fusion facility on its Foothills Campus, which broke ground in October 2024 ([optics.org](https://optics.org/news/15/10/37)) |

The pillars appear in four places: the guide's "Why" section, a section of the coloradostartups.org home page, one infographic, and a six-post social series. Every figure in shipped copy carries its source; a pillar with no outside proof ships as an aim and says so. "300 days of sunshine" stays out: the state climatologist said Colorado tends "to brag about our sunshine but mislead folks", and Denver averages about 115 clear days a year ([CBS Colorado, 2015](https://www.cbsnews.com/colorado/news/300-days-of-sun-not-really-just-good-marketing/)).

## 7. Regions, symbols, 3D and motion

### The regions, as Paul wrote them

| | 🐉 Photon Mountain | 🐦‍🔥 Fusion Canyon | 🦅 Space Peak |
|---|---|---|---|
| Site | photonmountain.co | fusioncanyon.co | spacepeak.co |
| Where | Boulder, Golden, Denver corridor | Fort Collins | Southern Colorado |
| Meaning | The mountain of light | The place of fusion energy, the place of stars | The peak of flight, the gateway to space (decision 67) |
| Symbol and logo | White dragon | Phoenix | Griffin, modeled on golden eagles |
| Theme | The dragon and angels | Gnomes that build things; gnomes and hobbits in nature (public word: halflings) | Dwarves, dwarven flying machines, griffins |
| Slice | White and Aspen Gold | Red Rocks and Alpenglow | Bluebird and Columbine |
| Held | Arvada is a corridor town, not a headline city | Fantasy branding for Loveland and Windsor is on hold: no art, crest or lore for them. They stay on the region's map. Greeley is not included | The Blanca Peak and Crestones exclusions and the no-deploy rule stay removed |
| Map | The road loop of decision 63 stands | The road loop stands, minus Greeley | The label reads Southern Colorado. The mapped loop and town list wait for Paul's word |
| Live today (checked 2026-11-28, 11:24 MT) | No DNS record yet; the site runs on a workers.dev address | No DNS record; no site yet | **Live.** spacepeak.co answers HTTP 200; Paul said "go live" today (its `docs/GO-LIVE.md`) |

Space Peak is in production, so its changes are proven on a branch preview first (§12, C1). Pointing the other two `.co` domains at their sites stays each region's own launch step and Paul's go-live call.

### Colorado first, theme second: how it is enforced

| Rule | Where it bites |
|---|---|
| Every painting starts from a real photo of a real landmark, which stays recognisable | `art/DIRECTION.md`, the render entry points (decision 43) |
| A page's first screen names a real place, person or industry before any creature | Guide rule; a line in the PR review rubric for copy |
| A lore word always rides beside its plain label | `data/voice.yaml` (decision 12) |
| Each region lists at least three real industries and three real places, each with a source | `data/world.yaml`, checked by the builder |
| Real people are shown only in real photos, with consent. No model ever generates a real person | `art/direction/13-photography.md` |
| A sacred place is never decoration. Pikes Peak is Tava, sacred to the Ute, and its note is Paul's call | The website's own rule, carried into `art/` and the crest prompts |
| Photography of real Colorado is a first-class asset, not filler | Deliverable 14 |

### Symbol direction (proposals; Paul picks the finals)

| Symbol | Real Colorado | Theme | Crest on a light ground | Fix from today |
|---|---|---|---|---|
| 🐉 White dragon | Bighorn-curl horns, snow and sun | Dragon of light; angels as light-winged guardians | White and gold dragon head in profile, rays of light behind, gold rim and wings | Violet field and navy ground go. The crest rule "never a sun" holds: rays, no disc |
| 🐦‍🔥 Phoenix | Red-tailed hawk build | Plasma phoenix rising, a white-gold star in its chest | Orange and gold bird on a light field, red rim | Replaces the ring of fire; the old phoenix was red on red and failed at 48 px |
| 🦅 Griffin | Golden eagle head, wings and talons; mountain lion body | Dwarves and their flying machines | Gold and violet griffin rampant, one star above. No peak in the crest | Replaces the plain eagle. Spelled griffin, as in the brief |
| Master crest | The 2014 shield, the C, the peak | Winged clan crest (Paul: "Keep it") | Same design, light ground, no tone under navy | Navy-to-black canvas goes |

Art prompts name their references every time (decision 70). Decision 44's pairings stand for Fusion Canyon and Space Peak; the references for Photon Mountain's dragon and angels are picked in U16 and logged in `art/`. Trademarked words stay out of shipped files and sites (`dist/`, the guide, the websites): `tools/franchise_gate.py` enforces it there, while `art/` and the gate's own word list name them, as decision 30 allows.

| Step | Tool (decision 73) | How | Output |
|---|---|---|---|
| 1. Render | FIBO 2.0 | The private ZeroGPU Space; the existing `crest`, `region_crest` and `banner` entry points in `art/render/fibo_cards.py` with light-ground prompts; 3 seeds each | Candidates |
| 2. Judge | | Contact sheet at 128, 48 and 32 px; three blind judges; legibility first | 2 finalists per symbol |
| 3. Paul picks | | Sheet shown in chat with a one-click choice | Finals |
| 4. Tiers | FIBO 2.0 | Full-color crest (1024 to 128); a flat one-color navy seal for small sizes, print and merch; favicon set; a flat navy icon set | `dist/crests/`, `dist/logo/`, `dist/icons/` |
| 5. Region art | FIBO 2.0 | One hero painting per region on a real regional landscape photo | `dist/regions/` |
| 6. 3D | Meshy | A three-quarter statue of each creature rendered in FIBO, then image-to-3D with texture in Meshy; turntables in the guide | `dist/3d/<symbol>.glb` |
| 7. Video | LTX-V 2.5 | Cinemagraph loops of each symbol; a prism hero loop from a FIBO still. Under 1 MB, no flashes | `dist/clips/` |
| 8. Animation | Rive | Crest idle and hover states, once Paul's Rive seat is live | `dist/rive/` |

Not images, so still code: page layout, type, color swatches, charts of data, Mermaid diagrams, maps drawn from data, and the viewer that spins a Meshy model. Decision 37 already treats charts and Mermaid this way; maps from data are read the same. Real photographs of Colorado are outside the rule too. So are the finishing steps on a FIBO image (compositing, type on a template, the navy-point grade), which decision 49 already does in code.

Meshy facts (its pricing and help pages, read 2026-11-28): Pro is $20 a month billed monthly, with 1,000 credits, textured downloads, API access and a private licence. An image-to-3D model with texture costs 30 to 35 credits. Four models at up to three tries is about 420 credits. Meshy's terms are read in full before the first call and added to `art/LICENSES.md`.

## 8. Deliverables

| # | Deliverable | Format | Location |
|---|---|---|---|
| 1 | Brand guidelines, interactive, light only | HTML site | `guide/` → colorado-startups.github.io/brand/ |
| 2 | Core idea, headline, six pillars, messaging, boilerplates | YAML | `data/strategy.yaml`, `data/voice.yaml` |
| 3 | Architecture, lockups, the joint line | YAML, Mermaid | `data/architecture.yaml` |
| 4 | Regions: meanings, symbols, towns, real places and industries | YAML | `data/world.yaml` |
| 5 | Logo system: crest, wordmark, seal, favicon, clear space, do and don't | PNG, ICO | `dist/logo/`, `logo/README.md` |
| 6 | Region crests and seals, used as each region site's logo | PNG | `dist/crests/` |
| 7 | Color tokens and the role map | YAML → CSS, DTCG 2025.10 JSON | `tokens/brand_tokens.yaml`, `dist/tokens.css`, `dist/tokens.json` |
| 8 | Tailwind and Figma exports | Tailwind v4 `@theme` CSS, v3 preset, one DTCG file per Figma mode | `dist/tokens.tailwind.css`, `dist/tailwind.preset.js`, `dist/figma/` |
| 9 | Typography | YAML; Aileron (CC0) and Atkinson Hyperlegible (OFL) as today; Atkinson Hyperlegible Mono for code, its licence checked in U28 | `tokens/type.yaml` |
| 10 | Iconography and emoji set | A flat navy icon set rendered in FIBO; an emoji list with meanings; crest emoji for Slack | `dist/icons/`, `data/emoji.yaml`, `dist/emoji/` |
| 11 | Illustration and symbol rules | Markdown | `art/DIRECTION.md` v6, `art/direction/12-light-and-color.md` |
| 12 | **3D symbols**: dragon, phoenix, griffin, master crest | GLB from Meshy, a turntable viewer, a loop each | `dist/3d/`, guide Symbols section |
| 13 | **Motion**: symbol loops and the prism hero (LTX-V 2.5); crest states (Rive); motion tokens and rules | WebM, MP4, RIV, YAML | `dist/clips/`, `dist/rive/`, `art/motion.md` |
| 14 | Photography of real Colorado | Rules, a shot list per region, a public-domain starter set, the navy-point grade, consent and sacred-place rules | `art/direction/13-photography.md` (new; `08-real-places.md` stays), `dist/photos/` |
| 15 | **Interactive pieces** in the guide | Palette explorer, live contrast checker, region switcher, color-vision preview, 3D turntables, template previews | `guide/` |
| 16 | **Infographics and charts** | The light story, the six pillars, the brand tree, the region map: built from layout, data and FIBO art. A chart theme on the mark step | `guide/`, `dist/infographics/`, `tokens/` |
| 17 | Map style | Light basemap, navy line casing in place of the dark casing, region fills from the mists, regions told apart by label and pattern as well as hue (both gaps named in brand#41) | `data/map-style.yaml`, used by the three sites |
| 18 | Region art | One hero painting per region | `dist/regions/` |
| 19 | Voice and tone | YAML: social humor that lands the point, no self-deprecation, no em dashes; 20 example posts | `data/voice.yaml`, `data/words.yaml` |
| 20 | Templates | Social (square, landscape, story), events (poster, signage, table card), event cover, slides (images plus a Google Slides template), newsletter (full HTML template, light only), name badge, member badge, swag sheet with print specs, QR style | `templates/kit.yaml`, `dist/templates/`; editable copies in Canva and Adobe Express |
| 21 | Channel kit | Avatar and cover per channel: LinkedIn, Slack, Luma, GitHub org; email signature | `dist/templates/` |
| 22 | Partner and sponsor co-branding | Lockup files and rules: Colorado Compute, the State, sponsors; partner logos as sent | `dist/lockups/`, guide Family section |
| 23 | Region organizer kit and press kit | One zip each: logos, templates, boilerplate, photos, fact sheet | Release assets |
| 24 | Code theme "Colorado Light" | Shiki and VS Code theme JSON | `dist/code-theme/` |
| 25 | Accessibility | The contrast matrix, color-vision check, motion rules, light-only note | Guide section, `governance/accessibility.md` |
| 26 | Governance and contributing | Owners, releases, how members contribute, outside-PR rule, brand use | `governance/`, `CONTRIBUTING.md`, `TRADEMARKS.md` |
| 27 | Asset library | One zip per release plus the guide's Files section | Release asset `brand-kit.zip` |
| 28 | The navy floor lint and the rendered audit | Python with self-test and a contract test; text, raster and rendered modes. Consumers get it through their brand pull, locked by hash | `tools/check_ink.py` (new), in `tools/verify.sh` |
| 29 | Consumer migration note | A "Consumers must" list per tag | `CHANGELOG.md` |
| 30 | Brand skill for Claude | Generated from the data. Reverses decision 49's cut, which dropped the skill because nothing consumed it | `dist/skill/colorado-startups-brand/SKILL.md` |
| 31 | Design System artifact | Private claude.ai artifact, built from `dist/` | Link in the guide's Files |
| 32 | Plan and progress log | Markdown | `docs/brand-update-plan.md`, `docs/brand-update/` |

## 9. Skills, connectors and tools

### What is installed (read 2026-11-28)

| Kind | Found |
|---|---|
| Artifact types | 7: Data, Design, Design System, Docs, Sheets, Slides, Whiteboard |
| Connectors, connected | 36, including GitHub, Figma, Canva, Adobe, Hugging Face, Miro, Claude Docs, Google Slides, Luma, Notion, Felt Maps |
| Desktop tools | Claude in Chrome, the built-in browser, PowerPoint, Word |
| Render lanes | The brand's own ZeroGPU Spaces; Comfy Cloud; local Comfy (never run on this Mac) |
| Plugin skills | Brand, design, Figma, Canva, Adobe, Meshy, Hugging Face, superpowers, Claudius, feature-dev, code-review, dataviz and many unrelated ones |
| Not signed in | Claude Design connector (HTTP 403); Slack plugin; Rive (not subscribed); Meshy (not subscribed) |

### What the plan uses

| Tool | For |
|---|---|
| `brand-voice:guideline-generation`, `brand-voice:enforce-voice`, `claudius:plain-voice` | Voice section, copy checks |
| `design:design-system`, `design:accessibility-review`, `design:design-critique` | Token audit, WCAG review, page critique |
| `frontend-design:frontend-design`, `artifact-design`, `dataviz` | The guide's pages and interactive pieces, charts |
| `art/render/fibo_cards.py`, `art/render/ltx_clips.py`, `huggingface-skills:huggingface-zerogpu`, `huggingface-skills:huggingface-spaces` | FIBO stills, LTX loops, the render Spaces |
| Meshy, in Paul's signed-in Chrome or through `meshy-3d-agent:meshy-3d-generation` | 3D models. The web app needs no key; the skill needs one, stored by Paul's one click if used |
| Rive | Crest animation, once the seat is live |
| Figma connector with `figma:figma-use`, `figma:figma-generate-library`, `figma:figma-use-motion` | Variables with region modes, a library file, motion specs. Paul's seat is View on a Starter team, so writes may be refused; the JSON import works either way |
| Canva connector with `canva:canva-brand-check` | Editable volunteer templates, checked against the brand. The connector can list brand kits but not create one, and none exists |
| Adobe connector (`adobe-for-creativity:adobe-fonts`, Express export) | Express copies of templates, font checks |
| Google Slides connector; the Slides and Design System artifact types; Claude Docs | A slide template volunteers can edit; a brand deck; the artifact; a shareable plan copy if wanted |
| `gh`, the `merging` skill, the `pr-review-toolkit:code-reviewer` agent, `code-review:code-review` | Issues, cards, PRs, review and merge |
| Playwright in CI; the built-in browser and the Playwright plugin here | The rendered audit runs in the cloud; pages are opened and looked at here, at 375 px and desktop |
| `feature-dev:feature-dev` | The lint and the token exports |
| `superpowers:writing-plans`, `superpowers:executing-plans`, `superpowers:subagent-driven-development`, `superpowers:using-git-worktrees`, `superpowers:verification-before-completion` | Execution |
| `skill-creator:skill-creator`, `claude-md-management:claude-md-improver`, `plugin-authoring` | The brand skill, the `CLAUDE.md` blocks, a light Claude app theme |
| Claude in Chrome | Project workflows, GitHub settings, billing page reads, Meshy, channel uploads |
| WebSearch, WebFetch, `anthropic-skills:deep-research` | Sourcing each pillar's proof |
| Mermaid in markdown; the Whiteboard type or Miro only if a flow outgrows Mermaid | Diagrams |

### Installed, checked and not used

| Tool | Why not |
|---|---|
| TRELLIS.2 on ZeroGPU, `comfy-cloud:generate-3d`, `comfy-cloud:generate-image` | Decision 73 names the four image tools |
| `anthropic-skills:theme-factory` | The tokens are the theme |
| `figma:figma-3d-transforms`, `figma:figma-shaders`, Adobe `image_vectorize` and `animate_design`, `anthropic-skills:canvas-design` | They draw images outside decision 73 |
| `anthropic-skills:pptx`, `figma:figma-use-slides`, `canva:bulk-create` | Slides ship as images plus a Google Slides template; revisit when a volunteer asks for a file format |
| `marketing:brand-review`, `anthropic-skills:brand-guidelines` | Covered by the brand-voice and design skills; the second is Anthropic's own brand |
| Luma, `link:link-post`, `postiz`, Slack skills | They post or change public content. Outside this plan's approval |
| Felt Maps | The sites draw their own maps; the map style ships as data |

## 10. GitHub

### Where each template comes from

| Source | What the plan takes |
|---|---|
| SoulCraft-Org/git-crafter | The CI standard, the pages action that builds the Quality and Process pages, `templates/quality/` and `templates/process/` configs, the issue forms `bug.yml`, `fix.yml` and `config.yml`, the PR template, the Projects ideal (fields, views, workflows), the `merging` skill, the house rules |
| Colorado-Startups/claudius-pro | Nothing. It is private and holds a paid installer shell with nothing built yet (read 2026-11-28) |
| Colorado-Startups/claudius | The Quality pack for Claude tabs, the page kit's file shapes, the `feature.yml` issue form, the desktop app settings in `templates/claude/`, its plugin layout as the model for the brand skill's own plugin |
| SoulCraft-Org/compute-crafter | Its `spend` process map (free allowances first, use read the same day) for the render lane; its Hugging Face guide for the render Spaces |
| Colorado-Startups/startup-credits · Colorado-Compute/compute-credits | Their credit catalogs, read before any new compute lane is added |
| Colorado-Startups/.github | The reusable `cloud-test.yml`, the org profile |
| Colorado-Startups/git-crafter-overlay | Not used as a template or a rule source, and not touched. It was raised once, because this account's facts file lives there; Paul chose his compute and logins repos for the record (decision 78) |

### Issues to file (duplicates searched first; each uses its repo's issue form and one area label)

| Repo | Issues |
|---|---|
| brand | Dark mode and night band still ship · Crests, emblem and banner sit on near-black grounds · Fusion Canyon crest has no phoenix · Space Peak crest is an eagle · Region data conflicts with the brief · `github_actions` label is `#000000` · `tokens/README.md` says 36 roles, there are 42 · `release.yml` cites a missing `labels.json` · Render queue clips row is stale · Quality engine and pack pins are behind, and `tokens_css` is unset · `CLAUDE.md` says never merge, the house rule says merge · City paintings await their own redesign (decision 71) · brand#41 links to the new region tokens and map style |
| space-peak | Body ink is `#000000` and a test enforces it · Three infographic SVGs use `#1a1a2e` · Region label, meaning, joint line, logo · `blocked` and `github_actions` labels are black. Issue #199 is closed and stays closed, and Paul's 2026-11-27 filter in `site/src/lib/claims/served.ts`, which keeps the old exclusion rows off the site, is left as it is |
| photon-mountain | Summit Night dark surfaces in doctrine and 17 `var(--ink)` grounds · Map shadows use `#000` · Five "in collaboration with Colorado AI" lines · Summit Sun retires for the dragon crest; palette goes white and gold · No brand pin · `.claude/skills/pm-design-check`, `cowork_project_instructions.md` and the PR template encode the old palette |
| fusion-canyon | Vision page defaults to dark · Map hillshade is `#000000` · Fort Collins leads; Greeley out · Two-walls mark retires for the phoenix; "the place of stars" added · Quality engine pinned to v4.1.0 · `github_actions` label is black |
| coloradostartups.org | Dark mode and night band (about 130 values) · Black fade on OG cards · Slack manifest ground `#12182B` · Greeley still in Fusion Canyon data · Grayscale portraits · Map lines use a dark casing (brand#41) · `github_actions` label is black |
| coloradostartups-site | Volunteer kit dark blocks · `make_cards.py` near-black · Greeley connector page · `github_actions` label is black |
| startup-credits | Quality pin at v4.0.0 · `github_actions` label is black |
| .github | Profile page: new idea, meanings, region table and crest links |

### Project

| Item | Plan |
|---|---|
| Board | Brand project #5. Add views Board, Backlog, Shipped, Stuck; fields Pillar and Area; status workflows (added or reopened sets Todo, a linked PR sets In Progress, closed sets Done); insights charts (Git Crafter's Projects ideal) |
| Auto-add | An auto-add workflow for issues labelled `enhancement`, set in the browser by Claude in Chrome. Brand gains Claudius's `feature.yml` issue form (it has only `bug.yml`, `fix.yml` and `config.yml` today), and the `enhancement` label is created in every repo that gets a card |
| Cards | One card per feature, each opened from a `feature.yml` issue so card and issue are linked: Prism tokens · Navy floor lint · Rendered audit · Light-only guide · Symbols · Region art · 3D · Motion · Templates · Icons and emoji · Co-brand kit · Tailwind and Figma exports · Photography · Asset library · Brand skill · Design System artifact · Quality tabs |
| Regions and sites | Cards on boards #7 (Photon Mountain), #8 (Fusion Canyon) and #2 (the website). A new board for Space Peak |
| Card pictures | Off for now: Git Crafter's picture maker uses near-black ink (`quality/cards/picture.mjs`), and its Quality page hard-codes one shadow under the floor (`quality/render/page-figures.css`) that `tokens_css` cannot reach. Both gaps are filed as issues in brand that link the exact lines, because the house rule bars this account from opening issues in another owner's repo. The picture metric gets a recorded override with its `goal_source`, and the rendered audit carries a dated exception for that one shadow |
| Sessions | One session per consumer card, as the Projects ideal asks. Brand's own cards are worked by this session's worktree subagents, one per owner row |

### Quality, Speed and Consumption, following Git Crafter's pattern

Git Crafter builds one Quality page per repo. Each GitHub tab is a tab on it, and each feature adds its own tab, targets, ideal and process map (`quality/README.md`, `quality/CONFIG.md`, `templates/projects/pages.md`; Claudius page kit; read 2026-11-28).

| GitHub tab | Quality tab id |
|---|---|
| Code | `code` |
| Issues · Pull requests · Discussions | `issues` · `pull-requests` · `discussions` |
| Actions · Projects | `actions` · `projects` |
| Wiki | none in the engine; `documentation` scores the docs |
| Security | `security`, `dependabot`, `scanning` |
| Insights · Settings | `insights` · `settings` |
| The site | `pages` |

| Per feature, exactly | File |
|---|---|
| Register the tab | `["<id>", "Name"]` in `tabs` of `quality/config.json` |
| Three metrics: one quality, one speed, one consumption. Each has `id`, `tab`, `kind`, `label`, `means`, `unit`, `goal`, `near`, `direction`, `goal_source`, `source`, `defined`. Ids use the repo's own names (`color.*`), never the template collector's (`design.*`) | `quality/targets/<feature>.json` |
| The ideal: 25 words at most, with dated sources | `quality/ideals/<id>.json` |
| A collector with a sample file and a `node --test`, or the metric shows "not measured" | `quality/collectors/<feature>.mjs` |
| A process map: 6 steps at most, each naming a tool, a rule of 20 words at most and one metric; all three kinds covered | `quality/process/config.json` |

| Step | Detail |
|---|---|
| Pins | Engine to v7.2.0 and Claudius pack to v1.5.0 in brand (its `actions.lock` holds v7.0.0 to v7.1.0 today); old pins bumped in fusion-canyon (v4.1.0) and startup-credits (v4.0.0); photon-mountain, space-peak and coloradostartups.org move from v7.0.2 (pins read 2026-11-28) |
| GitHub tabs | Brand's page already carries all 13 ids in the table above (read from `quality/config.json`). Each consumer's page is checked for the same set, and missing ids are added |
| Page colors | `tokens_css` set to `dist/quality-tokens.css` in every repo's `quality/config.json` |
| Baseline first | The `color` tab and its collector land in W0 and record today's counts before anything changes, so the page shows the drop |
| Feature tabs in brand | `color`, `symbols`, `motion-3d`, `templates`, `tokens-export`, `guide`, `voice`, `co-brand`, `asset-library`, `brand-skill` |
| Example, `color` | Quality: `color.navy_floor_violations`, goal 0. Speed: `color.token_build_seconds`. Consumption: `color.tokens_css_bytes` |
| Consumers | One `brand` tab each: floor violations (goal 0), days behind the latest brand release, bytes of brand assets shipped |
| Renders | Consumption: FIBO calls per shipped file; Meshy credits used of 1,000 |
| Process maps | Git Crafter's `delivery`, `board`, `triage`, `document` and `secure`; Compute Crafter's `spend` for the render lane; one own map per brand feature |
| Missed metrics become issues | Git Crafter's `issue_sync` does this, and its tracking rule says misses are never filed by hand. It needs a `BOARD_TOKEN` secret, and brand has none (names listed 2026-11-28). It is turned on when Paul stores one with a single click. Until then misses show on the page and in the weekly Quality read that Git Crafter's project setup schedules, and are not filed |
| Feature tabs arrive early | Each unit adds its own feature's tab with its metrics marked "not measured"; U40 fills in the collectors. Speed and consumption are then recorded while the work happens |
| Repos without a page | `.github` is a profile repo with no `quality/config.json`; it gets no `brand` tab |

## 11. Claude desktop app

| Setup | How | Needs Paul |
|---|---|---|
| Brand rules in every repo's `CLAUDE.md` | A short generated block that names the brand repo as the source | No |
| Brand skill | Generated from the data and shipped as a small plugin from the brand repo, the brand's one home (decision 6); loaded per repo. Photon Mountain's `pm-design-check` skill and Cowork instructions are updated to match | No |
| Design System artifact | Built from `dist/` with the Design System type; private until shared | No |
| A light Claude theme | Navy text, white grounds, prism accents, made with `plugin-authoring` if the theme surface allows it | No |
| Memory | The no-black rule, the land of light, the image tools and today's answers are saved | No |
| Connectors | GitHub, Figma, Canva, Adobe, Hugging Face, Google Slides and Claude Docs are connected | No |
| Code tab settings | Read 2026-11-28: branch prefix `claude` and auto-archive match the Claudius template. The default permission mode is bypass where the template says Auto; that is a security setting, so it is reported and left to Paul | His choice |

**Paul's hands-on list (each one click or one sign-in, with a direct link sent in chat when it comes up):**

| # | Step | When | If skipped |
|---|---|---|---|
| 1 | Subscribe to Meshy Pro, monthly, $20, and sign in to Meshy in Chrome. Cancel when the 3D ships; Claude reminds | Before unit U24 | 3D waits; everything else ships |
| 2 | Subscribe to Rive Cadet and sign in (approved 2026-11-16) | Before the Rive part of U25 | Motion ships as LTX loops |
| 3 | Pick symbol finals from each contact sheet, and look at one graded portrait | Two rounds in W2; the portrait in W1 | Everything else continues; `beta.1` waits for the picks |
| 4 | Run `/design-login` so the Claude Design connector signs in | Any time | The Design System artifact still ships; only the Claude Design sync waits |
| 5 | Optional: store a `BOARD_TOKEN` with one click, so missed metrics file their own issues | Any time | The orchestrator reads the Quality page weekly |
| 6 | Optional: change the Figma seat to an editing seat if it is free; create a Canva brand kit if the plan allows one | If a write is refused | The Figma JSON files and Canva templates still ship |

## 12. Execution: built to run without Paul

### Units

Each unit is one PR, or one GitHub admin task, that one agent can finish and prove alone. "∥" marks units that run in parallel with their neighbors.

| ID | Unit | Where (owner row) | Needs | Done when |
|---|---|---|---|---|
| U00 | Save the plan; scaffold the log; save memory; record decisions 67 to 78 and reserve numbers to 95; add a `docs/` row to `governance/folders.md`; add the hands-on steps to Paul's queue file (`governance/owners/02-paul-s-queue.md`); record the backup point | `docs/`, `decisions.md`, `governance/`, orchestrator | Approval | Files on `main`; the backup named by commit (`main` at `96a1a82`, one commit past tag `v4.5.0`) with a sha256 manifest of `dist/` |
| U06 ∥ | Record the Meshy and Rive subscriptions in `Colorado-Startups/compute` and the two vendor accounts in `paul-co-startups/logins`; file the issue about the house rule's facts file. The overlay is not touched | Those two repos, one PR each | U00 | Both PRs merged by their repos' own checks; the issue exists |
| U01 | The lint in warn mode: text tests 1 to 3, self-test, exception list with its contract test | `tools/` | U00 | `python3 -I tools/check_ink.py --self-test` passes; `bash tools/verify.sh` green |
| U02 ∥ | Plumbing: builder writes one download row per line and knows glb, riv and zip; `pages.yml` copies all of `dist/`; `check_dashes.py` gains `--dir`; brand gains the `feature.yml` issue form | `tools/`, `.github/` | U00 | `bash tools/verify.sh` green; pages build green |
| U03 | Quality baseline: `color` tab, targets, collector with sample and test; engine and pack pins; baseline counts for all eight repos | `quality/` | U01 | The Quality page shows today's counts |
| U04 ∥ | Admin: file the issues, recolor black labels, create `enhancement` in every repo that gets a card | GitHub | U00 | Every issue in §10 exists once |
| U05 ∥ | Admin: project fields, views, workflows, auto-add, cards; Space Peak board | GitHub | U02, U04 | Each card links its issue |
| U12 | Guide goes light first: toggle and dark blocks removed, base styles set text and fill to navy. Done before the tokens change, so the public guide never shows a half state | `guide/` | U01 | Rendered at 375 px and desktop; 0 console errors; no dark block |
| U10 | The role map, then Prism tokens: four steps, region mode, band names flipped, dark theme removed, link moved, one State color dropped; the contrast matrix and color-vision check | `tokens/`, `tools/` | U12 | Builder gate passes every pair; 0 lint violations in `tokens/` and dist text; the guide still renders |
| U11 ∥ | Exports: Tailwind, Figma mode files, `quality-tokens.css`. A second small PR in the `quality/` row points `tokens_css` at it; consumers receive the file through their brand pull | `tools/`, `dist/`, then `quality/` | U10 | Files build; a Tailwind sample compiles; the Quality page text is navy |
| U13 ∥ | The navy point: toe-curve export step, raster mode in the lint, a portrait test set, every existing raster and clip regraded with a side-by-side sheet. City paintings keep their designs. Paul sees one graded portrait first | `art/`, `dist/` | U01 | Every file passes the raster test as shipped, after encoding; sheets reviewed by eye |
| U14 ∥ | The rendered audit as a cloud-test script | `tools/`, `.github/` | U12 | Runs green on the built guide in the cloud |
| → | **Tag `v5.0.0-alpha.1`** | | U10 to U14 | Gate A1 |
| U15a ∥ | `data/strategy.yaml`: idea, headline, pillars with sources | S1 row | U00 | Builder passes; every figure sourced |
| U15b ∥ | `data/architecture.yaml`, `data/world.yaml`: joint line, crest as logo, regions, towns, real places | S2 row | U00 | Builder and franchise gate pass |
| U15c ∥ | `data/voice.yaml`, `data/words.yaml`: humor rules, halflings, griffin, 20 example posts | S3 row | U00 | Voice lint and gate pass |
| U16 ∥ | Art direction v6: light grounds, region themes and references, people and sacred-place rules, parts 12 and 13; no renders | `art/` | U15b | Dash check and gate pass |
| U17 ∥ | Brand skill generator and the `CLAUDE.md` block | `tools/`, `dist/skill/` | U15a to U15c | Skill builds from data |
| → | **Tag `-alpha.2`** | | `alpha.1` shipped; U15a to U17 | Gate A2 |
| U20 | Master crest, banner, flat icon: render, judge, sheet. Starts the day U16 lands, because render minutes are the critical path | `art/`, `dist/logo/` | U16 | Sheet posted with the references named; **Paul picks** |
| U21 | Region crests: render, judge, sheet | `dist/crests/` | U20 | Sheet posted; **Paul picks** |
| U22 | Seals, favicons, channel kit, the FIBO icon set | `dist/logo/`, `dist/icons/`, `templates/` | U21 | Raster test passes; icons legible at 24 px |
| U23 | Region art: one hero painting per region | `dist/regions/` | U21 | Raster test passes; reviewed by eye |
| U24 | 3D: FIBO statues, Meshy models, turntables | `dist/3d/`, `guide/` | U21, Paul's Meshy sign-in | Each GLB loads in the guide; credits used are logged |
| U25 | Motion: symbol loops and the prism hero in LTX; Rive states when the seat is live | `dist/clips/`, `dist/rive/` | U21 | Frame check: no flash, camera holds |
| U26 ∥ | Templates: social, events, cover, slides and the Google Slides template, newsletter, badges, swag, QR style. Built on FIBO art and type only: no stock art, no other image generator | `templates/` | U10 to start; rebuilt once U22 lands the crests | `templates/build.py` output diffed in a cloud test |
| U27 ∥ | Co-brand lockups and the partner-logo rule | `dist/lockups/` | U22 | Lockups in the guide |
| U28 ∥ | Code theme, map style, chart theme, the mono typeface | `data/`, `tokens/`, `dist/` | U10 | Files listed in the guide; font licence recorded |
| U29 ∥ | Photography rules and starter set | `art/`, `dist/photos/` | U13 | Every photo credited and graded |
| U30 ∥ | Guide: new sections and interactive pieces | `guide/` | U11, U22 | Rendered audit green; every control works |
| → | **Tag `-beta.1`** | | U20 to U22, U26, U27 | Gate B1 |
| U31 | Asset library, organizer kit, press kit, release workflow | `.github/`, `dist/` | U22 to U30 | Zips attach to the release |
| U32 ∥ | Admin: channel uploads. The new crest and covers go on LinkedIn, Slack, Luma and the GitHub org, in Paul's signed-in Chrome | Those channels | U22 | Each channel shows the new crest; a screenshot of each in the log |
| → | **Tag `-rc.1`** | | `beta.1` shipped; U23 to U31 | Gate RC |
| → | **Tag `v5.0.0`** | | Every consumer's second pass green on `rc.1` | Gate R |
| C1 | space-peak, the canary, and a live site. First pass at `alpha.1`: navy ink, test flipped, label, meaning as its hero line, joint line, the `CLAUDE.md` brand block. Second pass at `rc.1`: the griffin crest as its logo. Third: the final pin at `v5.0.0` | Its own session | `alpha.1`, then `rc.1`, then `v5.0.0` | Its commands green; rendered audit green on the branch preview before each merge, then on spacepeak.co |
| C2 ∥ | photon-mountain. First pass: `04_tools/brand_tokens.py`, doctrine, joint line, its skill and Cowork instructions. Second pass: the dragon crest as its logo; its SVG favicon and Summit Sun files retire for the crest's PNG and ICO set | Its own session | C1's first pass merged, then `rc.1` | Same |
| C3 ∥ | fusion-canyon. First pass: vision page, spec, joint line. Second pass: the phoenix crest as its logo | Its own session | C1's first pass merged, then `rc.1` | Same |
| C4 ∥ | coloradostartups.org. First pass: tokens, night band, OG cards, maps, region data, pillars section. Second pass: new crests and region art | Its own session | C1's first pass merged, then `rc.1` | Same, plus `visual-check` shots |
| C5 ∥ | coloradostartups-site: volunteer kit, cards | Its own session | C4 | Same |
| C6 ∥ | .github profile | Its own session | `alpha.2` | Page renders |
| C7 ∥ | startup-credits: Quality pin | Its own session | U03 | Pages build green |
| U40 | Quality feature tabs and process maps in brand. Each consumer's `brand` tab ships inside that consumer's second pass | `quality/` | `rc.1` | Every tab shows a value or a stated reason |
| U41 ∥ | Claude desktop: artifact, skill plugin, theme; Figma library; Canva and Express copies | Claude, Figma, Canva | `v5.0.0` | Links in the guide |
| U42 | Final scan, every page and asset looked at, report | All repos | All | §15 passes |

Every consumer follows C1's three passes: `alpha.1` for CSS, regraded art and the `CLAUDE.md` brand block; `rc.1` for new art; `v5.0.0` as the final pin, which is one small PR per repo and part of the "Done" gate. A unit that touches two owner rows opens one PR per row, merged in order.

### Waves and gates

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#F4F1FF","primaryTextColor":"#001970","primaryBorderColor":"#001970","lineColor":"#001970","textColor":"#001970"}}}%%
flowchart LR
  W0["W0<br/>U00 to U06"] --> W1["W1 · worktrees in parallel<br/>U10 to U14"]
  W1 --> A1(["alpha.1"])
  W0 --> W1b["W1 · alongside<br/>U15a to U17"] --> A2(["alpha.2"])
  W1b --> W2["W2 · renders in order, from the day U16 lands<br/>U20 → U21 → U22 to U25"]
  A1 --> W2b["W2 · alongside<br/>U26 to U30"]
  W2 --> P{{"Paul picks<br/>twice"}} --> B1(["beta.1"])
  W2b --> B1
  B1 --> U31["U31"] --> RC(["rc.1"]) --> R(["v5.0.0"])
  A1 --> W3["W3 · one session per consumer<br/>C1 canary, then C2 to C7<br/>first pass at alpha.1, second at rc.1"]
  RC --> W3
  W3 --> R
  R --> W4["W4<br/>U40 to U42"] --> L(["v6.0.0 later:<br/>old names removed"])
```

| Gate | Passes when | Evidence kept in the log |
|---|---|---|
| G0, end of W0 | Lint self-test green; baseline counts on the Quality page; issues and cards exist | Command output, links |
| A1 | `bash tools/verify.sh` green; 0 text violations in `tokens/`, `guide/`, dist text; every pair in the matrix at its minimum; every raster passes; the rendered audit is green on the guide | Output, two screenshots, regrade sheets |
| A2 | Builder and franchise gate pass; no banned word in shipped files; every figure sourced | Output |
| B1 | Paul's picks recorded; symbols pass the raster test; templates rebuilt in a cloud test | Sheets, lint output |
| RC | Every raster passes or carries a logged exception; each 3D model loads; clips pass the frame check | Lint output, frame sheets |
| R | Every consumer PR green on `rc.1`; changelog lists "Consumers must" | CI links |
| Done | §15 | The final report |

No dates are promised. The pacing item is the free render lane: 30 planned ZeroGPU minutes a day. Measured use is 0.15 to 0.83 minutes a FIBO call (decisions 50, 57, 59, 60) and 0.5 to 0.9 a LTX call (decision 61).

### Render budget

| Item | Tool | Calls |
|---|---|---|
| Master crest: 2 light-ground treatments, 3 seeds | FIBO | 6 |
| Banner: 2 seeds, one retry round | FIBO | 4 |
| Flat icon: 4 candidates | FIBO | 4 |
| Region crests: 3 regions, 3 seeds, one retry round | FIBO | 18 |
| Flat seals: 4 symbols, 2 seeds | FIBO | 8 |
| Claudius icon | FIBO | 3 |
| Region art: 3 regions, 2 seeds | FIBO | 6 |
| Statues for 3D: 4 symbols, 2 seeds | FIBO | 8 |
| Prism hero still: 3 seeds | FIBO | 3 |
| Icon set sheets | FIBO | 6 |
| Retries | FIBO | up to 24 |
| City paintings, website art, characters, cards | The navy point, no render | 0 |
| **FIBO total** | Firm 66, with retries 90, cap 120 | |
| Channel uploads, templates, favicons | No render | 0 |
| Symbol loops: 4 symbols, 2 seeds; prism hero: 2 | LTX | 10, cap 12 |
| 3D: 4 models, up to 3 tries, 35 credits each | Meshy | about 420 of 1,000 credits |

```mermaid
%%{init: {"theme":"base","themeVariables":{"pie1":"#FFD100","pie2":"#FF9B5A","pie3":"#FD7276","pie4":"#B296FF","pie5":"#71BFFF","pie6":"#14DFE0","pie7":"#75E07C","pie8":"#FAF3DD","pie9":"#EBF5FE","pie10":"#F4F1FF","pieStrokeColor":"#001970","pieOuterStrokeColor":"#001970","pieTitleTextColor":"#001970","pieSectionTextColor":"#001970","pieLegendTextColor":"#001970"}}}%%
pie showData title FIBO calls, 66 firm
  "Region crests" : 18
  "Flat seals" : 8
  "Statues for 3D" : 8
  "Master crest" : 6
  "Region art" : 6
  "Icon set" : 6
  "Banner" : 4
  "Flat icon" : 4
  "Claudius icon" : 3
  "Prism hero" : 3
```

### Branch, PR and merge rules (from the templates)

| Rule | Source |
|---|---|
| Branch `claude/<topic>`; never push to `main`, force-push or hard-reset | Git Crafter `templates/projects/instructions.md`; house delegation rule |
| PR body: a `Closes #n` line, then What changed, Why, How verified, How to reverse; decisions appended; signed commits with DCO sign-off | Git Crafter PR template; brand `CLAUDE.md` |
| Merge: CI green at the head, a fresh-context review, corrections, then squash with `gh pr merge --auto --match-head-commit <sha>` | The `merging` skill |
| One PR per owner row; one open PR at a time for `tokens/` and one for renders | `governance/folders.md`; `art/fibo-calls.yaml` is single-writer |
| Merge train: rebase, `python3 tools/build_guide_data.py`, `bash tools/verify.sh`, squash. Never hand-merge `dist/brand.json` | Its `downloads` key holds every file's sha256 |
| Photon Mountain changes go into `04_tools/brand_tokens.py`, never its generated outputs | About 83 of its 120 dark values regenerate |
| An outside contributor's PR waits for Paul | Decision 34 |
| Never commit a secret, key or token; no session ever holds a key value | House keys rule; the export scan in `tools/verify.sh` and each repo's secret scan run on every PR |
| No em dashes in copy, docs, code comments, commits or issues | `tools/check_dashes.py`; each repo's voice lint |
| Heavy work never runs on this Mac | House compute rule: CI, cloud tests and the render Spaces |

### Surviving a context reset

| Piece | Design |
|---|---|
| Evidence | Each unit's PR adds its own file, `docs/brand-update/units/<id>.md`: what was done, the commands run and their output, links. No two units write the same file. A consumer session reports back and the orchestrator writes its file |
| Index | `docs/brand-update/progress.md`: a "Resume here" block of three lines, then one row per unit (status, PR, next action). Only the orchestrator writes it, after each merge |
| Task list | The app's task list mirrors the current wave; the project cards mirror the features |
| Resume procedure | Read the plan, read the index, run `gh pr list --state open` in each repo, then continue the first unit whose needs are done |
| Memory | The brand rules and Paul's answers are saved as memories in U00 |

### When something fails

| Failure | Response |
|---|---|
| CI red | Fix in the same PR, up to three tries; then file an issue with the log, mark the unit blocked, move to the next unit that does not need it |
| Render quota reached or a Space is down | Stop renders for the day; continue every non-render unit; note the balance read |
| A symbol fails at 32 px | One retry round is budgeted; then the flat seal serves as the small tier and an issue is filed |
| A regrade reads wrong on a city painting | Keep the original, log the exception, leave it for the city redesign issue |
| A connector refuses a write | Ship the file-based fallback; put the one-click fix on Paul's hands-on list |
| A consumer's unrelated test is already red | File an issue in that repo; do not block the other consumers |
| A deny rule blocks a step | Never route around it; use the allowed route or queue it for Paul (house rule) |

### Backups: nothing destructive

| Change | Backup and reversal |
|---|---|
| Replacing crests and token values; regrading art | Tag `v4.5.0` holds the old kit; a sha256 manifest is saved in U00; each PR states how to reverse |
| Retiring the Summit Sun and two-walls marks | Their files and doctrine stay in each repo as history |
| Removing dark mode | One revert per repo restores it |
| Label recolors, project fields | Old colors and values recorded in the issue before the change |
| Nothing is deleted | No repo, Space, board, branch protection or Worker is removed in this plan |

### Every stop for Paul

| Stop | Kind | Work that continues meanwhile |
|---|---|---|
| Pick master crest finals, then region crest finals | Brand: symbol designs | All tokens, data, templates, consumers |
| Look at one graded portrait before the bulk regrade | Brand: how real people look | Everything but portraits |
| The hands-on steps in §11 | Two paid sign-ins he approved, one login, three optional clicks | Everything else |
| A new critical question, if one appears | Raised at once in chat | Everything that does not depend on it |

## 13. Conflicts and risks

### Conflicts with the brief or with Paul's answers (the newer word wins)

| # | Found | Where | Resolution |
|---|---|---|---|
| 1 | Dark mode and a night band are doctrine | brand tokens and guide; website `brand_tokens.yaml`; Photon Mountain "Summit Night"; Fusion Canyon's dark-default vision page | Removed; light only (decision 69) |
| 2 | Body text is pure `#000000`, test-enforced | Space Peak `space-peak.css`, `brand.test.ts` | Navy; test flipped to enforce the floor |
| 3 | Crests, emblem, banner on near-black | `dist/crests/`, `dist/logo/` | Regraded for `alpha.1`; re-rendered on light grounds for `beta.1` |
| 4 | Photon Mountain is violet in the brand tokens | brand region token | White and gold |
| 5 | Photon Mountain's site has the Summit Sun mark (locked 2026-07-05), with a rule of "no prism or refracted beam" and a Summit Night peak | Photon Mountain `01_doctrine/brand_identity.md` | The dragon crest replaces it (decision 72). The Summit Sun stays as history |
| 6 | Photon Mountain's guidelines say never use "Colorado flag gold `#FFD100`" and set its own gold `#F2B233` as graphic only; Paul said on 2026-11-16 that Alpenglow and Laser Violet stay. Its neutral Granite `#545B6B` fails the tinted-neutral test | Photon Mountain `01_doctrine/brand_guidelines.md`, `brand_identity.md`, `04_tools/brand_tokens.py` | Gold `#FFD100` leads, as approved in the palette. The ban is lifted on record. Alpenglow and Laser Violet carry forward as its accents. Granite is tinted toward navy |
| 7 | The name `alpenglow` is already Photon Mountain's `#FF5A36` | Same file | One family hue named Alpenglow; Photon Mountain's token re-points to it |
| 8 | Photon Mountain's type is Space Grotesk, Inter and Space Mono | Same file | Kept. Regions keep their own typefaces (decision 11) |
| 9 | Photon Mountain's three city paintings carry other themes (moon elves and green dragons; dwarves and gnomes; knights and white gryphons). No angels anywhere | `data/world.yaml` `place_art`; decision 44 | City designs stay for now (decision 71). The dragon and angels arrive in new region art. Reading noted: "leave alone" means no redesign and no re-render; pixels darker than navy are still lifted, because no black is the hard rule. Say the word and the city paintings are skipped entirely |
| 10 | Photon Mountain's core lists Arvada; its tagline is "Build with light." | brand and website region data | Arvada stays a corridor town; headlines name Boulder, Golden, Denver. The tagline stays (decision 48) |
| 11 | Fusion Canyon is three cities; brand's towns list and the website's data still carry Greeley, though Fusion Canyon's own spec already has it out; tagline "Build for fusion." | brand `world.yaml`; website region data | Fort Collins leads every surface. Reading noted: "on hold" means Loveland and Windsor stay on the map but get no fantasy branding. Greeley is removed. The tagline stays |
| 12 | Fusion Canyon's crest is a ring of fire; "stars" is absent. Its own spec sets a two-walls mark, "teal, copper and canyon red", and the Poudre Gate | brand crest; Fusion Canyon `00_project_system/site_spec.md` | The phoenix crest replaces the two-walls mark (decision 72). "The place of stars" is added. Its three colors map to Hanging Lake, Alpenglow and Red Rocks. The Poudre Gate stays |
| 13 | Space Peak is Colorado Springs and Fountain; its crest is an eagle; its site says "Colorado's hub for the future of space." | brand, website and Space Peak data | Southern Colorado in every label; griffin; the approved meaning becomes the site's hero line, which also drops the hub word (decision 58). The map and towns wait |
| 14 | Space Peak leads with granite pink; violet moves to it from Photon Mountain | Space Peak `space-peak.css`; brand tokens | Bluebird and Columbine, as approved |
| 15 | Region colors were drawn from real stones (fluorite, Pikes Peak granite, Stout sandstone) | brand `data/world.yaml` `regions.rule` | Superseded by the slices; the rule is rewritten |
| 16 | Crest rules: the charge is "never a sun"; a one-color variant is "not made" | brand `data/world.yaml` `crests` | "Never a sun" holds. Flat one-color seals are now made; logged |
| 17 | The repos spell it gryphon | brand `data/world.yaml`; Space Peak site | Griffin, as in the brief |
| 18 | The Colorado Compute line differs by region, and five Photon Mountain files say "Colorado AI" | Space Peak "Supported by…"; Photon Mountain "A joint effort with…" | "Built jointly by Colorado Startups and Colorado Compute." on all three (decision 76); the five lines corrected |
| 19 | The statewide look is a dwarven forge kingdom; the three AI helpers are two dwarves and a gnome | website and private site doctrine; `data/world.yaml` keepers | Light and color lead the look; the helpers stay as statewide characters |
| 20 | Brief step 6 asked for original creatures | Decisions 39, 40, 44 | Paul's answer: borrow and blend stands; trademarked words stay off websites and shipped files (decision 70) |
| 21 | Decision 37 exempts only data charts and Mermaid from "all artwork is FIBO"; the first draft proposed code-drawn art, vector seals and an open icon set | This plan | Withdrawn. Images come only from the four tools (decision 73) |
| 22 | Decision 49 cut the AI skill | brand `decisions.md` | Reversed on record: the brief asks for a brand skill |
| 23 | More dark surfaces than the first audit named | `dist/website/` art (10 files), 3 character cards, navy slide grounds, `on-region-space-peak` set to `#000A33` in the light theme, the Quality pages' default text | All in scope |
| 24 | Brand `CLAUDE.md` says never merge | House rule says a thread merges its own PR | `CLAUDE.md` fixed to name the house rule |
| 25 | A legacy website art prompt puts dwarf and gnome helpers in Photon Mountain | website `art/prompts/region-photon-mountain.txt` | Rewritten with the region art |
| 26 | Pikes Peak is Tava, sacred to the Ute, "never decoration" | website `data/regions/space-peak.yaml` | No peak in the griffin crest; the rule is carried into `art/` |
| 27 | Decision 46: "No taglines", and cards show only the name | brand `decisions.md` | It stands. "Where light breaks into color." is a line of copy for pages and posts. It never rides with the logo and never goes on a card |
| 28 | Decision 15 and the guide's README ask for a guide readable in both themes | brand `decisions.md`, `guide/README.md` | Superseded by decision 69: one light theme |
| 29 | Vector infographics already ship: three SVGs on Space Peak, one a cross-section drawing, and code-built infographic pages on Photon Mountain | Space Peak `03_deliverables/`; Photon Mountain `03_deliverables/` | Reading noted: they are diagrams of data and engineering, read like charts, so they are recolored now. Any that is illustration rather than data is listed in an issue for a FIBO redo |
| 30 | The saved plan names two trademarked words as examples | `docs/` | Checked: the franchise gate scans `data`, `dist`, `guide`, `templates` and `logo`, not `docs/`, and `pages.yml` does not publish `docs/` |

### Risks

| Risk | Mitigation |
|---|---|
| Render quota: 40 minutes a day, credit gone Dec 1 | `alpha.1` ships tokens and regraded art with no render; calls batched by day |
| A phoenix or griffin fails at 32 px again | Light ground, one silhouette, the flat seal as the small tier, one retry round |
| FIBO struggles with a flat icon set at small sizes | Rendered as sheets, judged at 24 px; emoji stand in where an icon fails |
| The website pin bump is a migration: its sync test asserts `--c-ground: #000A33` and a non-empty night set | Flipped names for one major; tests edited in the same PR; slices that each render correctly, because its `main` reaches production through `deploy-gate.yml` |
| Space Peak's brand test hard-codes `v4.4.0`, `#000000` and `#000A33` | The canary PR flips the test to assert the navy floor |
| Crests sit on a navy square between `alpha.1` and `beta.1` | A one-line note on the guide until the light-ground crests land |
| Local clones are stale | Every consumer session fetches first |
| Trademark: the owner of the Hobbit name watches for it. On 2025-08-11 it filed for more time to oppose an application for HOBBIT HILL, serial 99148994, which was later abandoned ([TTABVue](https://ttabvue.uspto.gov/ttabvue/v?corr=MEGAN+MARTIN+MIDDLE+EARTH+ENTERPRISES+LLC&page=1)), and it sent a Southampton pub a cease-and-desist letter in 2020 ([Wikipedia](https://en.wikipedia.org/wiki/The_Hobbit,_Southampton)) | The franchise gate keeps trademarked words off websites and shipped files. Paul keeps the echo names Linken and Legallas; that risk is recorded with his call |
| Meshy's terms differ from what its help pages say | The terms are read in full before the first call; if they bar our use, 3D stops and Paul is told |
| Pillar copy drifts from facts | Each proof is sourced and dated; the lab's new name is used |
| Colorado Compute's own kit has near-black ink and a dark mode | Another company's surface: no writes from this account. The gap is filed as an issue in brand that links the lines, for that account to pick up |
| Scope: eight repos | Units, gates, one PR per owner row, evidence per unit |

## 14. Still open for Paul (none blocks the start)

| Question | Default if unanswered |
|---|---|
| Symbol finals, two rounds, with the art references named on each sheet | Everything else continues |
| Black hair turns slate navy when a portrait is regraded | The rule holds. Paul sees one graded portrait before any other portrait is touched |
| City paintings: the reading of "leave alone" is no redesign and no re-render, but tones darker than navy are still lifted | Regrade only. Say the word and they are skipped entirely |
| "Where light breaks into color." beside decision 46's "no taglines" | It is a line of copy for pages and posts. It never rides with the logo or on a card |
| "Southern Colorado" goes onto the live spacepeak.co now, while its map and town list wait | The label changes with the first pass; the map and towns wait for Paul's word (Pueblo, for one) |
| Does the no-black rule extend to Colorado Compute's own kit? | No. An issue in brand holds the gap for that account |
| Gaps in Git Crafter (near-black card ink, one hard-coded shadow) | Filed as issues in brand that link the lines. Say the word and they are filed in SoulCraft-Org/git-crafter instead |
| When do the city designs get their own pass? | Not in this plan; an issue holds the place |

## 15. Done means

| Check | How | Pass |
|---|---|---|
| No black, no near-black in code | `tools/check_ink.py` on every touched repo's source | 0 violations outside the exception list |
| No dark pixel | Raster mode on every shipped image and on clip frames after encoding | 0.1% or less under the floor and no patch over 16 px; symbols and icons also checked by eye at full size |
| No dark picture behind text | The raster tool's mean-lightness check on every image used as a ground | 0.70 or more, or the image moves into a frame |
| No black on the rendered page | The rendered audit on every built site | 0 computed colors under the floor; partner logos excepted |
| No dark ground | The rendered audit's ground check; grep for `prefers-color-scheme: dark`, `data-theme="dark"`, `.dark` | 0 |
| No em dashes | `tools/check_dashes.py`; each repo's voice lint | 0 in shipped copy |
| Contrast | The generated matrix; `design:accessibility-review` on the guide | Every pair at or above its minimum |
| Pages render | Each page opened and looked at, at 375 px and desktop; before and after shots in each PR | No broken image, no console error |
| Assets render | Every crest, seal, icon, template, 3D model, loop and painting opened and looked at | Legible at its smallest size |
| Builds and tests | The commands below, in CI or a cloud test | Green |
| Franchise gate | `tools/franchise_gate.py` on shipped files and built sites | Pass |
| Quality pages | Every new tab shows a measured value or "not measured" with a reason | Published, in brand colors |
| Spend | Billing pages read before and after; Meshy credits logged | $20 for Meshy; $17 a month for Rive once Paul subscribes; $0 on every other lane |
| Report | What shipped with links, spend, open questions | Sent to Paul |

| Repo | Commands (heavy work never runs on this Mac) |
|---|---|
| brand | `bash tools/verify.sh` · `gh workflow run cloud-test.yml --ref <branch> -f script=verify` · required check `ci / ci-ok` |
| space-peak | `node scripts/brand/pull.mjs` · `npm run check` · `npm run build` · `npm test` · `npm run -w @spacepeak/site test:e2e` |
| photon-mountain | `python3 04_tools/brand_tokens.py --self-test` · emit and diff the token outputs · `npm run check` · `npm test` · `npm run build` · Playwright in `site/` |
| coloradostartups.org | `npm run brand:pull` · `npm run brand:check` · `npm run check:push` · `npm run test:e2e` · `npm run lint:built` · `gh workflow run visual-check.yml` at 375 and 1280 |
| coloradostartups-site | `python3 04_tools/cs_site_lint.py --self-test` · `python3 04_tools/contract_test.py` · `python3 04_tools/export_public.py --check` |
| fusion-canyon | `python3 -I tools/voice_lint.py` over tracked Markdown · pages build |
| startup-credits | `python3 -I tools/checks.py` · `python3 -I catalog/check.py` · `bash tools/secret_scan.sh` |
| Every repo | `tools/check_ink.py --dir` and `tools/check_dashes.py --dir` (the `--dir` modes are added in U01 and U02) |

## 16. Sources (all opened 2026-11-28)

| Topic | Source |
|---|---|
| Place and community brands | [Endorsed brand strategies](https://visualcompublications.es/SAUC/article/download/5683/4020/23508) · [DCI on regional brands](https://aboutdci.com/blog/a-unified-approach-to-place-branding-whos-doing-it-well/) · [Techstars Startup Week licence](https://www.techstars.com/communities/startup-week/license-agreement) |
| Open source brands | [CNCF artwork](https://github.com/cncf/artwork) · [Rust trademark policy](https://rustfoundation.org/policy/rust-trademark-policy/) · [Trademarks and licences](https://openresource.dev/guide/licensing/trademarks/) |
| Co-branding | [Red Hat](https://www.redhat.com/en/about/brand/standards/co-branding/red-hat-led) · [IFRC](https://brand.ifrc.org/ifrc-brand-system/basics/logo/co-branding) |
| Design tokens | [DTCG 2025.10 stable](https://www.w3.org/community/design-tokens/2025/10/28/design-tokens-specification-reaches-first-stable-version/) · [Figma variables and DTCG](https://www.supernova.io/blog/understanding-the-differences-between-figma-variables-and-design-tokens) |
| Light and color | [Newton's Opticks](https://www.newtonproject.ox.ac.uk/view/texts/normalized/NATP00034) · [College Physics 25.5: dispersion](https://courses.lumenlearning.com/suny-physics/chapter/25-5-dispersion-the-rainbow-and-prisms/) · [College Physics 26.3: color](https://courses.lumenlearning.com/suny-physics/chapter/26-3-color-and-color-vision/) · [OKLCH in CSS](https://evilmartians.com/chronicles/oklch-in-css-why-quit-rgb-hsl) · the State palette in `research/color/state.yaml` |
| Trademark | [TTABVue: HOBBIT HILL, serial 99148994](https://ttabvue.uspto.gov/ttabvue/v?corr=MEGAN+MARTIN+MIDDLE+EARTH+ENTERPRISES+LLC&page=1) · [The Hobbit, Southampton](https://en.wikipedia.org/wiki/The_Hobbit,_Southampton) |
| Meshy | [Pricing](https://www.meshy.ai/pricing) · [Free plan](https://help.meshy.ai/en/articles/15696428-what-is-included-on-the-free-plan) · [Credit costs](https://docs.meshy.ai/en/webapp/pricing) |
| Colorado facts | [NIST in Colorado](https://www.nist.gov/states/colorado) · [National Laboratory of the Rockies](https://www.energy.gov/cmei/articles/energy-department-renames-nrel-national-lab-rockies) · [Geothermal awards](https://www.renewableenergymagazine.com/geothermal/polis-administration-awards-12-4-million-to-20260421) · [CSU laser fusion facility](https://optics.org/news/15/10/37) · [Colorado's name](https://statesymbolsusa.org/symbol/colorado/name-origin/colorado-state-name-origin) · [300 days of sunshine](https://www.cbsnews.com/colorado/news/300-days-of-sun-not-really-just-good-marketing/) |
