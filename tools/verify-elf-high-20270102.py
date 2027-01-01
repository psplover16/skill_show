#!/usr/bin/env python3
"""驗證墮落精靈高等五隻：monster.json 合法、圖集存在且尺寸=格數*384x384、
展示頁 DATA 可解析且內嵌圖尺寸一致。用法：python3 tools/verify-elf-high-20270102.py"""
import base64, json, os, re, struct, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MONSTERS = ['elf-blood-berserker', 'elf-tree-watcher', 'elf-panther-tamer',
            'elf-tide-maiden', 'elf-shadow-panther']
def png_size(raw):
    assert raw[:8] == b'\x89PNG\r\n\x1a\n'
    return struct.unpack('>II', raw[16:24])
def flatten(actions):
    for key, a in actions.items():
        yield key, a
        p = a.get('projectile')
        if p:
            yield key+'-body', {'atlas': p['bodyAtlas'], 'frames': p['frames']}
            yield key+'-projectile', {'atlas': p['atlas'], 'frames': p['frames']}
            yield key+'-combined', {'atlas': p['combinedAtlas'], 'frames': p['frames']}
        w = a.get('wave')
        if w:
            yield key+'-wave', {'atlas': w['atlas'], 'frames': w['frames']}
            for sk, seg in w.get('segments', {}).items():
                yield key+'-wave-'+sk, {'atlas': seg['atlas'], 'frames': seg['frames']}
errors = []
for slug in MONSTERS:
    mdir = os.path.join(ROOT, 'families', 'elf', slug)
    monster = json.load(open(os.path.join(mdir, 'monster.json'), encoding='utf-8'))
    acts = list(flatten(monster['actions']))
    for key, a in acts:
        path = os.path.join(mdir, a['atlas'] + '.b64')
        if not os.path.exists(path):
            errors.append(f'{slug} {key} 缺圖集 {a["atlas"]}.b64'); continue
        raw = base64.b64decode(open(path, encoding='utf-8').read().strip())
        w, h = png_size(raw)
        if (w, h) != (a['frames'] * 384, 384):
            errors.append(f'{slug} {key} 尺寸 {w}x{h} != {a["frames"]*384}x384')
    page = os.path.join(ROOT, 'docs', 'showcase-20270101', slug + '.html')
    html = open(page, encoding='utf-8').read()
    m = re.search(r'const DATA=(\[.*?\]);\n', html, re.S)
    if not m:
        errors.append(f'{slug} 展示頁無 DATA'); continue
    data = json.loads(m.group(1))
    if len(data) != len(acts):
        errors.append(f'{slug} 展示頁 {len(data)} 招 != monster.json {len(acts)} 招')
    for d in data:
        raw = base64.b64decode(d['src'].split(',', 1)[1])
        w, h = png_size(raw)
        if (w, h) != (d['frames'] * 384, 384):
            errors.append(f'{slug} 展示 {d["key"]} 尺寸 {w}x{h} 不符')
    print(slug, len(acts), 'actions OK', os.path.getsize(page), 'bytes')
if errors:
    print('FAIL'); [print(' -', e) for e in errors]; sys.exit(1)
print('ALL OK')
