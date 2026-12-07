# Motion: LTX-2.5 rules for the website's clips: Frame and size math

Part 2 of 4 of [`motion.md`](../motion.md).

## Frame and size math

The public `Lightricks/LTX-2.5` Space has no first-and-last-frame mode, stops at 121 frames and wants sides divisible by 64, so the shipped loops are 1280 × 640 and dissolve their last 24 frames into their first (decision 61). The table holds for a lane with the full model.

LTX-2.5 needs a frame count where `frames % 8 == 1`, and a width and height that divide by 32 (LTX-2.5 model card, "Constraints", read 2026-11-02). The numbers below are computed here from those two rules.

| Need | Setting | Why |
|---|---|---|
| 720p frame | Render 1280 × 736, crop 8 px from the top and the bottom to 1280 × 720 | 720 does not divide by 32; 736 is the next size that does |
| A loop of 10 s or less | 233 frames, 9.7 s at 24 fps | 241 frames, the next valid count, runs 10.04 s |
| A loop that repeats cleanly | Drop the last frame when encoding: 232 frames | In a first-and-last-frame loop the last frame repeats the first |
| A clip that plays once and stops | 113 frames or fewer, 4.7 s at 24 fps | It stops within 5 s, so it needs no pause control (WCAG 2.2.2) |
| Under about 1 MB (a goal) | About 800 kbit/s on average for a 9.7 s clip | 1 MB is 8,000 kbit; 8,000 ÷ 9.7 s is about 825 kbit/s |

## A sample prompt

For the home hero's loop, from its approved still:

> The Flatirons stay still as warm evening light slowly rises and falls across the red rock. Small lanterns along the bridges flicker, then glow steady. Thin mist drifts slowly through the pines below the city. The people crossing the near bridge walk on with small, natural movements. The long banners on the towers sway gently in a light breeze. The camera holds still at eye level, with no cuts.

## Encoding

Encoding runs on the clip Space `paul-co-startups/brand-clips` (`art/render/clip-space/`, HF's free CPU tier), never on this Mac: the deny rules block ffmpeg here (`~/.claude/rules/compute.md`, decision 61). `art/render/ltx_clips.py export` sends it each setting. These are starting values. Raise the CRF number until the clip meets the 1 MB goal, then check it by eye.

```sh
# WebM (VP9), no audio, cropped to 1280 x 720
ffmpeg -i ltx-output.mp4 -vf "crop=1280:720:0:8" -frames:v 232 -an \
  -c:v libvpx-vp9 -b:v 0 -crf 40 -row-mt 1 -map_metadata 0 \
  -metadata comment="AI-made (LTX-2.5)" hall.webm
# MP4 (H.264), no audio, for browsers without WebM
ffmpeg -i ltx-output.mp4 -vf "crop=1280:720:0:8" -frames:v 232 -an \
  -c:v libx264 -profile:v high -pix_fmt yuv420p -crf 28 \
  -movflags +faststart -map_metadata 0 \
  -metadata comment="AI-made (LTX-2.5)" hall.mp4
```

**Color.** The export's files are only the start: `tools/grade_clips.py` grades every frame with the navy point, then converts and tags the file BT.709, limited range, raises every pixel within 0.02 of the floor, and settles it until every frame passes decoded as BT.709 and as BT.601, so a player that ignores the tag shows what was tested (decision 93).

**Provenance beats the size goal.** Check the first LTX-2.5 output for embedded provenance: a content-credentials manifest, metadata tags or a watermark. If it carries any, the shipped files must carry it too. If an encode drops it, ship a format that keeps it, and meet the size goal second (LTX-2.x license §6; Attachment A, item 19). The `-metadata comment` tag above is the AI-made label (decision 46); read it back with `ffprobe` after each encode.
