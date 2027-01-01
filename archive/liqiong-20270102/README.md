# 麗瓊交付封存索引（2027-01-02）

Lin 指示：麗瓊給的東西全部保存，不刪除、不裁減、不破壞畫質；
正式素材進 `families/`，中間產物／廢棄／沒用素材放本目錄。
整體架構見 `docs/專案架構.md`。本目錄共 648 檔、約 329MB（初步整理，Lin 之後自行檢查）。

## 簽收盤點（2027-01-02，SHA256 已核對）

| 交付項 | 大小 | 解壓後 |
|---|---:|---|
| tamer-knife-attack-atlas-3072x384.png＋.gif（短刀普攻，正式） | 110K＋112K | `loose/` |
| 交接文件-給林俊孝.md | 12K | `loose/` |
| skill_show_all_content_20270102.zip（文兵內容包） | 56M | 138 檔，`source-packages/skill_show_all_content_20270102/` |
| skill_show_all_mp4_20270102.zip（文兵 MP4 包） | 35M | 13 支，`source-packages/skill_show_all_mp4_20270102/` |
| muse-all-mp4.zip（麗瓊方採用版 MP4） | 18M | 5 支，`source-packages/muse-all-mp4/` |
| muse-all-other.zip（麗瓊方其他全部） | 132M | 456 檔，`source-packages/muse-all-other/` |
| muse-all-mp4-supplement.zip（淘汰版＋重複副本） | 78M | 23 支，`source-packages/muse-all-mp4-supplement/` |

原始 zip 本身不入 repo（單包最大 132M 超 GitHub 單檔 100MB 上限），
內容逐檔解壓原樣保存於 `source-packages/`，無單檔超過 50MB。
`inventory.json` 是五包的檔名／大小盤點清單。

## 分類

### 正式素材原檔（已整合進 families/，此處保留原圖）
- 短刀普攻 PNG／GIF：`loose/`（families 內為原圖無損 base64＋GIF 複本）
- 文兵正式圖集 .b64／monster.json／展示頁：`source-packages/skill_show_all_content_20270102/repo/`
  （潮月 attack 三版／skill／海浪完整+A/B/C／death、影豹 attack／death、
  馴獸師短鞭普攻、古樹 death）
- 麗瓊方正式圖集 PNG（未量化原圖＋quantized）：`source-packages/muse-all-other/skill-show-work/`
  血月 attack-v3/out16（普攻定版）、attack-v2/out16（普攻2 保留）、skill-v2/out（技能待確認）、
  古樹 skill-ring/out＋out-split（回復圈＋本體／特效拆分）、skill-v4/out（前一版 -(2) 保留）
- 採用版來源 MP4：`source-packages/muse-all-mp4/` 5 支；
  文兵採用 take 在 `source-packages/skill_show_all_mp4_20270102/`（檔名無 rejected 者）

### 中間產物（製作過程，保留追溯）
- 逐格 frames、GIF、標格圖、QC JSON、輸入圖、build 腳本（只讀不執行）：
  `source-packages/muse-all-other/skill-show-work/`、`source-packages/skill_show_all_content_20270102/work/`
- 舊版展示頁與進度文件：`source-packages/muse-all-other/your_files/`、
  文兵 work 各目錄 showcase 副本、交接文件 5 份

### 中間過程／未採納（僅留檔，不要當採納版整合）
- `source-packages/muse-all-mp4-supplement/` 全部 23 支（淘汰版＋重複副本）
- 文兵未採用 take：tamer-whip take1/take2-rejected、tide-attack take3/take4、
  tide-death take1-rejected、tree-death take1-rejected
- 血月／古樹舊 8／12 格圖集與 deliver-other 舊交付：muse-all-other 內 attack-v2/out、attack-v3/out、deliver-other/
- `superseded-repo/`：被 16 格版取代的 repo 舊圖集 8 檔（潮月 5、馴獸師彎刀普攻、
  血月舊普攻、古樹舊技能），保留原 repo 相對路徑

## 注意
- 本目錄所有檔案原樣保存：未裁切、未縮放、未重新壓縮、未再量化、未轉檔。
- 腳本（.py）只讀不執行；重跑前先審查。
- 正式版位置與狀態以 `families/elf/*/monster.json` 與 `docs/專案架構.md` 為準。
