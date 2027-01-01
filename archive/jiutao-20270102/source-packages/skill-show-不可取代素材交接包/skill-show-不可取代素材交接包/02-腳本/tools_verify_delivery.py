import os, json, csv, sys
import numpy as np
from PIL import Image
root=sys.argv[1]
def info(p):
    im=Image.open(p); return {'path':os.path.relpath(p,root),'size':im.size,'mode':im.mode,'bytes':os.path.getsize(p)}
out={}
out['atlas']=info(os.path.join(root,'atlas/atlas-death-6144x384.png'))
out['quantized']=info(os.path.join(root,'atlas/atlas-death-6144x384-quantized.png'))
out['input']=info(os.path.join(root,'source/input-bottom-1024.png'))
# atlas per-frame margins/coverage
atlas=np.asarray(Image.open(os.path.join(root,'atlas/atlas-death-6144x384.png')).convert('RGBA'))
frames=[]
for i in range(16):
    cell=atlas[:,i*384:(i+1)*384]
    ys,xs=np.where(cell[...,3]>24)
    bb=[int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())]
    frames.append({'frame':i+1,'bbox':bb,'margins_LTRB':[bb[0],bb[1],383-bb[2],383-bb[3]],'coverage':round(float((cell[...,3]>24).mean()),4)})
out['atlas_frames']=frames
out['atlas_min_margins_LTRB']=[min(f['margins_LTRB'][k] for f in frames) for k in range(4)]
# gif
gif=Image.open(os.path.join(root,'atlas/preview-death-16f-140ms.gif'))
durs=[]; n=0
try:
    while True:
        durs.append(gif.info.get('duration')); n+=1; gif.seek(gif.tell()+1)
except EOFError: pass
out['gif']={'size':gif.size,'frames':n,'durations_ms':durs,'total_ms':sum(d for d in durs if d),'loop':gif.info.get('loop'),'bytes':os.path.getsize(os.path.join(root,'atlas/preview-death-16f-140ms.gif'))}
# selected frames
sel=sorted(os.listdir(os.path.join(root,'frames/selected16')))
out['selected16']={'count':len(sel),'files':sel,'sizes':sorted(set(Image.open(os.path.join(root,'frames/selected16',f)).size for f in sel))}
# qc
out['qc_csv_rows']=list(csv.reader(open(os.path.join(root,'qc/qc.csv'),encoding='utf-8')))
qc=json.load(open(os.path.join(root,'qc/qc.json'),encoding='utf-8'))
out['qc_json_type']=type(qc).__name__
out['qc_json_keys']=list(qc.keys()) if isinstance(qc,dict) else len(qc)
out['qc_json_preview']=json.dumps(qc,ensure_ascii=False)[:3000]
out['readme']=open(os.path.join(root,'README-QC.md'),encoding='utf-8').read()
out['prompt_head']=open(os.path.join(root,'source/prompt-take1.txt'),encoding='utf-8',errors='replace').read()[:1200]
html=open(os.path.join(root,'showcase-elf-blood-berserker-death.html'),encoding='utf-8',errors='replace').read()
out['showcase']={'bytes':len(html.encode()),'has_384':'384' in html,'has_140':'140' in html,'has_counter':('/ 16' in html or '/16' in html)}
for d,_,fs in os.walk(root):
    for f in fs:
        if f.endswith('.mp4'):
            p=os.path.join(d,f); out.setdefault('mp4s',[]).append({'path':os.path.relpath(p,root),'bytes':os.path.getsize(p)})
print(json.dumps(out,ensure_ascii=False,indent=2,default=str))
