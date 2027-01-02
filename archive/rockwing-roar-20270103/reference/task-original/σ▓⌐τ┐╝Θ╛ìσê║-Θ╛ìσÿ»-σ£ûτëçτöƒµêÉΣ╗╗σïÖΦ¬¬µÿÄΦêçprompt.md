# 岩翼龍刺「龍嘯」連續圖 — 圖片生成任務（給人勳／湯圓）

Lin 指示：龍嘯不要用生影片方式做，請人勳用圖片生成製作（逐格生圖，如裂地突襲 F01–F16 的做法）。

## 附件
- 岩翼龍刺-定妝-定版.webp（定妝 B 定版，角色外觀唯一基準）
- 岩翼龍刺-定妝-B-採用原版.webp（同圖備份）

## 任務
以定妝圖為風格與外觀參考，逐格生成「龍嘯」（龍族種族技能施放）16 格連續圖。本體乾淨，特效（音波）另案已有，不用畫進本體。

## 規格
- 16 格，每格 1600×1600（或你那邊慣用大格），洋紅底 #FF00FF，色鍵去背
- 側面朝畫面右邊；左右手以怪物自身左右為準
- 每格全身完整入鏡、尖端不裁切、邊距充足
- 身體大小 16 格一致，腳底基線一致，質心不跑
- 首尾站姿接近，可循環播放
- 交付銳化版＋無銳化版兩版（銳化參數照裂地突襲：UnsharpMask radius=2, percent=90, threshold=2，只作用本體、近洋紅背景還原原值）
- 附每格 prompt 原文、未採納 take 保留標明、sha256 清單、README

## 尾巴紅線（Lin 特別強調，這次重做主因）
1. 尾巴慢慢到尾端變尖（漸尖，不要齊切、不要一段特別細）
2. 尾巴雙色：上面（背側）顏色深、下面（腹側）顏色淺
3. 深色上面有尖刺（一列，往尾端漸小）
4. 尾巴整條曲線要順，相鄰格尾巴位置漸變，不要生硬跳位（前版第 9→10 格尾巴跳變被退件）

## 動作分段（16 格）
- F01–F03：站姿蓄勢，微微後仰吸氣，雙爪收攏，尾巴自然下垂微捲
- F04–F06：頭部後仰加大，胸腔擴張，嘴巴張開蓄力，尾巴伸展平衡
- F07–F10：向前咆哮全開，頭朝右前方，嘴大張，雙臂張開，身體前傾，尾巴伸直微上揚保持整條順
- F11–F13：咆哮持續漸弱，頭部慢慢回收，尾巴漸漸回收微捲（與 F10 漸變，不要跳位）
- F14–F16：收勢回站姿，嘴閉合，雙臂放下，尾巴回自然下垂，F16 接近 F01 可循環

## 生成 prompt（每格共用主體，逐格換動作段）
```
2D game sprite, single character, side view facing right, full body in frame with margin, 
rock-winged dragon assassin girl as in reference image (exact same outfit, horns, hair braid, 
rock claws, long tail), magenta background #FF00FF, clean silhouette, no weapon in hands, 
no sound wave effects, no text. Tail: long, gradually tapering to a pointed tip, two-tone 
(dark brown upper side with a row of small spikes shrinking toward the tip, light tan underside), 
smooth continuous curve, fully inside frame, not cut off. Action: {逐格動作}. 
Consistent character size and foot baseline across all frames.
```

逐格動作句（{逐格動作} 替換）：
- F01 standing ready, slight inhale, arms relaxed, tail hanging with gentle curl
- F02 chest expanding, head tilting back slightly, tail swaying gently
- F03 deep inhale, head back, mouth opening, claws drawn in, tail extending for balance
- F04 head thrown back, mouth wide open charging the roar, tail extended smooth
- F05 leaning forward beginning to roar toward the right, arms opening, tail straightening
- F06 roaring forward, mouth wide open, body leaning right, tail extended slightly raised
- F07 full roar peak, head thrust right, arms spread wide, tail fully extended smooth curve
- F08 full roar sustained, same pose with slight body vibration, tail steady
- F09 roar sustained, head slightly lower, tail beginning to relax
- F10 roar weakening, mouth closing halfway, tail gradually curling back (small change from F09)
- F11 recovering, head rising back, arms lowering, tail curling gently
- F12 exhaling, posture straightening, tail returning to hanging curl
- F13 standing recovery, mouth closed, tail hanging natural
- F14 relaxed standing, slight breathing, tail gentle sway
- F15 near idle stance, tail hanging with soft curl
- F16 idle stance matching F01 for loop, tail hanging gentle curl

## 驗收重點
- 尾巴 16 格完整、漸尖、雙色、深色面尖刺、整條順、相鄰格不跳位
- 不持武器、無音波特效、無白色刀光
- 身體大小一致、腳底基線一致、不裁切
