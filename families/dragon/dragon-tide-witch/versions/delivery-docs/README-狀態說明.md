# 潮汐龍巫交付包（2027-01-02 完成版）

狀態：六支動作 6/6 完成，本地打包，未 commit/push。

| 動作 | 正式版 | 格數/ms | 驗收 |
|---|---|---|---|
| idle | v7 | 16格 88ms | 使用者定版 2027-01-02 |
| move-a | v2 循環修正版（walk，RUN 只適用後續新 move） | 16格 70ms | 循環接點量測 16→1 步幅僅大平均 0.7% |
| attack | composite v3 光球下移版＋projectile v3＋置中版＋body | 16格 70ms | 使用者確認光球高度可以 2027-01-02 |
| skill | composite＋effect＋置中版＋body | 16格 105ms | 後製完成 |
| racial | composite 未量化為主＋body＋glow | 16格 105ms | 使用者「完美」定版 2027-01-02 |
| death | 現版 | 16格 140ms | 太像睡覺但使用者算通過 2027-01-02，MP4 保留 |

結構：actions/<action>/{atlas,frames,preview,prompt,qc,source-mp4}、concept/（定妝 A3 採用，A/A2/A4/B 保留未採用；實際輸入圖-padded/ 為 move/attack/skill/death 實際 padded 輸入）、preview/（全動作展示一頁、定妝圖 A3、舊版未採納）、scripts/、MP4對照表.md、決策紀錄.md、進度總覽.md。
原則：不刪資源、不裁減畫質、未採用標明不冒充正式；quantized 光暈有色帶，特效/composite 遊戲請用未量化版。

## 遊戲整合
後續遊戲怎麼使用本交付包，見 [使用說明-遊戲整合.md](使用說明-遊戲整合.md)。
