# archive/jiutao-20270102 — 九濤交接原檔與中間產物封存

2027-01-02 九濤完整交接（後續由 Lin 找其他人接手，九濤不再續做），
Lin 接受檔案並指示大整理整合。全部保存、不刪除、不裁減、不縮放、
不重新壓縮／不再量化；包內腳本只讀未執行。分類索引見本檔與
`inventory.json`（741 檔、約 239MB，含本 README 與 inventory 以外全部檔案雜湊）。

## 結構

- `source-packages/`：五個交付 zip 解壓原樣逐檔保存（原 zip 未入 repo，
  內容無刪減）：
  - `elf-blood-berserker-death-delivery/`（32 檔）血月 death：Take2 採用、
    Take1 右緣碰邊未採納在 intermediate。
  - `影豹馴獸師-death-交付包/`（37 檔）馴獸師 death 短刀版。
  - `岩甲地龍-全套交付包/`（251 檔）岩甲地龍全套，含未採納 take、
    skill 備案、定妝 A 選定／B 保留。
  - `潮汐龍巫-全套交付包/`（149 檔）潮汐龍巫：A3 六支 prompt／狀態檔
    （0/6 未生成）、投射物預備版、舊 A 版 idle/move-a/racial 未採納保留。
  - `skill-show-不可取代素材交接包/`（251 檔）21 支去重 source MP4、
    腳本、prompt、定妝／輸入圖、metadata／決策紀錄、總覽與交付規範。
- `source-packages/skill-show-全部動作GIF預覽/`（13 支 GIF）：岩甲地龍 8 支
  （含 skill v4 未採納、備案、選擇主版）、潮汐龍巫舊版 idle/move-a/racial
  （未採納，勿當正式）、馴獸師 death、血月 death。正式版以交接總覽
  版本取捨與 families/ 正式目錄為準，GIF 僅預覽核對。
- `loose/`：散件原樣（Take2 MP4、preview GIF、交接總覽、交付規範、
  三張展示 HTML、潮汐定妝 A3 PNG、任務說明兩版）。
- `inventory.json`：封存檔清單（路徑／bytes／sha256）。

## 正式版位置（不要誤用封存版）

- 血月 death、馴獸師 death：`families/elf/elf-blood-berserker/`、
  `families/elf/elf-panther-tamer/` 的 `atlas-death-6144x384.png.b64`
  （包內 quantized PNG 原樣 base64）。
- 岩甲地龍全套：`families/dragon/dragon-rock-armor/`（10 動作含 skill
  主版拆分與備案保留）。
- 潮汐龍巫：`families/dragon/dragon-tide-witch/` 只有定妝 A3 與投射物
  預備版，六支動作未完成，勿當正式完成；舊版未採納只在本封存。
- 展示頁：`docs/showcase-20270101/` 血月／馴獸師（各 6 招）、
  `dragon-rock-armor.html`（10 卡）、`dragon-tide-witch.html`（未完成標示）。

## 待接手

潮汐龍巫 A3 六支（prompt 在封存包 actions/*/a3/，順序
idle→move-a→attack→skill→racial→death）、森語龍祭司、夜翼龍刺未開始、
吸血鬼高等 4 隻等 Lin 決策。交付照 `docs/交付規範.md`。

更正註記（2027-01-02 肥龜秘書同步擴大定案）：所有動作一律
16 格，不再逐支確認；idle 16 格（atlas 6144x384）；move-a 16 格、
70ms/格、總長1.12秒（不是原規格8格）；attack 70ms/格、skill
105ms/格、death 140ms/格維持。執行範圍已定：潮汐龍巫A3六支與
後續接手動作先照16格執行；已完成舊素材是否回頭重做待對方
確認，先不要動舊素材。封存包內九濤原檔原樣不改，以本註記與
正式文件為準。
