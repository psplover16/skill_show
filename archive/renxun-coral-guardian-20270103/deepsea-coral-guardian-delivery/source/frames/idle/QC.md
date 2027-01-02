# 珊瑚守衛 idle QC (88ms, 16格呼吸循環)
母圖 f01 bbox高 76.9%。各格 bbox高為藍底非藍像素量測。通則檢查: 嚴格側面朝右、單琥珀眼、近側粗岩右拳垂於前景左下、遠側細左手垂於右下 (與母圖同配置, 未互換, 左手未碰右拳)、樹枝狀粉珊瑚、胸核+青裂紋、海藻貝殼裙、純藍底、不裁切、無特效/粒子/文字/武器、雙腳站定、呼吸幅度小。
註: ACTION_PLAN寫「近右拳前下/遠左手後下」指身體前後平面; 畫面配置以母圖為準 (近拳在左前景、遠手在右), 全16格一致。

| 格 | 最終檔 (source/) | 沿用/生成 | bbox高% | 瑕疵 |
|---|---|---|---|---|
| f01 | f01-master.png | 沿用母圖 master-approved-v1/master.png | 76.9 | 無 |
| f02 | media-generation-coral-guardian-idle-f02-retry-0-bc39f881-5096-412f-b9ab-cab8978518dc.png | 生成(retry採納) | 79.8 | 略大於母圖; 首版核心消失未採納保留 |
| f03 | media-generation-coral-guardian-idle-f03-0-6a83411b-0b19-4d74-b803-573ed994db07.png | 生成 | 79.4 | 略大; 與f02差異細微 |
| f04 | media-generation-coral-guardian-idle-f04-0-7de2ec38-0f4b-4b5f-ad4e-0d6df8f9568b.png | 生成 | 84.1 | 明顯偏大, 接f03可能大小跳動; retry更差(84.9%+下巴多珊瑚)未採納保留. 建議打包等比縮放對齊 |
| f05 | media-generation-coral-guardian-idle-f05-0-54ed94ee-9f90-4e23-a098-f3a50defce8a.png | 生成 | 83.4 | 明顯偏大; retry頸拉長未採納保留. 建議縮放對齊 |
| f06 | media-generation-coral-guardian-idle-f06-0-a1eec536-de6b-4b74-9ca7-a734406514f5.png | 生成 | 78.1 | 無明顯瑕疵; 呼吸差異細微 |
| f07 | media-generation-coral-guardian-idle-f07-0-b7d033fa-113e-4fad-8658-d3c47045626c.png | 生成 | 78.9 | 無明顯瑕疵 |
| f08 | media-generation-coral-guardian-idle-f08-0-9201fc91-460f-47ad-ba43-e37567b08e8a.png | 生成 | 78.9 | 無明顯瑕疵 |
| f09 | media-generation-coral-guardian-idle-f09-retry-0-f665464f-eb06-41fd-98f5-212a1cde49d7.png | 生成(retry採納) | 75.2 | 略小; 首版核心縮小未採納保留 |
| f10 | media-generation-coral-guardian-idle-f10-0-6c216eb2-a4fb-48fd-8ad0-ed169c73584a.png | 生成 | 76.6 | 無; 低點膝微彎成立 |
| f11 | media-generation-coral-guardian-idle-f11-0-2d421b93-dd2a-49c9-8023-d04093095122.png | 生成 | 76.5 | 無; 低點保持 |
| f12 | media-generation-coral-guardian-idle-f12-retry-0-c84176ef-3e25-4b18-a01b-c8370ea84991.png | 生成(retry採納, 有瑕疵) | 87.6 | 明顯過大、頭位過高腿偏長, 與前後格大小不一致; 首版九宮格多角色未採納保留. 建議打包縮放對齊或另行重生 |
| f13 | media-generation-coral-guardian-idle-f13-0-b42ad1c9-d666-4167-82fa-9b27ef750e4c.png | 生成 | 78.9 | 略大約2百分點 |
| f14 | media-generation-coral-guardian-idle-f14-0-35203f23-8f81-4f74-9e54-c75164b7599e.png | 生成 | 85.1 | 明顯偏大 (協調者量測; 生成者原判一致有誤). 建議縮放對齊 |
| f15 | media-generation-coral-guardian-idle-f15-0-a83898ca-e01e-493f-a5e5-fb1b4f9f19c4.png | 生成 | 79.0 | 略大 |
| f16 | media-generation-coral-guardian-idle-f16-retry-0-d7304342-5f41-4dbe-9c9d-bab2f543313a.png | 生成(retry採納) | 77.9 | 頭略低微駝, 接f01可能極小跳動; 首版核心幾乎消失未採納保留 |

未採納保留 (source/, 不刪): f02首版、f04-retry、f05-retry、f09首版、f12首版(九宮格)、f16首版。
Prompt原文: prompts/f02.txt-f16.txt (含 f02/f04/f05/f09 retry 檔; f12 retry附錄在f12.txt; f16 retry修正段在f16.txt)。
Contact: contact.png (4x4標號)。
結論: 16/16格齊全, 身份/朝向/左右手/枝形/裁切/特效全合格; 主要瑕疵為尺寸不一致 (f04/f05/f12/f14偏大85%上下, 其餘75-80%), 打包atlas時以bbox高等比縮放至統一目標高+腳底對齊可大部分消除, f12比例本身偏長需留意。

## 修復輪 2027-01-02
- f12 採納 media-generation-coral-guardian-idle-f12-repair-0-8b4c97f7-8734-45f1-a01e-8d545d93fe50.png 人物78.8%比例同母圖腿不偏長 (生成1次)。舊f12保留未採納。contact.png 已重建。
