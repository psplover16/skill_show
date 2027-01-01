岩甲地龍 attack — 生成方法說明（誠實標註）

本 session 的 media 工具只有生圖（image_gen / generate_icon），沒有圖生影片工具，
無法依 v20 以一支 4 秒影片生成。因此改用姿勢表：
- attack-sheet1.webp（2x2，格1-4）、attack-sheet2.webp（4x3，格5-16），
  以九濤選定的 A 版定妝圖 input-A-selected-1024.png 為參考圖生成，未改色、未用 B 版。
- prompt-attack-sheet1.txt / prompt-attack-sheet2.txt 為逐字生成 prompt，
  內含：非常慢刻意慢、禁止動態模糊每格銳利、固定鏡頭不縮放平移轉角、
  朝右側面全身、尾錘/背甲棘刺/四爪/頭角逐項點名全程入畫不碰邊、
  同一造型比例不變、純洋紅底 #FF00FF 無地面無陰影無文字無第二角色無音樂人聲、
  動作逐段寫清（蓄力→前足高舉→第9格接觸重踏→收招回站姿），本體無地面特效/裂痕。
- 每隻龍以連通元件抽取（等分切格會裁到尾錘），洋紅 key+despill，
  依各表的中性格寬度統一比例，正規化為 720x720 洋紅來源格，
  再以 scale 0.50 入 384x384 格、基準線 y=374、UnsharpMask r2/p150/t1 只套 RGB。
- source/attack-720x720-24fps-96f.mp4 為 16 姿勢各 hold 6 格組裝的 4 秒 MP4，
  非圖生影片原檔；無中間格。GIF 預覽為方便驗收循環播放，動作本身不循環（70ms/格、1.12秒）。
- 接觸格：第 9 格。
