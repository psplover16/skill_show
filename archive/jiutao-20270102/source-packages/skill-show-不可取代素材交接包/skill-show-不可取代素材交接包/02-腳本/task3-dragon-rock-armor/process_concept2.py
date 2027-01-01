from PIL import Image
import json, pathlib
base = pathlib.Path.home()/"workspace/skill-show-20270102/task3-dragon-rock-armor/candidates"
scales = {"A":0.90, "B":0.97}
out={}
for k,s in scales.items():
    p = base/f"rock-armor-dragon-concept-{k}-1024.png"
    im = Image.open(p).convert("RGB")
    data=list(im.getdata())
    mask=Image.new("L",im.size,0); mask.putdata([0 if c==(255,0,255) else 255 for c in data])
    bbox=mask.getbbox(); crop=im.crop(bbox)
    nw,nh=round(crop.width*s),round(crop.height*s)
    crop=crop.resize((nw,nh), Image.LANCZOS)
    # re-normalize magenta in resized crop
    d=[(255,0,255) if (r>180 and b>180 and g<120 and abs(r-b)<80) else (r,g,b) for r,g,b in crop.getdata()]
    crop.putdata(d)
    canvas=Image.new("RGB",(1024,1024),(255,0,255))
    x=(1024-nw)//2; y=(1024-nh)//2
    canvas.paste(crop,(x,y))
    canvas.save(p)
    your=pathlib.Path.home()/f"workspace/your_files/岩甲地龍-定妝圖-{k}.png"; canvas.save(your)
    data=list(canvas.getdata()); mask=Image.new("L",canvas.size,0); mask.putdata([0 if c==(255,0,255) else 255 for c in data])
    bb=mask.getbbox(); margins={"left":bb[0],"top":bb[1],"right":1024-bb[2],"bottom":1024-bb[3]}
    out[k]={"scale_applied":s,"bbox":bb,"margins":margins,"png":str(p),"your_files":str(your)}
print(json.dumps(out,ensure_ascii=False,indent=2))
(base/"qc-concept-final.json").write_text(json.dumps(out,ensure_ascii=False,indent=2))
