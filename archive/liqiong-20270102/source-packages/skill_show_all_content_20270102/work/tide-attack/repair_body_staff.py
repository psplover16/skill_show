from PIL import Image
import pathlib, numpy as np
base=pathlib.Path.home()/"workspace/skill_show_work/tide-attack/out16"
im=Image.open(base/"atlas-attack-body-6144x384.png").convert("RGBA")
def frame(i): return im.crop(((i-1)*384,0,i*384,384))
def transplant(target,donor,dx,dy):
    t=np.asarray(frame(target)).copy(); d=np.asarray(frame(donor))
    # clear staff-head region
    t[45:178,185:340]=0
    reg=d[45:178,185:340]
    ys,xs=np.where(reg[:,:,3]>10)
    for y,x in zip(ys,xs):
        ty,tx=45+y+dy,185+x+dx
        if 0<=ty<384 and 0<=tx<384: t[ty,tx]=reg[y,x]
    im.paste(Image.fromarray(t,"RGBA"),((target-1)*384,0))
transplant(5,6,-8,10)
transplant(10,9,6,4)
im.save(base/"atlas-attack-body-6144x384.png")
frames=[im.crop((i*384,0,(i+1)*384,384)) for i in range(16)]
gif=[]
for fr in frames:
    bg=Image.new("RGB",(384,384),(35,47,71)); bg.paste(fr,(0,0),fr); gif.append(bg)
gif[0].save(base/"tide-attack-body.gif",save_all=True,append_images=gif[1:],duration=70,loop=0)
z=Image.new("RGB",(900,300),(35,47,71))
for j,i in enumerate([4,5,6]):
    fr=im.crop(((i-1)*384+120,40,(i-1)*384+320,240)).resize((300,300),Image.NEAREST)
    bg=Image.new("RGB",(300,300),(35,47,71)); bg.paste(fr,(0,0),fr); z.paste(bg,(j*300,0))
z2=Image.new("RGB",(900,300),(35,47,71))
for j,i in enumerate([9,10,11]):
    fr=im.crop(((i-1)*384+120,40,(i-1)*384+320,240)).resize((300,300),Image.NEAREST)
    bg=Image.new("RGB",(300,300),(35,47,71)); bg.paste(fr,(0,0),fr); z2.paste(bg,(j*300,0))
z.save("/tmp/repair5.png"); z2.save("/tmp/repair10.png")
print("done")
