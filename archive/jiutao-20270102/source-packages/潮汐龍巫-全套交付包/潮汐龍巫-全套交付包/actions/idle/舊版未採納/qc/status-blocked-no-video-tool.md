# 潮汐龍巫 idle — 阻塞紀錄（2027-01-02）

- 狀態：未生成。執行 subagent session 的 media 命名空間僅有 image_gen 與 generate_icon，無影片生成函數（依 ~/docs/media.md：函數缺席即此 session 無法生成影片）。
- 非影片小時上限：未送出任何影片生成請求，額度未消耗。
- 未以姿勢表或靜圖替代，未產出 MP4／atlas／GIF／連續圖。
- 已備：prompt/prompt-idle-take1.txt（逐字 prompt，輸入圖 ~/workspace/your_files/潮汐龍巫-定妝圖-A.png，1024×1024，角色 bbox 226,64–802,961，內容 577×898，邊距 L226/T64/R221/B62）。
- 後續：由具影片工具的 agent 以該 prompt 圖生影片（約4秒 720×720 24fps 約96格），拿到 MP4 後先目視驗收造型／法杖右手／碰邊，再依任務後製：96格逐格查碰邊、抽8格、384×384 基準 y=374 邊距≥25px（底邊例外）、洋紅去背 despill、UnsharpMask r2/p150/t1 RGB 保留 alpha、atlas 3072×384 + quantized、同 scale、175ms/格循環；記錄內容寬高供其他動作對齊。產出 your_files/潮汐龍巫-idle-預覽.gif 與 your_files/潮汐龍巫-idle-連續圖.jpg。不合格最多重生一次（共2次生成）。
