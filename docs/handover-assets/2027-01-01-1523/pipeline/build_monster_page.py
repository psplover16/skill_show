#!/usr/bin/env python3
"""build_monster_page.py <monster-dir> <out.html> <title> [extra-spec.json]
All actions from monster.json (skip unselected), quantized embed."""
import base64, io, json, pathlib, subprocess, sys
from PIL import Image
d = pathlib.Path(sys.argv[1]).expanduser(); out = sys.argv[2]; title = sys.argv[3]
extra = json.loads(pathlib.Path(sys.argv[4]).read_text()) if len(sys.argv) > 4 else []
mj = json.loads((d / "monster.json").read_text())
names = {"idle":"靜態","move-a":"移動A（定版）","move-b":"移動B（未選）","move-c":"移動C（未選）",
 "attack":"普通攻擊","shoot":"射擊","rally":"集結","death":"死亡","revive":"復活",
 "death-revive":"死亡＋復活連續","racial":"種族技","skill-charge":"衝鋒技能",
 "skill-summon":"召喚技能","effect-summon":"召喚特效","attack-combined":"攻擊合成預覽",
 "shoot-combined":"射擊合成預覽"}
spec = list(extra)
for k, v in mj["actions"].items():
    if v.get("unselected"): continue
    b64f = d / (v["atlas"] + ".b64")
    if not b64f.exists(): print("skip missing", k); continue
    label = names.get(k, k)
    if k.startswith("projectile"): label = "投射物（" + k + "）"
    spec.append({"title": f"{mj['name']} {label}", "b64file": str(b64f),
                 "frames": v["frames"], "durationSec": v["durationSec"]})
# quantize b64 images to keep page <2.5MB: write q pngs
tmp = pathlib.Path("/tmp/monster-page"); tmp.mkdir(exist_ok=True)
for i, s in enumerate(spec):
    if "b64file" in s:
        im = Image.open(io.BytesIO(base64.b64decode(pathlib.Path(s["b64file"]).read_text()))).convert("RGBA")
        q = tmp / f"{i}.png"; im.quantize(colors=256, method=Image.FASTOCTREE).save(q, optimize=True)
        s["png"] = str(q); del s["b64file"]
    elif "png" in s:
        im = Image.open(pathlib.Path(s["png"]).expanduser()).convert("RGBA")
        q = tmp / f"{i}.png"; im.quantize(colors=256, method=Image.FASTOCTREE).save(q, optimize=True)
        s["png"] = str(q)
sp = tmp / "spec.json"; sp.write_text(json.dumps(spec, ensure_ascii=False))
print([s["title"] for s in spec])
subprocess.run(["python3", str(pathlib.Path.home()/"workspace/skill-show-work-2027/build_showcase.py"),
                out, title, str(sp)], check=True)
