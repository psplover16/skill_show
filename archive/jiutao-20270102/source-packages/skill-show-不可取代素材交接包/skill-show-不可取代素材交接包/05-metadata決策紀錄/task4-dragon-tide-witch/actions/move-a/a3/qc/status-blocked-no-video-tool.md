# 潮汐龍巫 A3 版 move-a — 阻塞紀錄（2027-01-02）

- 狀態：未生成。執行 subagent session 的 media 命名空間僅有 image_gen 與 generate_icon，無影片生成函數（依 ~/docs/media.md：函數缺席即此 session 無法生成影片）。非影片小時上限：未送出任何影片生成請求，額度未消耗。不重複請求、不以姿勢表或靜圖替代。
- 舊 move-a 未採納版保留在 actions/move-a/ 原檔，未覆蓋、未刪除；your_files/潮汐龍巫-move-a-預覽.gif 與 -連續圖.jpg 未更新（仍為舊版）；未更新全套展示/zip，未 push families/。
- 定妝輸入：~/workspace/your_files/潮汐龍巫-定妝圖-A3.png，1024×1024，目視確認：尾巴自下背往後拖、尾尖在腳跟後方左下、法杖右手持握、朝右側面全身、純洋紅底。量測（run-sandboxed）：角色 bbox 128,66–802,961，內容 675×896，邊距 L128/T66/R221/B62。
- 已備：a3/prompt/prompt-move-a-a3-take1.txt（逐字 prompt，含尾巴全程身體後方、尾尖腳跟後左下、不繞前不碰法杖不穿袍；法杖右手直立穩定不斜傾、杖尾不貼腳；原地循環行走朝右、雙腿交替可讀、袍襬髮尾尾尖隨步搖曳、身體不橫移、循環接回首格；非常慢、禁動態模糊、固定鏡頭、純洋紅底、無地面陰影文字第二角色音樂人聲；龍角髮尾袍襬尾鰭法杖手腳完整入畫不碰邊）。
- 目錄已建：actions/move-a/a3/{source,frames-source96,frames,atlas,qc,prompt}。
- 後續（具影片工具的 agent 接手）：以該 prompt + A3 定妝圖圖生影片約4秒 720×720 24fps 約96格；拿到 MP4 才算成功，遇影片小時上限立刻停誠實回報、不重複請求不替代。生成後目視驗收同一漂亮臉造型比例、尾巴在後、法杖右手不換手不斜傾不貼腳、碰邊；96格逐格查碰邊；抽8格步態循環均勻；384×384 基準 y=374、邊距≥25px（底邊例外）、內容高對齊 idle 約335–345px（idle 實測 339–341px）、同 scale、despill、UnsharpMask r2/p150/t1 只套 RGB 保留 alpha、atlas 3072×384 + quantized、140ms/格 GIF、連續圖、QC、prompt 存檔；逐格查尾巴在後、臉完整、法杖右手；生成檔案解析用 run-sandboxed 執行腳本。完成後更新 your_files/潮汐龍巫-move-a-預覽.gif 與 -連續圖.jpg；不要更新全套展示/zip，不要 push families/。回報規格、選格、邊距、內容高寬、尾巴/臉檢查、瑕疵、路徑；九濤驗收。

> 補正（2027-01-02）：實際額度原因以同目錄 status-blocked-video-limit.md 為準（idle weekly budget / move-a hourly limit / attack 因額度未送出）；本檔「無影片函數」紀錄保留存檔，不再作為狀態依據。
