# 森語龍祭司（dragon-forest-priestess）版本挑選說明

2027-01-02 正式完成 6/6，2027-01-03 整合進 families 正式目錄。全部 16 格、384 格、圖集 6144×384、朝畫面右。

## 定版與毫秒
idle 重生版腳不動（88ms/格）／move-a v2 去停頓加速定版（55ms）／
attack 乾淨本體＋飛葉快刀特效：appear-ready 完整版 16 格、front 前段 9 格、middle 中段 7 格，
composite v4 組合版保留（70ms；遊戲自行拼接本體+特效，或直接用 composite v4）／
skill composite/effect/置中單獨版暖金綠光暈（105ms）／racial composite/glow/body（105ms，光暈第5格起第11格最亮，腳底 Y=374）／
death v2 倒下中段納入（140ms，Lin 接受）。

## 版本差異（全部收入，遊戲挑選）
- 未量化版（檔名無 `-quantized`）：**遊戲優先用這版**；量化版（`-quantized`）光暈有色帶、容量優先才挑。
- composite 組合版直接播放；body＋projectile/effect/glow 拆層版供遊戲拼接（特效有原位與置中版）。
- `versions/unadopted/`：未採用保留版（attack composite v1–v3/projectile v1–v3、idle 初版與 v2、
  move-a v1、racial/skill 初版、death v1），全部收入標未採用，勿當定版。
- 本包無銳化/無銳化兩版、無 ASF 版（MP4 製作版）：來源 MP4（採用/未採用全保留）、frames、prompt、QC、
  腳本、定妝候選全在 `archive/delivery-20270102/森語龍祭司-交付包-20270102/`，
  交付文件複本在 `versions/delivery-docs/`。預覽 GIF 在 `preview/`。Pages 主頁森語龍祭司 8 支維持展示。
