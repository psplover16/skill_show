#!/usr/bin/env python3
"""驗證九濤交接整合：monster.json 合法、圖集尺寸=格數x384、
展示頁卡數與內嵌圖尺寸一致、引用路徑存在。
用法：python3 tools/verify-jiutao-20270102.py
"""
import base64, json, os, re, struct, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TARGETS = [('elf', 'elf-blood-berserker'), ('elf', 'elf-panther-tamer'),
           ('dragon', 'dragon-rock-armor'), ('dragon', 'dragon-tide-witch')]
def pngsize(raw):
    assert raw[:8] == b'\x89PNG\r\n\x1a\n'
    return struct.unpack('>II', raw[16:24])
ok = True
for fam, slug in TARGETS:
    mdir = os.path.join(ROOT, 'families', fam, slug)
    monster = json.load(open(os.path.join(mdir, 'monster.json'), encoding='utf-8'))
    for key, a in monster['actions'].items():
        p = os.path.join(mdir, a['atlas'] + '.b64')
        if not os.path.exists(p):
            print('MISSING', p); ok = False; continue
        w, h = pngsize(base64.b64decode(open(p).read().strip()))
        if (w, h) != (a['frames'] * 384, 384):
            print('SIZE MISMATCH', slug, key, w, h, a['frames']); ok = False
    page = os.path.join(ROOT, 'docs', 'showcase-20270101', slug + '.html')
    html = open(page, encoding='utf-8').read()
    data = json.loads(re.search(r'const DATA=(\[.*?\]);\n', html, re.S).group(1))
    expect = len(monster['actions']) + (1 if slug == 'dragon-tide-witch' else 0)
    # 精靈頁含 projectile/wave 展開，卡數 >= 動作數
    if fam == 'dragon' and len(data) != expect:
        print('CARD COUNT', slug, len(data), expect); ok = False
    for d in data:
        w, h = pngsize(base64.b64decode(d['src'].split(',', 1)[1]))
        if d['key'] == 'concept-a3':
            if (w, h) != (1024, 1024):
                print('CONCEPT SIZE', w, h); ok = False
        elif (w, h) != (d['frames'] * 384, 384):
            print('EMBED SIZE', slug, d['key'], w, h); ok = False
    print(slug, len(monster['actions']), 'actions,', len(data), 'showcase cards, page', os.path.getsize(page), 'bytes')
print('ALL OK' if ok else 'FAILED')
sys.exit(0 if ok else 1)
