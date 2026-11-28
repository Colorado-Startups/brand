# Art direction v6: the land of light: The idea

Part 1 of 13 of [`DIRECTION.md`](../DIRECTION.md).

## The idea

Colorado is the land of light, and light makes color (decision 77). Every image paints a real Colorado place in that light, as a bright, hand-painted video-game world (decision 43). Magic transforms it: the landmark blends two named worlds, and the place's own people fill it (decision 44). Paul's goal: people in Colorado Startups "have fun and feel like they're in a video game" (decision 43).

| Order | What | Source |
|---|---|---|
| 1 | The real place: epic, still recognisable, in light | Decisions 43 and 44; plan section 7 |
| 2 | Its community: its people, everywhere in the frame | Decision 44 |
| 3 | The theme's creatures as accents, and each region's creature as its crest | Decisions 44 and 72 |

Stills are FIBO 2.0, video is LTX-V 2.5, 3D is Meshy and animation is Rive (decision 73). Every card shows only its name, composited after the render in Aileron. There is no tagline and no text chip on the image (decision 46).

## What changed from v5

| v5 (2026-11-14) | v6 (this file) |
|---|---|
| Deep navy skies, navy grounds behind crests and characters | Light grounds: white or a mist. Navy is the darkest value, never a ground (decisions 68, 69 and 84; [Part 12](12-light-and-color.md)) |
| The State palette by token role | The Prism: seven Colorado hues in four steps, white the source, navy the floor (decision 68; [Part 12](12-light-and-color.md)) |
| A night look for one tile and a dark theme in the guide | No night, no dark mode; the night-stone tile retires (decision 69; [Part 11](11-renders-and-runs.md#texture-tiles)) |
| FIBO 2.0, LTX-2.5 and Rive | Four tools: FIBO 2.0, LTX-V 2.5, Meshy for 3D, Rive for animation only (decision 73) |
| Region art kept for later | Region art and crests are in scope, with their references named in `art/prompts/region-*.txt` (decision 86; [Part 2](02-the-five-places.md#the-three-regions)) |
| Crests on a deep navy ground; the Summit Sun and two-walls site marks | The creature crest is each region's logo, on a light ground (decisions 72 and 84) |
| Photos only as render inputs | Real Colorado photography is a first-class asset, with consent and sacred-place rules ([Part 13](13-photography.md)) |
| Shadows in deep navy and warm bronze | Colored shadows: light casts color, shadows keep it, never black ([Part 12](12-light-and-color.md#how-light-color-and-shadow-look)) |

The five city paintings keep their designs (decision 71). The navy point lifts any tone under navy in them; nothing else changes.

## What changed from v4 to v5

| v4 (2026-11-02) | v5 (2026-11-14) |
|---|---|
| The Hall, carved into the Front Range: granite halls, hearths, molten gold | Each real place transformed with magic and painted as a game world (decisions 43 and 44) |
| Seven rules from three influences (decision 30) | Decision 44's table: each place blends two named worlds, with its people, creature and mount |
| Chunky cel-shaded shapes, "dwarves and gnomes only", no text, runes or weapons | A bright hand-painted game look; each place's own people; the cards carry swords and bows |
| Founders lead, and the Hall's folk never take the headline | The place leads, its community fills it, the creatures are accents |
| Masked, photoreal edits that kept the landmark (decision 42) | One unmasked edit repaints the whole photo in one light (decision 43) |
| Hosted workflow nodes, each run waiting for a yes | The own ZeroGPU Space first, Modal second, Bria's hosted credit third (decisions 41 and 42) |
| Marks drawn as SVG | The logo is FIBO 2.0 raster, in three tiers (decisions 37 and 48) |
| Anima prompt files, then VGL templates for the Hall | The shipped prompts live in `art/render/fibo_cards.py`; the VGL templates wait for the deferred art |
| One Hall where the whole community gathers, with rooms for each page | No single Hall: the places are equals, and each website page takes its plain name (decision 58) |
