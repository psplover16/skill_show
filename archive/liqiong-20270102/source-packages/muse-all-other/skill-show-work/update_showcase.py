#!/usr/bin/env python3
"""Usage: update_showcase.py <html> <title> <frames> <durationSec> <atlas_png> <note> [--after TITLE_SUBSTR]"""
import re, json, base64, sys, pathlib
html, title, frames, dur, atlas, note = sys.argv[1:7]
after = sys.argv[8] if len(sys.argv)>8 and sys.argv[7]=="--after" else None
p=pathlib.Path(html).expanduser(); s=p.read_text()
m=re.search(r'const DATA=(\[.*?\]);\n',s,re.S); data=json.loads(m.group(1))
src="data:image/png;base64,"+base64.b64encode(pathlib.Path(atlas).expanduser().read_bytes()).decode()
entry=dict(title=title,frames=int(frames),durationSec=float(dur),src=src,note=note)
data=[d for d in data if d["title"]!=title]
if after:
    idx=next((i for i,d in enumerate(data) if after in d["title"]),len(data)-1)
    data.insert(idx+1,entry)
else:
    data.append(entry)
s=s[:m.start(1)]+json.dumps(data,ensure_ascii=False)+s[m.end(1):]
p.write_text(s); print("updated",p,title,"cards",len(data))
