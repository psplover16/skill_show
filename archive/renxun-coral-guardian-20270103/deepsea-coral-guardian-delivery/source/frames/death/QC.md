# 珊瑚守衛 death 16格 QC (140ms/格)
分鏡依 ACTION_PLAN.md death段. 最終姿勢標準 (人勳更正): 前景只有近側右拳一隻手, 遠左臂藏身體後方不出現第二隻手; K6 v4a前景兩手作廢未採納保留 (source/f16-key-v4a-unadopted.png), f16沿用新版K6 v5b.
contact sheet: contact.png (4x4, 採納版)

## 採納版清單 (source/)
- f01 media-generation-coral-guardian-death-f01-v2-0-1aa6eeaf-9c9a-4ff6-bf79-1efeef8fccdb.png — 站立後仰受擊, 右拳前左手後, 眼亮. 瑕疵: 後仰保守, 人物約90%高偏大.
- f02 media-generation-coral-guardian-death-f02-v2b-0-3da01b25-24a4-432c-85d5-7b65f5d66467.png — 搖晃微垂頭, 眼暗但可見. 瑕疵: 裂紋熄得偏多, 約86%高.
- f03 media-generation-coral-guardian-death-f03-v2-0-b707f4d0-5aa8-4122-979d-cfc1910ca71b.png — 膝彎下沉雙腳站立, 眼微弱. 瑕疵: 前弓式下沉, 胸核被遮, 約86%高.
- f04 media-generation-coral-guardian-death-f04-0-f8e88e46-6ef4-4350-82d9-ac8109944d58.png — 跪地右拳撐地. 瑕疵: 左手略偏前, 雙膝不對稱.
- f05 media-generation-coral-guardian-death-f05-v3-0-2cad1f0e-aef8-49ab-857c-ed2831b62101.png — 跪地前傾, 左手肩下下伸, 眼全暗. 瑕疵: 指尖離地有距.
- f06 media-generation-coral-guardian-death-f06-v3-0-aee5a00f-a442-4566-a57e-461afc22f7a1.png — 雙手撐地跪姿, 眼全暗. 瑕疵: 左手落點偏右拳右前方, 背部裂紋偏亮, 與f05差異小.
- f07 media-generation-coral-guardian-death-f07-v4-0-4cef9695-84a5-4aad-8873-d41f4009b444.png — 塌下中途胸腹離地, 僅右臂可見. 瑕疵: 橫向近滿版邊距2-4%, 裂紋偏亮.
- f08 media-generation-coral-guardian-death-f08-0-a8c5dba9-a778-41b3-b54b-1a2a55e50eee.png — 趴倒僅右拳, 眼全暗. 瑕疵: 已近完全趴倒略超前, 在contact中尺度較f09-16小一截 (打包需統一縮放對齊), 寬約95%.
- f09 media-generation-coral-guardian-death-f09-0-347c50bf-cbd8-499d-a17e-ce0c06d91589.png — 趴倒雙腿分開. 瑕疵: 已近最終姿勢, 頭未微抬.
- f10 media-generation-coral-guardian-death-f10-0-d2e4c255-2158-43e1-acd0-53e360d185dd.png — 貼地靜止. 瑕疵: 雙腿重疊分離弱 (同v5b), 裂紋偏亮.
- f11 media-generation-coral-guardian-death-f11-0-d78607e7-2b9c-4db6-a5d4-4fc204dbf0d8.png — 同f10. 瑕疵: 與f10近乎相同, 拳未更前伸, 裂紋偏亮.
- f12 media-generation-coral-guardian-death-f12-0-e39ea6d6-9754-402e-a227-436ad1c95dd5.png — 近最終. 瑕疵: 雙腿分離弱, 裂紋未黯淡, 裙邊小暗凸起.
- f13 media-generation-coral-guardian-death-f13-v3-0-b7afe92e-489e-4ba5-90ae-527c7460fe15.png — 完全趴倒裂紋微亮. 瑕疵: 裙擺下垂略大.
- f14 media-generation-coral-guardian-death-f14-0-93ab9e02-76ca-43dd-8070-3f6f9a93856e.png — 靜止裂紋黯淡. 瑕疵: 眼窩輪廓略糊.
- f15 media-generation-coral-guardian-death-f15-v4-0-7183f47f-2b69-4ddd-a5aa-a9340fb4e15c.png — 靜止近f16僅裙擺微移.
- f16 f16-key.png — 沿用K6 v5b定版複製 (keyframes/source/media-generation-coral-guardian-k6-death-v5b-0-2105d29e-e9e0-4888-a47c-e396999ab7de.png), 未重新生成.

## 整體檢查
- 倒下軌跡連續: 後仰(f01)→搖晃(f02)→膝彎(f03)→跪(f04)→前傾下伸(f05)→雙手撐地(f06)→塌下(f07)→趴倒(f08-09)→靜止(f10-16). 無跳邊.
- 左右手: f01-06右拳前/左手後或肩下撐地漸進; f07起左臂藏身後, f07-16前景只有右拳一隻手, 無第二隻手 (符合人勳更正).
- 眼光: f01亮>f02暗可見>f03微弱>f04極微>f05起全暗熄滅.
- 全格嚴格側面朝右 (趴倒頭在右), 樹枝狀珊瑚完整, 純藍底, 無消散粒子/特效/文字, 未裁切.
- 尺度瑕疵: f01-03約86-90%高偏大; f09-16寬約96% (與v5b定版一致); f08較小. atlas打包時需以身體長度/基線統一縮放對齊, 邊距>=25px靠縮放達成.
- 進程感瑕疵: f08-09已近最終, f10-12差異小, 收尾偏靜止 (death 140ms下可接受).

## 未採納保留 (source/ 內其餘 death 圖皆未採納, 不刪)
f01 v1(左右手互換), f02 v1+v2 take1, f03 v1(四足前撲), f05 v1/v2, f06 v1(眼太亮)/v2(跳趴倒), f07 v1(騰空)/v2(背上第二手)/v3(塌過頭), f13 v4a版, f15初版(裂紋過亮), f16 v4a複製檔. prompt各版次保留於 prompts/ (含 *-v1-unadopted.txt 舊左手後攤版).
