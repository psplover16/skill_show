# 血月狂戰士 death 16格試做交付

- 認領：九濤，CLAIM_BOARD commit `edc5573`
- 規格：16格、每格384×384、圖集6144×384、140ms/格、總長2.24秒、loop=false
- 來源影片：Take 2，720×720、24fps、96格、4.000秒
- 抽樣來源格（0-based）：0, 6, 13, 19, 25, 32, 38, 44, 51, 57, 63, 70, 76, 82, 89, 95
- 處理：洋紅去背 despill；整支同一 scale 0.49；水平保留來源相對位置並置中全域內容；每格地面接觸底邊對齊基準 y=374；UnsharpMask radius=2、percent=150、threshold=1，只套 RGB、保留 alpha。未裁切角色內容、未刪除任何 take。

## 防裁切與邊距

- Take 2 全96格非洋紅內容最小邊距：左36、上56、右12、下32 px；無碰邊、無平切。
- 圖集16格邊距最小值：左27、上90、右27、下9 px。底邊9px是基準線 y=374 的設計結果（384-374-1=9）；左/上/右均 ≥25px。
- 站立第1格內容高約285px，對照 idle 約301px，小約5%。

## 動作檢查

- 站姿靜止 → 踉蹌捂胸 → 雙斧分開掉落留地 → 向右倒地俯臥 → 末段靜止。
- 雙斧未換手；屍體與斧頭未消散，末格非空。
- Take 1 未採納並保留在 `intermediate/`：末段手部碰右緣，且末格只剩一把斧清楚可見。

## 已知瑕疵（誠實列出）

1. 末段右側斧頭大部分被頭部／手臂遮住，只剩部分可辨識；左側斧頭完整可見。雙斧掉落與留地過程在第8–13格可見。
2. 來源影片帶近乎靜音的 AAC 音軌（mean volume 約 -91 dB），無音樂／人聲；MP4 原檔未改。
3. 內容重心步移在倒地段較大（最大約33px），這是抽16格呈現倒地動作本身的位移；逐格數值見 `qc/qc.csv`。處理過程未逐格改 scale。
4. GIF 預覽為方便檢查設為循環播放；正式規格仍為 loop=false，展示頁播放到第16格停止。

## 檔案

- `source/elf-blood-berserker-death-take2-selected.mp4`：採用來源影片原檔
- `source/input-bottom-1024.png`：輸入圖原檔
- `source/prompt-take1.txt`：生成 brief 全文；Take 2 沿用同一 brief 重生
- `atlas/atlas-death-6144x384.png`：圖集原圖
- `atlas/atlas-death-6144x384-quantized.png`：quantized 版
- `atlas/preview-death-16f-140ms.gif`：GIF 預覽
- `frames/selected16/`：逐格圖16張（檔名含來源格號）
- `qc/qc.csv`、`qc/qc.json`：逐格 QC 表
- `qc/contact-sheet-selected16.jpg`、`qc/atlas-preview-dark.jpg`：檢查圖
- `showcase-elf-blood-berserker-death.html`：單檔展示頁，384px原尺寸播放
- `intermediate/`：Take 1 未採納影片與 contact sheet，保留不刪
- 來源96格 PNG 保留在交付資料夾 `frames/source96/`，未放入 zip 以控制附件大小；需要時可另行提供。
