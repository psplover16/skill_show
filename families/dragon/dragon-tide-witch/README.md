# 潮汐龍巫（dragon-tide-witch）版本挑選說明

2027-01-02 正式完成 6/6，2027-01-03 整合進 families 正式目錄（先前只有定妝 A3＋投射物預備版，
該預備版 `atlas-attack-projectile-prep-6144x384.png.b64`、`input-a3-1024.png.b64` 保留標作廢、勿當定版）。
全部 16 格、384 格、圖集 6144×384、朝畫面右。

## 定版與毫秒
idle v7（88ms/格）／move-a v2 循環修正版 walk（70ms）／attack composite v3＋projectile v3＋置中版＋body（70ms）／
skill composite＋effect＋置中版＋body（105ms）／racial composite＋body＋glow（105ms，Lin 定版「完美」）／
death 現版（140ms，太像睡覺但 Lin 算通過）。

## 版本差異（全部收入根目錄，遊戲挑選）
- 未量化版（檔名無 `-quantized`）：**遊戲優先用這版**，光暈無色帶。
- 量化版（`-quantized`）：檔案較小但光暈有色帶，只適合容量優先時挑選，不要與未量化混用同一支。
- composite 組合版：本體＋特效合成，預覽/直接播放用；body 本體版＋projectile/effect 特效版：
  遊戲拆層拼接用（投射物有原位版與置中版，置中版供程式定位發射）。
- 本包無銳化/無銳化兩版、無 ASF 版（MP4 製作版）：來源 MP4（採用/未採用 take 全保留）、逐格 frames、
  prompt、QC、腳本、定妝候選 A/A2/A3(採用)/A4/B 全在
  `archive/delivery-20270102/潮汐龍巫-交付包-20270102/`，交付文件複本在 `versions/delivery-docs/`。
- 預覽 GIF 在 `preview/`。Pages 主頁潮汐龍巫 8 支維持展示。
