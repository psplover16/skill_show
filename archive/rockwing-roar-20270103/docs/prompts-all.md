# 岩翼龍刺「龍嘯」prompts 全文彙整


---
## prompts-keyframes.md

# 岩翼龍刺「龍嘯」關鍵格 prompts (Phase 1: F01/F04/F07/F10/F16)
Route: Muse own image tool (media.generate_image) as painter, authorized by 人勳; Codex not signed in, no ChatGPT account. HD finish, 精緻手遊畫風. ASF generate2dsprite key drawings by image model without a clip; no video.
Reference attached in every call: reference-master.png (定妝定版, converted from webp; original webp kept).
Note on spec discrepancy: md 動作分段格號 vs 逐格動作句節奏略有位移 (e.g. segment F07-F10 = roar full, but per-frame F10 = weakening; segment F11-F13 weakening). Per parent instruction: follow 逐格動作句 until Lin corrects. Recorded here.

## Shared prompt body (md 共用主體 + ASF prompt-rules framing/style, verbatim as sent except {ACTION})
Create exactly ONE square image. Premium HD 2D game art, polished refined mobile-game art style (精緻手遊畫風): clean high-resolution hand-painted sprite illustration, crisp sharp edges, clean dark outline, rich but controlled colours, cel shading with soft highlights, fine readable detail, no blur, no photo-realism, no 3D render look. The attached image is the identity reference: this exact rock-winged dragon assassin girl, copy her exact outfit, dark brown rock armour, curved dragon horns, long dark braided ponytail, dragon wing on her back, rock claw gauntlets on both hands, scaly dragon legs with clawed feet, and long tail exactly. Single character, side view clearly FACING RIGHT: her face, gaze and chest turn toward the RIGHT edge, forward is RIGHT, her back and tail toward the LEFT. Full body in frame with generous empty margin on every side, nothing touching or crossing the edges, top of horns about 10 percent below top edge, feet about 8 percent above bottom edge, same character size and foot baseline as a standing idle sprite. Clean silhouette, no weapon in hands (only her rock claw gauntlets), no sound wave effects, no white slash effects, no text, no letters, no numbers, no logo, no watermark, no UI, no border, no frame, no grid. Tail red lines, very important: one long tail from her lower back, gradually tapering smoothly all the way to a pointed tip (never blunt-cut, never one segment suddenly thin), two-tone: dark brown upper/back side with ONE row of small spikes along the top edge shrinking gradually toward the tip, light tan underside, the whole tail one smooth continuous curve, fully inside frame, not cut off. Whole figure solid fully opaque pixels, no transparency, no glow, no aura. Background: solid flat pure magenta #FF00FF everywhere outside the character, no shadow, no ground, no gradient. Action: {ACTION}. Consistent character size and foot baseline across all frames.

## Per-frame action sentences (md 逐格動作句 verbatim)
- F01: standing ready, slight inhale, arms relaxed, tail hanging with gentle curl
- F04: head thrown back, mouth wide open charging the roar, tail extended smooth
- F07: full roar peak, head thrust right, arms spread wide, tail fully extended smooth curve
- F10: roar weakening, mouth closing halfway, tail gradually curling back (small change from F09)
- F16: idle stance matching F01 for loop, tail hanging gentle curl

## Amendments actually sent (F04/F07/F10/F16)
Shared body plus: "dragon wing folded small against her back exactly as in the reference (not spread large)"; F04 braid hanging down back, chest expanded/chin lifted/mouth wide open; F07 body leaning right, feet same baseline, mouth wide open roaring right, both claw arms spread wide; F10 tail still mostly extended LEFT, tip beginning to curl downward/inward, head slightly lower, mouth half open, arms beginning to lower; F16 mouth closed calm idle, arms relaxed. (F01 take1 sent without the folded-wing amendment; fixed by edit below.)

## Edit prompts (verbatim substance)
- F01 take2 edit: reproduce FIRST image (F01 take1) exactly; ONLY CHANGE fold dragon wing small/flat against back as in SECOND image (reference-master) instead of spread wide, braid hang down back instead of flying sideways, fill vacated area solid #FF00FF.
- F10 take2 edit: reproduce F10 take1 exactly; ONLY CHANGE repaint tail: remove tight spiral snail curl, tail mostly extended LEFT at hip height gradually curling back, tip slightly down/inward, no spiral, gradual taper to point, two-tone, one row spikes shrinking to tip, tan underside.
- F10 take3 edit: reproduce F10 take2 exactly; ONLY CHANGE remove small tight spiral hook at tail tip, simple pointed tip curving slightly downward, no spiral/hook/suddenly thin segment, two-tone/spikes/tan underside to tip.

---
## fix-F07.md

# 岩翼龍刺「龍嘯」F07 邊距修正 (2027-01-03)
人勳裁示修邊距。目標:左右邊距各 ≥80px (bbox x_min≥80 且 x_max≤1520),身體高度維持約1500px (其他關鍵格 1490-1531),不得靠整體縮小角色換邊距。Route: media.generate_image edit (Muse own image tool as painter),每次附 reference-master.png 定妝身份參考。最多3次嘗試,用滿3次。
量測方法: Python/Pillow,非洋紅 bbox;洋紅判定 R>180 且 G<90 且 B>180 (近似,生成底非像素純 #FF00FF);foot_y = bbox y_max。

## 原採納格 (修正前)
- accepted/rockwing-roar-F07-keyframe.png (舊): 1600x1600, bbox x35-1554 y62-1569 (1520x1508), foot_y=1569, 左邊距35 / 右邊距45 — 未達標。
- 已移至 takes/rockwing-roar-F07-keyframe-superseded-margin.png 保留 (sha256 a59a40628535bc3418b86a46eee6e0fa6f7bc5fc7537b3e087a066cf04de42e7)。

## Take1 — 採納 ✅
- 檔案: takes/media-generation-f07-fix-margin-take1-0-09eb60d7-ccb4-400d-91c3-c2d6b6503e2e.png
- 修法: edit 舊採納格 (第一張) + reference-master.png (第二張);唯一改變雙臂略收 (肘微彎、爪向內收約一隻爪寬) + 尾曲線略緊湊、尾尖上捲位置向內收;明令不縮小角色、高度約1500px、腳底基線/朝右/洋紅底/無武器無音波無白刀光無文字不變,包絡在中間90%寬、左右至少6%洋紅邊距。
- 量測: 1600x1600, bbox x145-1493 y60-1569 (1349x1510), foot_y=1569, 左邊距145 / 右邊距106 — 達標 (≥80),高度1510在1490-1531內,foot_y與舊格相同1569,證明非縮小換邊距 (高度反而+2px)。
- 視覺QC (親自看圖): 定妝身份/服裝/角/辮/翼/爪甲/鱗腿一致;頭向右嘴大張咆哮、身體前傾,高峰讀感在;朝右;無武器、無音波、無白刀光、無文字;不裁切;洋紅底四角約 (247-255,1-13,234-246) 近 #FF00FF 非像素純 (同其他格,去背時需容差/去溢色)。
- 尾四紅線: 順曲線漸尖至尖端 ✓、雙色深上淺下 ✓、深色面一排尖刺向尾尖漸小 ✓、無突然變細/鈍切 ✓。
- 瑕疵 (誠實): 尾巴內捲幅度比「略緊湊」大 — 尾尖由舊格上揚高位 (約畫面29%高) 降至約中段高、向內下捲成 C 形,「尾全伸展上揚」讀感減弱,與 F04 尾尖上捲 → F10 尾尖下彎 的軌跡相比,F07 尾尖提前降低;左/後臂爪手下垂、手指微蜷,張開幅度弱於右臂與舊格。咆哮高峰主體 (頭/嘴/前傾/右臂) 不受影響。若人勳認為尾尖高度不可退,需在3次上限外再抽/再修。
- 處置: 複製為 accepted/rockwing-roar-F07-keyframe.png (sha256 639794219908535aa62f2333c67d7365d98c07a24c73eed23bbce7ea05493349)。

## Take2 — 未採納 ❌
- 檔案: takes/media-generation-f07-fix-margin-take2-0-85cb297f-40bd-49fa-a983-b5d4dbaebd01.png
- 修法: edit Take1 + reference-master.png,只改尾 (全伸展上揚、尾尖回上左約28-33%高、左緣≥6%) 與左臂 (重新張開至肩高),其餘不變、不縮小。
- 量測: 1600x1600, bbox x207-1470 y43-1569 (1264x1527), foot_y=1569, 左邊距207 / 右邊距129 — 邊距/高度數字達標,但 y_min=43 來自過高尾弓而非角。
- 未採納原因 (視覺QC): 尾巴過度修正成高聳蠍尾弓,尾尖緊螺旋小捲 (違反無螺旋/順曲線漸尖紅線),尾上段異常粗長;左臂雖回復張開,但尾形不合格。

## Take3 — 未採納 ❌
- 檔案: takes/media-generation-f07-fix-margin-take3-0-3d0188c7-14cb-4f77-bdd2-14042f0c7a18.png
- 修法: 回舊採納格 edit + reference-master.png,最小幅度修正:雙臂同高張開肘微彎爪內收約一爪寬,尾形/尾尖高度完全不變只略緊湊右移,明令不內捲成C、不降尾尖、不高弓、無螺旋。
- 量測: 1600x1600, bbox x35-1554 y61-1569 (1520x1509), foot_y=1569, 左邊距35 / 右邊距45 — 與舊格幾乎相同,邊距未改善。
- 未採納原因: 模型幾乎原樣複製,邊距未達標 (視覺上尾/臂姿勢最佳,但不符本次修正目標)。

## 結論
3次嘗試中僅 Take1 同時達邊距 (145/106 ≥80)、高度1510、foot_y1569 不變,故採納 Take1 覆蓋 accepted/rockwing-roar-F07-keyframe.png,舊格保留於 takes/rockwing-roar-F07-keyframe-superseded-margin.png。未動其他關鍵格,未傳送給任何人。待人勳確認 Take1 尾尖降低/左爪下垂瑕疵是否接受;不接受則需追加嘗試 (建議:以 Take1 為底只修尾尖上揚至約35-40%高且禁螺旋,或重抽共用prompt+F07逐格句+邊距強調)。

## 追加嘗試:尾尖高度修正 (2027-01-03)
目標:修 Take1 尾內捲大C、尾尖降至中段朝下;尾整條向左伸展上揚順曲線,尾尖左上約上三分之一高、朝上或左上輕捲,絕不螺旋/緊鉤,漸尖雙色深上淺下、深色面尖刺漸小;守左右邊距各≥80 (尾尖x≥90、右爪x≤1520),身體大小/高度/腳底/朝右/嘴大張/雙臂張開/洋紅#FF00FF/無武器音波白刀光文字不變,不縮小角色。最多3次。量測同上 (Pillow,洋紅 R>180,G<90,B>180)。

### Tailraise Take1 — 未採納 (尾尖過高)
- 檔案: takes/media-generation-f07-fix-tailraise-take1-0-86f8bb2d-119f-4901-a58f-0725819b1b6e.png
- 修法: edit 現採納格 (第一張) + reference-master.png (第二張),唯一改變尾巴向左伸展上揚、尖端上三分之一高朝上/左上,其餘全守。
- 量測: 1600x1600, bbox x134-1492 y57-1569 (1359x1513), foot_y=1569, 左邊距134 / 右邊距107 — 達標。
- 視覺QC: 主體與現格一致 (朝右嘴大張、前傾、雙臂、定妝),尾全伸展上揚順曲線漸尖、雙色、尖刺漸小、無螺旋;但尾尖衝至約11%高 (近角高)、尖端朝左下輕勾,高於「上三分之一」規格。

### Tailraise Take2 — 採納 ✅
- 檔案: takes/media-generation-f07-fix-tailraise-take2-0-23bcd040-e7ea-4cee-929f-b2b2a147dc45.png
- 修法: edit Tailraise Take1 + reference-master.png,只調整尾上段:尖端降至上三分之一 (30-35%)、朝上/左上、不勾過頭,其餘全守。
- 量測: 1600x1600, bbox x162-1492 y57-1570 (1331x1514), foot_y=1570, 左邊距162 / 右邊距107 — 邊距≥80、h1514在1480-1540內、foot_y與原格1569僅差1px,非縮小換邊距。洋紅四角約 (250-255,2-6,243-247) 近#FF00FF非像素純 (同其他格)。
- 視覺QC (親自看圖): 定妝身份/服裝/角/辮/折翼/爪甲/鱗腿一致;朝右、頭前探嘴大張咆哮、身體前傾、右臂張開 (左/後臂爪下垂為原格既有瑕疵,未變);無武器、無音波、無白刀光、無文字;不裁切。尾整條向左伸展並上揚成寬弧、順曲線漸尖至尖端、雙色深上淺下 (淺色腹面延至下段)、深色面一排尖刺向尾尖漸小、無螺旋/無緊鉤/無突然變細。尾尖高位 (視覺約15%高),明顯高於 F04 尾尖 (約52%) 與 F10 尾尖 (約87%低位下彎),F04→F07→F10 軌跡恢復:伸展尖上捲→伸展上揚尖最高→伸展降低尖下彎。
- 瑕疵 (誠實): 模型未把尾尖降到指定的30-35%,尾尖仍約15%高 (高於上三分之一、近頭高但低於角尖),尖端朝左並略下勾而非朝上/左上;尾弧偏高聳。與原格尾尖中段朝下大C相比,「全伸展上揚」讀感與軌跡明顯改善,故在3次內採納為最佳;若人勳認為尾尖必須落在30-35%,需再追加嘗試。
- 處置: 現格 (原Take1) 移至 takes/rockwing-roar-F07-keyframe-superseded-tailcurl.png (sha256 639794219908535aa62f2333c67d7365d98c07a24c73eed23bbce7ea05493349),本take複製為 accepted/rockwing-roar-F07-keyframe.png (sha256 44ad4f695e5c1fe70dacaebad27b028ef3960d0581399e62c46414e72d5947f1),覆蓋後複量 bbox x162-1492 y57-1570 h1514 foot_y1570 一致。

### Tailraise Take3 — 未採納 ❌ (重抽姿勢退化)
- 檔案: takes/media-generation-f07-fix-tailraise-take3-0-6a96f0ad-3605-401a-bc3e-f57ab305646a.png
- 修法: 重抽共用prompt+F07逐格句+邊距與尾尖高位強調,參考圖附 reference-master.png + F04 + F10 當尾位錨點,說明F07尾尖應高於兩者且落在上三分之一。
- 量測: 1600x1600, bbox x188-1341 y40-1565 (1154x1526), foot_y=1565, 左邊距188 / 右邊距258 — 數字達標,尾尖 (188,約414) 約26%高最接近規格、無螺旋。
- 未採納原因 (視覺QC): 姿勢退回直立待機感 — 雙臂下垂未張開、身體未前傾、頭未前探、嘴張幅小、雙腿併攏,咆哮高峰讀感喪失,不符F07,整體不如現格與Take2。

### 追加結論
3次中採納 Tailraise Take2 覆蓋 accepted/rockwing-roar-F07-keyframe.png (邊距162/107、h1514、foot_y1570、尾伸展上揚尖高位無螺旋),原格保留於 takes/rockwing-roar-F07-keyframe-superseded-tailcurl.png。已知瑕疵:尾尖約15%高於上三分之一規格、尖端朝左略下勾、左爪下垂 (既有)。未動其他關鍵格,未傳送給任何人。

---
## fix-F10.md

# 岩翼龍刺「龍嘯」F10 殘勢修復 (2027-01-03)

目標（逐格句 F10: roar weakening, mouth closing halfway；人勳裁示加強殘勢）:
嘴半張仍在咆哮減弱（明顯張開但小於 F07 高峰）、雙臂半張未完全放下
（肘微彎、爪抬到約腰胯高度向外）、頭仍略向前傾；尾巴位置與曲線維持
原採納格錨點不跳位；身體大小/高度/腳底基線/朝右/洋紅 #FF00FF/
無武器/無音波/無白刀光/無文字不變。

## 修法（media.generate_image edit，共 3 次嘗試）
每張 edit 均附 reference-master.png 為第二張定妝參考，prompt 明令
尾巴完全不動（同位置同曲線：向左伸展已降低、尖端下彎、漸尖、
深上淺下雙色、深色面一排尖刺漸小）、只改頭/嘴/雙臂殘勢。
- take1: edit 原採納格，只改頭略前傾＋嘴半張＋雙臂半張。
  結果嘴半張達標、前（右）臂抬到腰高外張，但後（左）臂仍完全放下貼腿 → 未採納。
- take2: edit take1，只抬後臂。結果雙臂都抬起，但雙臂偏水平、
  爪略高於腰（接近胸腰間）、後肘彎曲偏大，殘勢偏強/僵 → 未採納（保留為備選）。
- take3: edit take2，只把雙臂略降：肘微彎、前臂斜向下外張約 30–40°、
  雙爪落到腰胯高度裙側向外。達標 → 採納。

## 量測（Pillow，非洋紅判定 R>180,G<90,B>180；皆 1600x1600）
| 圖 | bbox | w×h | foot_y |
|---|---|---|---|
| F07（高峰，僅比對未動） | x35-1554 y62-1569 | 1520×1508 | 1569 |
| F10 原採納格（已移 superseded） | x112-1144 y34-1563 | 1033×1530 | 1563 |
| take1 | x112-1256 y36-1563 | 1145×1528 | 1563 |
| take2 | x111-1254 y35-1562 | 1144×1528 | 1562 |
| take3（採納） | x111-1228 y34-1562 | 1118×1529 | 1562 |

尾錨點：x_min 112（原）→111（take3），foot_y 1563→1562，高度 1530→1529，
皆 1px 級差，尾巴視覺曲線/尖端下彎位置與原格一致，未跳位。
bbox 變寬（1033→1118）來自雙臂外張，屬預期。
洋紅四角非像素純 #FF00FF（take3 約 (255,16,249)/(255,21,253)/(238,2,236)/(242,11,241)），
與其他關鍵格同級生成噪聲，keying 階段需 tolerance/despill（同 QC-keyframes.md 註記）。

## QC（親自看圖＋F07 並排，takes/f10-fix-side-by-side-F07-old-take2-take3.png）
- 嘴：take3 明顯半張、下顎下垂、開口一眼可讀，明顯小於 F07 大張高峰，
  符合 mouth closing halfway；非原格幾乎閉合。開口偏小圓 O 形，屬可接受瑕疵。
- 雙臂：雙臂半張未完全放下，肘微彎、雙爪在腰胯高度向外張開離身，
  過渡方向 F07（肩高全張）→ take3（腰胯半張）合理，F08/F09 可漸變橋接。
- 頭：仍略向前（右）傾，朝右不變。
- 尾四紅線：漸尖到尖端（無鈍切/無突然變細）、雙色深上淺下、
  深色面一排尖刺向尖端漸小、整尾一條順曲線全在框內；位置/曲線與原格一致。
- 外觀一致：定妝服裝/龍角/辮/收攏翼/爪套/鱗腿與原格及 reference 一致；
  無武器、無音波、無白刀光、無文字；全身在框內邊距充足。

## 採納處置
- 舊格移至 takes/rockwing-roar-F10-keyframe-superseded-residue.png
  (sha256 fae18a6d7f4690de9597efc163fa92653ea7fcaf4da294fa4ac92ce66d41588d)
- take3 覆蓋 accepted/rockwing-roar-F10-keyframe.png
  (sha256 e1bbfbbee86dbf21e2c3bf68ad646db7678905ff10dbc7f2d07a48f087beee05，
  與 takes/media-generation-f10-fix-residue-take3-0-cca64457-541f-49b7-9add-ece6d6a28a31.png 相同)
- take1/take2 未採納原因如上，保留在 takes/。未動其他格（含 F07）。未傳給任何人。

---
## prompts-inbetweens-F02F03.md

# 岩翼龍刺「龍嘯」F02/F03 中間格 prompts + QC (2027-01-03)

Route: media.generate_image (Muse own image tool as painter, 人勳 authorized; Codex not signed in). 精緻手遊畫風, HD finish.
Anchors attached on generation takes: reference-master.png (定妝) + accepted/rockwing-roar-F01-keyframe.png + accepted/rockwing-roar-F04-keyframe.png, with text stating target frame lies between the anchors and tail-tip position is interpolated monotonically. Edit takes attached the previous take + F01 or reference-master as noted.
Rhythm: F02 = first step F01→F04 (chest expanding, head tilting back slightly, mouth closed/barely parted, tail still hanging low beginning to sway/extend left, tip up-curling at LOW position). F03 = second step (deep inhale, head back, mouth opening, both claws drawn in near chest, tail extending left over halfway, tip up-curling at MIDDLE position, between F02 and F04).
Tail-tip trajectory (visual approx): F01 tip ~(460,1135) low → F02 tip ~(366,1102) slightly higher/more left → F03 tip ~(455,965) middle → F04 tip ~(390,840) high. Monotonic rise, no jump, no spiral in accepted frames.
Each frame max 3 generation attempts; both used 3. F02 additionally received documented Pillow cleanup/registration (see below), no 4th generation.

## Measurements (Pillow; non-magenta = NOT (R>180,G<90,B>180); foot_y = bbox y_max; all 1600x1600)
| file | bbox | w×h | foot_y | margins L/R |
|---|---|---|---|---|
| F01 anchor | x326-1131 y41-1555 | 806×1515 | 1555 | 326/468 |
| takes/f02-take1.png | x174-1190 y77-1563 | 1017×1487 | 1563 | 174/409 |
| takes/f02-take2.png | x204-1188 y77-1562 | 985×1486 | 1562 | 204/411 |
| takes/f02-take3.png | x195-1188 y76-1560 | 994×1485 | 1560 | 195/411 |
| takes/f02-take3-clean.png = accepted/rockwing-roar-F02.png | x187-1193 y59-1562 | 1007×1504 | 1562 | 187/406 |
| takes/f03-take1.png | x174-1205 y77-1564 | 1032×1488 | 1564 | 174/394 |
| takes/f03-take2.png | x278-1205 y77-1565 | 928×1489 | 1565 | 278/394 |
| takes/f03-take3.png = accepted/rockwing-roar-F03.png | x278-1205 y76-1565 | 928×1490 | 1565 | 278/394 |
| F04 anchor | x171-1213 y75-1564 | 1043×1490 | 1564 | 171/386 |

Magenta corners near #FF00FF, not pixel-pure (generator noise, same as keyframes; keying needs tolerance/despill): F02 accepted corners (255,5,242)/(255,5,242)/(251,5,245)/(252,4,240); F03 accepted (255,21,255)/(255,17,248)/(238,0,231)/(249,4,237).
sha256: accepted F02 509243aac25d4671f44c48beec7a7c051d929f3017e13fa7988f358262481df5; accepted F03 5ab9c5e0802236aa98ca8ca92429f782801597f3c3478759da1ff386fba4dccc.

## QC / adoption
### F02 — accepted: takes/f02-take3-clean.png → accepted/rockwing-roar-F02.png
- take1 REJECTED: pose good (chest expanding, head slightly back, mouth closed, arms relaxed, wing folded, braid down back) but tail already fully extended with tip up at F04 high position (~y840) — jumped ahead, breaks monotonic tip trajectory; height 1487.
- take2 (edit take1, lower tail) REJECTED: tail overshot too low (tip bottom-left ~y1290) and split into feathery tip + separate small spiral hook underneath; height 1486.
- take3 (edit take2, single low tip) NEAR MISS: pose/tail position correct (hanging low, extending left, tip low) but tip ends in a clear inward spiral curl (red line: no spiral); height 1485 (5px under 1490 floor).
- Cleanup (Pillow, documented, no extra generation): erased only the inner spiral hook of take3 with a polygon mask [(300,1085),(400,1085),(400,1205),(295,1205),(300,1132),(372,1106)] filled with cloned magenta background from the same image top area, leaving one clean pointed tip at (372,1106) pointing right, open C-curve; then registration scale ×1.0135 (1505/1485) about foot baseline to height 1504, foot_y 1562. Result visually inspected full-frame + tail zoom + F01/F02/F03/F04 sequence strip: PASS.
- Accepted QC: facing right, chest expanding/lifted, head tilting back slightly, mouth closed, arms relaxed down, wing folded flat on back, braid down back, tail hanging low swaying/extending left, gradual taper to point, two-tone dark upper/light tan underside, one row of spikes shrinking to tip following curve, no spiral, no weapon/sound-wave/white-slash/text, margins ≥187px.
- Flaws (honest): tip underside edge is a straighter cut line from cleanup (reads as taper at sprite scale, visible on zoom); ×1.0135 Lanczos scale softens very slightly; head-back angle is at the strong end of "slightly" though clearly less than F03/F04; magenta not pixel-pure.

### F03 — accepted: takes/f03-take3.png → accepted/rockwing-roar-F03.png
- take1 REJECTED: claws drawn in near chest, head back, mouth opening — but tail tip again at F04 high position (~y840), faint white sparkle/breath specks near mouth; height 1488.
- take2 (edit take1, lower tip/remove specks) REJECTED: tail tip correctly lowered to middle (~y960) and specks gone, but mouth got closed in edit and tip turned feathery/flame-like with oversized spikes; height 1489.
- take3 (edit take2, open mouth + clean tip) ACCEPTED: mouth clearly opening (moderate, less than F04 wide), head back, chest expanded, both claws drawn in at chest height, tail extending left with clean pointed tip at middle height (~y965) curling gently up, gradual taper, two-tone, small spikes shrinking to tip, no spiral/hook, wing folded, braid down back, facing right, no weapon/sound-wave/white-slash/text/sparkles, height 1490 (floor of range), foot_y 1565, margins 278/394. Visually inspected full-frame + sequence strip.
- Flaws (honest): mouth opening is small-moderate (readable, but closer to "opening" start than deep gasp); front (right) claw is drawn in but held a little away from chest; tail leftward reach x278 is less extended than F04 x171 (tip height interpolation is correct, horizontal extension lags); light-tan side is prominent on the tip segment; height exactly at 1490 floor; magenta not pixel-pure.

Sequence check F01→F02→F03→F04 (side-by-side strip, visually inspected): head level→slight back→back→thrown back; mouth closed→closed→opening→wide open; arms down→down→drawn to chest→down (F04 anchor pose); tail tip low→low slightly raised/left→middle→high. Monotonic, no jump/spiral.

## Prompts verbatim
### F02 take1 (images: reference-master, F01, F04)
Create exactly ONE square image, 1600x1600. Premium HD 2D game art, polished refined mobile-game art style (精緻手遊畫風): clean high-resolution hand-painted sprite illustration, crisp sharp edges, clean dark outline, rich but controlled colours, cel shading with soft highlights, fine readable detail, no blur, no photo-realism, no 3D render look. The FIRST attached image is the identity reference (定妝): this exact rock-winged dragon assassin girl, copy her exact outfit, dark brown rock armour, curved dragon horns, long dark braided ponytail, dragon wing on her back, rock claw gauntlets on both hands, scaly dragon legs with clawed feet, and long tail exactly. The SECOND attached image is anchor frame F01 (standing ready, tail hanging low with gentle curl, tip curling up at LOW position). The THIRD attached image is anchor frame F04 (head thrown back, mouth wide open, tail extended to the LEFT with tip curling up at HIGH position). Generate the in-between frame F02, which lies between F01 and F04 but is only the FIRST small step from F01 toward F04, much closer to F01 than to F04; interpolate pose and especially tail-tip position monotonically between the two anchors, no jumping ahead. Single character, side view clearly FACING RIGHT: her face, gaze and chest turn toward the RIGHT edge, forward is RIGHT, her back and tail toward the LEFT. Full body in frame with generous empty margin on every side, at least 60px empty magenta on left and right, nothing touching or crossing the edges. Character size exactly matching the anchors: total figure height about 1490-1530px of the 1600px canvas, horn tips near y=50, feet bottom near y=1560, same foot baseline as F01/F04. Clean silhouette, no weapon in hands (only her rock claw gauntlets), no sound wave effects, no white slash effects, no text, no letters, no numbers, no logo, no watermark, no UI, no border, no frame, no grid. Dragon wing folded small and flat against her back exactly as in the reference and anchors (not spread large); long braided ponytail hanging down her back. Tail red lines, very important: one long tail from her lower back, gradually tapering smoothly all the way to a pointed tip (never blunt-cut, never one segment suddenly thin), two-tone: dark brown upper/back side with ONE row of small spikes along the top edge shrinking gradually toward the tip and following the curve, light tan underside, the whole tail one smooth continuous curve, fully inside frame, not cut off, NO spiral, NO tight hook. Whole figure solid fully opaque pixels, no transparency, no glow, no aura. Background: solid flat pure magenta #FF00FF everywhere outside the character, no shadow, no ground, no gradient. Action: chest expanding, head tilting back slightly, tail swaying gently. Precisely: this is step one of the inhale — chest visibly expanding and lifting, chin raised only slightly, head tilting back just a little (far less than F04), mouth closed or only barely parted (NOT wide open), arms still mostly relaxed down at her sides like F01, feet planted on the same baseline. Tail still hanging low like F01 but just beginning to sway and extend toward the LEFT: the tail base and midsection still low near the ground, the pointed tip curling upward at a LOW position, only slightly higher and slightly more to the left than F01's tip, and clearly much lower than F04's high extended tip. Consistent character size and foot baseline across all frames.

### F02 take2 edit (images: f02-take1, F01)
Edit the FIRST image. Reproduce the FIRST image exactly: same character, same pose, head tilting back slightly with mouth closed, chest expanding, arms relaxed down, folded wing against back, braid hanging down back, same outfit, facing RIGHT, solid flat pure magenta #FF00FF background, no weapon, no sound waves, no white slash, no text. ONLY TWO CHANGES: (1) Repaint the tail much LOWER: in the first image the tail is wrongly already fully extended with its tip curling up HIGH at mid-height like a later frame. Lower it to an early in-between position close to the SECOND image (F01 anchor, tail hanging low with gentle curl, tip curling up at low position): the tail hangs down from her lower back, sweeps low near the ground toward the LEFT, then curls gently upward on the left, ending in a pointed tip at a LOW position around y=1030-1080 of the 1600px canvas (about two-thirds down), only slightly higher and slightly more left than F01's tip, clearly far below the current high tip. Keep the tail long, gradually tapering smoothly to the pointed tip, two-tone dark brown upper side with ONE row of small spikes along the top edge shrinking toward the tip following the curve, light tan underside, one smooth continuous curve, no spiral, no tight hook, fully inside frame with at least 60px left margin. Fill all vacated area with solid flat pure magenta #FF00FF. (2) Enlarge the whole figure very slightly (about 1.5 percent) so total figure height is about 1505-1520px, keeping feet bottom at y about 1560 and at least 60px margin on left and right.

### F02 take3 edit (images: f02-take2, F01)
Edit the FIRST image. Reproduce the FIRST image exactly: same character, same pose, head tilting back slightly with mouth closed, chest expanding, arms relaxed down, folded wing against back, braid hanging down back, same outfit, facing RIGHT, solid flat pure magenta #FF00FF background, no weapon, no sound waves, no white slash, no text. ONLY CHANGE: repaint the tail as ONE single tail with ONE single pointed tip. The current tail is wrong: it ends too low at the bottom-left and splits into a feathery tip plus a separate small spiral hook underneath. Remove that hook and feathery split completely. New tail: from her lower back it hangs down, sweeps low toward the LEFT, then curves smoothly upward on the left side in one continuous C-curve like the SECOND image (F01 anchor) but extended a little further left, ending in one clean pointed tip curling upward at a LOW position around x=330, y=1050 of the 1600px canvas (about two-thirds down, well below mid-height), tip pointing up and slightly right. Gradually tapering smoothly all the way to the tip, two-tone dark brown upper side with ONE row of small spikes along the top/outer edge shrinking gradually toward the tip following the curve, light tan underside/inner side, no spiral, no hook, no fork, no second strand, fully inside frame with at least 60px left margin. Fill all vacated area with solid flat pure magenta #FF00FF. Keep figure height about 1500px, feet bottom near y=1560.

### F02 cleanup (Pillow, no generation)
Polygon-mask erase of take3 inner spiral hook only (mask [(300,1085),(400,1085),(400,1205),(295,1205),(300,1132),(372,1106)], fill = cloned magenta from same image top strip), leaving single pointed tip (372,1106); then Lanczos scale ×1505/1485≈1.0135, paste offset (-11,-19) on 1600x1600 magenta canvas → height 1504, foot_y 1562. Saved takes/f02-take3-clean.png, copied to accepted/rockwing-roar-F02.png.

### F03 take1 (images: reference-master, F01, F04)
Create exactly ONE square image, 1600x1600. Premium HD 2D game art, polished refined mobile-game art style (精緻手遊畫風): clean high-resolution hand-painted sprite illustration, crisp sharp edges, clean dark outline, rich but controlled colours, cel shading with soft highlights, fine readable detail, no blur, no photo-realism, no 3D render look. The FIRST attached image is the identity reference (定妝): this exact rock-winged dragon assassin girl, copy her exact outfit, dark brown rock armour, curved dragon horns, long dark braided ponytail, dragon wing on her back, rock claw gauntlets on both hands, scaly dragon legs with clawed feet, and long tail exactly. The SECOND attached image is anchor frame F01 (standing ready, tail hanging low, tip low). The THIRD attached image is anchor frame F04 (head thrown back, mouth wide open, arms down, tail extended LEFT with tip curling up HIGH around y=840). Generate in-between frame F03, the SECOND step from F01 toward F04, between F02 and F04: clearly further along than a slight inhale but not yet at F04; interpolate pose and tail-tip position monotonically between the anchors, no jumping ahead to F04 and no falling back to F01. Single character, side view clearly FACING RIGHT: face, gaze and chest toward the RIGHT edge, forward is RIGHT, back and tail toward the LEFT. Full body in frame, at least 60px empty magenta margin on left and right, nothing touching edges. Figure LARGE, exactly anchor size: total figure height 1500-1520px of the 1600px canvas, horn tips near y=45, feet bottom near y=1560, same foot baseline as F01/F04. Clean silhouette, no weapon in hands (only rock claw gauntlets), no sound wave effects, no white slash effects, no text, no letters, no numbers, no logo, no watermark, no UI, no border, no frame, no grid. Dragon wing folded small and flat against her back exactly as in reference and anchors (not spread); braided ponytail hanging down her back. Tail red lines, very important: one long tail from her lower back, gradually tapering smoothly to a pointed tip (never blunt-cut, never one segment suddenly thin), two-tone dark brown upper side with ONE row of small spikes along the top edge shrinking gradually toward the tip following the curve, light tan underside, one smooth continuous OPEN curve, fully inside frame, NO spiral, NO tight inward hook, tip pointing up and slightly right. Whole figure solid fully opaque, no transparency, no glow, no aura. Background solid flat pure magenta #FF00FF everywhere outside the character, no shadow, no ground, no gradient. Action: deep inhale, head back, mouth opening, claws drawn in, tail extending for balance. Precisely: chest deeply expanded and lifted, head clearly tilted back with chin up (strong, but a little less thrown back than F04), mouth OPENING in a moderate open oval as she draws breath (clearly open, but NOT yet F04's wide-open roar), BOTH claw gauntlets drawn in and raised close to her chest with elbows bent, claws near chest height in front of her torso (not hanging down at her sides, not spread wide). Tail extending toward the LEFT for balance, more than halfway toward F04's extension: tail sweeps out left at about hip-to-knee height in a smooth open curve, pointed tip at a MIDDLE height around y=940-980 of the 1600px canvas, curling gently upward, clearly above a low hanging tip and clearly below F04's high tip at y=840. Feet planted on the same baseline. Consistent character size and foot baseline across all frames.

### F03 take2 edit (images: f03-take1, reference-master)
Edit the FIRST image. Reproduce the FIRST image exactly: same character (identity as SECOND image reference), deep inhale, head back, mouth opening moderately, both claw gauntlets drawn in close to chest, chest expanded, folded wing against back, braid hanging down back, same outfit, facing RIGHT, solid flat pure magenta #FF00FF background, no weapon, no sound waves, no white slash, no text. ONLY THREE SMALL CHANGES: (1) Lower the tail tip a little: currently the tail tip curls up too high, at the same height as the final F04 frame (around y=840). This is an earlier in-between frame, so keep the same smooth open tail curve extending LEFT but lower the outer half of the tail so the pointed tip ends at MIDDLE height around y=950-980 of the 1600px canvas, only about 120px lower than now, tip still pointing up and slightly right, open curve, NO spiral, NO tight hook. Keep tail gradually tapering to the point, two-tone dark brown upper side with ONE row of small spikes along the top edge shrinking toward the tip following the curve, light tan underside, fully inside frame with at least 60px left margin. Fill vacated area with solid flat pure magenta #FF00FF. (2) Remove the faint white sparkle/breath specks near her mouth; background there must be clean solid magenta, no effects at all. (3) Enlarge the whole figure very slightly (about 1.5 percent) so total figure height is about 1505-1515px, feet bottom near y=1562, at least 60px margin left and right.

### F03 take3 edit (images: f03-take2, reference-master)
Edit the FIRST image. Reproduce the FIRST image exactly: same character (identity as SECOND image reference), deep inhale, head back, chest expanded, both claw gauntlets drawn in close to chest, folded wing against back, braid hanging down back, same outfit, facing RIGHT, solid flat pure magenta #FF00FF background, no weapon, no sound waves, no white slash, no sparkles, no text, same figure size and foot baseline, tail in exactly the same position and curve extending LEFT with tip at middle height. ONLY TWO SMALL CHANGES: (1) Open her mouth: it is currently closed; make it clearly OPEN in a moderate oval as she draws a deep breath, jaw dropped a little, dark mouth interior visible, but NOT wide-open roaring. Keep head angle unchanged. (2) Clean up the tail tip only: the tip is currently feathery/flame-like with oversized spikes; repaint just the last segment so the tail tapers smoothly and gradually to one clean pointed tip in the same place, with only small spikes along the top edge shrinking toward the tip, two-tone dark brown upper side and light tan underside, no feathers, no flame shape, no spiral, no hook. Everything else unchanged.

## Disposition
- accepted/rockwing-roar-F02.png (from takes/f02-take3-clean.png), accepted/rockwing-roar-F03.png (from takes/f03-take3.png). Rejected takes kept in takes/ as f02-take1/2/3.png, f03-take1/2.png (plus media-generation-* originals). No other frames touched. Not sent to anyone.

---
## prompts-inbetweens-F05F06.md

# 岩翼龍刺「龍嘯」F05/F06 內插格 (2027-01-03)
Route: media.generate_image (Muse own image tool as painter, 人勳 authorized). 精緻手遊畫風, HD.
Anchors: accepted F04 (頭後仰嘴大張蓄力、尾向左伸展尖上捲中位約52%)、F07新版 (咆哮高峰頭向右嘴大張前傾雙臂張開、尾向左伸展上揚寬弧尖高位約15%、邊距左162右107 h1514).
量測: Pillow 非洋紅 bbox, 洋紅判定 R>180,G<90,B>180; foot_y=bbox y_max; 邊距=左 x_min / 右 1599-x_max. 尾尖高=視覺尖端 y/1600 (輔以左區 x<450 最高非洋紅點).
紅線: 朝右、洋紅 #FF00FF (生成底近似非像素純, 四角約 R245-255,G0-11,B234-249, 同既有格)、左右邊距≥70、高度1480-1530、基線一致、無武器/音波/白刀光/文字、尾漸尖雙色深上淺下尖刺漸小順曲線無螺旋、翼收攏辮垂背. 每格3次嘗試.

## Shared prompt body
共用主體同 prompts-keyframes.md (精緻手遊、定妝身份複製、朝右、洋紅底、尾四紅線、無武器音波白刀光文字), 加邊距強調: 左右至少約6%寬空洋紅、包絡勿貼邊; 高度約畫面94%; 翼收攏貼背、辮垂背.

## F05 — leaning forward beginning to roar toward the right, arms opening, tail straightening
節奏規格: 頭由後仰轉向右前、嘴大張開始咆哮、臂半張、尾伸直上揚尾尖約35-40%. 附圖: reference-master.png + F04 + F07, 說明內插.
- take1 takes/f05-take1.png: bbox x162-1493 y60-1571 h1512 左162右106 foot_y1571. 未採納: 幾乎複製 F07 (尾尖約15%、臂全張、寬站前傾), 非內插.
- take2 takes/f05-take2.png: prompt 加強勿複製F07、以F04直立為底僅開始轉向、臂半張至腰、尾尖38%齊胸. bbox x166-1224 y59-1561 h1503 左166右375 foot_y1561. 未採納(近失): 姿勢正確 (頭右嘴大張、微前傾、臂半張) 但尾尖約27%過高且尖端下勾.
- take3 takes/f05-take3.png ✅採納: edit take2+定妝, 只降/直尾上段至尖約38%齊腰、尖朝左上、無勾/螺旋. bbox x90-1223 y59-1561 (1134x1503) 左90右376 foot_y1561, 高度/邊距達標. 視覺QC: 定妝身份/服裝/角/辮垂背/翼收攏貼背 (翼略大同F07程度)/爪甲/鱗腿一致; 朝右頭轉右前嘴大張開始咆哮、身體微前傾、雙臂半張 (前臂至腰前、後臂彎於身側)、腿近直立同F04基線; 無武器音波白刀光文字、不裁切. 尾向左伸展順曲線漸尖、雙色深上淺下 (淺腹延至下段)、尖刺順曲線漸小、無螺旋/緊鉤/突然變細; 尾尖左端點 (90,576)=36.0% 落在35-40%規格內 (尾弧最高點 y494=30.9%). 瑕疵: 尖端朝左略平而非明顯上指; 右側空邊較大 (姿勢包絡偏左, 同F04取向).
- 處置: 複製 accepted/rockwing-roar-F05.png sha256 5b88bb42e4f5ab6e290f18e95198fdc8bb5feeaa11293273e4e4d5d2172086cd

## F06 — roaring forward, mouth wide open, body leaning right, tail extended slightly raised
節奏規格: 身體明顯前傾、嘴大張、臂近全張、尾伸展上揚尾尖約22-28%, 趨近F07. 附圖: reference-master.png + F05採納 + F07.
- take1 takes/f06-take1.png: bbox x163-1489 y58-1569 h1512 左163右110 foot_y1569. 未採納: 近複製 F07 (尾尖約15%、臂全張寬站).
- take2 takes/f06-take2.png: edit F05 向F07推進約2/3. bbox x138-1540 y117-1546 h1430 左138右59 foot_y1546. 未採納: 高度1430低於1480、右邊距59<70、辮水平飛起 (非垂背)、尾尖約13%過高.
- take3 takes/f06-take3.png ✅採納(附瑕疵): edit take1+定妝, 只降尾上段尖至約25%齊肩. bbox x103-1489 y58-1568 (1387x1511) 左103右110 foot_y1568, 高度/邊距達標. 視覺QC: 身份/服裝/角/辮垂背/翼收攏/爪甲/鱗腿一致; 朝右頭前探嘴大張咆哮、身體明顯前傾、雙臂近全張、寬站趨近F07; 無武器音波白刀光文字、不裁切. 尾向左伸展上揚寬弧順曲線漸尖、雙色深上淺下、尖刺漸小、無螺旋. 瑕疵: 模型只把尾尖由約15%降至約17-18% (左區最高點 (295,279)=17.4%), 未達22-28%規格, 尖端朝左略勾; 姿勢與F07接近 (臂/站姿近高峰), F06→F07 差異主要在尾尖高度與細節. 3次內最佳, 故採納; 若需尾尖嚴格25%, 需追加嘗試 (建議以take3只修尾或重抽並弱化F07附圖權重).
- 處置: 複製 accepted/rockwing-roar-F06.png sha256 554cec1828b7101fba233ae5983ca7ee815632b87c19facc68e7e330c7793795

## 尾尖軌跡
F04 約52% (左區最高 y818=51.1%) → F05 尖端36.0% → F06 約17.4% → F07 約14.2%. 單調上升、不跳回、無螺旋; 但 F05→F06 上升幅度大、F06→F07 小 (F06尾尖高於規格所致), 誠實記錄.
未動其他格.

---
## prompts-inbetweens-F08F09.md

# 岩翼龍刺「龍嘯」F08/F09 內插紀錄 (2027-01-03)
Route: media.generate_image (Muse own image tool as painter). 錨點 accepted: F07新版 (高峰嘴大張臂全張前傾、尾伸展上揚寬弧尾尖約15%高), F10新版 (嘴半張臂半張、尾向左伸展降低水平、尖端下彎約87%低位)。量測: Pillow 非洋紅 bbox (洋紅判定 R>180,G<90,B>180); 尾尖% = 尖端端點 y/1600 (視覺判讀+尾區 topmost 輔助), 自上起算。

## 共用主體
prompts-keyframes.md 共用 prompt 主體, 並加: 翼收攏貼背 (folded small against back, not spread), 辮垂背, 左右各 ≥6% 洋紅邊距, 高度約94%畫面/腳底基線同 F07/F10, 朝右, 洋紅 #FF00FF, 無武器/音波/白刀光/文字, 尾漸尖雙色深上淺下、深色面一排尖刺向尖漸小順曲線、無螺旋緊鉤。

## F08 — full roar sustained, same pose with slight body vibration, tail steady
附圖: reference-master.png (定妝) + F07 + F10, 說明內插且姿勢近 F07。節奏: 幾乎同 F07 高峰 (嘴大張臂全張前傾, 身體微震差異), 尾仍上揚尾尖略降約22-28%高。
- take1 (takes/f08-take1.png): 幾乎複製 F07, 尾尖仍約15-18%, bbox x163-1490 y58-1569 h1512 foot1569 L163/R109。未採納 (尾未降)。
- take2 edit (只降尾上弧至25%): 尾降過頭, 尖約40%, 尖端過細鞭狀、上段尖刺缺, bbox x85-1490 y58-1570 h1513 L85/R109。未採納。
- take3 edit (回抬至25%): 尾又回 F07 高度尖約18%, bbox x161-1490 y57-1570 h1514 L161/R109。未採納 (備選, 尾形最乾淨)。
- take4 edit (微降約5%高至23-25%): 採納 ✅ 尾尖約28%高 (尾區 topmost y458=28.6%), bbox x162-1491 y58-1569 (1330x1512) foot_y1569 L162/R108, 高度在1480-1530、邊距≥70、基線同 F07 (1570)。
  QC: 朝右頭前探嘴大張、雙臂全張、前傾、微震差異可讀 (頭/臂/尾與 F07 有別); 定妝/角/辮垂背/折翼/爪甲/鱗腿一致; 無武器音波白刀光文字; 尾寬弧順曲線漸尖、雙色深上淺下、尖刺順曲線、無螺旋緊鉤。瑕疵: 尾尖端略毛邊/尖刺外翻, 非 F07 式乾淨單尖; 尾尖28%在規格22-28上緣。
  處置: 複製 accepted/rockwing-roar-F08.png (sha256 6a994894676ef552c4f5eeaa183be510dea269637fcfd38e2764053d17a545e6)。

## F09 — roar sustained, head slightly lower, tail beginning to relax
附圖: reference-master.png + F08採納 + F10。節奏: 頭略低、嘴仍大張略小、臂仍張略收, 尾開始放鬆下降尾尖約40-50%高朝左/左下, 尾下段已降低伸展、只剩尖端未下彎到底。
- take1: 身體達標, 但尾已折下尖約71% (近 F10)、左邊距59<70, bbox x59-1496 y58-1568 h1511 foot1568。未採納。
- take2 edit (抬末段尖至45%+內收): 尖抬過頭約32% (胸高), 下段低伸展正確, bbox x132-1496 y57-1569 h1513 L132/R103。未採納 (備選, 幾何最符「下段低+尖未折」但尖偏高)。
- take3 edit (微降末段至45%): 又折到底尖約78%, bbox x108-1495 y56-1567 h1512 L108/R104。未採納。
- take4 edit (回 take2, 尖與腰帶同高末段水平左指): 採納 ✅ 尾尖約63%高 (端點約 y1015), 尾弧頂約51%, bbox x96-1496 y57-1568 (1401x1512) foot_y1568 L96/R103, 高度/邊距/基線達標。
  QC: 頭略低於 F08、嘴仍大張略小 (明顯大於 F10 半張)、雙臂仍張略降略收、前傾略減未直立; 定妝一致、辮垂背、折翼; 無武器音波白刀光文字; 尾下段已降低向左伸展 (同 F10 低位走向)、末段放鬆下垂尖朝左下、漸尖雙色深上淺下、尖刺向尖漸小、無螺旋緊鉤。
  誠實偏差: 尾尖63% 低於規格40-50% — 4版尖高 71/32/78/63% 無一落入40-50, 模型在「上捲32%」與「折下71-78%」間二分。選 take4 因軌跡步距最均、F09→F10 跳感最小 (見下); 若嚴守40-50需在 edit 上限外追加嘗試 (備選 take2 尖32% 幾何最接近規格意圖)。
  處置: 複製 accepted/rockwing-roar-F09.png (sha256 e41474752ec26b682a2c277f1e060ea5ee0af6d824208064497d3a82bf42de9d)。

## 尾尖軌跡 (並排 takes/f08f09-side-by-side-F07-F08-F09-F10.png 親看)
F07 約15% → F08 約28% → F09 約63% → F10 約87%, 單調下降 ✅。步距 13/35/24 個百分點; F09 尾身已低伸展、尖已部分下垂, F09→F10 只剩尖端續彎到底+身體直立/嘴臂收, 跳感已縮小。嘴: F07大張→F08大張→F09大張略小→F10半張; 臂: 全張→全張→略收→半張腰高; 頭/前傾逐步回收。高度 F07 1514 / F08 1512 / F09 1512 / F10 1529, foot_y 1570/1569/1568/1562, 基線一致。洋紅四角近 #FF00FF 非像素純 (同其他格, 去背需容差/去溢色)。未動其他格。

## F09 過渡修復嘗試 (2027-01-03, 全覽檢查 F09→F10 跳感最大)
目標: 真正中間格 — 身體開始直立回收 (雙腿寬蹲收窄一半、膝微彎)、頭略低、嘴張開明顯小於 F08 大於 F10 半張、雙臂仍張降至肩-腰之間半張偏上、尾向左伸展降低尾尖約68-75%高朝左下 (現63%略低、未到 F10 87%)、尾漸尖雙色尖刺漸小順曲線無螺旋; 邊距左右≥80、高度1480-1530、朝右洋紅 #FF00FF 無武器音波白刀光文字、翼收攏辮垂背、不縮小、不變 F10 複製。方法: media.generate_image edit 現 F09 (第一張) + accepted F10 (第二張回收錨點) + reference-master.png (第三張定妝), 共3次。量測 Pillow 非洋紅 bbox (R>180,G<90,B>180), 尾尖% 視覺判讀端點 y/1600。
- take1 (takes/f09-fix-transition-take1.png): bbox x111-1227 y34-1560 1117x1527 foot1560 L111/R372。幾乎複製 F10: 直立窄站、嘴半張、雙臂腰胯半張、尾水平低伸尖下彎約87%。未採納 (回收過頭, F08→此格跳感更大)。
- take2 (takes/f09-fix-transition-take2.png, 量化錨點版: 腳距450-500px/前爪x1300y760/尾尖x180y1120): bbox x98-1509 y63-1552 1412x1490 foot1552 L98/R90。腿仍寬蹲深彎、嘴仍大張近高峰、後臂仍全張高舉僅前臂降至腰際 (不對稱)、尾尖衝至約82%且尖端內捲朝右上。未採納 (身體未回收、尾過衝)。
- take3 (takes/f09-fix-transition-take3.png, 逐肢回收幅度版): bbox x107-1495 y55-1569 1389x1515 foot1569 L107/R104。幾乎現 F09 本身: 寬蹲站、雙臂全張肩高、嘴大張皆未回收, 僅尾更低尖約85%內捲朝右近 F10。未採納 (F08→尾跳28→85, 身體 F09→F10 跳感原封不動, 整體不如現格)。
三聯/五格驗證: takes/f09-fix-transition-triple-F08-take3-F10.png、takes/f09-fix-transition-strip-F08-cur-take2-take3-F10.png 親看。結論: 3版在「複製 F10」與「保留高峰身體+尾過衝至82-87%」間二分, 無一同時做到腿收窄一半+臂降半張偏上+嘴中間+尾尖68-75%朝左下; 皆不如現格步距 (F08尾28%→現F09 63%→F10 87%)。處置: 保留現 accepted/rockwing-roar-F09.png 不覆蓋 (sha256 e41474752ec26b682a2c277f1e060ea5ee0af6d824208064497d3a82bf42de9d 未變), 未產生 superseded 檔, 未動其他格。若要再修, 建議上限外追加: 或改以 F10 為底往 F08 方向回推一半 (反向 edit), 或分兩步先只收腿/臂不動尾、再降尾尖至70%。

---
## prompts-inbetweens-F11F13.md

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

---
## prompts-inbetweens-F14F15.md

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
