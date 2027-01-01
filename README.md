# skill_show — 遊戲怪物造型展示

2D Roguelike 槍戰打寶遊戲的怪物美術展示與圖集交付 repo。

## 目前進度（2026-12-18）
- **2027-01-01 20:28 最新交接：接手先讀 [`docs/HANDOVER_2027-01-01_2028.md`](docs/HANDOVER_2027-01-01_2028.md)**（精靈高等待重生＋未完成11支、防裁切、額度、認領、起始prompt）。
- **2027-01-01 交接：新遊戲美術後續製作請先讀 [`docs/HANDOVER_2027-01-01.md`](docs/HANDOVER_2027-01-01.md)**（已完成／待做全部／定版製作方法 v20＋銳化中／第一步先做一隻其他怪物走路給負責人確認）。
- 已完成美術：史萊姆、哥布林、亡靈、惡魔、機械、墮落精靈、吸血鬼、龍族（v2 整族重做完成）、深海（115 Tasks 完成，種族技能泡泡護盾）、熔岩、虛空（11 家族 112 種全數納入，含哥布林馴狼者定版取回、史萊姆程式繪製 SlimeArt）。
- 怪物展示：根目錄 `index.html`，分家族延遲載入，圖集在 `assets/`。
- 單檔展示頁（圖片內嵌、直接用瀏覽器開啟即可看，不需 server）：[史萊姆](showcase/slime.html)、[深海](showcase/deepsea.html)、[龍族](showcase/dragon.html)、[哥布林](showcase/goblin.html)、[熔岩](showcase/lava.html)、[虛空](showcase/void.html)。有新／舊兩版模型的怪物兩版都保留，新版標「新版（建議選用）」排前並加徽章，舊版標「舊版（保留參考）」，請選用新版。
- 全部家族完成；虛空待逐隻驗收與移動定版（見 docs/STATUS.md）。
- 吸血鬼已定案正式取代獸人，獸人移除、不再開發。
- 墮落精靈與吸血鬼已完成，技能詳細、美術要求與全部 Tasks 見 `docs/ELF_SDD_PLAN.md`、`docs/VAMPIRE_SDD_PLAN.md`。
- 已完成家族不要重做；只在負責人明確要求修正時才改。

## 新協作者快速接手（3 步）
1. Clone 本 repo，用 Muse 開啟。
2. 把 `PROMPT.md` 整段貼給你的 Muse。
3. 先開啟根目錄 `index.html` 看目前展示，再讀 `docs/STATUS.md` 與 `docs/SPEC.md`，摘要理解與下一個家族計畫，等負責人確認再開始。

## 目錄
- `PROMPT.md` — 貼給 Muse 的起始 prompt
- `docs/STATUS.md` — 目前進度、已完成／待做家族與重要定版事項
- `docs/SPEC.md` — 美術規格、交付格式、檢查清單（必讀）
- `docs/SDD_WORKFLOW.md` — SDD 開發流程與家族設計點數制（必讀，含變身算 2 點、不變身 BOSS 的替代技能須滿足變身條件後才能使用）
- `docs/SPRITE_PRODUCTION_QC_GUIDE.md` — Sprite 製作與驗收指南（必讀）：生成管線、定位框架、框架錨點平移驗收、逐格 QC 清單、修正流程，所有協作者照此製作與驗收
- `docs/ELF_SDD_PLAN.md` — 墮落精靈家族定案：每隻點數組成、27 個具名能力的技能詳細與美術要求、123 個 Tasks
- `docs/VAMPIRE_SDD_PLAN.md` — 吸血鬼家族定案：每隻點數組成、26 個具名能力的技能詳細與美術要求、107 個 Tasks
- `docs/亡靈死亡復活動畫串接規格.md` — 亡靈死亡／復活拆分與播放時間
- `monster-data/monsters.json` — 全部家族怪物名單（id/名稱/角色/強弱）
- `index.html` + `assets/` — 目前怪物展示（延遲載入版）
- `showcase/` — 單家族單檔展示頁（圖片內嵌）：`slime.html`、`deepsea.html`、`dragon.html`、`goblin.html`、`lava.html`、`void.html`，clone 後直接開啟；由 `tools/build-<家族>-showcase.py` 產生，更新圖集後重跑 builder 並覆寫此處
- `families/<family>/<monster-id>/` — 各家族原始交付（圖集、monster.json、對照圖與候選版本）
- `docs/專案架構.md` — 專案架構與分類（遊戲用／原檔／中間產物，2027-01-02 麗瓊交付整理）
- `archive/liqiong-20270102/` — 2027-01-02 麗瓊交付全部原檔與中間產物封存（不刪除，索引見該目錄 README）
- `archive/jiutao-20270102/` — 2027-01-02 九濤交接全部原檔與中間產物封存（不刪除，索引見該目錄 README）
- `docs/交付規範.md` — 交付規範（必讀）：source MP4／腳本／prompt／定妝輸入圖／metadata 決策紀錄／進度總覽必須一併交付
- `tools/` — 圖集製作與檢查工具範本；單一家族展示頁用 `tools/build-<家族>-showcase.py` 產生（墮落精靈為範例，見 `docs/SDD_WORKFLOW.md`），不要自創版式或每次重作

## 規則摘要
一次一個家族、逐隻做、確認一隻再下一隻；每格 384；
靜態 8 格、移動 A／B／C 各 8 格、攻擊 8 格、種族技能 12 格、死亡 12 格；
逐格整體檢查不抽樣；成果要能直接給遊戲開發使用（圖集 + JSON 接觸格）。
未被選到的候選版本保留在 GitHub，不可刪除；展示只放已選版本。
