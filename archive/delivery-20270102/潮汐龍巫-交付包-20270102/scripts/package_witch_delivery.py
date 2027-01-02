import shutil, hashlib, os
from pathlib import Path
W=Path.home()/"workspace/skill_show_work"; V=Path.home()/"workspace/video-projects"
ORIG=Path.home()/"workspace/skill_show_20270102/archive/jiutao-20270102/source-packages/潮汐龍巫-全套交付包/潮汐龍巫-全套交付包"
D=W/"潮汐龍巫-交付包-20270102"
if D.exists(): shutil.rmtree(D)
def cp(src,dst):
    src=Path(src); dst=D/dst; dst.parent.mkdir(parents=True,exist_ok=True); shutil.copy2(src,dst)
def cpdir(src,dst,pat="*"):
    for p in sorted(Path(src).glob(pat)):
        if p.is_file(): cp(p,f"{dst}/{p.name}")
# actions: atlas formal + frames + gif + qc
A={
 "idle":(W/"tide-witch-idle-a3-v1/out-v7",["atlas/atlas-idle-a3-6144x384-16f-v7.png","atlas/atlas-idle-a3-6144x384-16f-quantized-v7.png"],"frames","preview-idle-a3-16f-88ms-v7.gif","qc"),
 "move-a":(W/"tide-witch-move-a/out",["atlas/atlas-tide-witch-move-a-v2-6144x384-16f.png","atlas/atlas-tide-witch-move-a-v2-6144x384-16f-quantized.png"],"frames-v2","preview-tide-witch-move-a-v2-16f-70ms.gif","qc"),
 "attack":(W/"tide-witch-attack/out",["atlas/atlas-tide-witch-attack-composite-v3-6144x384-16f.png","atlas/atlas-tide-witch-attack-composite-v3-6144x384-16f-quantized.png","atlas/atlas-tide-witch-attack-projectile-v3-6144x384-16f.png","atlas/atlas-tide-witch-attack-projectile-v3-6144x384-16f-quantized.png","atlas/atlas-tide-witch-attack-projectile-centered-6144x384-16f.png","atlas/atlas-tide-witch-attack-projectile-centered-6144x384-16f-quantized.png","atlas/atlas-tide-witch-attack-body-6144x384-16f.png","atlas/atlas-tide-witch-attack-body-6144x384-16f-quantized.png"],"frames-composite-v3","preview-tide-witch-attack-composite-v3-16f-70ms.gif","qc"),
 "skill":(W/"tide-witch-skill/out",["atlas/atlas-tide-witch-skill-composite-6144x384-16f.png","atlas/atlas-tide-witch-skill-composite-6144x384-16f-quantized.png","atlas/atlas-tide-witch-skill-effect-6144x384-16f.png","atlas/atlas-tide-witch-skill-effect-6144x384-16f-quantized.png","atlas/atlas-tide-witch-skill-effect-centered-6144x384-16f.png","atlas/atlas-tide-witch-skill-effect-centered-6144x384-16f-quantized.png","atlas/atlas-tide-witch-skill-body-6144x384-16f.png","atlas/atlas-tide-witch-skill-body-6144x384-16f-quantized.png"],"frames-composite","preview-tide-witch-skill-composite-16f-105ms.gif","qc"),
 "racial":(W/"tide-witch-racial-a3-take2/out",["atlas/atlas-racial-a3-composite-6144x384-16f.png","atlas/atlas-racial-a3-composite-6144x384-16f-quantized.png","atlas/atlas-racial-a3-body-6144x384-16f.png","atlas/atlas-racial-a3-body-6144x384-16f-quantized.png","atlas/atlas-racial-a3-glow-6144x384-16f.png","atlas/atlas-racial-a3-glow-6144x384-16f-quantized.png"],"frames","preview-racial-a3-composite-16f-105ms.gif","qc"),
 "death":(W/"tide-witch-death/out",["atlas/atlas-tide-witch-death-6144x384-16f.png","atlas/atlas-tide-witch-death-6144x384-16f-quantized.png"],"frames","preview-tide-witch-death-16f-140ms.gif","qc"),
}
for act,(base,atlases,frames,gif,qc) in A.items():
    for a in atlases: cp(base/a,f"actions/{act}/atlas/{Path(a).name}")
    cpdir(base/frames,f"actions/{act}/frames")
    cp(base/gif,f"actions/{act}/preview/{gif}")
    # extra gifs centered
    for g in base.glob("preview-*centered*.gif"): cp(g,f"actions/{act}/preview/{g.name}")
    for q in (base/qc).glob("*.json"): cp(q,f"actions/{act}/qc/{q.name}")
    for q in (base/qc).glob("contact*.jpg"): cp(q,f"actions/{act}/qc/{q.name}")
    # prompts from orig
    for p in (ORIG/"actions"/act).rglob("prompt*.txt"): cp(p,f"actions/{act}/prompt/{p.name}")
# MP4 dedup: use no-audio named versions; note media-generation originals in table
mp4=[
 ("idle","c729d257-33cc-51bf-8c53-fe0be81c1af5/tide-dragon-witch-idle-a3.mp4","潮汐龍巫-idle-a3-take1-採用.mp4"),
 ("move-a","1fba5622-758e-5434-a867-ffde273c3ea9/tide-dragon-witch-move-a-a3.mp4","潮汐龍巫-move-a-a3-take1-採用.mp4"),
 ("attack","00bb698c-d1e9-5fcb-97f7-40bfcf484544/tide-dragon-witch-attack-a3.mp4","潮汐龍巫-attack-a3-take1-採用.mp4"),
 ("skill","7babcbac-6118-514e-8517-845bdbc88b02/tide-dragon-witch-skill-a3.mp4","潮汐龍巫-skill-a3-take1-採用.mp4"),
 ("racial","463aa9ae-a8a3-5018-bd73-7ff8dd35b2a0/tide-dragon-witch-racial-a3.mp4","潮汐龍巫-racial-a3-take1-未採用-杖尖裁切.mp4"),
 ("racial","463aa9ae-a8a3-5018-bd73-7ff8dd35b2a0/tide-dragon-witch-racial-a3-take2.mp4","潮汐龍巫-racial-a3-take2-採用.mp4"),
 ("racial","463aa9ae-a8a3-5018-bd73-7ff8dd35b2a0/tide-dragon-witch-racial-a3-take3.mp4","潮汐龍巫-racial-a3-take3-未採用-法杖旋轉出界.mp4"),
 ("racial","463aa9ae-a8a3-5018-bd73-7ff8dd35b2a0/tide-dragon-witch-racial-a3-take4.mp4","潮汐龍巫-racial-a3-take4-未採用-杖尖裁切.mp4"),
 ("death","879569d4-a177-5b4b-984a-4ba1a4646160/tide-dragon-witch-death-a3.mp4","潮汐龍巫-death-a3-take1-採用.mp4"),
]
rows=[]
for act,rel,name in mp4:
    src=V/rel; cp(src,f"actions/{act}/source-mp4/{name}")
    h=hashlib.sha256((D/f"actions/{act}/source-mp4/{name}").read_bytes()).hexdigest()
    rows.append((str(src),f"actions/{act}/source-mp4/{name}",h))
# concept + preview orig (plain copy, not executed)
for p in (ORIG/"concept").rglob("*"):
    if p.is_file(): cp(p,f"concept/{p.relative_to(ORIG/'concept')}")
for p in (ORIG/"preview").rglob("*"):
    if p.is_file(): cp(p,f"preview/{p.relative_to(ORIG/'preview')}")
# padded inputs witch 4
for n in ["witch-move-a-padded.png","witch-attack-padded.png","witch-skill-padded.png","witch-death-padded.png"]:
    cp(W/"padded-inputs"/n,f"concept/實際輸入圖-padded/{n}")
# scripts
for d in ["batch-convert","batch-effects"]:
    for p in (W/d).glob("*.py"): cp(p,f"scripts/{d}/{p.name}")
for p in (W/"tide-witch-idle-a3-v1").glob("*.py"): cp(p,f"scripts/idle/{p.name}")
for p in (W/"tide-witch-racial-a3-take2").glob("*.py"): cp(p,f"scripts/racial/{p.name}")
for p in (W/"tide-witch-racial-a3-take2").glob("*.mjs"): cp(p,f"scripts/racial/{p.name}")
cp(W/"package_witch_delivery.py","scripts/package_witch_delivery.py")
# showcase
cp(W/"潮汐龍巫-全動作展示.html","preview/潮汐龍巫-全動作展示.html")
# docs
(D/"MP4對照表.md").write_text("# MP4 對照表（去重）\n\n每支唯一生成收一份（去音訊版）；同目錄 media-generation-* 原始檔為含音訊對應副本，不重複交付。\n\n| 原路徑 | 交付檔名 | sha256 |\n|---|---|---|\n"+"\n".join(f"| `{a}` | `{b}` | `{h}` |" for a,b,h in rows)+"\n",encoding="utf-8")
print("mp4",len(rows))
