# 岩翼龍刺「龍嘯」F14/F15 prompts + QC (2027-01-03)
Route: media.generate_image as painter. Every call attached reference-master.png (定妝) + accepted F16 keyframe + accepted F01 keyframe as anchors (edit calls: current take first, then F16, then reference-master). Read prompts-keyframes.md / QC-keyframes.md first; shared prompt body reused with amendments: wing folded small flat against back, braid hanging down back, mouth fully closed, arms relaxed lowered, figure height ~95% of square canvas (horns 2-3% below top, feet ~2% above bottom, matching F16/F01 scale rather than the older 10%/8% framing), left/right margin >=60px on 1600, tail hanging down behind legs curving left near ground, gradual taper to pointed tip, two-tone dark-brown top with one row of spikes shrinking to tip, light tan underside, one smooth curve, no spiral/hook, facing right, solid flat pure magenta #FF00FF, no weapon/sound-wave/white-slash/text.

## Per-frame action + rhythm (as sent)
- F14: "relaxed standing, slight breathing, tail gentle sway." Near-idle, more relaxed/closer to idle than a standing-recovery pose (F13, generated on another route, not seen here), not yet identical to F16: shoulders dropped, chest very slightly expanded with soft breath, head level, mouth closed; tail hanging with gentle sway, curve slightly more open than F16, up-curling tip a little lower and slightly more outward than F16, mid-sway returning toward F16.
- F15: "near idle stance, tail hanging with soft curl." Immediately before F16 then loop to F01, very close to F16, one tiny step, no jump: chest settled, tail hanging soft curl almost exactly F16 position, tip only a hair lower/less curled than F16.

## Takes / edits
- F14 take1 (f14-take1): PASS, accepted as-is, no edits. takes/media-generation-f14-take1-0-6e44c88a-3f1a-461d-b0f4-0fc9c4ba81c4.png
- F15 take1 (f15-take1): near miss — body/idle/mouth/wing/braid all correct, but tail tip curled inward into a low downward hook, tip approx (429,1224), lower than F14, so F14->F15->F16 non-monotonic and farther from F16. Edit 1: repaint last third of tail to F16 shape, tip up, a hair lower than F16.
- F15 take2 (edit 1): tip raised but over-curled into small thin hook bending back down-left, tip approx y980, higher than F16. Edit 2: remove hook, clean pointed tip up-right, a hair lower than F16, healthy taper.
- F15 take3 (edit 2): PASS with flaw (below), accepted. takes/media-generation-f15-take3-0-6dce884d-f934-4b84-8221-2275c0b7766c.png
- F15 take4 (edit 3, attempted to lower tip to F16 height): REJECTED, worse — tail hangs straight down-left to near ground ending in small low hook, two-tone/spike arrangement degraded. Kept in takes/. Edit budget (3) exhausted; take3 retained as best.

## Measurement (Pillow, non-magenta = NOT (R>180,G<90,B>180); visually inspected each take)
| frame | accepted file | size | bbox | height | foot_y | margins L/R/T/B |
|---|---|---|---|---|---|---|
| F14 | accepted/rockwing-roar-F14.png (take1) | 1600x1600 | x330-1137 y38-1555 (808x1518) | 1518 | 1555 | 330/462/38/44 |
| F15 | accepted/rockwing-roar-F15.png (take3) | 1600x1600 | x349-1142 y39-1562 (794x1524) | 1524 | 1562 | 349/457/39/37 |
| F16 anchor | accepted/rockwing-roar-F16-keyframe.png | 1600x1600 | x353-1160 y35-1565 | 1531 | 1565 | 353/439/35/34 |
| F01 anchor | accepted/rockwing-roar-F01-keyframe.png | 1600x1600 | x326-1131 y41-1555 | 1515 | 1555 | 326/468/41/44 |
Rejected F15 takes measured: take1 x348-1131 y43-1561 h1519 foot1561; take2 x349-1143 y40-1563 h1524 foot1563; take4 x374-1143 y37-1563 h1527 foot1563. All in height/margin/baseline spec; rejections were tail-tip shape/rhythm only.
Magenta corners near #FF00FF but not pixel-pure (e.g. F14 (254,13,249)/(237,2,229), F15 (254,13,238)/(237,0,232)), same generator noise as accepted keyframes; keying phase tolerance/despill as noted in QC-keyframes.md.

## QC conclusion
- F14 PASS: facing right, mouth closed, arms relaxed down, wing folded against back, braid down back, full body, no weapon/FX/text. Tail hanging gentle sway, gradual taper, dark top + one row spikes shrinking to tip, tan underside, smooth curve, tip up-curl approx (474,1125) — lower/more open than F16 tip (515,1078), close to F01 tip (472,1124). Breathing read is subtle (chest/shoulders relaxed-settled rather than a visibly expanded chest); pose clearly near-idle relaxed.
- F15 PASS (with flaw): facing right, mouth closed, arms relaxed down, wing folded, braid down back, full body, no weapon/FX/text. Tail hanging soft curl, gradual taper to clean pointed tip pointing up-right, dark top + spikes shrinking to tip, tan underside, smooth curve, no hook/spiral. FLAW: tip approx (529,996), about 82px HIGHER than F16 tip (515,1078), so tip path F14 y1125 -> F15 y996 -> F16 y1078 -> F01 y1124 reads as gentle sway overshoot then settle, not a strict monotonic approach to F16; body pose itself is near-identical idle so no pose jump, and F15->F16 tip step (82px) is comparable to existing F16->F01 step (46px). If strict monotonic tip approach is required, F15 needs a fresh re-roll (3-edit budget used; take4 attempt degraded).
- F13 not seen (other route): F14-vs-F13 relaxation ordering could not be verified here; F14 is near-idle relaxed as specified.
- No other frames touched.
sha256: F14 e5abf25d519dc5c1e188394c029c92467185fffb01e94185a319dcc4f79c581b; F15 e6fcf8e019f0a8f313c6b1177421d0b1f19df17780b20adfa734a4e54c40a21e
