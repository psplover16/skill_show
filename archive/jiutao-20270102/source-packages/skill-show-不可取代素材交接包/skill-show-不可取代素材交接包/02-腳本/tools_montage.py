import sys, os
from PIL import Image, ImageDraw
frames_dir, out, step = sys.argv[1], sys.argv[2], int(sys.argv[3])
files=sorted(f for f in os.listdir(frames_dir) if f.endswith('.png'))
sel=list(range(0,len(files),step))
if sel[-1]!=len(files)-1: sel.append(len(files)-1)
cols=6; cell=240; rows=(len(sel)+cols-1)//cols
sheet=Image.new('RGB',(cols*cell,rows*cell),(255,0,255))
d=ImageDraw.Draw(sheet)
for i,idx in enumerate(sel):
    im=Image.open(os.path.join(frames_dir,files[idx])).convert('RGB').resize((cell,cell))
    x,y=(i%cols)*cell,(i//cols)*cell
    sheet.paste(im,(x,y)); d.rectangle([x,y,x+52,y+22],fill=(0,0,0)); d.text((x+6,y+5),str(idx+1),fill=(255,255,0))
sheet.save(out); print(out, sheet.size, [i+1 for i in sel])
