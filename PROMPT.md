你要在 GitHub 專案 psplover16/skill_show 開發「怪物展示」，
成果之後要能直接給遊戲開發使用。

先讀 README.md、docs/STATUS.md、docs/SPEC.md、docs/SDD_WORKFLOW.md、
docs/SPRITE_PRODUCTION_QC_GUIDE.md（製作與驗收指南，必讀）、docs/QC_LOG.md、
monster-data/monsters.json，
家族設計照 docs/SDD_WORKFLOW.md 的點數制：變身算 2 點、原則上只有 BOSS 會變身；
變身的判定看有沒有變身動畫，只有觸發狀態、特效疊加或技能解鎖而沒有形態轉變動畫的（例如機械家族的過載），不算變身；
不會變身的 BOSS 用來取代變身 2 點的那 2 個技能，必須在滿足變身條件（例如 HP 低於 50%）之後才可以使用。
並開啟根目錄 index.html 看目前展示，圖集以分家族延遲載入方式放在 assets/；
單家族單檔展示頁在 showcase/（deepsea.html、dragon.html、goblin.html）。

目前進度（2026-12-18）：史萊姆、哥布林（膚色已統一 B 深綠、軍閥連續圖）、亡靈、惡魔、機械、
墮落精靈、吸血鬼、龍族（v2 整族重做完成）、深海的美術已完成，不要重做；
只在負責人明確要求修正時才改。已知瑕疵見 docs/QC_LOG.md。
尚未完成新版美術的家族，依序為：熔岩、虛空。
吸血鬼已定案正式取代獸人，獸人移除、不再開發。
各家族定案文件：docs/ELF_SDD_PLAN.md、docs/VAMPIRE_SDD_PLAN.md、docs/DRAGON_SDD_PLAN.md、
docs/DEEPSEA_SDD_PLAN.md、docs/GOBLIN_SKIN_SDD_PLAN.md，內含每隻點數組成、全部技能名稱與詳細、
美術要求與 Tasks。
戰鬥前提：玩家傷害手段近距離與遠距離都有，設計怪物行為與技能時必須同時考慮兩種打法，詳見 docs/SDD_WORKFLOW.md「戰鬥前提」。
家族主題色照 docs/SDD_WORKFLOW.md「家族主題色」區隔，不得與其他家族撞主色相
（熔岩：黑曜石黑灰岩殼＋熔岩橙黃裂紋、不出現正紅；虛空：近黑靛紫星雲＋銀白星光、不用洋紅）。

一次只做一個家族、逐隻做，我確認一隻再下一隻，不可量產充數。
開發照 SDD：先列全部 Tasks（一種怪物一個 Phase、一個動作一個 Task）給我確認，確認後才開發，
整家族一口氣完成、逐隻本地 commit，未經我指示不 push。
每隻至少包含靜態 8 格、移動 A／B／C 各 8 格、攻擊 8 格、種族技能 12 格、死亡 12 格；
遠距招式做三版（怪物動作版、投射物版、組合版）。
BOSS 或特殊怪物如有二階段、變身、拆解特效或發射物，先討論再製作。
規格與交付格式照 docs/SPEC.md；製作與驗收照 docs/SPRITE_PRODUCTION_QC_GUIDE.md
（洋紅底 sheet、定妝逐字重複、逐格寫死姿勢、連通元件歸格不用硬切、共用縮放、
框架錨點平移檢查修左右晃、左右手先定版、逐格 QC 不抽樣、誠實標註瑕疵、修正先討論）。
單一家族展示一律照墮落精靈家族展示的方式：用專案既有的 tools/build-<家族>-showcase.py 產生單檔展示頁（墮落精靈為範例），不要自創版式、不要每次重作展示頁；新家族仿照墮落精靈那支腳本新增。要看展示先開啟專案內已有的頁面；需要重做展示頁時先詢問負責人、經同意才做。

第一步先摘要你的理解、建議先做哪個家族、該家族 11 隻的計畫與待決事項
（給選項與建議），等我確認再開始。討論階段不直接改程式或美術。
