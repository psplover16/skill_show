from PIL import Image
import json, pathlib
base = pathlib.Path.home()/"workspace/skill-show-20270102/task3-dragon-rock-armor/candidates"
srcs = {
 "A": base/"media-generation-game-sprite-character-concept-0-4eb03729-3fce-4f27-98b1-dfd7e5e3a929.webp",
 "B": base/"media-generation-game-sprite-character-concept-0-6324444a-cc08-4f71-8a2e-0e670cdea0fa.webp",
}
out = {}
for k, p in srcs.items():
    im = Image.open(p).convert("RGB")
    assert im.size == (1024,1024), im.size
    px = im.load()
    corners = [px[0,0], px[1023,0], px[0,1023], px[1023,1023]]
    # normalize near-magenta background to pure #FF00FF
    data = []
    for r,g,b in im.getdata():
        if r>180 and b>180 and g<110 and abs(r-b)<70:
            data.append((255,0,255))
        else:
            data.append((r,g,b))
    im.putdata(data)
    # bbox of non-magenta
    mask = Image.new("L", im.size, 0)
    mask.putdata([0 if c==(255,0,255) else 255 for c in data])
    bbox = mask.getbbox()
    margins = {"left":bbox[0],"top":bbox[1],"right":1024-bbox[2],"bottom":1024-bbox[3]}
    dst = base/f"rock-armor-dragon-concept-{k}-1024.png"
    im.save(dst)
    your = pathlib.Path.home()/f"workspace/your_files/岩甲地龍-定妝圖-{k}.png"
    im.save(your)
    out[k] = {"src":str(p),"png":str(dst),"your_files":str(your),"corners_before":corners,"bbox":bbox,"margins":margins,"size":im.size}
print(json.dumps(out, ensure_ascii=False, indent=2))
(base/"qc-concept.json").write_text(json.dumps(out,ensure_ascii=False,indent=2))
