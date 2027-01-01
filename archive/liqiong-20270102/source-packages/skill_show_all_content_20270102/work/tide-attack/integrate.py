import base64, io, json, pathlib, re
from PIL import Image
import numpy as np

work = pathlib.Path.home()/"workspace/skill_show_work/tide-attack/out"
repo = pathlib.Path.home()/"workspace/skill_show"
fam = repo/"families/elf/elf-tide-maiden"
names = ["atlas-attack-3072x384","atlas-attack-body-3072x384","atlas-projectile-waterball-3072x384","atlas-attack-combined-3072x384"]
quant = {}
for name in names:
    im = Image.open(work/f"{name}.png").convert("RGBA")
    q = im.quantize(colors=256, method=Image.FASTOCTREE)
    buf = io.BytesIO(); q.save(buf, format="PNG", optimize=True)
    data = buf.getvalue(); quant[name] = data
    (fam/f"{name}.png.b64").write_bytes(base64.b64encode(data))
    # verify round-trip
    back = Image.open(io.BytesIO(base64.b64decode((fam/f"{name}.png.b64").read_bytes()))).convert("RGBA")
    a = np.asarray(back)[:,:,3]
    print(name, back.size, len(data), "alpha>25 px", int((a>25).sum()))

# monster.json
mp = fam/"monster.json"
m = json.loads(mp.read_text())
m["actions"]["attack"]["notes"] = "2027-01-01 普攻水球重生 take5 抽8格(來源格1/24/40/52/58/76/84/96) scale0.55(720源) 140ms/格 釋放格5 銳化v20 基準y=374 邊距L/T/R>=26 錨點步移<=0.85px 本體高278較idle314小(共用縮放取捨)"
m["actions"]["attack"]["projectile"]["notes"] = "水球三版齊全:本體(釋放後去水球)/投射物(1-2格空,3-4蓄力,5-8飛行,完整一顆含水花拖尾)/合成預覽;杖端寶珠全程保留"
mp.write_text(json.dumps(m, ensure_ascii=False, indent=2)+"\n")

# showcase: replace DATA src/notes for the 4 attack cards only
sp = repo/"docs/showcase-20270101/elf-tide-maiden.html"
s = sp.read_text()
match = re.search(r"const DATA=(\[.*?\]);\nconst grid", s, re.S)
data = json.loads(match.group(1))
notes = {
 "潮月巫女 普攻": ("atlas-attack-3072x384", "2027-01-01 重生take5 8格 釋放格5 scale0.55 140ms/格 銳化v20 邊距>=26 錨點步移<=0.85"),
 "潮月巫女 投射物水球": ("atlas-projectile-waterball-3072x384", "水球投射物:1-2格空 3-4蓄力 5-8飛行 完整一顆"),
 "潮月巫女 普攻本體": ("atlas-attack-body-3072x384", "普攻本體:釋放後去水球 杖端寶珠保留"),
 "潮月巫女 普攻合成預覽": ("atlas-attack-combined-3072x384", "合成預覽=本體+水球"),
}
for d in data:
    if d["title"] in notes:
        name, note = notes[d["title"]]
        d["src"] = "data:image/png;base64," + base64.b64encode(quant[name]).decode()
        d["note"] = note
        d["frames"] = 8; d["durationSec"] = 1.12
new_s = s[:match.start(1)] + json.dumps(data, ensure_ascii=False) + s[match.end(1):]
sp.write_text(new_s)
print("showcase bytes", len(new_s), "cards", [(d["title"], d["frames"]) for d in data])
