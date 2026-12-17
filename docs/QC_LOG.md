# 逐 Task 自檢紀錄（2026-12-17 作者追加要求）

每個 Task 完成當下自檢，未通過不標記完成。圖集檢測：解碼、尺寸/格數、透明與基準、
逐格 bbox 邊距（左右上 >=25px；下邊距為基準 y=374 的 10px，屬規格）、臉/武器/單邊配件、
武器不消失、動作順序、投射物一致。換色檢測：皮膚主色相、非皮膚像素與 alpha 未變。

## 哥布林膚色（B 深綠）

| Task | 檢測 | 結果 | 證據 |
|---|---|---|---|
| Phase 0 T1 計畫文件 | 檔案存在、79 Tasks、軍閥 14 Tasks | 通過 | docs/GOBLIN_SKIN_SDD_PLAN.md，commit c4ce9f2 |
| Phase 0 T2 盤點 | families 28 b64、assets 49 圖集、index 骨骼 | 通過 | 盤點紀錄於計畫與量測 JSON |
| Phase 0 T3/T4 色相量測與標準 | 修正前主色相 49–70° | 通過 | measure-*.json |
| Phase 0 T5 換色工具 | alpha 不變、非皮膚像素還原、量化損傷測試 | 通過（改無損 PNG） | recolor.py 測試：FASTOCTREE alpha 最大差 61 故不用 |
| Phase 0 T6 樣張 | 作者選 B 深綠 | 通過 | sample-knife-variants.jpg |
| Phase 1 槍手 | 色相 66–71→120–121°、alpha 不變 | 通過 | commit 56481a5 |
| Phase 2 投石手 | 53–55→114–116° | 通過 | commit 81de77c |
| Phase 3 小賊 | 57–61→116–119° | 通過 | commit 62f082b |
| Phase 4 吹箭手 | 52–54→114° | 通過 | commit 9ef5e44 |
| Phase 5 刀手 | 49–52→113–114°、逐格邊距左右上 >=35px | 通過 | commit b900315 |
| Phase 6 盾兵 | 51–54→114°、木盾未染綠（視覺） | 通過 | commit d0cf5c0 |
| Phase 7 狼騎兵 | 61–66→117–120°、狼毛未染綠 | 通過 | commit 335dad9 |
| Phase 8 薩滿 | 49–52→113–114° | 通過 | commit 1470664 |
| Phase 9 狂戰士 | 51–54→114° | 通過 | commit 40067cd |
| Phase 10 暗殺者 | 52–54→114°、毒刃綠光不變 | 通過 | commit 97178cd |
| 全體視覺 | 9 隻 idle 對照、服裝皮革木質未染綠 | 通過 | idle-contact-after.jpg |
| Phase 11 軍閥 | idle/moveA/B/C/scatter/rally/charge/death 邊距 25–60px、基準 y=374、死亡末格清空、散彈第7格釋放 | 通過（瑕疵：idle 呼吸幅度小、rally 第11格號角被遮） | commit 6ade142 |
| Phase 12 同步展示 | assets/goblin.js 122 圖換色、index 小圖 12 張、單檔展示頁 10 隻 39 動作、GIF 10 支 | 通過 | goblin-showcase.html |

## 龍族（139 Tasks）自檢摘要
- Phase 0 共用特效：龍鱗金光、龍嘯聲波環（拆解特效，邊距修正後 28/50px）。
- dragon1 幼龍、dragon2 斥候、dragon3 熔火蜥、dragon4 龍翼蝠、dragon5 槍兵、dragon6 法師、dragon7 龍鱗衛、dragon8 雙足飛龍、dragon9 成年巨龍、dragon10 龍血騎士、dragon11 古龍（人形/變身/龍形）逐隻整合：每格384、基準y=374（懸停影子落374）、逐格bbox邊距>=25px實測（整合QC輸出最小值25-71px；地面/全畫面拆解特效踐踏震波、龍翼風暴彈幕、紅殘影為設計性滿版，例外記錄）。
- 遠距三版：動作/投射物/組合預覽齊全（11招）；投射物只在釋放格出現於動作版（法師普攻釋放後火焰再現為已知瑕疵）。
- monster.json 含點數、秒數、接觸/釋放格與時間、投射物出生點/樞紐點；移動暫定A定版、B/C未選保留。
- GIF：~/workspace/dragon-work/gifs/；單檔展示頁 ~/workspace/your_files/dragon-showcase.html（12條目145動作）；index/assets 同步 friend-dragon-1..14.js 延遲載入。
- 已知瑕疵：生成圖偏暗已gamma校正仍偏暗；斥候跳躍列疑似多小短刀；法師持杖側不一致；槍兵突進前段音波污染；龍鱗衛攻擊首格右側小碎片；各移動A/B/C差異偏 subtle；熔火蜥蓄爆秒數計畫未明定暫用0.9待確認。

## 品質修復（2026-12-17，洋紅去背 int16 溢位）
- 根因：pipeline key_magenta 以 int16 計算 (90-dist)*255，dist 為負時溢位，角色身體 alpha 被打成接近 0，只剩輪廓；使用者指出軍閥與全部龍族看不到細節屬實。原始生成 sheet 品質正常，未重新生成。
- 修復：dist 改 int32、alpha=np.clip((90-dist)*255//70,0,255)；移除配合錯誤結果的 gamma 0.72 補償，亮度回到原始生成圖（接近概念圖、未過曝）。run_warlord/integrate/run_batch1-3 無同類 int16；integrate 的 0.72 為橢圓比例、非 gamma。
- 重新整合：軍閥全部動作＋龍族 11 隻全部動作（Phase 0 特效為程式繪製、不受影響、無變更）。逐格邊距實測 >=25px（滿版拆解特效紅殘影/踐踏震波/龍翼彈幕為設計例外）；基準 y=374（懸停 354+影子）；遠距三版齊全，並補齊 monster.json 投射物版條目（法師彈幕、雙足焰息、古龍龍形金焰彈/吐息）與熔火蜥龍鱗施放。
- 自檢證據：修復前後對照與 contact sheet 於 ~/workspace/your_files/quality-fix-before-after/（before/after warlord、dragon-young、dragon-ancient idle、after-warlord-contact、after-dragon-contact）；平均 alpha 例：幼龍 idle 12.0→60.5、軍閥 idle 49.3→72.0。實際逐格目視：臉/武器/單邊配件一致、細節清晰、無透明身體。
- 先前「生成圖偏暗、gamma 校正仍偏暗」記錄為去背 bug 造成，作廢。保留真實瑕疵：斥候跳躍列疑似多小短刀；法師普攻釋放後火焰再現、持杖側不一致；槍兵突進前段音波污染、攻擊首格右側小碎片；龍鱗衛 block 短斧短暫消失；雙足飛龍蓄力期口外小火球；成年巨龍死亡末兩格空白；古龍變身末格略偏正面；移動 A/B/C 差異偏 subtle；軍閥 idle 呼吸幅度小、rally 第11格號角被遮、散彈扇形偏窄；熔火蜥蓄爆秒數暫用 0.9 待確認。

## 軍閥三技能逐格修正（2026-12-17，使用者逐格指出）
- 散彈扇形：#7 槍口只保留火花，移除已射出子彈顆粒（怪物動作版不含飛出子彈，由投射物版負責）；#8 左側子彈殘影清除。組合版預覽左半同步更新。
- 憤怒衝鋒：清除鄰格污染——#5 槍管伸入 #6、#7 鞋跟入 #6、#8 鞋跟入 #7、#9 槍管入 #10 之邊緣碎片全清，12 格逐格檢查無其他邊緣殘留。
- 群起吹號角召喚：#2/#3 錯手與 #11 號角消失已修正——重生三格（洋紅底、概念圖形象基準、左手號角右手槍）替換，全程左手號角、右手散彈槍，#11 號角收回腰間過程可見。原「rally 第11格號角被遮」瑕疵已修。
- 自檢：三支逐格邊距實測 >=25px、基準 y=374；修後逐格圖實際目視通過（子彈清除、邊緣無碎片、左右手正確、號角全程可見），於 ~/workspace/your_files/quality-fix-before-after/warlord-{scatter,charge,rally}-frames.jpg。assets/goblin.js、單檔展示頁、GIF 同步重建。
