#!/usr/bin/env python3
"""熔岩 Phase0+弱小4隻 builder: 洋紅去背/連通歸格/共用縮放校正/錨點對齊/圖集b64/GIF/monster.json
四規則: 左右手(生成prompt定版+目視)、錨點固定(質心不跑)、邊距>=25 assert、身體大小以idle中位bbox面積校正各動作縮放。"""
import base64, io, json, math, os, statistics, sys
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

ROOT = os.path.join(os.path.dirname(__file__), '..', 'families', 'lava')
CELL, BASE_Y, MARGIN = 384, 374, 25

def chroma(path):
    im = Image.open(path).convert('RGB')
    a = np.asarray(im).astype(np.float32)
    r, g, b = a[...,0], a[...,1], a[...,2]
    m = np.minimum(r, b) - g                      # magenta score
    alpha = np.clip((80.0 - m) / 80.0, 0, 1) * 255
    spill = np.clip(m, 0, None) * 0.75
    r2, b2 = np.clip(r - spill, 0, 255), np.clip(b - spill, 0, 255)
    out = np.dstack([r2, g, b2, alpha]).astype(np.uint8)
    img = Image.fromarray(out, 'RGBA')
    al = img.split()[3].filter(ImageFilter.MinFilter(3))   # 收縮1px
    img.putalpha(al)
    return img

def extract_frames(path, n):
    """連通元件依質心歸最近格中心; 回傳每格 RGBA crop (或 None)"""
    img = chroma(path); W, H = img.size
    cols = n // 2; cw, ch = W / cols, H / 2
    alpha = np.asarray(img)[..., 3]
    lab, cnt = ndimage.label(alpha > 30)
    frames = [None] * n
    raw_comps = []
    for i in range(1, cnt + 1):
        ys, xs = np.where(lab == i)
        if len(xs) < 60: continue
        raw_comps.append(dict(id=i, area=len(xs), cx=xs.mean(), cy=ys.mean(),
                              bbox=(xs.min(), ys.min(), xs.max(), ys.max())))
    def cell_of(c):
        col = min(cols - 1, max(0, int(c['cx'] // cw))); row = min(1, int(c['cy'] // ch))
        return row * cols + col
    mains = {}
    for c in raw_comps:
        if c['area'] > 5000:
            f = cell_of(c)
            if f not in mains or c['area'] > mains[f]['area']: mains[f] = c
    comps = []
    for c in raw_comps:
        if c['area'] > 5000:
            comps.append((cell_of(c), c['id'], c['area']))
        else:  # 小元件: 原則留本格; 僅當鄰格主體明顯更近(投射物跨格)才改歸
            own = cell_of(c); best, bd, od = own, 1e18, 1e18
            for f, m in mains.items():
                dx = max(m['bbox'][0] - c['cx'], 0, c['cx'] - m['bbox'][2])
                dy = max(m['bbox'][1] - c['cy'], 0, c['cy'] - m['bbox'][3])
                d = (dx*dx + dy*dy) ** 0.5
                if f == own: od = d
                if d < bd: bd, best = d, f
            if not (best != own and bd < 90 and bd < od): best = own
            comps.append((best, c['id'], c['area']))
    arr = np.asarray(img).copy()
    for idx in range(n):
        ids = [i for (f, i, s) in comps if f == idx]
        if not ids: continue
        mask = np.isin(lab, ids)
        ys, xs = np.where(mask)
        x0, x1, y0, y1 = xs.min(), xs.max()+1, ys.min(), ys.max()+1
        crop = arr[y0:y1, x0:x1].copy()
        crop[~mask[y0:y1, x0:x1], 3] = 0
        frames[idx] = Image.fromarray(crop, 'RGBA')
    return frames

def med_wh(frames, idxs):
    ws = [frames[i].width for i in idxs if frames[i]]
    hs = [frames[i].height for i in idxs if frames[i]]
    return statistics.median(ws), statistics.median(hs)

def place(frame, scale, align, anchor_x=192):
    """回傳 384x384 frame; align: ground/hover/fly/center/death/effect-ground"""
    if frame is None: return Image.new('RGBA', (CELL, CELL))
    w = max(1, round(frame.width * scale)); h = max(1, round(frame.height * scale))
    im = frame.resize((w, h), Image.LANCZOS)
    canvas = Image.new('RGBA', (CELL, CELL))
    if align in ('left-ground', 'left-hover'):
        x = anchor_x  # anchor_x = 左緣固定位置
    elif align == 'death':
        x = anchor_x - w  # anchor_x = 右緣(頭)固定
    else:
        x = round(anchor_x - w / 2)
    if align in ('ground', 'left-ground', 'death', 'effect-ground'):
        y = BASE_Y - h
    elif align in ('hover', 'left-hover'):
        y = 362 - h
    elif align == 'fly':
        y = round(200 - h / 2)
    else:
        y = round(192 - h / 2)
    canvas.alpha_composite(im, (x, y))
    return canvas

def margins(frames384):
    out = []
    for f in frames384:
        bb = f.split()[3].getbbox()
        if not bb: out.append(None); continue
        out.append(min(bb[0], bb[1], CELL - bb[2]))  # 底邊基準y=374另計
    return out

def centroid_xs(frames384):
    out = []
    for f in frames384:
        a = np.asarray(f)[..., 3].astype(float)
        if a.sum() == 0: out.append(None); continue
        out.append(round(float((a.sum(0) * np.arange(CELL)).sum() / a.sum()), 1))
    return out

def save_atlas(frames384, slug_dir, key, frame_w=CELL):
    n = len(frames384)
    atlas = Image.new('RGBA', (frame_w * n, CELL))
    for i, f in enumerate(frames384): atlas.alpha_composite(f, (i * frame_w, 0))
    os.makedirs(os.path.join(slug_dir, 'preview'), exist_ok=True)
    png_name = f'atlas-{key}-{frame_w*n}x384.png'
    atlas.save(os.path.join(slug_dir, 'preview', png_name))
    q = atlas.quantize(colors=256, method=Image.FASTOCTREE)
    buf = io.BytesIO(); q.save(buf, 'PNG', optimize=True)
    with open(os.path.join(slug_dir, png_name + '.b64'), 'w') as fh:
        fh.write(base64.b64encode(buf.getvalue()).decode())
    return png_name

def save_gif(frames384, slug_dir, key, dur):
    bg = Image.new('RGBA', frames384[0].size, (24, 20, 18, 255))
    ims = []
    for f in frames384:
        c = bg.copy(); c.alpha_composite(f); ims.append(c.convert('RGB'))
    ims[0].save(os.path.join(slug_dir, 'preview', f'{key}.gif'), save_all=True,
                append_images=ims[1:], duration=int(dur * 1000 / len(ims)), loop=0)

# action config: key, name, frames, dur, loop, align, ref_frames(校正用), extra json
MONSTERS = {
 'lava-worm': dict(id='lava1', name='熔岩蟲', role='bomber', align='left-ground',
   notes='弱小6點=基礎包5(移動+死亡+熔岩護甲+灼燒光環+普攻熔核自爆)+技能熔漿噴吐。無手口器定版。護甲/光環為Phase0共用特效另交付。移動A暫定定版B/C未選保留。',
   actions=[
    ('idle','靜態',8,1.4,True,None),('move-a','移動A 爬行（暫定定版）',8,0.98,True,None),
    ('move-b','移動B 拱身蠕動（未選）',8,0.98,True,None),('move-c','移動C 彈跳撲進（未選）',8,0.98,True,None),
    ('attack','普通攻擊 熔核自爆',8,0.98,False,{'contactFrame':6}),
    ('skill-spray','技能 熔漿噴吐（動作版）',12,1.68,False,{'releaseFrame':7}),
    ('skill-spray-projectile','技能 熔漿噴吐（投射物版）',8,0.7,True,{'proj':True}),
    ('death','死亡 崩塌消散',12,2.1,False,{'death':True})],
   combined=[('skill-spray-combined','技能 熔漿噴吐（組合預覽）','skill-spray','skill-spray-projectile',7,170)]),
 'lava-fire-elemental': dict(id='lava2', name='火元素', role='ranged', align='hover',
   notes='弱小6點=基礎包5+技能火牆。右手(遠側)擲彈、左手(近側)施法永不碰彈。懸浮,影子落y=374。護甲/光環Phase0共用。移動A暫定定版B/C未選。',
   actions=[
    ('idle','靜態 懸浮',8,1.4,True,None),('move-a','移動A 前漂（暫定定版）',8,0.98,True,None),
    ('move-b','移動B 搖擺漂移（未選）',8,0.98,True,None),('move-c','移動C 後漂拉距（未選）',8,0.98,True,None),
    ('attack','普通攻擊 熔火彈（動作版）',8,1.12,False,{'releaseFrame':5}),
    ('attack-projectile','普通攻擊 熔火彈（投射物版）',8,0.7,True,{'proj':True}),
    ('skill-firewall','技能 火牆（施法動作）',12,1.68,False,{'castFrame':6}),
    ('skill-firewall-effect','技能 火牆（地面特效）',12,1.68,True,{'effect':'ground'}),
    ('death','死亡 沉降消散',12,2.1,False,{'death':True})],
   combined=[('attack-combined','普通攻擊 熔火彈（組合預覽）','attack','attack-projectile',5,150)]),
 'lava-ash-imp': dict(id='lava3', name='灰燼小鬼', role='melee', align='ground',
   notes='弱小6點=基礎包5+技能灰燼撲擊。右手(近側)爪擊、左手下垂。護甲/光環Phase0共用。移動A暫定定版B/C未選。',
   actions=[
    ('idle','靜態',8,1.4,True,None),('move-a','移動A 奔跑（暫定定版）',8,0.98,True,None),
    ('move-b','移動B 低身潛行（未選）',8,0.98,True,None),('move-c','移動C 疾衝（未選）',8,0.98,True,None),
    ('attack','普通攻擊 灰燼爪擊',8,0.98,False,{'contactFrame':5}),
    ('skill-pounce','技能 灰燼撲擊',12,1.68,False,{'contactFrame':7}),
    ('death','死亡 前趴消散',12,2.1,False,{'death':True})],
   combined=[]),
 'lava-bat': dict(id='lava4', name='熔岩蝙蝠', role='charger', align='fly',
   notes='弱小6點=基礎包5+技能熔火吐息。雙翼對稱、尾巴單一、飛行死亡墜落。護甲/光環Phase0共用。移動A暫定定版B/C未選。',
   actions=[
    ('idle','靜態 懸停拍翼',8,1.4,True,None),('move-a','移動A 拍翼飛行（暫定定版）',8,0.98,True,None),
    ('move-b','移動B 滑翔（未選）',8,0.98,True,None),('move-c','移動C 波浪俯衝（未選）',8,0.98,True,None),
    ('attack','普通攻擊 俯衝咬擊',8,0.98,False,{'contactFrame':6}),
    ('skill-breath','技能 熔火吐息（動作版）',12,1.68,False,{'releaseFrame':5}),
    ('skill-breath-projectile','技能 熔火吐息（投射物版）',8,0.7,True,{'proj':True}),
    ('death','死亡 墜落消散',12,2.1,False,{'death':True})],
   combined=[('skill-breath-combined','技能 熔火吐息（組合預覽）','skill-breath','skill-breath-projectile',5,230)]),
}
EFFECTS = [
 ('armor','熔岩護甲特效','armor2',12,1.68,False,'center'),
 ('aura','灼燒光環特效','aura',12,1.68,True,'effect-ground'),
 ('ground','熔岩地面/領域特效','ground',12,1.68,True,'effect-ground')]

def build_effects(report):
    slug = 'lava-effects'; d = os.path.join(ROOT, slug)
    actions = {}
    for key, name, src, n, dur, loop, align in EFFECTS:
        frames = extract_frames(os.path.join(d, 'src', src + '.webp'), n)
        mw = max(f.width for f in frames if f); mh = max(f.height for f in frames if f)
        scale = min((CELL - 2*MARGIN) / mw, (CELL - 2*MARGIN) / mh)
        out = [place(f, scale, align) for f in frames]
        mg = margins(out); assert all(m is None or m >= MARGIN for m in mg), (key, mg)
        png = save_atlas(out, d, key); save_gif(out, d, key, dur)
        actions[key] = dict(name=name, atlas=png, frames=n, durationSec=dur, loop=loop,
                            phases=[name]*n, align='center', pivot=[0.5,0.5], anchor=[192,200])
        report.append(f'{slug}/{key} scale={scale:.3f} margins={mg} centroidX={centroid_xs(out)}')
    meta = dict(id='lava-effects', name='熔岩護甲＋灼燒光環＋熔岩地面', family='lava', role='racial-effect',
                tier='effect', frameSize=384, points=0, slug=slug,
                notes='Phase0共用特效3份:熔岩護甲(受擊裂紋光網,減傷近遠都有效/反傷只近距)、灼燒光環(地面熱浪圈+火星,近距灼燒遠距無效)、熔岩地面/領域。全家族疊加播放不畫死在角色圖集。邊距>=25。',
                actions=actions)
    json.dump(meta, open(os.path.join(d,'monster.json'),'w'), ensure_ascii=False, indent=2)

def build_monster(slug, cfg, report):
    d = os.path.join(ROOT, slug)
    raw = {}
    for key, name, n, dur, loop, extra in cfg['actions']:
        raw[key] = extract_frames(os.path.join(d, 'src', key + '.webp'), n)
    idle_w, idle_h = med_wh(raw['idle'], range(8))
    scale0 = min((CELL - 2*MARGIN) / idle_w, 334 / idle_h)
    anchor_x = round(192 - idle_w * scale0 / 2) if cfg['align'].startswith('left') else 192
    built, actions = {}, {}
    for key, name, n, dur, loop, extra in cfg['actions']:
        extra = extra or {}
        frames = raw[key]
        if extra.get('death'): frames = frames[:11] + [None]  # 末格全空
        if extra.get('proj'):
            mw = max(f.width for f in frames if f); mh = max(f.height for f in frames if f)
            scale = min(240 / mw, 200 / mh); align = 'center'; ax = 192
        elif extra.get('effect'):
            mw = max(f.width for f in frames if f); mh = max(f.height for f in frames if f)
            scale = min((CELL-2*MARGIN)/mw, (CELL-2*MARGIN)/mh); align='effect-ground'; ax=192
        else:
            ref = list(range(min(n, 8))) if not extra.get('death') else list(range(4))
            if key == 'attack' and slug == 'lava-worm': ref = list(range(5))
            mw_, mh_ = med_wh(frames, ref)
            ratio = math.sqrt((idle_w*idle_h) / (mw_*mh_))
            ratio = min(1.45, max(0.7, ratio))
            scale = scale0 * ratio
            align = 'death' if extra.get('death') else cfg['align']
            ax = round(192 + idle_w*scale0/2) if align=='death' else anchor_x
            # 最寬/最高格邊距把關(依對齊方式可用寬高): 必要時整支等比縮小(記錄)
            maxw = max(f.width for f in frames if f); maxh = max(f.height for f in frames if f)
            avail_w = (CELL-MARGIN-ax) if align.startswith('left') else (ax-MARGIN) if align=='death' else CELL-2*MARGIN
            avail_h = {'ground':349,'left-ground':349,'death':349,'hover':337,'left-hover':337,'fly':334}[align]
            fit = min(avail_w/maxw, avail_h/maxh)
            if scale > fit:
                report.append(f'{slug}/{key} FIT shrink {scale:.3f}->{fit:.3f}')
                scale = fit
        out = [place(f, min(scale, 298/f.width) if f else scale, 'effect-ground', 210) if (align=='death' and i>=8) else place(f, scale, align, ax) for i,f in enumerate(frames)]
        mg = margins(out)
        bad = [(i+1,m) for i,m in enumerate(mg) if m is not None and m < MARGIN]
        assert not bad, (slug, key, bad)
        built[key] = out
        png = save_atlas(out, d, key); save_gif(out, d, key, dur)
        a = dict(name=name, atlas=png, frames=n, durationSec=dur, loop=loop, phases=[name]*n)
        for k in ('contactFrame','releaseFrame','castFrame'):
            if k in extra:
                a[k] = extra[k]; a[k.replace('Frame','TimeSec')] = round(dur*(extra[k]-1)/n, 3)
        if extra.get('proj'): a.update(align='center', pivot=[0.5,0.5])
        if extra.get('effect'): a.update(align='ground', pivot=[0.5,1.0], anchor=[192,374])
        actions[key] = a
        bw, bh = med_wh(frames, list(range(min(n,8))))
        report.append(f'{slug}/{key} scale={scale:.3f} medBody={round(bw*scale)}x{round(bh*scale)} '
                      f'minMargin={min(m for m in mg if m is not None)} centroidX={centroid_xs(out)}')
    for ckey, cname, akey, pkey, rel, spawn_y in cfg['combined']:
        aframes, pframes = built[akey], built[pkey]
        n = len(aframes); out = []
        for i in range(n):
            canvas = Image.new('RGBA', (768, CELL))
            canvas.alpha_composite(aframes[i], (0,0))
            if i + 1 > rel:
                proj = pframes[i % len(pframes)]
                bb = proj.split()[3].getbbox()
                pcrop = proj.crop(bb)
                cx = min(768 - MARGIN - pcrop.width//2, 430 + (i + 1 - rel - 1) * 62)
                canvas.alpha_composite(pcrop, (cx - pcrop.width//2, spawn_y - pcrop.height//2))
            out.append(canvas)
        dur = actions[akey]['durationSec'] + 1.4
        png = save_atlas(out, d, ckey, frame_w=768); save_gif(out, d, ckey, dur)
        actions[ckey] = dict(name=cname, atlas=png, frames=n, durationSec=round(dur,2), loop=False,
                             phases=[cname]*n, frameWidth=768, releaseFrame=rel,
                             releaseTimeSec=round(dur*(rel-1)/n,3))
        report.append(f'{slug}/{ckey} combined {n}f dur={dur:.2f}')
    # move 暫定A alias
    import shutil
    src = actions['move-a']['atlas']
    alias = src.replace('atlas-move-a-', 'atlas-move-')
    shutil.copy(os.path.join(d,'preview',src), os.path.join(d,'preview',alias))
    shutil.copy(os.path.join(d,src+'.b64'), os.path.join(d,alias+'.b64'))
    actions['move'] = dict(name='移動（暫定A）', atlas=alias, frames=8, durationSec=0.98, loop=True,
                           phases=['移動（暫定A）']*8)
    meta = dict(id=cfg['id'], name=cfg['name'], family='lava', role=cfg['role'], tier='weak',
                frameSize=384, points=6, slug=slug,
                notes=cfg['notes'] + f' 共用縮放基準scale0={scale0:.3f}(idle中位{round(idle_w)}x{round(idle_h)}),各動作以idle面積校正;錨點x={anchor_x},基準y=374,邊距>=25。',
                selectedMove=dict(key='A', label='移動A（暫定定版）', atlas=actions['move-a']['atlas'],
                                  provisional=True, retainedCandidates=['A（暫定定版）','B（未選）','C（未選）']),
                actions=actions)
    json.dump(meta, open(os.path.join(d,'monster.json'),'w'), ensure_ascii=False, indent=2)

if __name__ == '__main__':
    report = []
    only = sys.argv[1] if len(sys.argv) > 1 else None
    if only in (None, 'effects'): build_effects(report)
    for slug, cfg in MONSTERS.items():
        if only in (None, slug): build_monster(slug, cfg, report)
    print('\n'.join(report))
