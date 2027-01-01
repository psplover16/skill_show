# 潮汐龍巫 skill 潮汐龍息 A3 — A3待補（影片額度）狀態（2027-01-02）

- 狀態：**未生成（A3待補，影片額度）**。無 A3 MP4、無 A3 atlas/GIF/連續圖，不得冒充完成。
- 未生成原因：影片額度受限（idle: `video_daily_budget_exhausted` weekly；move-a: `video_hourly_limit_exceeded`），本支未生成、無 MP4/atlas/GIF/連續圖。不以靜圖/姿勢表替代。
- 定妝輸入：~/workspace/your_files/潮汐龍巫-定妝圖-A3.png（尾巴身後、尾尖腳跟後、法杖右手）。
- 已備逐字英文 prompt：../prompt/prompt-skill-a3-take1.txt
- 預定規格：16格 105ms/格，atlas 6144×384 + quantized（本體/特效/合成三版）；內容高目標 335-345px。
- 動作/後製要點：蓄力舉杖→法杖指向右前釋放向前直線水柱+水彈；本體影片不烘焙大特效，僅杖尖小水光。特效後製另拆三版：(1)本體版 6144×384+quantized；(2)特效版（向前直線水柱+水彈，透明底同尺寸同格序，依實際杖尖位置對齊，右邊距≥25）；(3)合成版（本體+特效同格疊合）6144×384+quantized。GIF/連續圖以合成版為準並註明三版。

後製規格（影片取得後才執行，現未執行）：
- 圖生影片：以 ~/workspace/your_files/潮汐龍巫-定妝圖-A3.png 為輸入圖 + prompt/ 逐字英文 prompt，約4秒 720×720 24fps 約96格；非常慢、禁動態模糊、固定鏡頭、朝右側面全身、純洋紅 #FF00FF、無地面/陰影/文字/第二角色/音樂；同一漂亮臉；法杖右手不換手（death 掉落例外見下）；尾巴全程身體後方、尾尖腳跟後、不繞前、不碰法杖、不穿袍；尖端完整不碰邊。
- 96格逐格查碰邊：任一格角色/法杖/髮尾/尾鰭碰邊或被裁切，整支不合格，須重生或退回，不可硬裁。
- 抽格後單格 384×384，基準 y=374，邊距≥25px（底邊例外），內容高目標 335-345px。
- 洋紅去背 + despill；UnsharpMask radius=2 / percent=150 / threshold=1，只套 RGB、保留 alpha。
- 逐格目視查：尾巴在身體後方、臉完整同一張臉、法杖在右手不換手（death 掉落後查不換手且留地面）。
- 生成檔案（MP4/影格）解析與後製腳本一律以 run-sandboxed 執行。
- 未生成前不得產出或宣稱 atlas/GIF/連續圖完成；舊版素材不得冒充 A3 成果。

- 目錄：actions/skill/a3/{source,frames-source96,frames,atlas,qc,prompt}（空目錄待影片取得後填入）。
- 未 push families/。
