# 潮汐龍巫 — 交付包狀態說明（A3待補，2027-01-02）

## 誠實狀態：A3 六支動作皆未生成（0/6 A3完成）
- 定妝採用 A3：`preview/潮汐龍巫-定妝圖-A3.png`（尾巴身後、尾尖腳跟後、法杖右手）。
- idle A3：送出被擋 `video_daily_budget_exhausted`（weekly）。
- move-a A3：送出被擋 `video_hourly_limit_exceeded`。
- attack A3 本體：因影片額度未送出。
- skill / racial / death A3：因影片額度未生成。
- 六支逐字英文 prompt 與狀態/後製規格在 `actions/<動作>/a3/prompt/` 與 `actions/<動作>/a3/qc/status-blocked-video-limit.md`；a3 其餘目錄（source/frames-source96/frames/atlas）為空，待影片取得後填入。不得冒充完成。

## 六支預定規格
- idle 8格 3072×384+quantized 175ms/格；move-a 8格 3072×384+quantized 140ms/格。
- attack 16格 6144×384+quantized 70ms/格（發射格第8，本體/投射物/合成三版）。
- skill 潮汐龍息 16格 105ms/格（本體/特效/合成三版；本體不烘焙大特效，僅杖尖小水光）。
- racial 潮汐詠唱 16格 105ms/格（本體/珠光特效/合成三版）。詠唱設計：1-4法杖垂低閉眼低頭；5-7緩舉至胸前上方、另一手輕抬、下巴微抬；8-11法杖高舉珍珠朝上、頭微仰嘴閉或微張不張口吼、眼微閉或發光、髮袍尾鰭上飄、微浮/踮起；12-14緩降；15-16回待機。禁止仰頭張口吼。珍珠發光時序：5格起逐漸發光→11格巔峰→12格衰退→15格回原亮度→16格原樣；本體 prompt 要求珍珠不自發光，後製逐格定位珍珠中心加光暈/提亮控制曲線產三版。光環沿用 families/dragon/dragon-effects/ 龍鱗金光+聲波環讀作詠唱光環（本包未 push families/）。
- death 16格 140ms/格（踉蹌捂胸→法杖右手掉落留地面→向右倒地靜止不消散、末格非空、靠左留空間）。
- 共同：約4秒720×720 24fps約96格、非常慢禁動態模糊、固定鏡頭朝右側面全身、純洋紅#FF00FF、無地面陰影文字第二角色音樂、同一漂亮臉、法杖右手不換手、尾巴身後尾尖腳跟後不繞前不碰法杖不穿袍、尖端不碰邊、內容高335-345、96格查碰邊、y=374、邊距≥25、despill、UnsharpMask r2/p150/t1、逐格查尾巴/臉/右手、run-sandboxed。

## attack 投射物預備版（非交付）
`actions/attack/a3/projectile/` 為程序繪製預備版（16格6144×384+quantized、70ms/格），發射點為假設值，本體完成後依實際杖尖重跑對齊；不算 attack 完成交付。

## 舊版未採納註記
- 舊 idle / move-a（`actions/idle/`、`actions/move-a/` 非 a3 部分，及 `preview/舊版未採納/`）：尾巴繞前，不合 A3 尾巴身後規格，**未採納**，僅保留原檔對照，不是 A3 成果。
- 舊 racial（`actions/racial/` 非 a3 部分，及 `preview/舊版未採納/`）：龍吼版，仰頭張口吼不合新詠唱設計，**未採納**，僅保留原檔對照，不是 A3 成果。
- 舊定妝 A/B 僅存檔於 concept/，採用版為 A3。
