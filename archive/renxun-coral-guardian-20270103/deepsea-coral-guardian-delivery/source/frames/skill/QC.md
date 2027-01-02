# 珊瑚守衛 skill「珊瑚再生」16格 QC

完成 16/16 格。f09 沿用 K4 關鍵格（複製為 source/f09-key.png，未重新生成）；其餘 15 格逐格單獨生成，每格附母圖（第一）+K4（第二）參考，prompt 原文在 prompts/f01.txt–f16.txt（f09.txt 註明沿用來源）。contact sheet：contact.png（4x4，f01–f16）。

## 採納檔（source/）
- f01 media-generation-coral-guardian-skill-f01-0-6f29ce79-5de8-4f6d-abc4-361e5b641418.png（重生1次）
- f02 media-generation-coral-guardian-skill-f02-0-aa94d59e-7cfd-461f-950d-e13a974ca4ce.png（重生1次）
- f03 media-generation-coral-guardian-skill-f03-0-54abad6c-4eba-43c5-a9c8-2eac9b4c5d9a.png
- f04 media-generation-coral-guardian-skill-f04-0-c29a889a-70c0-4b8f-9d9d-ffaa74e10c91.png
- f05 media-generation-coral-guardian-skill-f05-0-9f1335d0-f430-4ed1-a4ad-dfb504606502.png
- f06 media-generation-coral-guardian-skill-f06-0-7b9c5bb2-c91e-4186-b262-f3e8378297e8.png（重生1次）
- f07 media-generation-coral-guardian-skill-f07-0-c8f04113-3287-464d-9ed1-a92047a2107d.png（重生1次，仍有瑕疵見下）
- f08 media-generation-coral-guardian-skill-f08-0-6de627cd-aebd-4786-b475-57fcb6bfd234.png
- f09 f09-key.png（沿用 K4：keyframes/source/media-generation-coral-guardian-k4-skill-0-31c69afa-3f65-4219-a54e-3fdb9f40ef37.png）
- f10 media-generation-coral-guardian-skill-f10-0-9468c713-afb8-40af-963f-9d9ee7497a62.png
- f11 media-generation-coral-guardian-skill-f11-0-9dd67d20-a5d2-452d-b46d-80f693ca1e30.png（首版採納；重生版降過頭未採納）
- f12 media-generation-coral-guardian-skill-f12-0-654273b9-7940-4adc-b3e1-0f88a89111be.png（重生1次）
- f13 media-generation-coral-guardian-skill-f13-0-026790c1-863e-40a2-ae1d-a5413a903b59.png
- f14 media-generation-coral-guardian-skill-f14-v2-0-cbbb6841-00dd-45f8-a2c1-d8ac4c5b49fe.png（重生1次）
- f15 media-generation-coral-guardian-skill-f15-v2-0-a41e3e71-9b97-456d-8fb0-acaaa3a8c78d.png（重生1次）
- f16 media-generation-coral-guardian-skill-f16-0-9df2ff48-c700-451e-8512-4d55fdfac902.png

未採納舊圖全部保留在 source/ 未刪（f01/f02/f06/f07/f11/f12/f14/f15 各1張，檔名見各批回報；f11 未採納為重生版 5db9a50b）。

## 通則 QC（全16格）
嚴格側面朝右、純藍底 #0000FF、樹枝狀粉珊瑚、近右拳撐地扎根（f03觸地、f04–f12撐地、f13離地）、遠左手上舉施法、左右手不互換、左手未碰右拳、不裁切、無治療粒子/光環/文字/武器：全數通過。右拳軌跡垂放→下放→觸地→撐地→離地→回收連續；左手低垂→腰胸→肩→高舉→回落→垂放連續無跳邊。

## 瑕疵（誠實記錄）
1. **f07 提前到達高點（主要瑕疵）**：左手高度幾乎等同 f09，f07≈f08≈f09≈f10≈f11 形成高點平台，上升漸進在 f07–f09 近乎靜止。重生1次仍未壓低（模型複製 K4 姿勢），依規則未再多生。若要修，建議另行授權重生 f07（不附 K4、改附母圖+f06）。
2. f08 左手與 f09 高度幾乎無差，「僅略低於 f09」不明顯。
3. f11 左手微降幅度極小、近同 f10，f11→f12 落差偏大。
4. 人物高度佔比約 72–85% 不一（f01約81%、f14–f16約80–83%、高舉格約84–85%，母圖約77%），組裝 atlas 時需統一縮放對齊，避免大小跳動。
5. f02 微蹲幅度偏小、右拳僅略低於 f01；f03 右拳枝刺略粗；f13 右拳離地間隙略高於「剛離地」；f14 右拳枝刺略偏水平。皆可接受。

## 修復輪 2027-01-02
- f07 採納 media-generation-coral-guardian-skill-f07-edit-0-264f0a5e-b717-4af2-9cc9-18135c7fa7b8.png (母圖+f06生成兩張一低一高未採納784c8e87/ada0de64, 後者局部編輯降左手至指尖約齊頭頂未過頭冠)。高點平台瑕疵已改善: f06肩高->f07頭高->f08/f09高點。contact.png 已重建。
