# 岩甲地龍 racial / death — 交接狀態（2027-01-02）

## 狀態：卡在影片生成工具缺席，未生成 MP4（誠實回報）
本 subagent session 載入 media namespace 後只有 `media.image_gen` 與 `media.generate_icon`，
**沒有影片生成工具**。依 ~/docs/media.md「Environment gates」：需要的 media 函式缺席時，
即此 session 無法生成該媒體，不另找替代路徑。因此 racial / death 兩支影片尚未生成，
後續抽格/去背/圖集/QC/GIF/連續圖/your_files 複製皆未執行（無 MP4 不假造）。

## 已完成
- 目錄：`actions/racial/{source,atlas,frames,qc,prompt}/`、`actions/death/{...}/`
- Prompt 逐字存檔（v20 規格全寫入：非常慢刻意慢、禁動態模糊每格銳利、固定鏡頭不縮放平移轉角、
  朝右側面全身、尾錘/背甲棘刺/四爪/頭角逐項點名全程入畫不碰邊、同一造型比例不變、
  純洋紅底 #FF00FF 無地面無陰影無文字無第二角色無音樂人聲、動作逐段）：
  - `actions/racial/prompt/prompt-racial-take1.txt`
    （前段挺胸昂首背甲微張＝龍鱗姿態 → 後段仰頭張口咆哮＝龍嘯姿態 → 收招；
      明寫不要金光光環、不要聲波環、不要任何特效）
  - `actions/death/prompt/prompt-death-take1.txt`
    （踉蹌搖晃 → 前膝跪倒 → 俯臥/側倒 → 末段 ≥25% 靜止；不消散、末格不全空、屍體與尾錘留地）
- 後處理 script（泛化自 task2 process_death.py，py_compile 通過）：
  `actions/process_action.py` — 抽格、來源逐格碰邊檢查、選16格、洋紅 key/despill、
  scale 0.50、基準線 y=374、UnsharpMask r2/p150/t1 只套 RGB、圖集 6144×384 原圖+quantized、
  GIF（指定 ms/格）、洋紅底標格號 contact sheet、QC csv+json
  （圖集格號/來源格號/來源四邊邊距/碰邊/圖集 L/T/R/B/錨點步移/已知瑕疵）。

## 特效沿用（不重做）
racial 為龍鱗＋龍嘯雙施放，**只做怪物本體動作**；金光光環/聲波環等共用特效沿用
repo `families/dragon/dragon-effects/`，不重做、不 push families/。本次未 sparse add（無需看格式）。

## 續跑步驟（parent 或具影片工具的 agent）
1. 以輸入圖 `selected/input-A-selected-1024.png`（A 版，勿改色勿用 B）+ 上列 prompt 各生成
   一支約 4 秒 720×720 24fps 約 96 格 MP4（racial、death 各一），拿到 MP4 才算成功；
   MP4 放 `actions/<action>/source/`。
2. 後處理（生成檔案解析經 run-sandboxed）：
   - `run-sandboxed --input <mp4> --input actions/process_action.py --output actions/racial/ -- python3 actions/process_action.py --action racial --ms 105 --mp4 <mp4>`
   - death 同理 `--action death --ms 140`
   - 若輸出 WARNING 選格含碰邊：重生影片，或以 `--start/--end` 改選完整未碰邊連續段，
     禁止置中掩蓋；圖集邊距須 ≥25px（底邊基準例外）。
3. 目視逐格自檢 contact sheet + GIF，瑕疵以 `--defects defects.json`（{"格號":"說明"}）重跑寫入 QC。
4. 複製到 `~/workspace/your_files/岩甲地龍-racial-預覽.gif`、`岩甲地龍-racial-連續圖.jpg`、
   `岩甲地龍-death-預覽.gif`、`岩甲地龍-death-連續圖.jpg`。
5. 成品交九濤驗收，不送 Lin。規格：racial 16格/6144×384/105ms/1.68s/不循環；
   death 16格/6144×384/140ms/2.24s/不循環、末 2-3 格近乎不動。
