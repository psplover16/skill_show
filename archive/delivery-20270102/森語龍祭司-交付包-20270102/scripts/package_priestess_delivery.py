#!/usr/bin/env python3
import shutil, hashlib, os
from pathlib import Path
W=Path.home()/"workspace/skill_show_work"
DST=W/"森語龍祭司-交付包-20270102"
if DST.exists(): shutil.rmtree(DST)
def cp(src,dst):
    src=Path(src); dst=Path(dst); dst.parent.mkdir(parents=True,exist_ok=True)
    shutil.copy2(src,dst)
def cpdir(src,dst):
    src=Path(src); dst=Path(dst)
    if src.exists(): shutil.copytree(src,dst)
# action config: srcdir, formal atlas patterns, gif, qc, frames dirs
A={
 "idle":("forest-priestess-idle",["*idle-regen*"],["*idle-regen*"],["*idle-regen*","contact-idle-regen*"],["frames-regen"]),
 "move-a":("forest-priestess-move-a",["*move-a-v2*"],["*move-a-v2*"],["*move-a-v2*","contact-v2*"],["frames-v2"]),
 "attack":("forest-priestess-attack",["*attack-body-*","*razor-leaf-front-*","*razor-leaf-middle-*","*razor-leaf-appear-ready-*","*attack-composite-v4-*","*attack-projectile-v4-*","*projectile-centered-v4-*"],
   ["*attack-16f*","*razor-leaf*","*composite-v4*","*projectile-centered-v4*"],
   ["qc-attack*","contact-attack*","contact-composite-v4*","contact-razor-leaf*"],
   ["frames","frames-composite-v4","frames-razor-leaf-appear-ready"]),
 "skill":("forest-priestess-skill",["*skill-body-*","*skill-composite-*","*skill-effect-*","*skill-effect-centered-*"],["*skill*"],["qc-*","contact-*"],["frames","frames-composite","frames-effect","frames-effect-centered"]),
 "racial":("forest-priestess-racial",["*racial-body-*","*racial-composite-*","*racial-glow-*"],["*racial*"],["qc-*","contact-*"],["frames","frames-composite","frames-glow"]),
 "death":("forest-priestess-death",["*death-v2-*"],["*death-v2*"],["*death-v2*","contact-death-v2*"],["frames-v2"]),
}
for act,(sd,atlas,gifs,qcs,frames) in A.items():
    base=W/sd/"out"; out=DST/"actions"/act
    for pat in atlas:
        for f in sorted((base/"atlas").glob(pat)): cp(f,out/"atlas"/f.name)
    # unadopted older atlas retained labeled
    formal={p.name for p in (out/"atlas").glob("*")} if (out/"atlas").exists() else set()
    for f in sorted((base/"atlas").glob("*")):
        if f.name not in formal: cp(f,out/"atlas"/"未採用保留"/f.name)
    for pat in gifs:
        for f in sorted(base.glob(pat)):
            if f.suffix==".gif": cp(f,out/"preview"/f.name)
    for pat in qcs:
        for f in sorted((base/"qc").glob(pat)): cp(f,out/"qc"/f.name)
    for fd in frames: cpdir(base/fd,out/"frames"/fd)
    (out/"prompt").mkdir(parents=True,exist_ok=True)
    (out/"source-mp4").mkdir(parents=True,exist_ok=True)
# MP4
VP=Path.home()/"workspace/video-projects"
mp4=[
 ("idle","3753c6a7-e21b-59b9-b0d3-610fe7508486/forest-dragon-priestess-idle.mp4","森語龍祭司-idle-初版-未採用-腿走路.mp4","未採用：idle 腿在走路，使用者否決"),
 ("idle","e14446b8-f3db-5860-8c6b-e20d3b729524/forest-dragon-priestess-idle-regen.mp4","森語龍祭司-idle-重生版-採用.mp4","採用"),
 ("move-a","8df4e851-da0a-5cc9-b901-87bfe3423a85/forest-dragon-priestess-move-a.mp4","森語龍祭司-move-a-take1-採用.mp4","採用（v2 去停頓加速定版）"),
 ("attack","721b27ed-8564-5e6f-aa00-09fb462b4101/forest-dragon-priestess-attack.mp4","森語龍祭司-attack-take1-採用.mp4","採用（選格避杖尖碰右緣格）"),
 ("skill","5f608728-ba09-580f-9ea1-659020a0e2ed/forest-dragon-priestess-skill.mp4","森語龍祭司-skill-take1-採用.mp4","採用"),
 ("racial","7f27c93a-67d3-5848-a9f9-d57e95843259/forest-dragon-priestess-racial.mp4","森語龍祭司-racial-take1-採用.mp4","採用（人物偏小，轉換下移腳底 Y=374）"),
 ("death","ea505deb-396d-5277-a1a4-ebdbf943ac16/forest-dragon-priestess-death.mp4","森語龍祭司-death-take1-採用.mp4","採用（v2 倒下中段納入）"),
]
rows=[]
for act,rel,name,note in mp4:
    src=VP/rel; dst=DST/"actions"/act/"source-mp4"/name; cp(src,dst)
    h=hashlib.sha256(dst.read_bytes()).hexdigest()
    rows.append((act,f"~/workspace/video-projects/{rel}",name,h,note))
# concept
cpdir(W/"forest-priestess-concept",DST/"concept")
for f in sorted((W/"padded-inputs").glob("priestess-*.png")):
    cp(f,DST/"concept"/"實際輸入圖-padded"/f.name)
# labeled candidate copies
cand={"media-generation-forest-dragon-priestess-concep-0-41d8dc8a-3853-4f33-b697-f229c341b56d.webp":"候選A-年輕翡翠金-未採用.webp",
"media-generation-forest-dragon-priestess-concep-0-52c3562b-e964-466d-8853-2518bbe2b63e.webp":"候選B-成熟深林琥珀-採用原版.webp",
"media-generation-forest-dragon-priestess-concep-0-38d8fc10-5343-46af-9b70-ef60043cd26d.webp":"候選C-空靈薄荷玉白-未採用.webp"}
for src,name in cand.items():
    p=W/"forest-priestess-concept"/src
    if p.exists(): cp(p,DST/"concept"/name)
# preview showcase
cp(W/"森語龍祭司-全動作展示.html",DST/"preview"/"森語龍祭司-全動作展示.html")
cp(W/"forest-priestess-concept"/"森語龍祭司-定妝-定版.png",DST/"preview"/"森語龍祭司-定妝-定版.png")
# scripts
for f in ["convert.py","extract_analyze.py","convert_priestess_5.py","convert_priestess_death_v2.py","convert_priestess_v2.py"]:
    cp(W/"batch-convert"/f,DST/"scripts"/"batch-convert"/f)
for f in sorted((W/"batch-effects").glob("*priestess*"))+sorted((W/"batch-effects").glob("*razor*"))+[W/"batch-effects"/"build_showcase_priestess.py",W/"batch-effects"/"split_razor_leaf_front_middle.py"]:
    cp(f,DST/"scripts"/"batch-effects"/f.name)
cp(Path(__file__),DST/"scripts"/"package_priestess_delivery.py")
# prompts brief
briefs={
"idle":"idle 重生 brief 要點：只生成1支不重試；720x720 24fps 約4秒無音訊；固定鏡頭側面面向右全身留邊距不碰邊；純洋紅 #FF00FF；無地面陰影文字第二角色特效；非常慢無動態模糊。站立完全不動，雙腳釘原地不踏步不走路腿靜止，只有呼吸、髮絲袍擺微動、尾尖輕擺。法杖自己右手直立不換手；尾巴身後左下逐漸變細尖端腳跟後，不繞身前不碰法杖不穿袍。初版 brief 相同但生成結果腿走路，未採用。",
"move-a":"move-a brief 要點：原地步行步態連續移動、雙腿交替、法杖右手直立、尾巴身後；純洋紅固定鏡頭全身不碰邊。轉換 v2 去頭尾停頓、55ms/格定版。後續新 move 一律 RUN。",
"attack":"attack brief 要點：只生成1支；蓄力後法杖指向右前方釋放，雙腳站定；不畫投射物/葉片特效，杖尖琥珀珠極小閃光；法杖右手；尾巴身後變細；純洋紅不碰邊（實際杖尖碰右緣，選格避開）。",
"skill":"skill 森語祝福 brief 要點：蓄力後法杖向前舉起釋放祝福，雙腳站定；不畫光暈大特效投射物，琥珀珠不自發光（綠光暈後製）；法杖右手；尾巴身後變細；純洋紅不碰邊。",
"racial":"racial 詠唱 brief 要點：法杖低垂低頭閉眼→舉至胸前→高舉過頭頭微仰嘴閉合絕不吼叫→放下回待機；不畫光暈，琥珀珠不自發光（光暈後製第5格起第11格最亮）；雙腳站定；法杖右手；尾巴身後變細；舉杖不裁切（實際上邊距4px、人物偏小）。",
"death":"death brief 要點：踉蹌捂胸→法杖從右手滑落掉地留在地上→向右倒下躺著不動，不溶解不淡出不消失，最後一格人物還在；倒下後不碰邊（實際兩側碰邊，v2 納入中段縮小塞格）；尾巴身後變細；純洋紅。",
}
for act,txt in briefs.items():
    (DST/"actions"/act/"prompt"/f"prompt-{act}-brief.md").write_text(f"# 森語龍祭司 {act} 生成 brief\n\n> 以下為生成 brief 原文要點整理，非逐字 prompt 全文，不捏造未留存文字。共同規格：720x720、24fps、約4秒、無音訊、固定鏡頭、純洋紅 #FF00FF、無地面/陰影/文字/第二角色、非常慢無動態模糊、每支只生成1支失敗停下回報、padded 輸入圖預縮小。\n\n{txt}\n",encoding="utf-8")
(DST/"concept"/"concept-brief.md").write_text("# 森語龍祭司定妝 brief 要點\n\n> brief 要點整理，非逐字原文。以潮汐龍巫 A3 定妝圖為風格參考：側面面向右、全身、純洋紅、法杖自己右手、尾巴身後。規格：木、技能森語祝福、綠色光暈＋葉片投射物（後製）。三候選 A 年輕翡翠金／B 成熟深林琥珀／C 空靈薄荷玉白，使用者選 B 原版不改（琥珀珠不改綠）。\n",encoding="utf-8")
(DST/"concept"/"README-定妝標示.md").write_text("# 定妝標示\n\n- 定版採用：`森語龍祭司-定妝-定版.png`（B 原版，尾巴局部修圖：普通綠色龍尾、逐漸變細、末端直不捲、剪10px修尖）\n- 候選 A/C：未採用保留。候選 B 原圖：採用來源。\n- 其餘 media-generation-*.webp / *.json：尾巴修圖過程未採用版（葉尾、鱷魚尾、整條重繪、剪15px版等），保留標明不冒充定版。\n- `實際輸入圖-padded/`：6 張實際餵影片生成的 padded 輸入圖（idle/move-a/attack/skill/racial/death）。\n",encoding="utf-8")
# docs
(DST/"MP4對照表.md").write_text("# 森語龍祭司 MP4 對照表\n\n去重：每支唯一生成交付一份（無音訊播放版）；含音訊的 media-generation 原始副本不重複交付，與下表同目錄對應。\n\n| 動作 | 原路徑 | 交付檔名 | sha256 | 採用狀態 |\n|---|---|---|---|---|\n"+"\n".join(f"| {a} | `{o}` | `{n}` | `{h}` | {note} |" for a,o,n,h,note in rows)+"\n",encoding="utf-8")
(DST/"README-狀態說明.md").write_text("""# 森語龍祭司交付包（2027-01-02）

狀態：**6/6 本體完成＋特效完成**，本地打包，未 commit/push。

| 動作 | 正式版 | ms/格 | 備註 |
|---|---|---|---|
| idle | 重生版（腳不動） | 88 | 初版腿走路未採用 |
| move-a | v2 去停頓加速定版 | 55 | 使用者定版 |
| attack | 乾淨本體＋飛葉快刀特效(前)9格/(中)7格＋appear-ready完整版；composite v4 保留 | 70 | 使用者自行拼接本體+特效 |
| skill | composite/effect/置中單獨版（暖金綠光暈） | 105 | |
| racial | composite/glow/body（光暈第5格起第11格最亮） | 105 | 人物下移腳底Y=374 |
| death | v2 倒下中段納入 | 140 | 使用者接受 |

結構：`actions/<動作>/{atlas,frames,preview,prompt,qc,source-mp4}`、`concept/`（定妝定版/候選/未採用修圖/padded輸入圖）、`preview/`（全動作展示一頁）、`scripts/`、根目錄 MP4對照表/決策紀錄/進度總覽。未採用 atlas 在各動作 `atlas/未採用保留/`。
""",encoding="utf-8")
(DST/"決策紀錄.md").write_text("""# 森語龍祭司決策紀錄（2027-01-02）

- 定妝：候選 B 成熟深林琥珀原版採用，琥珀珠不改綠（使用者選「B 原版不改」）；綠光暈後製採暖金綠配琥珀珠。
- 尾巴：不要樹葉尾，普通綠色龍尾、末端逐漸變細、末端直不捲（整條尾巴保持弧度，只末端直）；只局部修原圖葉片部分，不整條重繪；最終剪10px修尖細定版。
- 格數：所有動作一律16格（飛葉快刀特效拆(前)9格/(中)7格除外，使用者指定）；舊素材不重做。
- 一隻怪物一個展示頁；特效單獨版置中、遊戲能單獨用；投射物水平發射、軌跡偏下。
- move-a：去頭尾停頓選格＋70→55ms/格加速，v2 使用者定版。所有 move 後續新出應為 RUN；本支 walk 版保留定版。
- idle：初版腿走路否決；合成 v2 亦不接受；重生 MP4 鎖雙腳完全不動，採用重生版。
- attack：選格避開杖尖碰右緣格（56,57,58,60,64,65,66）；人物乾淨本體、無飛葉快刀，使用者自行拼接本體＋特效單獨版。
- 飛葉快刀：密集11片；葉子不旋轉、葉尖朝飛行方向、高速拉長變形＋殘影；剛從法杖出現時捲起、發射出去後才展開；特效單獨版為空中靜態連續圖（懸浮中央不飛走，輕微浮動/殘影脈動）；拆(前)1-9格出現→展開、(中)10-16格展開→準備發射。
- skill/racial 綠光暈：暖金綠柔光中心對齊琥珀珠；racial 曲線第5格起、第11格最亮、衰減至15格回正常。
- racial：人物放下面一點，固定 offset、每格腳底 Y=374 相同。
- death：v1 避裁切格致倒下中段缺失；v2 納入倒下中段、縮小塞格邊距吃緊不裁切，使用者接受（「這樣就很可以了」）。
- 已知缺陷：attack/racial/death 人物偏小（來源寬度/縮小限制）；death 尾尖杖頭尖端少許已被來源 MP4 裁切、倒下中段較模糊；attack 合成版葉片飛行距離短很快飛出格外（遊戲用靜態單獨版）；quantized 光暈有色帶，合成/特效建議用未量化版；捲葉團小尺寸捲紋不明顯。
- 驗收：使用者逐支驗收（move 定版、death v2 接受、attack 乾淨本體分離），2027-01-02。
""",encoding="utf-8")
(DST/"進度總覽.md").write_text("""# skill_show 進度總覽（2027-01-02）

- 潮汐龍巫：6/6 完成，交付包完成（`潮汐龍巫-交付包-20270102/`，本地未 push）。
- 森語龍祭司：6/6 本體＋特效完成，本交付包（本地未 push）。
- 夜翼龍刺：未開始（先定妝；規格：土、夜翼突襲、龍人刺客＋小翼收攏＋暗影粒子）。
- 吸血鬼高等4隻：等 Lin/使用者決策，不開工。
- 血月狂戰士 death、影豹馴獸師 death：已在 main，不重做。
- 整合進 repo / commit / push：等使用者指示。規格以 main 930222c（全動作16格只管潮汐與後續新動作）為準。
""",encoding="utf-8")
files=[p for p in DST.rglob("*") if p.is_file()]
print(len(files), sum(p.stat().st_size for p in files))
for a in sorted(A): print(a, len([p for p in (DST/'actions'/a).rglob('*') if p.is_file()]))
print("concept",len([p for p in (DST/'concept').rglob('*') if p.is_file()]),"scripts",len([p for p in (DST/'scripts').rglob('*') if p.is_file()]),"preview",len([p for p in (DST/'preview').rglob('*') if p.is_file()]))
