# skill_show — 遊戲怪物造型展示

2D Roguelike 槍戰打寶遊戲的怪物美術展示與圖集交付 repo。
哥布林家族 11 隻已完成（基準），後續由協作者用 Muse 開發其他家族：
亡靈、惡魔、機械、獸人、墮落精靈、龍族、深海、熔岩、虛空（每家族 11 隻）。

## 朋友快速接手（3 步）
1. Clone 本 repo，用 Muse 開啟。
2. 把 `PROMPT.md` 整段貼給你的 Muse。
3. 你的 Muse 會先執行 `python3 tools/decode-assets.py` 還原哥布林圖集 PNG，
   再讀規格與怪物名單，摘要理解與第一個家族計畫，等你確認再開始。

## 目錄
- `PROMPT.md` — 貼給 Muse 的起始 prompt
- `docs/SPEC.md` — 美術規格、交付格式、檢查清單（必讀）
- `monster-data/monsters.json` — 全部家族怪物名單（id/名稱/角色/強弱）
- `examples/goblin-knife/` — 已完成範例的 JSON 說明格式
- `tools/` — 圖集製作與檢查工具範本
- `families/goblin/` — 哥布林基準圖集（.png.b64，decode-assets.py 還原成 PNG）
- `families/<family>/<monster-id>/` — 各家族交付（圖集 PNG + monster.json + 對照圖）

## 規則摘要
一次一個家族、逐隻做、確認一隻再下一隻；每格 384、四動作
（靜態8格/移動8格/攻擊8格/種族技能12格）；逐格整體檢查不抽樣；
成果要能直接給遊戲開發使用（圖集+JSON 接觸格）。
