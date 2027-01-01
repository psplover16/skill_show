# 影豹馴獸師 death 短刀版 16格交付

- 驗收：九濤本人驗收（不需逐項送 Lin）；血月狂戰士 death 已由九濤確認 OK 後接續本項。
- 規格：16格、每格384×384、圖集6144×384、140ms/格、總長2.24秒、loop=false
- 來源影片：Take 1，720×720、24fps、96格、4.000秒、無音軌
- 抽樣來源格（0-based）：0, 6, 13, 19, 25, 32, 38, 44, 51, 57, 63, 70, 76, 82, 89, 95
- 處理：洋紅去背 despill；整支同一 scale 0.50；水平保留來源相對位置並置中全域內容；每格地面接觸底邊對齊基準 y=374；UnsharpMask radius=2、percent=150、threshold=1，只套 RGB、保留 alpha。未裁切角色內容。

## 防裁切與邊距

- Take 1 全96格非洋紅內容最小邊距：左30、上60、右20、下22 px；無碰邊、無平切。
- 圖集16格邊距最小值：左25、上74、右24、下8 px。下邊距8–9px是基準線 y=374 的設計結果；左/上/右均 ≥24px。
- 站立第1格內容高301px，對照 idle 圖集約300px，幾乎一致。

## 動作檢查

- 站姿（右手近側持短彎刀、空手抬起）→ 空手捂胸踉蹌 → 第8格短刀落至腳邊、第9格起平躺地面留地 → 向右倒地俯臥 → 第14–16格靜止（15→16重心步移0.03px）。
- 短刀未換手、未變鞭/劍、未消失；屍體與短刀未消散，末格非空且短刀清晰可見。
- 無鞭子、無第二角色/影豹、無文字/陰影/地面線。

## 已知瑕疵（誠實列出）

1. 倒地過渡第10–12格披風揚起幅度大、身體有短暫騰空感，重心步移最大約29px（第10→11格）；逐格數值見 `qc/qc.csv`。處理過程未逐格改 scale。
2. 短刀在圖集尺寸下較小（末格刀身約30px寬），但完整可辨識且留在屍體前方地面。
3. GIF 預覽為方便檢查設為循環播放；正式規格仍為 loop=false，展示頁播放到第16格停止。

## 檔案

- `source/elf-panther-tamer-death-take1-selected.mp4`：採用來源影片原檔
- `source/input-bottom-1024-generation.png`、`source/input-small-1024-clean.png`：輸入圖
- `source/prompt-take1.txt`：生成 brief 全文
- `atlas/atlas-death-6144x384.png`：圖集原圖
- `atlas/atlas-death-6144x384-quantized.png`：quantized 版
- `atlas/preview-death-16f-140ms.gif`：GIF 預覽
- `frames/selected16/`：逐格圖16張（檔名含來源格號）
- `frames/source96/`：來源96格 PNG（保留於工作目錄，未放入 zip 以控制大小）
- `qc/qc.csv`、`qc/qc.json`：逐格 QC 表
- `qc/contact-sheet-selected16.jpg`、`qc/atlas-preview-dark.jpg`：檢查圖
- `showcase-elf-panther-tamer-death.html`：單檔展示頁（動畫+GIF+16格連續圖+QC摘要）
- `process_death.py`：處理腳本
