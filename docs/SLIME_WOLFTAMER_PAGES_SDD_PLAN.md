# 馴狼者／史萊姆納入＋GitHub Pages 新舊版標示 SDD 計畫（2026-12-25 作者裁決版）

> 狀態：作者已裁決並核准施工（取代原提案與文末待確認問題）；本地施工、未 push，
> 等作者指示才 push。
> 依據：`docs/STATUS.md`、`docs/SDD_WORKFLOW.md`、`docs/SPRITE_PRODUCTION_QC_GUIDE.md`
> （含作者四規則、展示頁抓 bug 標準）、`docs/REGEN_SDD_PLAN.md`、
> `docs/REGEN_HANDOVER_2026-12-23.md`、`docs/GOBLIN_SKIN_SDD_PLAN.md`。
> 背景：本專案是給遊戲用的怪物素材庫，112 種每一隻 sprite 都要完整收在專案內；
> 目前哥布林馴狼者有名單缺素材、史萊姆 2 種只在遊戲端、Pages 展示也缺這 3 隻。

## 作者裁決（2026-12-25，定案）

1. **馴狼者取回 `tamer2`，不新做**：取回既有 tamer2 素材納入專案，
   不重新生成馴狼者動作圖；原提案的造型／左右手／點數新做設計作廢。
2. **史萊姆沿用最新版技能、綠色配色、程式繪製，不改提案**：
   小史萊姆與史萊姆王沿用最新版技能定義與綠色配色，以程式繪製產出，
   不另改技能提案內容；原提案的水藍綠配色與新技能設計作廢。
3. **原圖不動，靠 SCALE 展示 384**：既有原圖檔案不修改、不重切；
   展示頁以 SCALE 縮放至 384 格呈現，格子規格問題以此定案。
4. **新舊標示 index＋showcase 同步**：新舊版標示不只做 Pages 主展示
   `index.html`，`showcase/` 單家族單檔同步標示，兩處一致。
5. **做完自我測試展示頁資源載入**：施工完成後自行測試展示頁
   （index＋showcase）資源載入，確認條目圖集都載得到、無破圖，才算完成，
   不讓作者當 QC。
6. **`monsters.json` 一併修**：獸人段換吸血鬼 11 隻（見下，已完成）。

## 現況盤點（2026-12-25 唯讀核對，遠端 fe9a2ef3）

- `monster-data/monsters.json`：哥布林馴狼者 `goblin7`／lesser（中等）／charger；
  小史萊姆 `J`／weak／melee；史萊姆王 `甲`／boss。名單只有 id／name／role／tier，無技能定義。
- `families/goblin/` 只有 10 隻目錄，缺馴狼者；`families/` 無 slime 目錄。
  馴狼者依裁決 1 取回既有 `tamer2` 納入，不新做。
- 史萊姆：STATUS 寫「已套入遊戲並確認」、SPEC 寫「已完成，不要重做」，
  但 repo 內無 families 目錄、無 assets、index／showcase 無條目。
  依裁決 2 沿用最新版技能、綠色配色、程式繪製納入。
- Pages 展示：根目錄 `index.html`（CATALOG 129 條目）＋ `assets/monsters/*.js` 延遲載入；
  單家族單檔在 `showcase/`（goblin／lava／void 等，lava／void 單檔未標新舊）。
  index 已有 regen 新版條目 11 隻（熔岩 5：炎魔將軍、熔岩魔神、灰燼小鬼、熔岩衛士、
  黑曜騎士；虛空 6：暗星騎士、虛空君王、虛空行者、虛空守衛、裂隙射手、虛空吞噬者），
  現行命名「(舊)」在前、「(新)」在後，無建議選用標示。
  注意：熔火射手 regen 條目在 index 缺失，且 `lava-archer`、`lava-obsidian-knight`
  slug 各重複出現兩次，需一併盤點修正。
- ~~`monsters.json` 與實際名單不一致：有獸人 11 隻、無吸血鬼~~
  已依裁決 6 修正（見 Tasks T1）。

## 執行原則

- 原圖不動：既有圖檔不修改、不重切，展示靠 SCALE 縮放至 384（裁決 3）。
- 新舊兩版都保留不刪：新版標「新版（建議選用）」排在舊版之前並預設選取、
  加明顯徽章樣式；舊版標「舊版（保留參考）」。
- index 與 showcase 標示同步（裁決 4），含熔火射手 regen 補登與 slug 重複修正。
- 驗收照 QC 指南逐格檢查與展示頁抓 bug 標準（384 原尺寸、格數顯示、重新播放、
  秒數輸入、複製全部秒數、窄面板不裁切、新檔名避快取、禁止整檔文字替換 base64）；
  完成後自我測試展示頁資源載入（裁決 5），不合格先修好再回報，
  瑕疵標怪物／動作／格／播放現象＋逐格圖標紅。
- 本地逐項 commit，未經作者指示不 push；push 前先 dry-run 回報變更清單。

## Tasks（實際執行清單）

狀態標示：✅ 已完成／🔄 進行中／⬜ 待執行（狀態截至 2026-12-25 本檔 commit 時）

- ✅ T1 `monster-data/monsters.json` 獸人段換吸血鬼 11 隻：key 改 `vampire`，
  位置在 mech 後、elf 前（原 orc 位置）；依 `families/vampire/*/monster.json`
  的 id／name／role／tier 填入血僕 `vamp1` … 吸血鬼君王 `vamp11`
  （tier：weak×4／lesser×4／strong×2／boss×1）；已驗證總數 112、
  無 `orc`、含 `vampire`。本地 commit `d20f6cd`。
- ✅ T2 本計畫依作者裁決修正：馴狼者取回 tamer2 不新做、史萊姆沿用最新版技能
  綠色配色程式繪製不改提案、原圖不動靠 SCALE 展示 384、新舊標示
  index＋showcase 同步、做完自我測試展示頁資源載入、monsters.json 一併修；
  Tasks 改為本實際執行清單並標狀態。本地 commit（本檔）。
- ✅ T3 馴狼者取回 `tamer2` 素材納入 `families/goblin/`（對應 `goblin7`），
  補 monster.json 與圖集條目，不新做動作圖；逐格 QC 後本地 commit。
  已完成：commit `1517150`（gob-wolf-tamer2 六支圖集原樣＋monster.json＋assets）。
- ✅ T4 史萊姆 2 隻（小史萊姆 `J`、史萊姆王 `甲`）沿用最新版技能、綠色配色、
  程式繪製納入 `families/slime/`，補 monster.json；逐格 QC 後本地 commit。
  已完成：commit `a246c26`（SlimeArt 程式繪製綠色定版原樣＋兩隻 monster.json）。
- ✅ T5 index 新增馴狼者、小史萊姆、史萊姆王條目（assets/monsters 延遲載入檔
  同步產生），家族分組正確（哥布林補第 11 隻、新增史萊姆家族）；
  原圖不動，展示靠 SCALE 縮放至 384。
- ✅ T6 新舊版標示（index）：有 regen 新版的怪物改名「新版（建議選用）」
  排在舊版之前並預設選取、加徽章樣式，舊版改名「舊版（保留參考）」；
  含熔火射手 regen 補登與 `lava-archer`、`lava-obsidian-knight` slug 重複修正。
- ✅ T7 新舊版標示（showcase 同步）：重建 showcase/goblin.html（含馴狼者）、
  新增 showcase/slime.html，lava／void 等單檔同步新舊標示，與 index 一致。
  進行中：lava／void 單檔已同步，commit `49a94ee`；goblin／slime 單檔待補。
- ✅ T8 文件同步：README 展示連結與進度、STATUS 史萊姆與馴狼者狀態更新、
  QC_LOG 記錄本批驗收量測與已知瑕疵。
- ✅ T9 自我測試展示頁資源載入：實際開啟 index 與 showcase 各單檔，
  驗證新條目、新舊標示與全部圖集資源載入無破圖，照抓 bug 標準逐項檢查；
  不合格修好重測，通過才回報完成。
- ⬜ T10 Push dry-run 回報變更清單，等作者指示才 push；push 後實測
  GitHub Pages 回報。
