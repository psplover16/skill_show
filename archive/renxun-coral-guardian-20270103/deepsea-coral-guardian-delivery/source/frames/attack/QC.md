# 珊瑚守衛 attack QC (70ms, f10=K3沿用)

狀態: 13/16 完成。f06-f08 因 media 生成 HTTP 429 rate limit 未生成 (prompt 已存 prompts/f06.txt-f08.txt, 含 ANTI-SWAP 條款, 可直接照原文補生成; 本輪依規則不重試)。contact.png 中 f06-f08 為 MISSING 佔位。

## 採納格 (source/)
- f01 media-generation-coral-guardian-attack-f01-v2-0-2e22c782-7b5c-4214-8be2-4ebef88ba9bb.png (重生1) 有瑕疵保留: 遠左臂仍在前方下垂未向後平衡, 人物約85%高; f01->f02 左臂有跳位風險.
- f02 media-generation-coral-guardian-attack-f02-v2-0-a3b0af2b-8094-46a0-b86f-922d2768a36e.png (重生1) 合格: 右拳後拉腰高, 左手向後下方.
- f03 media-generation-coral-guardian-attack-f03-0-0b028864-b600-45ba-8944-9d5ded65ca8a.png 合格: 後仰, 右拳肩高身後; 人物約80%高.
- f04 media-generation-coral-guardian-attack-f04-v2-0-2ff60c10-db05-44c7-9c16-09f2e68c3aed.png (重生1) 有瑕疵保留: 右拳頭後上方, 近肩珊瑚與舉拳手臂連接含糊, 蹲偏深, 約85%高.
- f05 media-generation-coral-guardian-attack-f05-0-4b7cc3f3-6877-4dc8-a871-a53dee09bb0b.png (重生1) 合格: 粗拳過頭, 左細臂向後. 瑕疵: 胸核被遮, 拳刺多於3枝, 約90%高, 已接近蓄勢頂點 (f06須再拉長踮腳拉開差距).
- f06/f07/f08 缺: rate limit, 見上.
- f09 media-generation-coral-guardian-attack-f09-0-95800d39-09b4-4ebd-ae7a-ac94d7f625ed.png 合格: 右拳右前方膝高半空高於f10. 瑕疵: 拳面偏水平, 前腿被拳遮.
- f10 f10-key.png 沿用 K3 關鍵格 keyframes/source/media-generation-coral-guardian-k3-attack-0-cd731af3-f31e-486a-81e2-2a096c9aec9f.png.
- f11 media-generation-coral-guardian-attack-f11-0-8b5ec14b-db7e-48ac-a75c-4efb937ef17d.png (重生1) 勉強保留: 兩次都幾乎複製f10, 未做出比f10更低/身最前.
- f12 media-generation-coral-guardian-attack-f12-0-90e61d2c-9c06-4f00-b649-b4cc58735d75.png 合格: 接觸保持; 微沉不明顯, 與f10/f11近乎同姿 (保持格可接受).
- f13 media-generation-coral-guardian-attack-f13-0-c14c9728-529f-4135-b967-b786cd097cd2.png 合格: 拳離地膝高回收. 瑕疵: 回收幅度略大, 拳面偏水平.
- f14 media-generation-coral-guardian-attack-f14-0-79b2bdd0-6613-4777-bbc2-bd47bb23c3ba.png (重生1) 合格: 身回正, 右拳腰前, 左手後高; 約76%高, 裙擺後飄強.
- f15 media-generation-coral-guardian-attack-f15-0-f0fb3967-b048-481a-b0fb-8eaac611056d.png (重生1) 合格: 拳垂身側, 左手後低; 約83%高.
- f16 media-generation-coral-guardian-attack-f16-0-50444169-4ec3-44cf-952b-3999673993a3.png 合格: 近母圖站姿接idle; 約78%高.

## 未採納 (保留未刪, source/)
- f01 v1 media-generation-coral-guardian-attack-f01-0-0766b480-9827-48f5-a1f8-307f9ca60121.png 右拳前伸如出拳中段.
- f02 v1 media-generation-coral-guardian-attack-f02-0-07c570ff-6eff-4019-a2d2-fa09ef8e8ba5.png 疑似三臂.
- f04 v1 media-generation-coral-guardian-attack-f04-0-f717669f-aa53-4fa3-81e0-2beeeb61be2f.png 左右臂互換風險.
- f05 take1 media-generation-coral-guardian-attack-f05-0-b822a9c2-c771-4d35-9096-b055a36ff88f.png 左右互換 (細臂舉起).
- f11 take1 media-generation-coral-guardian-attack-f11-0-27a6d335-5f70-4687-a4e2-182fbf791f59.png 幾乎複製f10.
- f14 v1 media-generation-coral-guardian-attack-f14-0-ad924cf1-1dee-4fcf-abbb-46a21216f912.png 左臂跑到前方.
- f15 v1 media-generation-coral-guardian-attack-f15-0-c057428c-41fb-4a53-a2cc-cdb5a55518d8.png 左手提前回前方跳邊.

## 整體
右拳軌跡 f01身側->f02腰後->f03肩後->f04頭後->f05過頭->[f06-f08缺]->f09半空->f10接觸->f11/f12保持->f13回收->f14腰前->f15身側->f16站姿, 已完成段連續. 遠左臂除f01外全程向後平衡不碰右拳. 全格側面朝右, 樹枝狀珊瑚 (拳下緣1-2根偏錐形同母圖), 純藍底, 不裁切, 無衝擊特效/粒子/文字. 人物普遍76-90%高大於72%目標, 打包時共用縮放對齊需注意.
補齊建議: rate limit解除後照 prompts/f06.txt-f08.txt 生成3格 (f06拳位/身長明顯高於f05), 重做 contact.png.

## 修復輪 2027-01-02
- f06 採納 media-generation-coral-guardian-attack-f06-repa-0-af79f26b-66ea-4a4a-9bfd-07fde10e7b73.png 拳最高點過頭踮腳拉長; 瑕疵人物約90%高/拳珊瑚>3支含錐刺。未採納6105f9f9。
- f07 採納 media-generation-coral-guardian-attack-f07-repa-0-f07deebf-da4b-4dbb-af32-4a8e9099dd04.png 下砸中途拳頭前上方; 瑕疵肘偏彎/拳珊瑚錐刺超量。未採納c3b34522。
- f08 採納 media-generation-coral-guardian-attack-f08-repa-0-19a9e257-4ad5-4b71-8f6c-30864f7c974b.png (重生1) 拳下巴至上胸未觸地; 瑕疵略低於臉高/胸核未露。未採納fe2f7898拳過低。
- attack 16/16 齊全, contact.png 已重建。

## 修復輪3 2027-01-02（人勳指正 f04/f07 錯誤手）
- 問題：舊 f04 舉起拳臂在頭後/軀幹後層、舊 f07 前伸大拳臂在頭後且近側臂不見，均讀成遠側左手攻擊。
- f04 採納 repair3a `media-generation-coral-guardian-attack-f04-repair3a-0-1c25b82d-adbf-44a2-9f90-ad15fc642809.png`：近右粗臂前景肩前舉起、拳在頭左上方後拉、臂連接在軀幹前層；遠左細手身後低垂。瑕疵：拳珊瑚刺偏多、部分偏錐狀。
- f04 repair3b 未採納保留：遠左手跑到身前低垂，錯手風險。
- f07 採納 repair3b `media-generation-coral-guardian-attack-f07-repair3b-0-a3a9f874-5d00-480d-873c-099050dd3830.png`：近右粗臂前景橫過胸前、拳在頭右前方約頭高下砸途中；遠左細手身後低垂平衡。瑕疵：拳刺部分偏錐狀。
- f07 repair3a 未採納保留：拳太低至腰高，幾乎複製 f08。
- prompt：prompts/f04-repair3a.txt、f04-repair3b.txt、f07-repair3a.txt、f07-repair3b.txt。舊採納格全保留未刪。

## f05/f06 交換順序（人勳裁示 2027-01-02）
- 人勳裁示 attack f05/f06 交換順序，來源檔對應互換：新 f05 = 原 f06 來源 `media-generation-coral-guardian-attack-f06-repa-0-af79f26b-66ea-4a4a-9bfd-07fde10e7b73.png`，新 f06 = 原 f05 來源 `media-generation-coral-guardian-attack-f05-0-4b7cc3f3-6877-4dc8-a871-a53dee09bb0b.png`。來源檔不改名不刪除，prompt 檔保留原樣（prompt 內容對應原格號）。
- 新順序軌跡：f04 後拉蓄勢 → f05 過頭最高 → f06 前舉 → f07 下砸。
- make_contacts_repair.py ADOPTED attack 清單第 5/6 項已互換；pack_atlas.py 與 atlas-asf 膠水腳本皆讀同一清單，自動同步。

## f05 整格重做（人勳裁示，非修正）
- 舊 f05（原 f06 來源 attack-f06-repa-0-af79f26b…）身體明顯扁窄，與鄰格不一致，標未採納保留。
- 全新生成 2 張（prompt frames/attack/prompts/f05-redo.txt，母圖+f04+f06參考）：redo acf5a130 拳太靠前與 f06 重複，未採納；redo bce3e28d 採納為新 f05：近右粗臂前景舉過頭、拳在頭後上方最高、軀幹寬厚與 f04/f06 一致、頭大小一致、腿粗站穩、遠左細手身後低垂。瑕疵：拳珊瑚刺偏多部分偏錐狀、胸核偏大橢圓。
- attack-effect 對齊拳接觸點：f10 拳底珊瑚中心量測舊版 x=206、ASF版 x=187，地面 y=374；特效爆發中心改對齊各自拳位、環底貼 y=374。
