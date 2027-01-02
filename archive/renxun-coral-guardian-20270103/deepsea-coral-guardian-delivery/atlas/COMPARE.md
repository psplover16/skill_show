# 珊瑚守衛 ASF 工具鏈重打包 vs 自製 pack_atlas.py 版

舊版在 `../atlas/` 保留未動；新版在 `atlas-asf/`。

## 工具鏈（ASF）
- 去背中間格：非ASF膠水 `glue_prep_keyed.py`（重用 pack_atlas.key_out，只去背不縮放；
  idle f01 母圖 1024 approve 版等比放大至 idle 中位高 1264 置入 1600 畫布，統一 source canvas）。
- 縮放/對齊：ASF `scale_frames.py` 九組（`scaled/<name>/scale-frames.json`，idle 一份複製至 `scale-frames.json`）。
- QC：ASF `sheet_qc.py frames` 九組（`qc/<name>/sheet-qc.json`；attack-effect 工具報錯無報告，見下）。
- Clips：ASF `build_animation_clips.py`（`clips-built/animation-clips.json`，複製至 `animation-clips.json`；manifest `clips.json` 為膠水合併）。
- 引擎匯出：ASF `export_engine.py --target all`（`engine-export/`：aseprite/godot/godot-sprite3d/unity，2 pages）。
- 非ASF膠水 `glue_pack.py`：atlas 6144x384 條、cells 兩版（銳化 Unsharp r2/90%/t2，alpha 不變）、
  preview GIF、overview.png、compare.png、stats.json。ASF 工具不產 6144 條狀 atlas 與銳化版，故膠水補齊。

## Scale / root（關鍵修正）
- 全本體一個共用 scale **0.212**、共用 root anchor (192,374)、384x384 格。
  推導衝突誠實記錄：idle 站姿中位高約1264px，高300需 scale 0.237，但寬姿勢
  （death 趴下寬1547、move 寬1504、racial 寬1468）在此 scale 下邊距僅 8–21px 違反 >=25 原則；
  scale 0.212 使全本體邊距 >=25（attack 左22、attack-effect 左右21/22 例外，見下），
  代價是站姿高約 268px（idle h 256–289），比舊版 300 小約一成。
- 不再逐格 bbox 高正規化、不再逐格 bbox 底對齊：grounded 動作（idle/attack/skill/racial/death）
  用 `--lock feet`（地面接觸點對齊）+ centroid `--lock x`（death 只 lock feet，centroid 會把趴下格推偏）；
  move-a 無 lock、neutral=f06（最低地面格），騰空保留：bbox 底 344–374（舊版全壓 374–375）。
- `--profile` 沿用試過但不適用：profile 的 stance source_anchor (600,1475) 套到逐格獨立生成的
  其他動作會整體右偏（racial 右溢 76px），且 `--root-lock stance/torso-x` 在本設計量測不穩
  （skill shift 達 +47/-37、idle torso-x 左溢 14px）。改全動作同 numeric scale + 同 root 值，
  各組 scale-frames.json 記錄一致的 scale/canvas/anchor。
- 特效 registered：skill-effect scale 0.234 anchor(192,372) lock feet,x（環貼地面）；
  racial-effect scale 0.2339 anchor(192,352) lock x（泡心置中）；attack-effect scale 0.2153 anchor(192,371) lock feet,x。

## 逐動作差異（alpha>24 bbox 實測，舊 -> ASF）
| 動作 | 邊距L/R min | bbox底 | 寬 range | 高 range |
|---|---|---|---|---|
| idle | 60/60 -> 78/77 | 375 -> 374–375 | 231–264 -> 203–228 | 301–302 -> 256–289 |
| move-a | 27/26 -> 37/27 | 374–375 -> **344–374 騰空保留** | 279–331 -> 248–319 | 239–301 -> 227–280 |
| attack | 27/26 -> 22/50 | 375 -> 374–375 | 160–331 -> 172–302 | 268–301 -> 245–322 |
| skill | 27/26 -> 62/30 | 374–375 -> 374–375 | 188–331 -> 170–282 | 300–301 -> 247–289 |
| racial | 26/26 -> 37/30 | 374–375 -> 374–375 | 187–331 -> 185–311 | 248–301 -> 234–298 |
| death | 32/31 -> 28/28 | 370–375 -> 371–375 | 200–321 -> 193–328 | 120–301 -> 121–310 |
| skill-effect | - -> 24/29 | - -> 344–372 | - -> 112–330 | - -> 44–343 |
| racial-effect | - -> 32/32 | - -> 220–366 | - -> 31–320 | - -> 35–321 |
| attack-effect | - -> 22/21 | - -> 332–371 | - -> 78–340 | - -> 49–240 |

- attack f05：舊 w249 h301 -> ASF w262 h318；f06：舊 w160 h301 -> ASF w172 h322。
  f06 窄是來源姿勢本身（蓄勢拉長），ASF 版不再把高壓到300、比例自然，但仍是全動作最窄格。
- death f16 趴下：舊 w321 h133（寬正規化320）-> ASF w328 h136，比例由共用 scale 決定、未拉寬；
  death 全程高 310->121 自然變矮。差異不大，因舊版寬320與共用 scale 結果接近。
- 大小一致性代價：來源格逐格獨立生成、主體大小漂移約 ±6%，共用 scale 誠實保留漂移
  （idle 高 256–289），舊版逐格正規化把漂移藏起來但扭曲姿勢比例。何者較好由驗收決定。
- 邊距 <25：attack 左 22（f09）、skill-effect 左24、attack-effect 左22/右21；其餘 >=25。無裁切、無藍邊（親看 overview/compare）。

## WARN / FAIL 逐字（sheet_qc.py，frames 為 0-based）
- idle warn：identity_residual value f3=1.61 f4=1.86 f8=1.64 f9=1.51 f13=1.91 threshold 1.5；
  near_duplicates 23 pairs threshold IoU 0.95；torso_drift value 20.17 threshold 2.0。
- move-a fail：identity_head_ratio frames [3,5,9,10,11,14,15] values 1.068/0.874/1.068/1.068/0.913/0.874/1.068 threshold [0.95,1.05]；
  near_duplicates [[1,2],[1,10],[2,10]] thr 0.95；phase_coverage warn "half 1 has no wide-stride contact frame"；
  leg_alternation warn "mixed: some half-cycle pairs repeat the lead"；torso_drift 114.67 thr 2.0。
- attack fail：identity_head_ratio frames [0,6,9,10,11] values 1.064/1.17/1.17/1.17/1.17 thr [0.95,1.05]；
  near_duplicates [[9,10],[9,11],[10,11]] thr 0.95；torso_drift 73.23 thr 2.0。
- skill fail：identity_head_ratio frames [2,3,4,7,8,9,14] values 1.06/1.06/1.08/0.92/0.92/0.92/0.94 thr [0.95,1.05]；
  near_duplicates [[7,8],[7,9],[8,9]] thr 0.95；torso_drift 52.47 thr 2.0；seam 1.54 thr 1.5 transitions [[10,11]]。
- racial fail：identity_head_ratio frames [1,2,3,8] values 1.083/1.083/1.062/0.938 thr [0.95,1.05]；
  identity_residual frames [12,13,14] values 1.55/1.52/1.55 thr 1.5；torso_drift 55.98 thr 2.0。
- death fail：identity_head_ratio frames [0,3,4,5] values 1.111/1.2/1.2/1.2 thr [0.95,1.05]；
  near_duplicates 13 pairs thr 0.95；torso_drift 60.63 thr 2.0；seam 6.64 thr 1.5。
- skill-effect fail（特效套角色檢查，僅供參考）：identity_head_ratio frames [0,1,2,6,9,10,11] thr [0.95,1.05]；
  torso_drift needs-visual-review frames [15]；seam 2.08 thr 1.5。
- racial-effect fail（同上）：identity_head_ratio frames [1,14,15] values 1.058/0.904/0.865 thr [0.95,1.05]；
  torso_drift 184.34 thr 2.0；seam 2.11 thr 1.5。
- attack-effect：sheet_qc 報錯 "The head band is too small to match; use larger frames or a larger --head-frac."
  （--head-frac 0.6 亦同），無 QC 報告——特效前段近空白格使 head band 量測失敗，工具功能缺口。
- build_animation_clips qa warn：tick_grid value 8.333（ms 非 60Hz tick 整數倍，定版 ms 優先）；
  loop_seam needs-visual-review value 0.829123；其餘 png_byte_copy/webp_timeline/telegraph/
  near_duplicate_holds/manifest_lint pass。export_engine pass（9 clips/144 frames/2 pages）。
- torso_drift 的 trunk 量測在本設計會抓到拳/珊瑚而非軀幹，數值僅供參考；identity_head_ratio
  反映逐格生成的主體大小漂移，是來源格問題非打包引入。

## 產出清單
18 張 atlas-*-6144x384[-sharpened].png、cells/ 288 單格兩版、18 preview GIF、
scaled/*/scale-frames.json+clips.json、qc/*/sheet-qc.json、clips.json、clips-built/（animation-clips.json+review）、
engine-export/（aseprite/godot/godot-sprite3d/unity）、overview.png、compare.png、stats.json、膠水腳本兩支。

## align2 特效對齊修正（人勳裁示 2027-01-02）
原則：本體位移16格均一(dx,dy)、Y軸全程不變；特效各格中心同一座標。
實作：舊版 pack_atlas.py align2_shift()；ASF版 glue_align2.py（scale_frames後、glue_pack前平移scaled格，重跑須先還原*-pre-align2）。參數 pack_atlas.ALIGN2。
- attack-effect：爆發/裂紋盤中心對齊拳接觸點 舊(206,358)/ASF(187,358)（地面374、橢圓中心358）。各格目測中心y=[333x7,328,323,295,335,330,340,340,335,330]，dy=358-中心y（f10 +63）。裁切：f10環底裁~11px、裂紋尖裁至格底（alpha>24裁切 舊2180px/ASF1761px），地面透視可接受；f09/f11/f12亦有格底裁切（舊2372/2593/2591px、ASF1743/1539/1774px）。
- skill：圓環f08中心 舊(192,332)/ASF(192,335)基準不變；本體16格均一 舊(0,-42)/ASF(0,-39)，腳底374->332/335落圓心，頭頂邊距 舊>=32/ASF>=46，無裁切。skill-effect各格環底對齊 舊y=360/ASF y=358（f08環底）、環心x=192；f05 ASF dy=+30修復與f06的Y差距。
- racial：泡泡中心 舊(192,192)/ASF(192,206)；本體f09 bbox中心 舊(192,239)/ASF(192,254)，本體16格均一 舊(0,-47)/ASF(0,-48)對齊球心，頭頂邊距ASF>=28、無裁切。racial-effect各格球心統一同座標（逐格微調<=3px）。
- 邊距：ASF attack-effect L17、skill-effect L24（<25，特效本體下層/地面透視）；其餘受影響組>=25。
- sheet_qc重跑：skill/skill-effect/racial/racial-effect fail（identity_head_ratio來源漂移，同前次）；attack-effect工具報錯head band too small（同前次，無報告）。clips warn、export pass（9 clips/144 frames/2 pages）。
- 疊合驗證：overlay-align2-old.png / overlay-align2-asf.png（attack f10/f11/f13、skill f05/f06/f08/f09、racial f09）。
