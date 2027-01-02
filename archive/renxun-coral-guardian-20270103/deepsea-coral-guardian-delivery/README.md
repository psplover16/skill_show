# deepsea-coral-guardian — 珊瑚守衛交付包 / Coral Guardian delivery

skill_show 深海高等試做第 1 隻。目標目錄名（Lin 核准）：`families/deepsea/deepsea-coral-guardian`。
本包依 Lin 1A 裁示：**來源 MP4 以等同素材代替**——逐格來源原圖（含未採納 take、逐張標明採納/未採納、SHA-256）、每格 prompt 原文與版次、定妝/輸入圖、可重跑腳本、metadata/QC/決策紀錄、進度總覽；不刪資源、不裁減畫質。繪製路線為 agent-sprite-forge 逐格生成（Muse 生圖工具為畫師），無影片路線。

## 規格 / Spec
- 6 動作 × 16 格：idle 88ms、move-a 70ms（跑/快走）、attack 70ms、skill「珊瑚再生」105ms、racial「泡泡護盾」施放 105ms、death 140ms（每格 ms）。
- 格 384×384，atlas 6144×384，朝畫面右，腳底基準 y=374（skill/racial 本體均一上移對齊特效圓心，見下），邊距原則 ≥25px。
- 手別（怪物自身左右）：近側右臂粗壯、前景、珊瑚刺拳＝唯一攻擊手；遠側左臂細、暗一階、身後，空手施法/平衡。death f07 起前景只有右拳。
- 特效分離單獨版：attack-effect、skill-effect、racial-effect 各 16 格置中，本體乾淨無特效。

## 正式打包版 / Packing (official)
**ASF 版為正式版**（agent-sprite-forge 工具鏈：scale_frames / sheet_qc / build_animation_clips / export_engine）。
舊版逐格正規化打包依人勳裁示**不交付**（不在本包內；COMPARE.md/compare.png 僅保留對照紀錄）。
- 全本體共用 scale 0.212 + 共用 root (192,374)；站姿高約 268px（放大到 300 會使寬姿勢邊距剩 8–21px 違反 ≥25，故取 268）；move-a 騰空保留（腳底 y 344–374）。
- 每組兩版：無銳化 + 銳化（UnsharpMask radius=2, percent=90, threshold=2，縮放後套用，alpha 不變）。來源原圖未銳化。
- `atlas/` 18 張 atlas + cells/ 288 單格 + 18 preview GIF + clips.json/animation-clips.json/stats.json；
  `engine-export/` Aseprite/Godot/Godot Sprite3D/Unity（export pass，9 clips/144 frames/2 pages）；
  `clips-built/`、`qc/`（sheet_qc 報告）、`scaled-records/`（scale 參數紀錄）。

## 特效圖層與對齊 / FX layering & alignment (384 格座標)
- 圖層：skill/racial 特效在**本體下層**；attack 特效在**本體上層**。
- 原則：同一動作本體位移 16 格均一 (dx,dy)，Y 軸全程不變；特效各格中心同一座標。
- attack-effect：爆發/裂紋中心對齊拳接觸地面點 (187,358)（地面 y=374）。
- skill：圓環中心 (192,335)；本體 16 格均一 (0,-39)，腳底落圓心。skill-effect 環底 y=358、環心 x=192。
- racial：泡泡中心 (192,206)；本體 16 格均一 (0,-48)，本體中心對齊球心。racial-effect 球心統一同座標。

## 已知瑕疵 / Known defects（誠實清單，詳見各 QC.md 與 atlas/COMPARE.md）
- 來源格主體大小漂移約 ±6%（逐格生成），sheet_qc 多組 identity_head_ratio FAIL（attack/death 最高 1.17–1.2）；屬來源問題非打包引入，ASF 版誠實保留。
- racial f04 掌心偏朝觀者、手指微蜷貼胸；f12 前臂偏水平、f13 偏大；skill/racial 部分格掌心朝向不完全側面。
- attack 拳珊瑚刺部分偏多/偏錐狀（f04/f05/f07）；f11 與 f10 近乎相同（接觸停頓）；f01 左臂位置有跳位風險。
- death f08 後收尾偏靜止、f10–f12 差異小；部分晚格裂紋偏亮、雙腿分離弱。
- idle 逐格大小略有差異，f16→f01 循環可能有小跳。
- move-a f06 右拳偏大/前臂水平、胸核被遮（修復格瑕疵）。
- attack-effect 環下緣沉到格底（地面透視裁切，f10 環底約 11px）；skill-effect 環寬/珊瑚高逐格略有跳、f06 偏小；racial-effect f07/f08/f11 球徑偏大、f06 內部水紋偏暗。
- 邊距 <25：attack-effect 左 17、skill-effect 左 24（特效下層/地面透視）。
- clips QA warn：tick_grid（定版 ms 非 60Hz tick 整數倍，ms 優先）、loop_seam needs-visual-review。
- attack-effect 無 sheet_qc 報告（工具 head band 量測失敗，前段近空白格）。

## 內容 / Contents
- `manifest.csv`：全部來源圖逐張（路徑/組別/格號/採納 yes-no/SHA-256）；採納本體 96 + 特效 48。
- `source/`：master takes+修圖+master-approved-v1、keyframes、frames 六動作（source+prompts+contact+QC）、effects 三組、prompts 版次、spec-master.json、style-refs（深海家族對標）。
- `docs/`：ACTION_PLAN.md、KEYS.md、progress-20270102.md（決策/進度紀錄）。
- `scripts/`：make_contacts_repair.py、glue_prep_keyed.py、glue_align2.py、glue_pack.py、pack_helpers.py（去背/對齊函式）、ASF_COMMANDS.md（ASF 工具指令紀錄）。
- `DISPLAY_PAGE.md`：展示頁說明（頁面本身由交付訊息附上）。
- `SHA256SUMS.txt`：全包檔案 SHA-256 清單。
