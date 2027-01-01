# 潮汐龍巫 idle A3 版 — 阻塞紀錄（2027-01-02）

- 狀態：未生成。執行 subagent session 載入 media 命名空間後僅有 image_gen 與 generate_icon，無影片生成函數（依 ~/docs/media.md：函數缺席即此 session 無法生成影片）。
- 非影片小時上限：未送出任何影片生成請求，額度未消耗；未重複請求、未以靜圖/姿勢表替代。
- 定妝輸入：~/workspace/your_files/潮汐龍巫-定妝圖-A3.png，1024×1024，角色 bbox 128,66–802,961，內容 675×896，邊距 L128/T66/R221/B62（run-sandboxed 執行 qc/analyze_input_a3.py 量測）。
- 已備：prompt/prompt-idle-a3-take1.txt（逐字 prompt：尾巴下背往後拖、尾尖腳跟後方左下、全程在後不繞前不碰法杖不穿袍；珍珠珊瑚法杖怪物自身右手持握；非常慢、禁動態模糊、固定鏡頭、朝右側面全身、純洋紅 #FF00FF、無地面陰影文字第二角色音樂人聲；龍角/髮尾/袍襬/尾鰭/法杖頂與尾端/手腳全程入畫不碰邊；雙腳不動呼吸循環）。
- 目錄已建：actions/idle/a3/{source,frames-source96,frames,atlas,qc,prompt}。舊 idle（尾巴繞前）原檔未覆蓋未刪除；your_files 預覽 GIF/連續圖未更新（仍舊版）；未更新全套展示/zip，未 push families/。
- 後續：由具影片工具的 agent 以該 prompt + A3 定妝圖圖生影片（約4秒 720×720 24fps 約96格），MP4 放 a3/source/ 後再後製：96格逐格查碰邊（碰邊整支不合格）、抽8格循環均勻選格、384×384 基準 y=374 邊距≥25px（底邊例外）、內容高約335-345px、洋紅去背 despill、UnsharpMask r2/p150/t1 只套RGB保留alpha、atlas 3072×384+quantized、175ms/格GIF、連續圖、QC json/csv；逐格目視查尾巴在後/臉完整/法杖右手；更新 your_files/潮汐龍巫-idle-預覽.gif 與 -連續圖.jpg。遇影片小時上限立刻停、誠實回報。

> 補正（2027-01-02）：實際額度原因以同目錄 status-blocked-video-limit.md 為準（idle weekly budget / move-a hourly limit / attack 因額度未送出）；本檔「無影片函數」紀錄保留存檔，不再作為狀態依據。
