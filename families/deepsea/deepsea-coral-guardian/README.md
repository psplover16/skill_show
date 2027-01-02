# 珊瑚守衛（deepsea-coral-guardian）版本挑選說明

2027-01-03 Lin 驗收通過全套，整合進 families 正式目錄。深海高等、木屬性，技能珊瑚再生、種族泡泡護盾。
全部 16 格、384×384 格、圖集 6144×384、朝畫面右、腳底 y=374（move-a 騰空保留 y 344–374）。

## 定版（遊戲製作優先挑這版）
根目錄 `atlas-<動作>-6144x384.png`（無銳化）與 `atlas-<動作>-6144x384-sharpened.png`（銳化）共 9 支 × 2 版：
idle 待機 v2 修正版（88ms/格，腳寬與腳 X 軸逐格統一）／move-a 移動（70ms，騰空保留）／
attack 普攻 v4 定版（70ms，左腳錨點 (262,367)，第 5/13 格 JSON 移除不播放、圖保留，播放 14 格）／
attack-effect 普攻特效（70ms，本體上層，中心 (187,358)）／skill 珊瑚再生（105ms，本體上移 (0,-39)）／
skill-effect（105ms，本體下層，圓環中心 (192,335)）／racial 泡泡護盾施放（105ms，本體上移 (0,-48)）／
racial-effect（105ms，本體下層，泡泡中心 (192,206)）／death 死亡（140ms）。
銳化參數 UnsharpMask radius=2、percent=90、threshold=2（人勳交付）；來源原圖未銳化，不要疊加二次銳化。
兩版都收，遊戲挑一版全套一致使用，不要混版。

## ASF 版與無 ASF 版
- ASF 版（定版基準）：人勳以 ASF 共用 scale 0.212＋共用 root (192,374) 打包，站姿約 268px。
  ASF 建置 frames/clips/review、scale 紀錄、引擎匯出（Aseprite/Godot/Godot Sprite3D/Unity）、
  ASF 指令與 QC 在 `versions/asf-and-records/`。
- 無 ASF 版：舊逐格正規化（站姿約 300）不在交付包內，只有對照紀錄
  `versions/asf-and-records/atlas/COMPARE.md` 與 compare/overlay 圖；遊戲不要用無 ASF 尺寸混搭定版。
- attack v4／idle v2 是在 ASF 定版圖集上逐格平移/等比修正，尺寸基準與 ASF 版一致。

## 其他版本（全部收入、標明用途）
- `versions/original-delivery/`：人勳原交付 18 張 atlas（idle/attack 為修正前原版）＋288 單格 cells。
- `archive/renxun-coral-guardian-20270103/`：完整原交付包 1,636 檔（source 原圖含未採納、prompt、
  腳本、metadata、QC、manifest、SHA256SUMS）＋ attack 左腳 v2/v3、attack v4、idle v2 修正版全檔、
  逐支驗收展示頁。未採納 take 全部保留，勿當定版。
- 預覽 GIF 在 `preview/`（原交付版與 idle v2/attack v4 定版各一份）。

## 已知瑕疵（交付方清單摘要）
來源格主體大小漂移約 ±6%；racial f04 掌心偏朝觀者等；attack 拳珊瑚刺部分偏錐狀；
death 後段偏靜止；特效邊距 attack-effect 左 17px、skill-effect 左 24px（<25px，地面透視/下層特效）。
完整清單見封存交付包 README 與 QC。
