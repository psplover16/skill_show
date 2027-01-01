# 潮汐龍巫 move-a 移動 A3 — A3待補（影片額度）狀態（2027-01-02）

- 狀態：**未生成（A3待補，影片額度）**。無 A3 MP4、無 A3 atlas/GIF/連續圖，不得冒充完成。
- 實際額度原因（補正）：送出後被擋，錯誤 `video_hourly_limit_exceeded`（每小時上限）。先前 status-blocked-no-video-tool.md 記「session 無影片函數、非額度」與實際額度原因不符，以本檔為準；舊檔保留存檔不刪。
- 定妝輸入：~/workspace/your_files/潮汐龍巫-定妝圖-A3.png（尾巴身後、尾尖腳跟後、法杖右手）。
- 已備逐字英文 prompt：../prompt/prompt-move-a-a3-take1.txt
- 預定規格：8格 140ms/格循環，atlas 3072×384 + quantized；內容高目標 335-345px。
- 動作/後製要點：原地朝右步態循環兩次、身體不橫移、法杖右手直立不斜傾杖尾不貼腳；抽8格步態循環均勻選格。

後製規格（影片取得後才執行，現未執行）：
- 圖生影片：以 ~/workspace/your_files/潮汐龍巫-定妝圖-A3.png 為輸入圖 + prompt/ 逐字英文 prompt，約4秒 720×720 24fps 約96格；非常慢、禁動態模糊、固定鏡頭、朝右側面全身、純洋紅 #FF00FF、無地面/陰影/文字/第二角色/音樂；同一漂亮臉；法杖右手不換手（death 掉落例外見下）；尾巴全程身體後方、尾尖腳跟後、不繞前、不碰法杖、不穿袍；尖端完整不碰邊。
- 96格逐格查碰邊：任一格角色/法杖/髮尾/尾鰭碰邊或被裁切，整支不合格，須重生或退回，不可硬裁。
- 抽格後單格 384×384，基準 y=374，邊距≥25px（底邊例外），內容高目標 335-345px。
- 洋紅去背 + despill；UnsharpMask radius=2 / percent=150 / threshold=1，只套 RGB、保留 alpha。
- 逐格目視查：尾巴在身體後方、臉完整同一張臉、法杖在右手不換手（death 掉落後查不換手且留地面）。
- 生成檔案（MP4/影格）解析與後製腳本一律以 run-sandboxed 執行。
- 未生成前不得產出或宣稱 atlas/GIF/連續圖完成；舊版素材不得冒充 A3 成果。

- 目錄：actions/move-a/a3/{source,frames-source96,frames,atlas,qc,prompt}（空目錄待影片取得後填入）。
- 未 push families/。
