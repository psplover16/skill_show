# 岩翼龍刺「龍嘯」F11/F12/F13 尾巴回收段 (2027-01-03)

Route: Muse own image tool (media.generate_image) as painter, 人勳 authorized; 精緻手遊畫風, HD, no video.
Anchors: accepted F10 (嘴半張雙臂半張、尾向左伸展降低、尖端下彎低位朝下),
F16 (idle 嘴閉臂放下、尾下垂微捲尖上捲), reference-master.png 定妝.
Shared prompt body: as prompts-keyframes.md (facing RIGHT, magenta #FF00FF,
full body margins >=60, same size/foot baseline, no weapon/sound-wave/white-slash/text,
tail gradually tapering two-tone dark-upper/light-tan-under one row spikes shrinking
to tip smooth curve, wing folded small, braid down back), plus per-frame sentence
and small-step rhythm below. Measurement: Pillow, non-magenta = NOT(R>180,G<90,B>180).

Per-frame sentences / rhythm:
- F11 recovering, head rising back, arms lowering, tail curling gently;
  嘴更小近閉、臂再降、尾仍伸展尖端開始向內回收 (尖朝下偏內).
- F12 exhaling, posture straightening, tail returning to hanging curl;
  嘴閉、姿勢直、尾半回收下垂、尖朝內上捲中低位.
- F13 standing recovery, mouth closed, tail hanging natural;
  站姿回復、尾下垂自然微捲尖上捲, 接近但未到 F16.

## Accepted
| frame | file (takes source) | bbox | w x h | foot_y | L/R margin |
|---|---|---|---|---|---|
| F10 anchor | accepted/rockwing-roar-F10-keyframe.png | x111-1228 y34-1562 | 1118x1529 | 1562 | 111/371 |
| F11 | accepted/rockwing-roar-F11.png (f11-take6) | x110-1286 y67-1562 | 1177x1496 | 1562 | 110/313 |
| F12 | accepted/rockwing-roar-F12.png (f12-take1) | x257-1218 y32-1565 | 962x1534 | 1565 | 257/381 |
| F13 | accepted/rockwing-roar-F13.png (f13-take3) | x339-1141 y34-1566 | 803x1533 | 1566 | 339/458 |
| F16 anchor | accepted/rockwing-roar-F16-keyframe.png | x353-1160 y35-1565 | 808x1531 | 1565 | 353/439 |

All 1600x1600 PNG, facing right, magenta bg (generator noise, not pixel-pure,
same as keyframes), full body, no weapon/sound-wave/white-slash/text,
wing folded, braid down back, tail tapering two-tone spikes shrinking smooth curve,
no spiral/tight hook in accepted frames. Visually inspected individually plus
contact strip takes/f11f13-contact-F10-F11-F12-F13-F16.png.
sha256: F11 769638762c9984e91fd1eef93fc49f11506ea3a028cfbfe27bbdded9c5e52b07;
F12 29311c3fe3df0070f95a1b660da542e4a12da8805339fd582224597293434d8b;
F13 030d6d60a8e101106f37d0da89feaf4495abc104dfd15981173c4d4bc1a19c66.

## Tail-tip trajectory conclusion
Tail left extent (bbox x_min) monotonic non-decreasing, no jump back:
F10 111 -> F11 110 -> F12 257 -> F13 339 -> F16 353.
Tip direction: F10 low pointing down -> F11 still extended left, tip low
pointing down-and-inward -> F12 wide C, tip turned inward/up ->
F13 hanging gentle curl, tip up at about knee height -> F16 hanging curl tip up.
No spiral/tight hook. Caveat: F11->F12 is the largest single step (x_min +147,
horizontal tail becomes wide C) and F12 tip sits higher than the ideal mid-low
(about thigh/knee-between height, higher than F13/F16 tip), so tip height
overshoots at F12 then settles; direction and left-extent remain monotonic.
F13 is close to F16 (x_min 339 vs 353) as intended for standing recovery,
leaving F14/F15 a small settle.

## Per-frame QC / flaws
- F11 take6 PASS with flaws: mouth fully closed rather than tiny opening;
  arms lowered to thigh height slightly out (good step from F10 hip half-spread);
  head upright rising back but in flatter profile, horns flatter, figure height
  1496 (in 1490-1530) with horn tips lower (y67); claw gauntlets large.
  Tail still extended left at same left extent as F10, tip low down-inward: no jump.
- F12 take1 PASS with flaws: mouth closed, posture straight, arms down close;
  tail half-recovered wide C; height 1534 (4px over 1530 guide), foot_y 1565 ok;
  tip higher than ideal mid-low (see trajectory caveat).
- F13 take3 PASS with flaws: mouth closed, standing recovery, arms relaxed,
  tail hanging natural gentle curl tip up; height 1533 (3px over guide),
  foot_y 1566; very close to F16 pose/tail (intended near-settle).

## Takes / rejected (kept in takes/)
F11: take1 fresh (ref+F10+F16) jumped to F16 hanging up-curl, mouth closed arms
down, tip thin crescent; take2 edit F10 jumped to hanging up-curl; take3 edit
repaint-tail snapped back to F10 exactly (mouth half open arms half-spread);
take4 edit jumped to hanging up-curl again. Model binary-snaps between F10/F16
templates when F16 attached / idle wording used. take5 fresh (ref+F10 only,
geometric tail description, F16 omitted to avoid snap - deviation from brief,
recorded here) tail extended correct but claw gauntlets shrunk to fists;
take6 edit take5 restoring claws only, tail unchanged -> accepted.
F12: take1 fresh (ref+F11+F16) -> accepted. take2 edit lower tip: x_min 308,
too close to F16, tip still high. take3 fresh: x393 overshoot past F16 hanging.
take4 fresh (ref+F11 only): left margin 48 (<60), tip pointing left-down, rejected.
F13: take1 fresh x241 tail still wide, left extent regressed vs F12.
take2 edit: tip tight spiral hook (red line) x423 overshoot, rejected.
take3 fresh (ref+F12+F16) -> accepted.

Other frames not touched.

## F12 tail-tip overshoot fix attempt (2027-01-03, max 3 takes, NOT accepted)
Goal: lower only the F12 tip from thigh/knee-between height to about mid-calf,
between F11 low tip and F13 knee-height tip; keep wide half-recovered C,
body/mouth-closed/arms-down/size/baseline/facing-right/magenta unchanged,
tapering two-tone tail, spikes shrinking, smooth curve, no spiral/tight hook.
Recipe each take: media.generate_image edit, image1 = accepted F12,
image2 = accepted F13 (tip-height ceiling anchor, tip top approx y1077),
image3 = reference-master.png; explicit orders: tip must not rise much above
F13 tip, must not droop to ground. Old F12 tip top approx (486,872), x_min 257.
Measurement: Pillow non-magenta bbox as above; tip-top = topmost non-magenta
in tail zone x<520,y>650 (for F11/F13/F16 that point is tail-base spike, not tip).
- takes/f12-fix-tip-take1.png: bbox x250-1216 y32-1564, 967x1533, foot_y 1564,
  L/R 250/383. REJECT: tail forks into two ends - an upper feathery tip at left
  (top approx y1109) plus the main tail ending in a tight spiral hook curling
  inward at the bottom near the ground. Red-line spiral + double tip.
- takes/f12-fix-tip-take2.png: bbox x361-1176 y32-1565, 816x1534, foot_y 1565,
  L/R 361/423. REJECT: snapped to F13/F16 hanging pose, wide C lost, x_min 361
  overshoots past F13 (339) and F16 (353), tip at knee height approx y1083,
  not mid-calf; would jump ahead of F13.
- takes/f12-fix-tip-take3.png: bbox x300-1217 y30-1564, 918x1535, foot_y 1564,
  L/R 300/382. REJECT (closest, still not to spec): single smooth wide-ish C,
  body/mouth/arms/baseline intact, but tip top approx (411,910) is only ~38px
  lower than old F12 (872) and still ~167px above F13 tip (1077), i.e. still
  thigh/knee-between overshoot, not mid-calf; x_min also narrowed 257->300
  toward F13. Tip-height trajectory remains non-monotonic.
Visually inspected each take individually plus contact strip
takes/f12-fix-tip-contact-F11-F12old-take3-F13-F16.png (F11/F12old/take3/F13/F16).
Conclusion: no take met spec within 3 tries; accepted/rockwing-roar-F12.png
kept unchanged (sha256 29311c3fe3df0070f95a1b660da542e4a12da8805339fd582224597293434d8b),
no superseded file created, other frames untouched. Model either keeps the
high wide-C tip, snaps to the F13/F16 hanging template, or invents a spiral.
