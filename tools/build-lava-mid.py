#!/usr/bin/env python3
"""熔岩中等4隻 builder: 共用 build-lava-weak 管線(洋紅去背/連通歸格/共用縮放/錨點/邊距assert/b64/GIF/json)。
四規則: 左右手定版(衛士左盾右錘/術士右杖左施法/射手右弓左弦/騎士右槍左盾)、錨點固定、邊距>=25、idle面積校正大小。"""
import importlib.util, json, math, os, shutil, sys
spec = importlib.util.spec_from_file_location('weak', os.path.join(os.path.dirname(__file__), 'build-lava-weak.py'))
weak = importlib.util.module_from_spec(spec); spec.loader.exec_module(weak)
extract_frames, med_wh, place, margins, centroid_xs = weak.extract_frames, weak.med_wh, weak.place, weak.margins, weak.centroid_xs
save_atlas, save_gif, ROOT, CELL, MARGIN = weak.save_atlas, weak.save_gif, weak.ROOT, weak.CELL, weak.MARGIN

MONSTERS = {
 'lava-guardian': dict(id='lava5', name='熔岩衛士', role='tank', points=7, align='ground',
  notes='中等7點=死亡+熔岩護甲+灼燒光環+普攻熔岩塊投擲+技能3(熔核連擲短CD/熔岩牆/岩盾格擋),少移動以技能補償。完全不動定點石像砲台:移動ABC改原地A呼吸脈動(暫定定版)/B轉向掃視/C蓄力震動,未選保留。左手(近側)岩盾永不放、右手(遠側)石錘揮出熔岩塊投擲。護甲/光環Phase0共用特效。',
  actions=[
   ('idle','靜態',8,1.4,True,None),('move-a','原地A 呼吸脈動（暫定定版）',8,1.12,True,None),
   ('move-b','原地B 轉向掃視（未選）',8,1.12,True,None),('move-c','原地C 蓄力震動（未選）',8,1.12,True,None),
   ('attack','普通攻擊 熔岩塊投擲（動作版）',8,1.26,False,{'releaseFrame':6}),
   ('attack-projectile','普通攻擊 熔岩塊投擲（投射物版）',8,0.7,True,{'proj':True}),
   ('skill-barrage','技能 熔核連擲（動作版，短CD）',12,1.68,False,{'releaseFrame':4}),
   ('skill-barrage-projectile','技能 熔核連擲（投射物版）',8,0.7,True,{'proj':True}),
   ('skill-wall','技能 熔岩牆（施法動作）',12,1.68,False,{'castFrame':6}),
   ('skill-wall-effect','技能 熔岩牆（牆體特效）',12,1.68,False,{'effect':'ground'}),
   ('skill-block','技能 岩盾格擋',12,1.68,False,{'castFrame':4}),
   ('death','死亡 石像崩塌',12,2.1,False,{'death':True})],
  combined=[('attack-combined','普通攻擊 熔岩塊投擲（組合預覽）','attack','attack-projectile',6,170),
            ('skill-barrage-combined','技能 熔核連擲（組合預覽）','skill-barrage','skill-barrage-projectile',4,170)]),
 'lava-pyromancer': dict(id='lava6', name='火焰術士', role='mage', points=8, align='ground',
  notes='中等8點=基礎包5+技能3(隕火墜落/烈焰推拒/熔火護盾)。右手持熔岩法杖、左手空手施法永不碰杖。隕火預警框與護盾特效拆解另交付。護甲/光環Phase0共用。移動A暫定定版B/C未選。',
  actions=[
   ('idle','靜態',8,1.4,True,None),('move-a','移動A 行走（暫定定版）',8,1.12,True,None),
   ('move-b','移動B 漂移（未選）',8,1.12,True,None),('move-c','移動C 後退拉距（未選）',8,1.12,True,None),
   ('attack','普通攻擊 熔火彈（動作版）',8,1.12,False,{'releaseFrame':5}),
   ('attack-projectile','普通攻擊 熔火彈（投射物版）',8,0.7,True,{'proj':True}),
   ('skill-meteor','技能 隕火墜落（施法動作）',12,1.68,False,{'castFrame':7}),
   ('skill-meteor-projectile','技能 隕火墜落（投射物版）',8,0.7,True,{'proj':True}),
   ('skill-meteor-warning','技能 隕火墜落（預警框特效）',12,1.68,False,{'effect':'ground'}),
   ('skill-push','技能 烈焰推拒',12,1.68,False,{'contactFrame':5}),
   ('skill-shield','技能 熔火護盾（施法動作）',12,1.68,False,{'castFrame':4}),
   ('skill-shield-effect','技能 熔火護盾（護盾特效）',12,1.68,False,{'effect':'center'}),
   ('death','死亡 前趴消散',12,2.1,False,{'death':True})],
  combined=[('attack-combined','普通攻擊 熔火彈（組合預覽）','attack','attack-projectile',5,150),
            ('skill-meteor-combined','技能 隕火墜落（組合預覽）','skill-meteor','skill-meteor-projectile',7,120)]),
 'lava-archer': dict(id='lava7', name='熔火射手', role='sniper', points=7, align='ground',
  notes='中等7點=基礎包5+技能2(熔核狙擊穿透/後跳射擊)。右手(遠側)持黑曜長弓、左手(近側)搭箭拉弦。護甲/光環Phase0共用。移動A暫定定版B/C未選。',
  actions=[
   ('idle','靜態',8,1.4,True,None),('move-a','移動A 奔跑（暫定定版）',8,1.12,True,None),
   ('move-b','移動B 潛行（未選）',8,1.12,True,None),('move-c','移動C 瞄準推進（未選）',8,1.12,True,None),
   ('attack','普通攻擊 熔核箭（動作版）',8,1.26,False,{'releaseFrame':6}),
   ('attack-projectile','普通攻擊 熔核箭（投射物版）',8,0.7,True,{'proj':True}),
   ('skill-snipe','技能 熔核狙擊（動作版）',12,1.68,False,{'releaseFrame':7}),
   ('skill-snipe-projectile','技能 熔核狙擊（投射物版）',8,0.7,True,{'proj':True}),
   ('skill-backjump','技能 後跳射擊',12,1.68,False,{'releaseFrame':5}),
   ('death','死亡 前趴消散',12,2.1,False,{'death':True})],
  combined=[('attack-combined','普通攻擊 熔核箭（組合預覽）','attack','attack-projectile',6,160),
            ('skill-snipe-combined','技能 熔核狙擊（組合預覽）','skill-snipe','skill-snipe-projectile',7,160)]),
 'lava-obsidian-knight': dict(id='lava8', name='黑曜騎士', role='charger', points=7, align='ground',
  notes='中等7點=基礎包5+技能2(黑曜衝鋒/熔槍投擲)。右手持黑曜長槍(單槍尖槍尾鈍圓)、左手小盾。護甲/光環Phase0共用。移動A暫定定版B/C未選。',
  actions=[
   ('idle','靜態',8,1.4,True,None),('move-a','移動A 行軍（暫定定版）',8,1.12,True,None),
   ('move-b','移動B 舉盾推進（未選）',8,1.12,True,None),('move-c','移動C 衝刺（未選）',8,1.12,True,None),
   ('attack','普通攻擊 黑曜槍刺擊',8,1.12,False,{'contactFrame':5}),
   ('skill-charge','技能 黑曜衝鋒',12,1.68,False,{'contactFrame':8}),
   ('skill-throw','技能 熔槍投擲（動作版）',12,1.68,False,{'releaseFrame':7}),
   ('skill-throw-projectile','技能 熔槍投擲（投射物版）',8,0.7,True,{'proj':True}),
   ('death','死亡 前趴消散',12,2.1,False,{'death':True})],
  combined=[('skill-throw-combined','技能 熔槍投擲（組合預覽）','skill-throw','skill-throw-projectile',7,160)]),
}

def extract_death(path, n):
    """死亡灰燼小元件低門檻歸格(面積>=12),避免消散格整格被丟棄成空洞"""
    import numpy as np
    from PIL import Image
    from scipy import ndimage
    img = weak.chroma(path); W, H = img.size; cols = n // 2; cw, ch = W / cols, H / 2
    alpha = np.asarray(img)[..., 3]; lab, cnt = ndimage.label(alpha > 20)
    frames = [None] * n; comps = []
    for i in range(1, cnt + 1):
        ys, xs = np.where(lab == i)
        if len(xs) < 12: continue
        cx, cy = xs.mean(), ys.mean()
        comps.append((min(cols-1, max(0, int(cx // cw))) + cols * min(1, int(cy // ch)), i))
    arr = np.asarray(img).copy()
    for idx in range(n):
        ids = [i for (f, i) in comps if f == idx]
        if not ids: continue
        mask = np.isin(lab, ids); ys, xs = np.where(mask)
        x0, x1, y0, y1 = xs.min(), xs.max()+1, ys.min(), ys.max()+1
        crop = arr[y0:y1, x0:x1].copy(); crop[~mask[y0:y1, x0:x1], 3] = 0
        frames[idx] = Image.fromarray(crop, 'RGBA')
    return frames

def build_monster(slug, cfg, report):
    d = os.path.join(ROOT, slug); raw = {}
    for key, name, n, dur, loop, extra in cfg['actions']:
        raw[key] = extract_death(os.path.join(d, 'src', key + '.webp'), n) if key == 'death' \
            else extract_frames(os.path.join(d, 'src', key + '.webp'), n)
        miss = [i+1 for i, f in enumerate(raw[key]) if f is None]
        if miss: report.append(f'{slug}/{key} MISSING frames {miss}')
    idle_w, idle_h = med_wh(raw['idle'], range(8))
    scale0 = min((CELL - 2*MARGIN) / idle_w, 334 / idle_h)
    anchor_x = 192; built, actions = {}, {}
    for key, name, n, dur, loop, extra in cfg['actions']:
        extra = extra or {}; frames = raw[key]
        if extra.get('death'): frames = frames[:11] + [None]
        if extra.get('proj'):
            mw = max(f.width for f in frames if f); mh = max(f.height for f in frames if f)
            scale = min(240 / mw, 200 / mh); align = 'center'; ax = 192
        elif extra.get('effect'):
            mw = max(f.width for f in frames if f); mh = max(f.height for f in frames if f)
            scale = min((CELL-2*MARGIN)/mw, (CELL-2*MARGIN)/mh)
            align = 'effect-ground' if extra['effect'] == 'ground' else 'center'; ax = 192
        else:
            ref = list(range(min(n, 8))) if not extra.get('death') else list(range(4))
            mw_, mh_ = med_wh(frames, ref)
            ratio = min(1.45, max(0.7, math.sqrt((idle_w*idle_h) / (mw_*mh_))))
            scale = scale0 * ratio
            align = 'death' if extra.get('death') else cfg['align']
            ax = round(192 + idle_w*scale0/2) if align == 'death' else anchor_x
            maxw = max(f.width for f in frames if f); maxh = max(f.height for f in frames if f)
            avail_w = (ax-MARGIN) if align == 'death' else CELL-2*MARGIN
            fit = min(avail_w/maxw, 349/maxh)
            if scale > fit:
                report.append(f'{slug}/{key} FIT shrink {scale:.3f}->{fit:.3f}'); scale = fit
        from PIL import Image
        out = [place(f, min(scale, 298/f.width) if f else scale, 'effect-ground', 210)
               if (align == 'death' and i >= 8) else place(f, scale, align, ax)
               for i, f in enumerate(frames)]
        mg = margins(out)
        bad = [(i+1, m) for i, m in enumerate(mg) if m is not None and m < MARGIN]
        assert not bad, (slug, key, bad)
        built[key] = out
        png = save_atlas(out, d, key); save_gif(out, d, key, dur)
        a = dict(name=name, atlas=png, frames=n, durationSec=dur, loop=loop, phases=[name]*n)
        for k in ('contactFrame', 'releaseFrame', 'castFrame'):
            if k in extra:
                a[k] = extra[k]; a[k.replace('Frame', 'TimeSec')] = round(dur*(extra[k]-1)/n, 3)
        if extra.get('proj'): a.update(align='center', pivot=[0.5, 0.5])
        if extra.get('effect'):
            a.update(align='ground' if extra['effect'] == 'ground' else 'center',
                     pivot=[0.5, 1.0] if extra['effect'] == 'ground' else [0.5, 0.5],
                     anchor=[192, 374] if extra['effect'] == 'ground' else [192, 192])
        actions[key] = a
        bw, bh = med_wh(frames, list(range(min(n, 8))))
        report.append(f'{slug}/{key} scale={scale:.3f} medBody={round(bw*scale)}x{round(bh*scale)} '
                      f'minMargin={min(m for m in mg if m is not None)} centroidX={centroid_xs(out)}')
    for ckey, cname, akey, pkey, rel, spawn_y in cfg['combined']:
        from PIL import Image
        aframes, pframes = built[akey], built[pkey]; n = len(aframes); out = []
        for i in range(n):
            canvas = Image.new('RGBA', (768, CELL)); canvas.alpha_composite(aframes[i], (0, 0))
            if i + 1 > rel:
                proj = pframes[i % len(pframes)]; bb = proj.split()[3].getbbox(); pcrop = proj.crop(bb)
                cx = min(768 - MARGIN - pcrop.width//2, 430 + (i + 1 - rel - 1) * 62)
                canvas.alpha_composite(pcrop, (cx - pcrop.width//2, spawn_y - pcrop.height//2))
            out.append(canvas)
        dur = actions[akey]['durationSec'] + 1.4
        png = save_atlas(out, d, ckey, frame_w=768); save_gif(out, d, ckey, dur)
        actions[ckey] = dict(name=cname, atlas=png, frames=n, durationSec=round(dur, 2), loop=False,
                             phases=[cname]*n, frameWidth=768, releaseFrame=rel,
                             releaseTimeSec=round(dur*(rel-1)/n, 3))
        report.append(f'{slug}/{ckey} combined {n}f dur={dur:.2f}')
    src = actions['move-a']['atlas']; alias = src.replace('atlas-move-a-', 'atlas-move-')
    shutil.copy(os.path.join(d, 'preview', src), os.path.join(d, 'preview', alias))
    shutil.copy(os.path.join(d, src + '.b64'), os.path.join(d, alias + '.b64'))
    actions['move'] = dict(name='移動（暫定A）' if slug != 'lava-guardian' else '原地（暫定A）',
                           atlas=alias, frames=8, durationSec=1.12, loop=True,
                           phases=[actions['move-a']['name']]*8)
    meta = dict(id=cfg['id'], name=cfg['name'], family='lava', role=cfg['role'], tier='medium',
                frameSize=384, points=cfg['points'], slug=slug,
                notes=cfg['notes'] + f' 共用縮放基準scale0={scale0:.3f}(idle中位{round(idle_w)}x{round(idle_h)}),各動作以idle面積校正;錨點x={anchor_x},基準y=374,邊距>=25。',
                selectedMove=dict(key='A', label='移動A（暫定定版）' if slug != 'lava-guardian' else '原地A（暫定定版）',
                                  atlas=actions['move-a']['atlas'], provisional=True,
                                  retainedCandidates=['A（暫定定版）', 'B（未選）', 'C（未選）']),
                actions=actions)
    json.dump(meta, open(os.path.join(d, 'monster.json'), 'w'), ensure_ascii=False, indent=2)

if __name__ == '__main__':
    report = []; only = sys.argv[1] if len(sys.argv) > 1 else None
    for slug, cfg in MONSTERS.items():
        if only in (None, slug): build_monster(slug, cfg, report)
    print('\n'.join(report))
