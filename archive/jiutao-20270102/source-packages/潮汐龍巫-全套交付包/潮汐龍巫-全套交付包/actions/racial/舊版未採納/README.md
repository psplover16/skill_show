# 潮汐龍巫 racial 種族施放（龍吼）— 後製完成

- 來源：`source/tide-witch-racial.mp4`（720×720、24fps、96格、4.0秒、無音軌）
- 規格：16格、圖集 6144×384（每格 384×384）、105ms/格、總長 1680ms、基準線 y=374、scale 0.5444（720→392，已對齊 idle 內容高平均340.1px；本動作平均340.4px。舊 scale0.5 未對齊版保留於 intermediate/scale0.5-未對齊idle版/）
- 選格（來源格號）：[0, 6, 12, 18, 24, 29, 34, 40, 46, 52, 57, 63, 70, 77, 86, 95]
- 動作：站姿 → 挺胸抬頭蓄勢（第1–5格）→ 仰頭張口龍吼（第6–7格形成、第8–11格 src40/46/52/57 峰值）→ 閉口收招回站姿（第12–16格）；法杖全程自身右手持握
- 後製：洋紅去背＋despill、UnsharpMask radius2/percent150/threshold1（只套 RGB、保留 alpha）、固定錨點對齊（x_offset=15、y_offset=37；來源腳底 bbox bottom 全程 y=673、法杖/腳位穩定）
- 邊距：來源96格最小邊距 L128/T46/R140/B46、碰邊 0 格；圖集16格最小邊距 L80/T61/R79/B10（底邊為基準線例外，其餘 ≥25px 大幅達標）
- 內容尺寸：寬 197–225px（平均209.2）、高 311–313px（平均312.5）

## 特效（共用，不烘焙進本體）

本體無特效：沿用 `families/dragon/dragon-effects/` 共用特效——龍鱗金光＋龍嘯聲波環，於引擎/合成層疊加，不重做特效、不烘焙光效進本體圖集（無水特效、無光環）。

## 產出

- `atlas/atlas-racial-6144x384.png`、`atlas/atlas-racial-6144x384-quantized.png`、`atlas/preview-racial-16f-105ms.gif`
- `frames/frame_01_source000.png` … `frame_16_source095.png`
- `qc/qc.json`、`qc/qc.csv`、`qc/contact-sheet-selected16.jpg`、`qc/atlas-preview-dark.jpg`（另含抽查用 contact-96-step4 / contact-mid-step2 / head-crop）
- `your_files/潮汐龍巫-racial-預覽.gif`（GIF 格式延遲以 1/100 秒計，實際寫入 100ms/格）、`your_files/潮汐龍巫-racial-連續圖.jpg`
- 腳本：`process_racial.py`（參考岩甲地龍 attack take4 `process_paw_slam.py`）
