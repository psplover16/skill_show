from PIL import Image
import json, hashlib, pathlib
ROOT=pathlib.Path.home()/'workspace/skill_show_work/forest-priestess-attack/out'
src=ROOT/'atlas/atlas-forest-priestess-attack-razor-leaf-appear-ready-6144x384-16f.png'
im=Image.open(src).convert('RGBA'); assert im.size==(6144,384)
frames=[im.crop((i*384,0,(i+1)*384,384)) for i in range(16)]
def quantize(img):
    # 256-color quantized preserving alpha (same approach as prior atlases)
    alpha=img.getchannel('A')
    rgb=Image.new('RGB',img.size,(0,0,0)); rgb.paste(img,mask=alpha)
    q=rgb.quantize(colors=255,method=Image.MEDIANCUT).convert('RGBA')
    q.putalpha(alpha); return q
def build(name,idxs,label):
    atlas=Image.new('RGBA',(384*len(idxs),384),(0,0,0,0))
    for j,i in enumerate(idxs): atlas.paste(frames[i],(j*384,0))
    p=ROOT/f'atlas/atlas-forest-priestess-attack-razor-leaf-{name}-{384*len(idxs)}x384-{len(idxs)}f.png'
    atlas.save(p)
    qp=p.with_name(p.stem+'-quantized.png'); quantize(atlas).save(qp)
    gif=ROOT/f'preview-forest-priestess-attack-razor-leaf-{name}-{len(idxs)}f-70ms.gif'
    gframes=[]
    for i in idxs:
        bg=Image.new('RGBA',(384,384),(24,28,36,255)); bg.alpha_composite(frames[i]); gframes.append(bg.convert('RGB'))
    gframes[0].save(gif,save_all=True,append_images=gframes[1:],duration=70,loop=0)
    # verify each cell pixel-identical to source frame
    chk=Image.open(p).convert('RGBA'); ok=[]
    for j,i in enumerate(idxs):
        cell=chk.crop((j*384,0,(j+1)*384,384))
        ok.append(cell.tobytes()==frames[i].tobytes())
    qc={'label':label,'source':src.name,'source_frames_1based':[i+1 for i in idxs],
        'frames':len(idxs),'cell':384,'ms_per_frame':70,'atlas':p.name,'atlas_size':list(atlas.size),
        'quantized':qp.name,'gif':gif.name,'cells_pixel_identical_to_source':ok,
        'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),
        'alpha_bbox_per_frame':[list(frames[i].getchannel('A').getbbox() or ()) for i in idxs]}
    qcp=ROOT/f'qc/qc-attack-razor-leaf-{name}.json'; qcp.parent.mkdir(exist_ok=True)
    qcp.write_text(json.dumps(qc,ensure_ascii=False,indent=2))
    print(name,atlas.size,'identical',all(ok),p.name,qp.name,gif.name,qcp.name)
build('front',list(range(0,9)),'attack 飛葉快刀特效單獨版(前) 第1-9格')
build('middle',list(range(9,16)),'attack 飛葉快刀特效單獨版(中) 第10-16格')
# contact sheet both on dark
sheet=Image.new('RGB',(384*9//2,384),(24,28,36))
for j in range(16):
    t=frames[j].resize((192,192))
    sheet.paste(t,((j%9)*192,(j//9)*192),t)
sheet.save(ROOT/'qc/contact-razor-leaf-front-middle-dark.jpg',quality=90)
print('contact ok')
