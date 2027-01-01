# skill_show 全內容包交接（文兵方，2027-01-02）

麗瓊要求：全部生成的東西打包 2 zip，一包 MP4、一包其他內容（圖集/GIF/展示頁/monster.json/QC/交接文件，不只採用版）。
範圍：潮月 attack 三版/skill/海浪完整+A/B/C/death、影豹 attack/death、馴獸師普攻短鞭、古樹 death，全部 16 格。
血月 death、馴獸師 death 改交林俊孝，不在本包（我方 7 天影片額度用完）。

內容包結構：
- repo/：依 repo 相對路徑的新增/修改檔（圖集 .png.b64、monster.json、展示頁），解壓後覆蓋至 repo
- work/：各動作產出（圖集 PNG、GIF、預覽、QC、展示頁副本、輸入圖、build 腳本），含未採用/舊版留檔
- HANDOVER_*.md：各包交接文件（刪除清單、建議 commit、檢查方式）

刪除清單（上傳者手動 git rm）：
- families/elf/elf-tide-maiden/atlas-attack-3072x384.png.b64
- families/elf/elf-tide-maiden/atlas-attack-body-3072x384.png.b64
- families/elf/elf-tide-maiden/atlas-attack-combined-3072x384.png.b64
- families/elf/elf-tide-maiden/atlas-projectile-waterball-3072x384.png.b64
- families/elf/elf-tide-maiden/atlas-skill-4608x384.png.b64
- families/elf/elf-panther-tamer/atlas-attack-3072x384.png.b64

MP4 包：全部 take（含未採用留檔），檔名標 adopted/rejected 或 take 編號，採用版見各交接文件。
需同步更新：CLAIM_BOARD/STATUS/美術進度/總清單/QC_LOG 標記上述完成 16 格。
