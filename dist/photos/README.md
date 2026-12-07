# Photos of real Colorado

Real photographs, never AI-made (decision 73 leaves photos outside its four tools). Rules: [`art/direction/13-photography.md`](../../art/direction/13-photography.md). Written by `tools/photo_grade.py`; never hand-edited.

| File | Holds |
|---|---|
| `credits.json` | One row per photo: file, region, shot id, place, creator, credit line, licence, source page, graded or not, size, sha256 |
| `ID.jpg` | A shipped photo. Long edge 2400 px at most, quality 92, the navy point applied, no EXIF or GPS |

| Status | Value |
|---|---|
| Shipped | 0 |
| Candidates, waiting for the owner's download approval | 12, in [`art/photos/starter-set.json`](../../art/photos/starter-set.json) |

Every photo carries its credit in IPTC (Creator, Credit Line, Copyright Notice, Source) and the XMP capture label. A photo of a real person is kept exactly as taken (decision 98), carries a release on file, and has a raster exception in `tools/check_ink_exempt.json`.
