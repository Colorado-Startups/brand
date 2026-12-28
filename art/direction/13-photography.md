# Art direction v6: the land of light: Photography

Part 13 of 13 of [`DIRECTION.md`](../DIRECTION.md). Part 8 keeps the rules for photos used as render inputs; this part covers photos that ship as photos.

## Why photos

Real Colorado comes first and the theme second (plan section 7). A photograph of a real place, person or industry is a first-class asset, not filler (deliverable 14). Real photographs sit outside decision 73's four tools: they are not generated, so no model makes them.

| Kind | Made by | Labelled |
|---|---|---|
| Photo | A camera: ours, a member's, or a public-domain or openly licensed source | As a photo, with its credit. Never AI-made |
| Painting | FIBO 2.0, as an edit of a real photo (decision 43) | AI-made, in its metadata (decision 46) |

A photo that FIBO has edited is a painting from then on, and never passes as a photo.

## Rules for a shipped photo

| Rule | Do | Never |
|---|---|---|
| True to the place | The place as it is, recognisable to a Coloradan | Composited fantasy, swapped skies, invented buildings |
| Light | Sunrise, day, golden hour, dusk with a lit sky | Night shots, heavy vignettes, crushed shadows, moody dark grades |
| Honest color | A clean, bright grade that keeps the place's real colors | Oversaturation that misstates the place |
| The navy point | Applied as the last step before encoding (unit U13), by `tools/photo_grade.py` | Shipping a file with tones under navy; a photo of a real person is the one exception (decision 98) |
| Behind text | Mean lightness 0.70 or more, else text beside it or on a light plate | White text on a dark photo |
| Credit | In the file's IPTC fields and in its sources list | A photo with no recorded source |
| Download | Read the source page, then ask the owner to approve that file | Downloading a photo before the owner says yes |

## The navy point and navy duotones

| Step | What it does | Source |
|---|---|---|
| Toe curve | Tones at OKLCH lightness 0.30 or above never change. A darker tone lifts to 0.30, a hair above navy, and takes on navy's hue the closer it was to black | Plan section 6 |
| Margin | The lift leaves 7 levels a channel, so a JPEG or video frame still clears the floor after encoding | Plan section 6 |
| Tested as shipped | Under-floor pixels 0.1% or less of the image, and no connected under-floor patch over 16 px, measured on the encoded file | Plan section 6 |
| Skin | Skin tones such as pixel values A66A4C, 5C3A2A and 4A2E22 sit above the toe and do not change (computed for the plan on 5,832 sampled colors) | Plan section 6 |
| Black hair | In a graded photo, pixel value 1C1410 becomes the deep slate navy 252C45 | Plan section 6 |
| A photo of a real person | Not graded and not re-encoded: kept exactly as taken, so the skin and hair rows never apply to one | Decision 98 |
| Duotone | A grayscale photo maps white highlights to navy `#001970` shadows, or a region's mist to navy. There is no black-and-white photo | Plan section 6 |

| Duotone | Highlight | Shadow | Use |
|---|---|---|---|
| Statewide | White `#FFFFFF` | Navy `#001970` | Archive photos of places and wildlife; never a photo of a person (decision 98) |
| Photon Mountain | Gold mist `#FAF3DD` | Navy `#001970` | Region pages and posts |
| Plasma Prairie | Alpenglow mist `#FEF0E9` | Navy `#001970` | Region pages and posts |
| Fluxon Ridge | Columbine mist `#F4F1FF` | Navy `#001970` | Region pages and posts |

## People: real, with consent, never generated

| Rule | Detail |
|---|---|
| Real people only in real photos | A person who appears in our work appears in a photo taken of them |
| Consent | Every identifiable person who is a photo's subject signs a release naming its uses: web, social, print. A guardian signs for a minor |
| Events | A posted notice and a no-photo badge at the door; anyone who asks is left out or removed |
| Where releases live | Off this public repo, because a release is personal data. A photo's record says only that a release is on file and its date |
| Never generated | No model draws a real person. No real person's photo, name or likeness goes into FIBO 2.0, LTX-V 2.5, Meshy or Rive, even as an edit source |
| No real person as a character | Our characters and keepers are fictional and labelled AI-made. A founder is never repainted as a dwarf, elf or any other theme people |
| Vendor terms agree | Meshy requires consent for an identifiable person's likeness (ToS 3.4) and bans personal information in inputs (ToS 2.2) (`art/LICENSES.md`) |

## Sacred places are never decoration

Pikes Peak is Tava, Tavá Kaa-vi to the Ute: the first peak the dawn reaches (`data/world.yaml` `real_places`). Ute oral traditions tell of the creation of Garden of the Gods, and Manitou Springs' mineral springs were sacred grounds (same file). No tribe has been consulted on this brand (same file), so the brand holds back.

| Rule | Detail |
|---|---|
| Shown only as the subject | A sacred place appears when the page or post is about that place, named by its Ute name beside its English one: "Tava (Pikes Peak)" |
| Never a backdrop | Not behind text, not a texture, not a crop inside a layout, not a hero image for something else |
| Never in a mark | No peak in the griffin crest (decision 84); no sacred place in any crest, seal, icon or lockup |
| Never repainted | New art never builds on, carves into, perches on or lights a sacred place with magic. The Solarpunk pass took up this rule: Colorado Springs now shows Cheyenne Mountain, never Tava (decision 110) |
| Exact as photographed | If a sacred place falls in frame of another subject's photo, it stays exactly as taken |

## Shot list per region

Real places from `data/world.yaml` (each sourced there, read 2026-11-28). Each shot has an id. The starter set in `dist/photos/` fills some of them: `art/photos/starter-set.json` names the candidate for each id, and `dist/photos/credits.json` lists what has shipped. PM-09 joined on 2026-12-07 for Boulder's research labs (decision 108).

### 🐉 Photon Mountain: Boulder, Golden and Denver

| Id | Shot | Town | Light | Industry it shows |
|---|---|---|---|---|
| PM-01 | The Flatirons from Chautauqua Park's meadow | Boulder | First light on the slabs | None; the place |
| PM-02 | Boulder Creek and its footbridges | Boulder | Midday | None; the place |
| PM-03 | NIST's and JILA's buildings on the Boulder campus, from public ground | Boulder | Clear day | Lasers, quantum measurement |
| PM-04 | The "M" on Mount Zion, and Clear Creek through town | Golden | Day; the M lit at dusk | Mines school, energy |
| PM-05 | North and South Table Mountain | Golden | Late afternoon | None; the place |
| PM-06 | The National Laboratory of the Rockies campus, from public ground | Golden | Clear day | Energy research |
| PM-07 | Confluence Park, where Cherry Creek meets the South Platte | Denver | Golden hour | None; the place |
| PM-08 | The skyline with the Front Range behind it, from the plains | Denver | Clear morning | Quantum, aerospace |
| PM-09 | The NCAR Mesa Laboratory on its mesa, from public ground | Boulder | Clear day | Atmospheric science |

Arvada is a corridor town: it appears where the corridor does, never as a headline city (plan section 7).

### 🐦‍🔥 Plasma Prairie: Fort Collins

| Id | Shot | Town | Light | Industry it shows |
|---|---|---|---|---|
| FC-01 | Horsetooth Rock on the western skyline | Fort Collins | Sunrise from the city | None; the place |
| FC-02 | Horsetooth Reservoir's shore | Fort Collins | Morning | None; the place |
| FC-03 | The Cache la Poudre River in Poudre Canyon | Fort Collins | Day | None; the place |
| FC-04 | Old Town Square | Fort Collins | Golden hour | Main street trade |
| FC-05 | CSU's Foothills Campus and the ATLAS laser facility, from public ground | Fort Collins | Clear day | Laser fusion research |
| FC-06 | Brewery exteriors, such as New Belgium and Odell; interiors only with the brewery's permission | Fort Collins | Day | Craft brewing |
| FC-07 | The Horsetooth Mountain Open Space ridge | Fort Collins | Morning | None; the place |
| FC-08 | The Oval at Colorado State University, from public ground | Fort Collins | Day | Research |

Loveland, Windsor, and Greeley are on hold: a real photo of any of them appears only where a page is about that town itself, with no theme (decision 84).

### 🦅 Fluxon Ridge: Southern Colorado

| Id | Shot | Town | Light | Industry it shows |
|---|---|---|---|---|
| SP-01 | Cheyenne Mountain from the city | Colorado Springs | Morning | Space defense |
| SP-02 | The Manitou and Pike's Peak Railway's train in Manitou Springs | Manitou Springs | Day | Rail, tourism |
| SP-03 | The Space Symposium, with the Space Foundation's permission and each subject's release | Colorado Springs | Indoor, bright | The space industry |
| SP-04 | The USOPC training center, from public ground | Colorado Springs | Day | Olympic sport |
| SP-05 | The bluebird sky over the plains east of the city | Colorado Springs | Clear noon | None; the place |
| SP-06 | The Air Force Academy's Cadet Chapel, from a public-affairs or public-domain image | Colorado Springs | Day | Aerospace education |
| SP-07 | Peterson Space Force Base, from a Space Force public-affairs image | Colorado Springs | Day | Military space operations |
| SP-08 | The Space Foundation's Discovery Center exterior, from public ground | Colorado Springs | Day | The space industry |

The mapped loop covers Colorado Springs and Fountain across Mesa Ridge and Austin Bluffs (website#625, decision 152); Manitou Springs stays nearby. Military sites, such as Peterson Space Force Base and the Cheyenne Mountain Complex, appear only through the public-domain images their own public affairs offices publish. We never photograph them. Great Sand Dunes sits under Statewide for the same reason.

### Statewide

| Id | Shot | Light |
|---|---|---|
| SW-01 | Aspens in autumn gold | Golden hour |
| SW-02 | Columbines in a high meadow | Day |
| SW-03 | A bluebird sky over fresh snow | Clear noon |
| SW-04 | Rocky Mountain bighorn sheep, the curl of the dragon's horns | Day |
| SW-05 | Golden eagles in flight, the griffin's model: public-domain wildlife photos | Day |
| SW-06 | Great Sand Dunes and the Sangre de Cristo Mountains | Alpenglow |

## Starter set and pipeline

| Step | Rule |
|---|---|
| List | `art/photos/starter-set.json`: public-domain, CC0 or CC BY photos with no identifiable people, each with its source page, file URL, licence evidence, size and credit |
| Download | None before the owner approves that file. A page is read, never the file. The candidate's `approved` field holds the date of that yes; `ingest` refuses a candidate without it |
| Look | Every downloaded file is checked by eye at full size for people, plates and marks before it ships |
| Crop | A candidate's `crop` box, in the upright photo's pixels, cuts out what must not ship: an incidental person, a licence plate, a business sign or billboard, a protected mark such as the Olympic rings. Never on a photo of people |
| Hold | A downloaded file that breaks a rule moves to `held` in the candidate list, with its reason, and never ships |
| Ingest | `python3 -I tools/photo_grade.py ingest ID FILE` writes `dist/photos/ID.jpg` and its row in `dist/photos/credits.json` |
| No people | The navy point, long edge 2400 px at most, JPEG quality 92, EXIF and GPS dropped |
| People | Never graded and never re-encoded (decision 98): the scan data is copied byte for byte, only the metadata changes. It must be an upright JPEG, with a release on file and a raster exception in `tools/check_ink_exempt.json` |
| Satellite and map views | Labelled in the shot's note as satellite images, never as photos of a place at ground level |
| Rebuild | `python3 -I tools/build_guide_data.py`, because `dist/brand.json` lists every shipped file with its hash |
| Check | `tools/photo_grade.py --check` runs in `tools/verify.sh` |

## Sources and licences

| Source | Allowed | Why |
|---|---|---|
| Works of the U.S. federal government (NPS, USFWS, USGS, NIST, NOAA) | ✓ Public domain; credit the agency | Federal works carry no copyright. A national lab run by a contractor is not a federal work: read each image's own terms |
| CC0 and public-domain files, such as on Wikimedia Commons | ✓ | Everything ours is CC0 (decision 65) |
| CC BY, any version | ✓ with the credit the licence asks for | As the place-art sources already do (`art/render/src/SOURCES.md`) |
| Our own photos, or a member's given under CC0 in writing | ✓ | We hold the rights |
| CC BY-SA | ✗ | Share-alike cannot sit inside a CC0 kit (decision 65) |
| CC BY-NC, CC BY-ND | ✗ | We use photos commercially and change every one (the navy point, crops) |
| Stock sites, "editorial use only", or a source with unclear terms | ✗ | Unless its licence is CC0 or public domain, read in full and recorded |

| Credit field | Holds |
|---|---|
| IPTC Creator, Credit Line | The photographer, and the agency or collection |
| IPTC Copyright Notice | The licence by name, then its URL |
| IPTC Source | The page the photo came from |
| XMP `Iptc4xmpExt:DigitalSourceType` | `digitalCapture`: a camera made it, no model did. The only label a photo carries; never an AI field |
| XMP `csart:Source` | The credit line, the licence and the source page in one line |
| Sources list | `dist/photos/credits.json`, one row per shipped photo: file, place, creator, licence, source, whether it was graded, its sha256. Render inputs stay in `art/render/src/SOURCES.md` |

The credit rides in IPTC and these two XMP fields because the public-tree scan (`tools/vendor/export_scan.py`) passes only the art-provenance XMP. No EXIF and no GPS ship.
