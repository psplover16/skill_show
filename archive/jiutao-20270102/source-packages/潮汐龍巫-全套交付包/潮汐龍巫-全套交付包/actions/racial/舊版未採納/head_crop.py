from pathlib import Path
from PIL import Image, ImageDraw
ROOT=Path(__file__).resolve().parent; paths=sorted((ROOT/'frames-source96').glob('frame_*.png'))
sel=[0,16,24,32,40,44,48,52,54,56,60,64,72,80,88,95]
sheet=Image.new('RGB',(4*360,4*380),(255,0,255)); d=ImageDraw.Draw(sheet)
for i,src in enumerate(sel):
    im=Image.open(paths[src]).convert('RGB').crop((280,20,620,360)).resize((360,360),Image.LANCZOS)
    x=(i%4)*360; y=(i//4)*380; sheet.paste(im,(x,y+20))
    d.rectangle([x,y,x+110,y+20],fill=(0,0,0)); d.text((x+4,y+4),f'src {src}',fill=(255,255,255))
sheet.save(ROOT/'qc'/'head-crop.jpg',quality=92); print(sel)
