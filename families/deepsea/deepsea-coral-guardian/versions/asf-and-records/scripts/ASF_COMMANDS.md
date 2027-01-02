# ASF 工具指令紀錄 / agent-sprite-forge commands used

工具在 agent-sprite-forge repo（generate2dsprite skill scripts）。順序：
1. `python3 scripts/glue_prep_keyed.py` — 非 ASF 膠水：只去背產全解析度 RGBA 中間格（atlas/keyed/，不進交付包，可重跑生成）。
2. ASF `scale_frames.py` 九組：共用 scale 0.212、anchor (192,374)（attack-effect scale 0.2153、anchor (187,371) 後經 align2 對齊至中心 y=358）；參數紀錄在 `scaled-records/*/scale-frames.json` 與 `atlas/scale-frames.json`。產出 atlas/scaled/（中間格不進包）。
3. `python3 scripts/glue_align2.py` — scale 後、pack 前平移：skill 本體 (0,-39)、racial 本體 (0,-48)、特效中心對齊（見 README）。不冪等，重跑前先還原 scaled。
4. ASF `sheet_qc.py frames` 九組 → `qc/*/sheet-qc.json`（attack-effect 工具報錯無報告）。
5. `python3 scripts/glue_pack.py` — 合併 clips manifest、atlas 條/cells 銳化+無銳化/GIF/overview/compare/stats。
6. ASF `build_animation_clips.py` → `clips-built/`（animation-clips.json 複製至 atlas/）。
7. ASF `export_engine.py --target all` → `engine-export/`（aseprite/godot/godot-sprite3d/unity）。
8. `python3 scripts/make_contacts_repair.py` — 重建本體 contact sheets（ADOPTED 清單在此檔；death 清單在 pack_helpers.DEATH）。
