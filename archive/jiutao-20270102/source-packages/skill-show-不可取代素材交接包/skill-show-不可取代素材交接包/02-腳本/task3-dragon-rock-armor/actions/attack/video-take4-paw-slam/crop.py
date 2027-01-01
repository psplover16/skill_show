from pathlib import Path
from PIL import Image, ImageDraw
ROOT=Path(__file__).resolve().parent; paths=sorted((ROOT/'frames-source96').glob('frame_*.png'))
idxs=list(range(36,60,2))+[47,49,51,53,55]
idxs=sorted(set(idxs))
cols=6; cw,ch=340,380
rows=(len(idxs)+cols-1)//cols
S=Image.new('RGB',(cols*cw,rows*(ch+22)),(255,0,255)); d=ImageDraw.Draw(S)
for j,i in enumerate(idxs):
    im=Image.open(paths[i]).convert('RGB').crop((340,160,720,560)).resize((cw,ch),Image.LANCZOS)
    x=(j%cols)*cw; y=(j//cols)*(ch+22); S.paste(im,(x,y+22))
    d.rectangle([x,y,x+110,y+22],fill=(0,0,0)); d.text((x+4,y+5),f'src {i}',fill=(255,255,255))
S.save(ROOT/'qc'/'candidate-crop-frontleg.jpg',quality=92); print(S.size,idxs)
# also full frames 42,44,46,48,50 side by side bigger
idxs2=[40,42,44,46,48,50,52,55]
S2=Image.new('RGB',(4*480,2*502),(255,0,255)); d2=ImageDraw.Draw(S2)
for j,i in enumerate(idxs2):
    im=Image.open(paths[i]).convert('RGB').resize((480,480),Image.LANCZOS)
    x=(j%4)*480; y=(j//4)*502; S2.paste(im,(x,y+22))
    d2.rectangle([x,y,x+110,y+22],fill=(0,0,0)); d2.text((x+4,y+5),f'src {i}',fill=(255,255,255))
S2.save(ROOT/'qc'/'candidate-keyframes.jpg',quality=92); print(S2.size)
