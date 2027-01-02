# 森語龍祭司交付包（2027-01-02）

狀態：**6/6 本體完成＋特效完成**，本地打包，未 commit/push。

| 動作 | 正式版 | ms/格 | 備註 |
|---|---|---|---|
| idle | 重生版（腳不動） | 88 | 初版腿走路未採用 |
| move-a | v2 去停頓加速定版 | 55 | 使用者定版 |
| attack | 乾淨本體＋飛葉快刀特效(前)9格/(中)7格＋appear-ready完整版；composite v4 保留 | 70 | 使用者自行拼接本體+特效 |
| skill | composite/effect/置中單獨版（暖金綠光暈） | 105 | |
| racial | composite/glow/body（光暈第5格起第11格最亮） | 105 | 人物下移腳底Y=374 |
| death | v2 倒下中段納入 | 140 | 使用者接受 |

結構：`actions/<動作>/{atlas,frames,preview,prompt,qc,source-mp4}`、`concept/`（定妝定版/候選/未採用修圖/padded輸入圖）、`preview/`（全動作展示一頁）、`scripts/`、根目錄 MP4對照表/決策紀錄/進度總覽。未採用 atlas 在各動作 `atlas/未採用保留/`。

## 遊戲整合
後續遊戲怎麼使用本交付包，見 [使用說明-遊戲整合.md](使用說明-遊戲整合.md)。
