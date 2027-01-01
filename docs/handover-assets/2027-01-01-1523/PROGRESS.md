# 哥布林 death 9 隻進度（每2支休息3分鐘）
負責人指示：每生成2個影片休息3分鐘再繼續。排程生成被系統擋（scheduled_video_not_available，需訂閱），改在聊天室直接生成，批次間實際等待滿3分鐘。
順序：暗殺者、狂戰士、吹箭手、槍手、刀手、薩滿、盾兵、投石手、小賊
批次1（2027-01-01 15:08 送出）：暗殺者 video 20da64b5-2edd-5b6b-9e2f-f0f1d68c96c3、狂戰士 video 54846384-8a7a-58c6-9658-a8eebeb6322a
後製：death 12格 durationSec2.4，工具 ~/workspace/skill-show-work-2027/analyze_video.py + build_action.py --nframes 12 --align-bottom，尺寸對標idle，銳化與idle對齊（過銳降percent=60），量化寫 atlas-death-4608x384.png.b64，monster.json新增death，逐隻本地commit不push，展示頁一隻一頁全部動作（build_monster_page.py）放 ~/workspace/your_files/skill-show-20270101-review/。
額度上限95%，14:36用量22%。
批次1結果：暗殺者被每小時影片上限擋下（video_hourly_limit_exceeded，無MP4），未重試。等負責人指示再送。
狂戰士成功並整合 commit（death12格）。接著休息3分鐘，批次2：暗殺者重送+吹箭手。
休息3分鐘完成（用量25%）。批次2送出：暗殺者 b08c766c-4a2c-5121-8192-3a4f4213d794、吹箭手 dc2a34db-2674-5dda-b32d-4b3edaaa49f7。狂戰士commit fe14b79。
批次2兩支皆被每小時上限擋下（15:12）。等10分鐘後重送批次2（暗殺者+吹箭手）；若再被擋停下回報。
2027-01-01 15:13 負責人追加：哥布林缺跑步也要新增。盤點（monster.json）：缺move跑步7隻=暗殺者、狂戰士、吹箭手、刀手、薩滿、盾兵、投石手；小賊只有walk走路（依跑步原則可能也要補跑，待負責人確認）；圖騰/炮台為建築不需移動；槍手move-a已完成。順序：先補完death剩8隻，再補run 7隻（跑步8格100ms/格），同樣每2支休息3分鐘。
負責人定案（15:14）：跑與走至少要有一個；小賊有walk不用補跑；狂戰士也要跑（已在7隻名單）。缺跑定版7隻：暗殺者、狂戰士、吹箭手、刀手、薩滿、盾兵、投石手。
