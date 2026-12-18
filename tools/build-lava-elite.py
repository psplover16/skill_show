#!/usr/bin/env python3
"""熔岩菁英2隻+BOSS熔岩魔神 builder: 共用 build-lava-weak 管線(洋紅去背/連通歸格/共用縮放/錨點/邊距assert/b64/GIF/json)。
四規則: 巨人雙拳右拳主攻/將軍雙手大劍逐格雙手在柄/魔神右錘左施法(外殼脫落敲擊雙手持錘唯一例外)、錨點固定、邊距>=25、idle面積校正大小(脫殼後形態對齊脫殼前idle)。"""
import importlib.util, json, math, os, shutil, sys
spec = importlib.util.spec_from_file_location('weak', os.path.join(os.path.dirname(__file__), 'build-lava-weak.py'))
weak = importlib.util.module_from_spec(spec); spec.loader.exec_module(weak)
spec2 = importlib.util.spec_from_file_location('mid', os.path.join(os.path.dirname(__file__), 'build-lava-mid.py'))
mid = importlib.util.module_from_spec(spec2); spec2.loader.exec_module(mid)
extract_frames, extract_death = weak.extract_frames, mid.extract_death
med_wh, place, margins, centroid_xs = weak.med_wh, weak.place, weak.margins, weak.centroid_xs
save_atlas, save_gif, ROOT, CELL, MARGIN = weak.save_atlas, weak.save_gif, weak.ROOT, weak.CELL, weak.MARGIN

MONSTERS = {
 'lava-giant': dict(id='lava9', name='熔岩巨人', role='tank', tier='strong', points=8, move_dur=1.68,
  notes='菁英8點=基礎包5+技能3(熔核再生回血/岩殼硬化高防禦近遠都有效/擲岩三版)。石頭形象慢速:移動1.68秒步頻慢震地、攻速慢(重拳1.68秒接觸格6大範圍)、HP高、防禦高、攻擊範圍大。雙拳右拳(畫面右)主攻、左拳輔助。護甲/光環Phase0共用。移動A暫定定版B/C未選。',
  actions=[
   ('idle','靜態',8,1.4,True,None),('move-a','移動A 緩步震地（暫定定版）',8,1.68,True,None),
   ('move-b','移動B 拳拖推進（未選）',8,1.68,True,None),('move-c','移動C 重踏行軍（未選）',8,1.68,True,None),
   ('attack','普通攻擊 熔岩重拳',8,1.68,False,{'contactFrame':6}),
   ('skill-regen','技能 熔核再生（回血動作）',12,2.1,False,{'castFrame':6}),
   ('skill-regen-effect','技能 熔核再生（回血特效）',12,2.1,False,{'effect':'center'}),
   ('skill-harden','技能 岩殼硬化（高防禦）',12,2.1,False,{'castFrame':5}),
   ('skill-throw','技能 擲岩（動作版）',12,2.1,False,{'releaseFrame':7}),
   ('skill-throw-projectile','技能 擲岩（投射物版）',8,0.7,True,{'proj':True}),
   ('death','死亡 岩殼崩塌',12,2.52,False,{'death':True})],
  combined=[('skill-throw-combined','技能 擲岩（組合預覽）','skill-throw','skill-throw-projectile',7,170)],
  overlay=[('skill-regen-combined','技能 熔核再生（組合預覽）','skill-regen','skill-regen-effect')]),
 'lava-general': dict(id='lava10', name='炎魔將軍', role='brute', tier='strong', points=8, move_dur=1.12,
  notes='菁英8點=基礎包5+技能3(炎浪斬扇形炎浪/熔火咆哮緩速畏懼施放不能移動攻擊/炎魔衝鋒)。紅金岩鎧(黑曜岩鎧+紅色熔岩裂紋+金邊)、雙手持熔岩大劍逐格雙手在柄。護甲/光環Phase0共用。移動A暫定定版B/C未選。',
  actions=[
   ('idle','靜態',8,1.4,True,None),('move-a','移動A 行軍（暫定定版）',8,1.12,True,None),
   ('move-b','移動B 持劍推進（未選）',8,1.12,True,None),('move-c','移動C 疾行（未選）',8,1.12,True,None),
   ('attack','普通攻擊 炎魔大劍斬',8,1.26,False,{'contactFrame':6}),
   ('skill-wave','技能 炎浪斬（施放動作）',12,1.68,False,{'contactFrame':8}),
   ('skill-wave-effect','技能 炎浪斬（炎浪特效）',12,1.68,False,{'effect':'ground'}),
   ('skill-roar','技能 熔火咆哮',12,1.68,False,{'castFrame':6}),
   ('skill-charge','技能 炎魔衝鋒',12,1.68,False,{'contactFrame':8}),
   ('death','死亡 前趴消散',12,2.52,False,{'death':True})],
  combined=[],
  overlay=[('skill-wave-combined','技能 炎浪斬（組合預覽）','skill-wave','skill-wave-effect')]),
 'lava-overlord': dict(id='lava11', name='熔岩魔神', role='boss', tier='boss', points=12, move_dur=1.26,
  notes='BOSS12點(體質以11點計,傷害不下修,家族強度特例)=基礎包5+技能7(脫殼前5:熔岩眷屬召喚熔岩蟲/熔岩噴發三版/熔岩領域/熔岩咆哮緩速畏懼/熔岩衝鋒;外殼脫落後專用2:熔核炮三版左手凝聚投擲/熔岩踐踏震波,HP<50%脫殼前不可用)。平時右手(畫面右)持熔岩巨錘攻擊、左手(畫面左)空手施法永不碰錘,脫殼前後同;唯一例外=外殼脫落敲擊動畫雙手持錘敲地板。外殼脫落HP<50%觸發不算變身:16格(脫殼6舉錘3雙手敲地板2碎片收勢5,2.8秒)黑曜岩鎧崩落、內部金黃流淌紅色岩漿、敲擊大範圍高傷害暈眩+岩石碎片拆解特效、敲完武器變身體配色(金黃+紅岩漿,同一把錘只變配色)。脫殼後靜態/移動/重錘/死亡金黃紅岩漿版,身體大小與脫殼前一致。護甲/光環Phase0共用。移動A暫定定版B/C未選。',
  actions=[
   ('idle','靜態',8,1.4,True,None),('move-a','移動A 威儀緩步（暫定定版）',8,1.26,True,None),
   ('move-b','移動B 漂移推進（未選）',8,1.26,True,None),('move-c','移動C 疾行（未選）',8,1.26,True,None),
   ('attack','普通攻擊 熔岩重錘',8,1.4,False,{'contactFrame':6}),
   ('skill-summon','技能 熔岩眷屬召喚',12,1.68,False,{'castFrame':7}),
   ('skill-eruption','技能 熔岩噴發（動作版）',12,1.68,False,{'releaseFrame':7}),
   ('skill-eruption-projectile','技能 熔岩噴發（投射物版）',8,0.7,True,{'proj':True}),
   ('skill-domain','技能 熔岩領域（施法動作）',12,1.68,False,{'castFrame':6}),
   ('skill-domain-effect','技能 熔岩領域（地面特效）',12,1.68,True,{'effect':'ground'}),
   ('skill-roar','技能 熔岩咆哮',12,1.68,False,{'castFrame':6}),
   ('skill-charge','技能 熔岩衝鋒',12,1.68,False,{'contactFrame':8}),
   ('shed','外殼脫落（HP<50%觸發）',16,2.8,False,{'contactFrame':11}),
   ('shed-debris','外殼脫落 岩石碎片特效',12,1.68,False,{'effect':'ground'}),
   ('form-idle','脫殼後 靜態',8,1.4,True,None),
   ('form-move','脫殼後 移動',8,1.26,True,None),
   ('form-attack','脫殼後 普通攻擊 熔岩重錘',8,1.4,False,{'contactFrame':6}),
   ('skill-core','技能 熔核炮（動作版，脫殼後專用）',12,1.68,False,{'releaseFrame':7}),
   ('skill-core-projectile','技能 熔核炮（投射物版，脫殼後專用）',8,0.7,True,{'proj':True}),
   ('skill-stomp','技能 熔岩踐踏（動作版，脫殼後專用）',12,1.68,False,{'contactFrame':8}),
   ('skill-stomp-effect','技能 熔岩踐踏（震波特效，脫殼後專用）',12,1.68,False,{'effect':'ground'}),
   ('form-death','脫殼後 死亡 前趴消散',12,2.52,False,{'death':True}),
   ('death','死亡 前趴消散（脫殼前）',12,2.52,False,{'death':True})],
  combined=[('skill-eruption-combined','技能 熔岩噴發（組合預覽）','skill-eruption','skill-eruption-projectile',7,170),
            ('skill-core-combined','技能 熔核炮（組合預覽，脫殼後專用）','skill-core','skill-core-projectile',7,160)],
  overlay=[('skill-domain-combined','技能 熔岩領域（組合預覽）','skill-domain','skill-domain-effect'),
           ('skill-stomp-combined','技能 熔岩踐踏（組合預覽，脫殼後專用）','skill-stomp','skill-stomp-effect'),
           ('shed-combined','外殼脫落（碎片組合預覽）','shed','shed-debris')]),
}

def build_monster(slug, cfg, report):
    d = os.path.join(ROOT, slug); raw = {}
    for key, name, n, dur, loop, extra in cfg['actions']:
        raw[key] = extract_death(os.path.join(d, 'src', key + '.webp'), n) if (extra or {}).get('death') \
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
            align = 'death' if extra.get('death') else 'ground'
            ax = round(192 + idle_w*scale0/2) if align == 'death' else anchor_x
            maxw = max(f.width for f in frames if f); maxh = max(f.height for f in frames if f)
            if align == 'death':
                # 站立格維持idle校正縮放;趴倒寬格逐格寬度上限334(不縮小站立格)
                fit = 349/maxh
            else:
                avail_w = CELL-2*MARGIN
                fit = min(avail_w/maxw, 349/maxh)
            if scale > fit:
                report.append(f'{slug}/{key} FIT shrink {scale:.3f}->{fit:.3f}'); scale = fit
        def frame_scale(f, i):
            if f is None: return scale
            if align == 'death': return min(scale, (298 if i>=8 else 334)/f.width, 349/f.height)
            return scale
        out = []
        for i, f in enumerate(frames):
            fs = frame_scale(f, i)
            if align == 'death' and i >= 8:
                out.append(place(f, fs, 'effect-ground', 210))
            elif align == 'death' and f is not None:
                ax_i = max(ax, min(CELL-MARGIN, MARGIN + round(f.width*fs)))
                out.append(place(f, fs, align, ax_i))
            else:
                out.append(place(f, fs, align, ax))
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
    from PIL import Image
    for ckey, cname, akey, pkey, rel, spawn_y in cfg['combined']:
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
    for ckey, cname, akey, ekey in cfg.get('overlay', []):
        aframes, eframes = built[akey], built[ekey]; n = len(aframes); out = []
        for i in range(n):
            canvas = Image.new('RGBA', (CELL, CELL))
            canvas.alpha_composite(eframes[i % len(eframes)], (0, 0))
            canvas.alpha_composite(aframes[i], (0, 0))
            out.append(canvas)
        dur = actions[akey]['durationSec']
        png = save_atlas(out, d, ckey); save_gif(out, d, ckey, dur)
        actions[ckey] = dict(name=cname, atlas=png, frames=n, durationSec=dur, loop=False, phases=[cname]*n)
        report.append(f'{slug}/{ckey} overlay-combined {n}f dur={dur:.2f}')
    src = actions['move-a']['atlas']; alias = src.replace('atlas-move-a-', 'atlas-move-')
    shutil.copy(os.path.join(d, 'preview', src), os.path.join(d, 'preview', alias))
    shutil.copy(os.path.join(d, src + '.b64'), os.path.join(d, alias + '.b64'))
    actions['move'] = dict(name='移動（暫定A）', atlas=alias, frames=8,
                           durationSec=cfg['move_dur'], loop=True,
                           phases=[actions['move-a']['name']]*8)
    meta = dict(id=cfg['id'], name=cfg['name'], family='lava', role=cfg['role'], tier=cfg['tier'],
                frameSize=384, points=cfg['points'], slug=slug,
                notes=cfg['notes'] + f' 共用縮放基準scale0={scale0:.3f}(idle中位{round(idle_w)}x{round(idle_h)}),各動作以idle面積校正;錨點x={anchor_x},基準y=374,邊距>=25。',
                selectedMove=dict(key='A', label='移動A（暫定定版）',
                                  atlas=actions['move-a']['atlas'], provisional=True,
                                  retainedCandidates=['A（暫定定版）', 'B（未選）', 'C（未選）']),
                actions=actions)
    json.dump(meta, open(os.path.join(d, 'monster.json'), 'w'), ensure_ascii=False, indent=2)

if __name__ == '__main__':
    report = []; only = sys.argv[1] if len(sys.argv) > 1 else None
    for slug, cfg in MONSTERS.items():
        if only in (None, slug): build_monster(slug, cfg, report)
    print('\n'.join(report))
