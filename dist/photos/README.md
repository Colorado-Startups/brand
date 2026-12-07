# Photos of real Colorado

Real photographs, never AI-made (decision 73 leaves photos outside its four tools). Rules: [`art/direction/13-photography.md`](../../art/direction/13-photography.md). The photos and `credits.json` are written by `tools/photo_grade.py`, never by hand. Shipped by decision 108.

| File | Holds |
|---|---|
| `credits.json` | One row per photo: file, region, shot id, place, creator, credit line, licence, source page, graded or not, crop box, size, sha256 of the file and of its source |
| `ID.jpg` | A shipped photo. Long edge 2400 px at most, quality 92, the navy point applied, no EXIF or GPS |

| Status | Value |
|---|---|
| Shipped | 11, 11.1 MB |
| Approved, not yet shipped | 0 |
| Held, never shipped | 1: `horsetooth-reservoir` (a person is its subject) |
| Candidates waiting for the owner's download approval | 2: `jila-tower`, `ncar-mesa-lab`, in [`art/photos/starter-set.json`](../../art/photos/starter-set.json) |

## Credits

Show the credit line wherever a photo appears. A CC BY photo requires it, with its title, its licence link and the word "edited". CC0 and public-domain photos ask for none; we credit every photographer and agency anyway. A federal agency's photo implies no endorsement by that agency.

| File | Shot | Place | Credit | Licence | Pixels |
|---|---|---|---|---|---|
| `chautauqua-flatirons.jpg` | PM-01 | The Flatirons from Chautauqua Park's meadow, Boulder | Photo: "Chautauqua Park" by Akos Kokai, CC BY 2.0, via Flickr and Wikimedia Commons, edited ([source](https://commons.wikimedia.org/wiki/File:Chautauqua_Park_(9712391194).jpg)), cropped | [CC BY](https://creativecommons.org/licenses/by/2.0/) | 2400 × 831 |
| `mount-zion-m.jpg` | PM-04 | The M on Mount Zion, Golden | Photo: Nolabob, own work, Wikimedia Commons ([source](https://commons.wikimedia.org/wiki/File:Mount_Zion_near_Golden,_Colorado.jpg)) | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | 2400 × 1600 |
| `denver-from-orbit.jpg` | PM-08 | Denver and the Front Range, from orbit | Image: NASA Earth Observatory, from Landsat 7 and SRTM data ([source](https://commons.wikimedia.org/wiki/File:Denver_Skyline_(4801).jpg)) | [Public domain (US federal work)](https://www.nasa.gov/nasa-brand-center/images-and-media/) | 2400 × 1600 |
| `horsetooth-trail.jpg` | FC-07 | Horsetooth Mountain trail, Fort Collins | Photo: Jamesmartin111, own work, Wikimedia Commons ([source](https://commons.wikimedia.org/wiki/File:Horsetooth_mtn6.jpg)) | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | 2400 × 1834 |
| `cheyenne-mountain.jpg` | SP-01 | Cheyenne Mountain, Colorado Springs | Photo: Thomson200, own work, Wikimedia Commons ([source](https://commons.wikimedia.org/wiki/File:Cheyenne_Mountain_viewed_from_Colorado_Springs,_July_2016.jpg)), cropped | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | 2400 × 1000 |
| `usopc-training-center.jpg` | SP-04 | U.S. Olympic and Paralympic Training Center, Colorado Springs | Photo: Carol M. Highsmith, Library of Congress, Prints and Photographs Division ([source](https://commons.wikimedia.org/wiki/File:The_U.S._Olympic_Training_Center_in_Colorado_Springs,_Colorado_LCCN2015633979.jpg)), cropped | [Public domain](https://www.loc.gov/pictures/item/2015633979/) | 2400 × 1112 |
| `aspens-autumn.jpg` | SW-01 | Aspens in autumn, Colorado | Photo: Mshuang2, own work, Wikimedia Commons ([source](https://commons.wikimedia.org/wiki/File:Yellow_Aspen_trees_in_Fall.jpg)) | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | 2400 × 1800 |
| `colorado-columbine.jpg` | SW-02 | Colorado columbine, Great Sand Dunes | Photo: Patrick Myers, National Park Service, Great Sand Dunes National Park and Preserve ([source](https://commons.wikimedia.org/wiki/File:Colorado_Columbine_(43424374962).jpg)) | [Public domain (US federal work)](https://www.nps.gov/aboutus/disclaimer.htm) | 2400 × 1800 |
| `bighorn-sheep-medano.jpg` | SW-04 | Rocky Mountain bighorn sheep, Medano Pass | Photo: National Park Service, Great Sand Dunes National Park and Preserve ([source](https://commons.wikimedia.org/wiki/File:Bighorn_Sheep_(53647694548).jpg)) | [Public domain (US federal work)](https://www.nps.gov/aboutus/disclaimer.htm) | 2400 × 1843 |
| `golden-eagle-arsenal.jpg` | SW-05 | Golden eagle, Rocky Mountain Arsenal National Wildlife Refuge | Photo: Vic Schendel, U.S. Fish and Wildlife Service, Mountain-Prairie Region ([source](https://commons.wikimedia.org/wiki/File:Vic_Schendel-_Golden_eagle_(48804576076).jpg)) | [Public domain (US federal work)](https://www.usa.gov/government-works) | 2400 × 1464 |
| `great-sand-dunes-alpenglow.jpg` | SW-06 | Great Sand Dunes and the Sangre de Cristo Mountains | Photo: Patrick Myers, National Park Service, Great Sand Dunes National Park and Preserve ([source](https://commons.wikimedia.org/wiki/File:Alpenglow_on_Dunes_and_Sangre_de_Cristo_Mountains_(33885689791).jpg)) | [Public domain (US federal work)](https://www.nps.gov/aboutus/disclaimer.htm) | 2400 × 1250 |

Every photo carries its credit in IPTC (Creator, Credit Line, Copyright Notice, Source) and the XMP capture label. A photo of a real person is kept exactly as taken (decision 98), carries a release on file, and has a raster exception in `tools/check_ink_exempt.json`.
