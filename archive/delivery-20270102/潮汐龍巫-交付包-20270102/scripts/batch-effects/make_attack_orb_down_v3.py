# attack projectile horizontal flight v3: launch frame8 (346,80), then y=80 fixed
exec(open('/home/hatch/workspace/skill_show_work/batch-effects/make_effects.py').read().split("# frame params")[0])
import json, pathlib, glob
# params: kind,cx,cy,r,strength,trail,angle
attack={5:('orb',92,120,10,0.55,0,-0.25),6:('orb',160,86,14,0.75,0,-0.25),7:('orb',330,80,17,0.95,0,-0.25),
8:('orb',346,104,20,1.0,34,0),9:('orb',362,104,18,0.95,56,0),10:('orb',374,104,15,0.85,60,0),
11:('orb',382,104,11,0.6,52,0),12:('drop',366,104,0,0.55,0,0),13:('drop',350,104,0,0.3,0,0)}
base=pathlib.Path.home()/'workspace/skill_show_work/tide-witch-attack/out'
frames=sorted(glob.glob(str(base/'frames/*.png')))
body=[Image.open(p).convert('RGBA') for p in frames]
fx=[]
for i in range(1,17):
    L=layer()
    if i in attack:
        kind,cx,cy,r,s,tr,ang=attack[i]
        if kind=='orb': orb(L,cx,cy,r,s,tr,angle=ang)
        else: droplets(L,cx,cy,s)
    fx.append(finish(L))
comp=[]
for b,f in zip(body,fx):
    c=b.copy(); c.alpha_composite(f); comp.append(c)
def atlas(imgs,name):
    at=Image.new('RGBA',(6144,384),(0,0,0,0))
    for i,im in enumerate(imgs): at.paste(im,(i*384,0))
    at.save(base/'atlas'/name)
    at.quantize(colors=256,method=Image.FASTOCTREE).save(base/'atlas'/name.replace('.png','-quantized.png'))
    print(name)
atlas(fx,'atlas-tide-witch-attack-projectile-v3-6144x384-16f.png')
atlas(comp,'atlas-tide-witch-attack-composite-v3-6144x384-16f.png')
for d,imgs in [('frames-projectile-v3',fx),('frames-composite-v3',comp)]:
    (base/d).mkdir(exist_ok=True)
    for i,im in enumerate(imgs,1): im.save(base/d/f'frame-{i:02d}.png')
gif=[]
for c in comp:
    bg=Image.new('RGBA',(384,384),(20,24,32,255)); bg.alpha_composite(c); gif.append(bg.convert('RGB'))
gif[0].save(base/'preview-tide-witch-attack-composite-v3-16f-70ms.gif',save_all=True,append_images=gif[1:],duration=70,loop=0)
for bgc,tag in [((20,24,32),'dark'),((245,245,245),'white')]:
    sheet=Image.new('RGB',(384*4,384*4),bgc)
    for i,c in enumerate(comp):
        bg=Image.new('RGBA',(384,384),bgc+(255,)); bg.alpha_composite(c)
        sheet.paste(bg.convert('RGB'),((i%4)*384,(i//4)*384))
    sheet.resize((1024,1024)).save(base/'qc'/f'contact-composite-v3-{tag}.jpg',quality=92)
qc={'action':'attack','version':'v3-orb-down-24px','ms_per_frame':70,'launch_frame':8,
 'atlases':{'projectile':'atlas-tide-witch-attack-projectile-v3-6144x384-16f.png','composite':'atlas-tide-witch-attack-composite-v3-6144x384-16f.png'},
 'frames':{str(i):({'kind':attack[i][0],'center':attack[i][1:3],'radius':attack[i][3],'strength':attack[i][4],'trail':attack[i][5],'angle':attack[i][6]} if i in attack else None) for i in range(1,17)},
 'notes':'orb shifted down 24px: y=104 fixed frames 8-13 horizontal, angle=0; charge 5-7 unchanged at staff tip; composite unquantized preferred'}
(base/'qc'/'qc-attack-effects-v3.json').write_text(json.dumps(qc,ensure_ascii=False,indent=1))
print('done')
