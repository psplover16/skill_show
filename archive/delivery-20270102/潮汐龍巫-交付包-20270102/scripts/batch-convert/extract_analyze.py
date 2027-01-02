import subprocess, pathlib, json
import numpy as np
from PIL import Image
jobs={
 "tide-witch-move-a":("~/workspace/video-projects/1fba5622-758e-5434-a867-ffde273c3ea9/tide-dragon-witch-move-a-a3.mp4",70),
 "tide-witch-attack":("~/workspace/video-projects/00bb698c-d1e9-5fcb-97f7-40bfcf484544/tide-dragon-witch-attack-a3.mp4",70),
 "tide-witch-skill":("~/workspace/video-projects/7babcbac-6118-514e-8517-845bdbc88b02/tide-dragon-witch-skill-a3.mp4",105),
 "tide-witch-death":("~/workspace/video-projects/879569d4-a177-5b4b-984a-4ba1a4646160/tide-dragon-witch-death-a3.mp4",140),
 "forest-priestess-idle":("~/workspace/video-projects/3753c6a7-e21b-59b9-b0d3-610fe7508486/forest-dragon-priestess-idle.mp4",88),
 "forest-priestess-move-a":("~/workspace/video-projects/8df4e851-da0a-5cc9-b901-87bfe3423a85/forest-dragon-priestess-move-a.mp4",70),
}
root=pathlib.Path.home()/"workspace/skill_show_work"
for name,(mp4,ms) in jobs.items():
    d=root/name; frames=d/"frames-source96"; frames.mkdir(parents=True,exist_ok=True)
    if len(list(frames.glob("*.png")))<96:
        subprocess.run(["ffmpeg","-y","-v","error","-i",str(pathlib.Path(mp4).expanduser()),"-fps_mode","passthrough",str(frames/"frame_%03d.png")],check=True)
    files=sorted(frames.glob("*.png")); stats=[]
    for i,f in enumerate(files):
        a=np.array(Image.open(f).convert("RGB")).astype(int)
        excess=np.minimum(a[:,:,0],a[:,:,2])-a[:,:,1]
        mask=excess<90
        ys,xs=np.where(mask)
        # sharpness: gradient magnitude on green channel inside bbox
        g=a[:,:,1].astype(float)
        sharp=float(np.mean(np.abs(np.diff(g,axis=1)))+np.mean(np.abs(np.diff(g,axis=0))))
        stats.append(dict(i=i,x0=int(xs.min()),x1=int(xs.max()),y0=int(ys.min()),y1=int(ys.max()),
            cx=float(xs.mean()),cy=float(ys.mean()),sharp=round(sharp,3)))
    (d/"analyze96.json").write_text(json.dumps(stats))
    mm=[min(s['x0'] for s in stats),min(s['y0'] for s in stats),719-max(s['x1'] for s in stats),719-max(s['y1'] for s in stats)]
    touch=[s['i'] for s in stats if s['x0']==0 or s['y0']==0 or s['x1']==719 or s['y1']==719]
    print(name,len(files),"minMargins L/T/R/B",mm,"touch",touch,
          "bboxW",min(s['x1']-s['x0'] for s in stats),max(s['x1']-s['x0'] for s in stats),
          "bboxH",min(s['y1']-s['y0'] for s in stats),max(s['y1']-s['y0'] for s in stats))
    # contact sheet every 4 frames, 6x4
    thumbs=[]
    for i in range(0,96,4):
        thumbs.append(Image.open(files[i]).convert("RGB").resize((240,240)))
    sheet=Image.new("RGB",(240*6,240*4),(20,20,20))
    for j,t in enumerate(thumbs): sheet.paste(t,((j%6)*240,(j//6)*240))
    (d/"out").mkdir(exist_ok=True)
    sheet.save(d/"out"/"contact-96-step4.jpg",quality=85)
