#!/usr/bin/env python3
"""重建龍族高等展示頁（岩甲地龍全套、潮汐龍巫未完成狀態頁）。
只讀 families/dragon/<slug>/monster.json 與 .png.b64，原 bytes 內嵌，
384px 原尺寸、全中文、格數顯示、重新播放。潮汐龍巫 A3 定妝圖為
1024 原圖內嵌、展示等比縮放並標明，六支動作 0/6 未完成誠實標示。
用法：python3 tools/build-dragon-high-showcase-20270102.py
"""
import base64, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
# 借用精靈展示模板：讀取腳本文字擷取 TEMPLATE，避免重複維護
src = open(os.path.join(ROOT, 'tools', 'build-elf-high-showcase-20270102.py'), encoding='utf-8').read()
TEMPLATE = src.split('TEMPLATE = """', 1)[1].split('"""', 1)[0]

def build(slug, extra=None):
    mdir = os.path.join(ROOT, 'families', 'dragon', slug)
    monster = json.load(open(os.path.join(mdir, 'monster.json'), encoding='utf-8'))
    data = []
    for key, a in monster['actions'].items():
        b64 = open(os.path.join(mdir, a['atlas'] + '.b64'), encoding='utf-8').read().strip()
        assert base64.b64decode(b64)[:8] == b'\x89PNG\r\n\x1a\n'
        data.append({'key': key, 'label': a.get('label', key), 'atlas': a['atlas'],
                     'frames': a['frames'], 'durationSec': a['durationSec'],
                     'loop': bool(a.get('loop')), 'notes': (a.get('status', '') + ' ' + a.get('notes', '')).strip(),
                     'src': 'data:image/png;base64,' + b64})
    if extra:
        data = extra(mdir, monster) + data
    title = monster.get('displayName', slug)
    if slug == 'dragon-tide-witch':
        title += '（未完成 0/6，定妝A3＋投射物預備版）'
    html = (TEMPLATE.replace('__TITLE__', title)
            .replace('__COUNT__', str(len(data)))
            .replace('__DATA__', json.dumps(data, ensure_ascii=False)))
    out = os.path.join(ROOT, 'docs', 'showcase-20270101', slug + '.html')
    open(out, 'w', encoding='utf-8').write(html)
    print(slug, len(data), 'cards', os.path.getsize(out), 'bytes')

def tide_extra(mdir, monster):
    b64 = open(os.path.join(mdir, 'input-a3-1024.png.b64'), encoding='utf-8').read().strip()
    return [{'key': 'concept-a3', 'label': '定妝圖 A3 輕盈飄逸版（選定）',
             'atlas': 'input-a3-1024.png', 'frames': 1, 'durationSec': 1.0, 'loop': False,
             'notes': '1024x1024洋紅底原圖內嵌、展示等比縮放；尾巴身體後方、法杖右手。六支動作0/6未生成，prompt在archive/jiutao-20270102/，待接手。' + monster['notes'],
             'src': 'data:image/png;base64,' + b64}]

build('dragon-rock-armor')
build('dragon-tide-witch', tide_extra)
