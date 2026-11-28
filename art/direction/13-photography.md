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
| The navy point | Applied as the last step before encoding (unit U13) | Shipping a file with tones under navy |
| Behind text | Mean lightness 0.70 or more, else text beside it or on a light plate | White text on a dark photo |
| Credit | In the file's IPTC fields and in its sources list | A photo with no recorded source |

## The navy point and navy duotones

| Step | What it does | Source |
|---|---|---|
| Toe curve | Tones at OKLCH lightness 0.30 or above never change. A darker tone lifts to 0.30, a hair above navy, and takes on navy's hue the closer it was to black | Plan section 6 |
| Margin | The lift leaves 7 levels a channel, so a JPEG or video frame still clears the floor after encoding | Plan section 6 |
| Tested as shipped | Under-floor pixels 0.1% or less of the image, and no connected under-floor patch over 16 px, measured on the encoded file | Plan section 6 |
| Skin | Skin tones such as pixel values A66A4C, 5C3A2A and 4A2E22 do not change (computed for the plan on 5,832 sampled colors). Only the floor test applies to pixels | Plan section 6 |
| Black hair | Turns a deep slate navy: pixel value 1C1410 becomes 252C45. Paul sees one graded portrait before any other portrait is touched | Plan sections 6 and 14 |
| Duotone | A grayscale photo maps white highlights to navy `#001970` shadows, or a region's mist to navy. There is no black-and-white photo | Plan section 6 |

| Duotone | Highlight | Shadow | Use |
|---|---|---|---|
| Statewide | White `#FFFFFF` | Navy `#001970` | Archive photos, portraits in a grid |
| Photon Mountain | Gold mist `#FAF3DD` | Navy `#001970` | Region pages and posts |
| Fusion Canyon | Alpenglow mist `#FEF0E9` | Navy `#001970` | Region pages and posts |
| Space Peak | Columbine mist `#F4F1FF` | Navy `#001970` | Region pages and posts |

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
| Never repainted | New art never builds on, carves into, perches on or lights a sacred place with magic. The five city paintings keep their designs (decision 71); their redesign pass takes up this rule |
| Exact as photographed | If a sacred place falls in frame of another subject's photo, it stays exactly as taken |

## Shot list per region

Real places from `data/world.yaml` (each sourced there, read 2026-11-28). Unit U29 builds the starter set in `dist/photos/`.

### 🐉 Photon Mountain: Boulder, Golden and Denver

| Shot | Town | Light |
|---|---|---|
| The Flatirons from Chautauqua Park's meadow | Boulder | First light on the slabs |
| Boulder Creek and its footbridges | Boulder | Midday |
| NIST's and JILA's buildings on the Boulder campus, from public ground | Boulder | Clear day |
| The "M" on Mount Zion, and Clear Creek through town | Golden | Day; the M lit at dusk |
| North and South Table Mountain | Golden | Late afternoon |
| The National Laboratory of the Rockies campus, from public ground | Golden | Clear day |
| Confluence Park, where Cherry Creek meets the South Platte | Denver | Golden hour |
| The skyline with the Front Range behind it, from the plains | Denver | Clear morning |

Arvada is a corridor town: it appears where the corridor does, never as a headline city (plan section 7).

### 🐦‍🔥 Fusion Canyon: Fort Collins

| Shot | Town | Light |
|---|---|---|
| Horsetooth Rock on the western skyline | Fort Collins | Sunrise from the city |
| The Cache la Poudre River in Poudre Canyon | Fort Collins | Day |
| Old Town Square | Fort Collins | Golden hour |
| CSU's Foothills Campus and the ATLAS laser facility, from public ground | Fort Collins | Clear day |
| Brewery exteriors; interiors only with the brewery's permission | Fort Collins | Day |

Loveland and Windsor are on hold: a real photo of either appears only where a page is about that town itself, with no theme (decision 84).

### 🦅 Space Peak: Southern Colorado

| Shot | Town | Light |
|---|---|---|
| Cheyenne Mountain from the city | Colorado Springs | Morning |
| The Manitou and Pike's Peak Railway's train in Manitou Springs | Manitou Springs | Day |
| The Space Symposium, with the Space Foundation's permission and each subject's release | Colorado Springs | Indoor, bright |
| The USOPC training center, from public ground | Colorado Springs | Day |
| The bluebird sky over the plains east of the city | Colorado Springs | Clear noon |
| Golden eagles in flight, and mountain lions: public-domain wildlife photos | Statewide | Day |

The towns list and the mapped loop wait for Paul's word (decision 84), so the shot list stays in Colorado Springs and Manitou Springs. Military sites, such as Peterson Space Force Base and the Cheyenne Mountain Complex, appear only through the public-domain images their own public affairs offices publish. We never photograph them.

### Statewide

| Shot | Light |
|---|---|
| Aspens in autumn gold | Golden hour |
| Columbines in a high meadow | Day |
| A bluebird sky over fresh snow | Clear noon |
| Rocky Mountain bighorn sheep, the curl of the dragon's horns | Day |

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
| IPTC Creator, Credit Line, Copyright Notice | The photographer or agency, and the licence |
| IPTC Web Statement of Rights | The licence's URL |
| IPTC Source | The page the photo came from |
| Sources list | One row per photo: file, what, source link, licence. Render inputs stay in `art/render/src/SOURCES.md`; shipped photos get their own list in `dist/photos/` (unit U29) |
