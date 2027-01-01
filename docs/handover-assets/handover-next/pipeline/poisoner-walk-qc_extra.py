from PIL import Image
import numpy as np, os
root=os.path.expanduser('~/workspace/skill-show-poisoner-walk')
atlas=Image.open(f'{root}/out-final/atlas-move-3072x384.png').convert('RGBA')
frames=[atlas.crop((i*384,0,(i+1)*384,384)) for i in range(8)]
def median_color(fr,box):
    a=np.asarray(fr.crop(box)).astype(float)
    m=a[:,:,3]>200
    return [round(float(np.median(a[:,:,c][m])),1) for c in range(3)]
# robe torso box, face/skin box, flask box (approx fixed regions)
for name,box in [('robe',(150,150,210,230)),('hood',(170,80,230,130)),('flask-waist',(120,235,200,275))]:
    cols=[median_color(f,box) for f in frames]
    print(name,cols)
    print(' channel range',[round(max(c[i] for c in cols)-min(c[i] for c in cols),1) for i in range(3)])
arr=[np.asarray(f).astype(float) for f in frames]
for i in range(8):
    j=(i+1)%8
    print(f'diff {i+1}->{j+1}',round(float(np.abs(arr[i]-arr[j]).mean()),2))
