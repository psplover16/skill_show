# 潮汐龍巫 attack A3 遠程水彈 — 狀態紀錄（2027-01-02）

- 狀態：本體影片未生成。本 subagent session 的 media 命名空間僅有 image_gen 與 generate_icon，無影片生成函數（依 ~/docs/media.md：函數缺席即此 session 無法生成影片）。
- 非影片小時上限：未送出任何影片生成請求，額度未消耗。不重複、不以靜圖/姿勢表替代。
- 定妝已目視確認：~/workspace/your_files/潮汐龍巫-定妝圖-A3.png，法杖在她自身右手（畫面右側），尾巴在身體後方、尾尖在腳跟後方左下，臉為右側面。
- 已備逐字 prompt：prompt/prompt-attack-a3-take1.txt（輸入圖用 A3 定妝圖；約4秒 720×720 24fps、非常慢禁動態模糊、固定鏡頭朝右側面全身、純洋紅底、法杖右手不換手、尾巴全程身體後方不繞前不碰法杖不穿袍、尖端不碰邊；待機→蓄力法杖後收/舉起→約50%法杖指向右前方釋放並短暫定格→收招回待機；明寫不烘焙大型水特效/水彈/水柱，僅杖尖小水光與小水珠）。
- 已備投射物預備版（程序繪製）：projectile/ 內 16 格透明圖集 6144×384 + quantized、逐格圖、連續圖、GIF（70ms/格）、make_projectile.py、projectile-meta.json。時序：第1-2格空、第3-7格杖尖凝聚小水珠漸大、第8格發射完整水彈、第9-16格向右飛行拖尾衰減；第16格右邊距 43px（≥25）。發射點預設 (250,145) 為假設值，本體完成後依實際杖尖位置改 make_projectile.py 的 START_X/START_Y 重跑對齊；此預備版不冒充完成交付。
- 後續（具影片工具的 agent）：以 A3 定妝圖 + 上述 prompt 圖生影片，MP4 存 source/（新版放 a3/，不覆蓋舊檔）；拿到後交回後製：96格逐格查碰邊、本體抽16格（發射=第8格）、三版圖集（本體/投射物/合成）各 6144×384 + quantized、384格基準 y=374 邊距≥25（底邊例外）、despill、UnsharpMask r2/p150/t1、70ms/格、內容高對齊 idle 約335-345、本體左置留右側飛行空間；逐格查尾巴在後/臉完整/法杖右手；GIF合成預覽、合成連續圖、投射物連續圖、QC、prompt 存檔；生成檔解析用 run-sandboxed；更新 your_files/潮汐龍巫-attack-預覽.gif、-連續圖.jpg、-投射物連續圖.jpg；不更新全套展示/zip、不 push families/。
- 若模型自加水彈烘焙進本體：後製本體版需說明/處理，合成版可利用（或改用程序投射物覆蓋對齊）。
- your_files 的 attack 三檔尚未更新（本體未成功，不冒充完成）。

> 補正（2027-01-02）：實際額度原因以同目錄 status-blocked-video-limit.md 為準（idle weekly budget / move-a hourly limit / attack 因額度未送出）；本檔「無影片函數」紀錄保留存檔，不再作為狀態依據。
