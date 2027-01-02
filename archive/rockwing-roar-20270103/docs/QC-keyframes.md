# 岩翼龍刺「龍嘯」關鍵格 QC (Phase 1, 2027-01-03)
Route: Muse own image tool as painter (人勳 authorized; Codex not signed in, no ChatGPT account). ASF generate2dsprite: key drawings by image model without a clip, HD finish, 精緻手遊畫風. No video. Reference: reference-master.webp/png (定妝定版) attached every generation.
Spec note: md 動作分段 vs 逐格動作句節奏位移 — followed 逐格動作句 per parent instruction, pending Lin correction. Not sent to 萬金油; awaiting 人勳 keyframe confirmation before remaining 11 frames.

## Accepted (all 1600x1600 PNG, magenta bg, facing right, full body, no weapon/sound-wave/white-slash/text; visually inspected one by one)
| frame | file | bbox (non-magenta) | foot_y | QC conclusion |
|---|---|---|---|---|
| F01 | accepted/rockwing-roar-F01-keyframe.png (take2 edit) | x326-1131 y41-1555 (806x1515) | 1555 | PASS 站姿蓄勢、尾下垂微捲漸尖雙色尖刺、翼收攏貼背、辮垂背 |
| F04 | accepted/rockwing-roar-F04-keyframe.png (take1) | x171-1213 y75-1564 (1043x1490) | 1564 | PASS 頭後仰嘴大張蓄力、尾向左伸展順曲線尖端上捲、雙色尖刺 |
| F07 | accepted/rockwing-roar-F07-keyframe.png (take1) | x35-1554 y62-1569 (1520x1508) | 1569 | PASS 咆哮高峰頭向右嘴大張雙臂張開、尾全伸展上揚順曲線漸尖雙色尖刺 |
| F10 | accepted/rockwing-roar-F10-keyframe.png (take3 edit) | x112-1144 y34-1563 (1033x1530) | 1563 | PASS(附瑕疵) 尾仍向左伸展但已降低、尖端下彎漸尖雙色尖刺,與F07→F09漸變方向合理 |
| F16 | accepted/rockwing-roar-F16-keyframe.png (take1) | x353-1160 y35-1565 (808x1531) | 1565 | PASS idle回站、尾下垂微捲,與F01姿勢/尾向/翼/辮接近可循環 |

Contact sheet: contact-sheet-keyframes.png (3200x688, labeled, cyan baseline at y=1560/1600).
Size/baseline: bbox heights 1490-1531px (~2.7% spread, pose-dependent: F04 head-back/F07 crouch naturally shorter), foot_y 1555-1569 (14px spread). Registration in full-16 phase will align foot baseline exactly; no rescale applied to keyframe raws.
Magenta: corners approx (238-255, 0-19, 234-255) — near #FF00FF but not pixel-pure (generator noise); keying phase must despill/tolerance-key, and final delivery should flatten background to pure #FF00FF if Lin requires exact.

## Rejected takes (kept in takes/)
- F01 take1 media-generation-f01-take1-0-1d5dbf8d...png — wing spread wide + braid flying sideways, inconsistent with 定妝 folded wing/other frames. Fixed by edit -> take2 accepted.
- F10 take1 media-generation-f10-take1-0-583de61b...png — tail tip tight spiral snail curl, tail already hanging (jump from F07 extended), mouth barely open, arms fully down. Edited.
- F10 take2 media-generation-f10-take2-edit-tail-0-e1d8acc6...png — tail extended correctly but tip ends in small tight spiral hook, last segment thin. Edited -> take3 accepted.

## Honest flaw list
1. F07 side margins tight: bbox x35 / right margin 45px on 1600 (arms+tail envelope). Nothing cropped, but not "邊距充足"; full-16 registration can scale F05-F09 envelope frames down slightly or 人勳 may ask re-roll smaller. Body height matches others, so scaling down trades size consistency.
2. F10 mouth only slightly/half open (reads weaker than "mouth closing halfway" after peak) and arms already fully lowered — recovery reads advanced; F08/F09 must bridge arms/mouth gradually, or F10 could be edited (mouth/arms) if 人勳 wants stronger roar residue.
3. F10 tail tip now points down; F11-F13 must curl it back inward/up toward F16 hanging curl — direction change is gradual-able but must be watched (the F09->F10 jump that got previous version rejected).
4. Wing size varies slightly frame to frame (F07 wing a bit larger/more open than F01/F16 folded); braid swing in F07. Within hand-drawn tolerance, note for in-betweens.
5. Background magenta not pixel-pure #FF00FF (see above); semi-transparent-looking skirt/wing membrane edges may key with fringe — check at keying.
6. F01 vs F16: F16 ~1% taller, x-position shifted right ~27px; loop seam needs registration alignment (foot baseline + centroid) in full phase.
7. Claw gauntlets in F07 read larger (perspective/spread); no weapon held — claws are part of design per 定妝.

## Next phase plan (remaining 11: F02 F03 F05 F06 F08 F09 F11 F12 F13 F14 F15), after 人勳 confirms keyframes
- Generate each from 定妝 reference + shared prompt + per-frame action sentence, additionally attaching the two neighbouring accepted keyframes as pose/tail-position anchors (e.g. F08/F09 between F07 and F10 with tail tip height interpolated; F02/F03 between F01/F04; F05/F06 between F04/F07; F11-F13 tail curling from F10 extended-down-tip to hanging; F14/F15 approaching F16).
- Tail tip trajectory plan: F01 hanging curl tip up -> F04 extended tip up-left -> F07 fully extended raised tip top-left -> F10 extended lowered tip down -> F16 hanging curl tip up; in-betweens interpolate tip position monotonically per segment, no jump.
- QC each frame visually (identity, tail 4 red lines, facing, margin, magenta, no weapon/FX), edit near-misses, keep rejected takes with reasons.
- Then register all 16 (common foot baseline/centroid, 1600x1600), flatten/key magenta, produce sharpened (UnsharpMask r=2 p=90 t=2, body only, near-magenta restored) + unsharpened sets, contact sheet + animated preview, prompts/README/sha256 per md delivery spec.
