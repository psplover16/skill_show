#!/usr/bin/env python3
"""虛空 builder: 洋紅去背/連通歸格/整隻單一縮放(最大寬高基底)/身體核心錨點/邊距>=40 assert/圖集b64/GIF/monster.json
熔岩教訓: 不逐動作縮放、不逐格縮放; 大小先一致(單一倍率)再對錨點; 格數依難易度 8/10/12/16/20。"""
import base64, io, json, os, statistics, sys
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

ROOT = os.path.join(os.path.dirname(__file__), '..', 'families', 'void')
CELL, BASE_Y, MARGIN = 384, 374, 40

def chroma(path):
    im = Image.open(path).convert('RGB')
    a = np.asarray(im).astype(np.float32)
    r, g, b = a[...,0], a[...,1], a[...,2]
    m = np.minimum(r, b) - g
    alpha = np.clip((80.0 - m) / 80.0, 0, 1) * 255
    spill = np.clip(m, 0, None) * 0.75
    out = np.dstack([np.clip(r-spill,0,255), g, np.clip(b-spill,0,255), alpha]).astype(np.uint8)
    img = Image.fromarray(out, 'RGBA')
    img.putalpha(img.split()[3].filter(ImageFilter.MinFilter(3)))
    return img

def extract_frames(path, n):
    img = chroma(path); W, H = img.size
    cols = (n + 1) // 2; cw, ch = W / cols, H / 2
    alpha = np.asarray(img)[..., 3]
    lab, cnt = ndimage.label(alpha > 30)
    comps = []
    for i in range(1, cnt + 1):
        ys, xs = np.where(lab == i)
        if len(xs) < 60: continue
        comps.append(dict(id=i, area=len(xs), cx=xs.mean(), cy=ys.mean(),
                          bbox=(xs.min(), ys.min(), xs.max(), ys.max())))
    def cell_of(c):
        return min(1, int(c['cy'] // ch)) * cols + min(cols-1, max(0, int(c['cx'] // cw)))
    mains = {}
    for c in comps:
        if c['area'] > 5000:
            f = cell_of(c)
            if f not in mains or c['area'] > mains[f]['area']: mains[f] = c
    assign = []
    for c in comps:
        if c['area'] > 5000:
            assign.append((cell_of(c), c['id']))
        else:
            own = cell_of(c); best, bd, od = own, 1e18, 1e18
            for f, mm in mains.items():
                dx = max(mm['bbox'][0]-c['cx'], 0, c['cx']-mm['bbox'][2])
                dy = max(mm['bbox'][1]-c['cy'], 0, c['cy']-mm['bbox'][3])
                d = (dx*dx+dy*dy) ** 0.5
                if f == own: od = d
                if d < bd: bd, best = d, f
            if not (best != own and bd < 90 and bd < od): best = own
            assign.append((best, c['id']))
    arr = np.asarray(img).copy(); frames = [None]*n
    for idx in range(n):
        ids = [i for (f, i) in assign if f == idx]
        if not ids: continue
        mask = np.isin(lab, ids); ys, xs = np.where(mask)
        x0, x1, y0, y1 = xs.min(), xs.max()+1, ys.min(), ys.max()+1
        crop = arr[y0:y1, x0:x1].copy(); crop[~mask[y0:y1, x0:x1], 3] = 0
        frames[idx] = Image.fromarray(crop, 'RGBA')
    return frames

def anchor_cx(frame):
    """身體核心錨點: 中段(高35%-75%)alpha質心x, 避開武器/特效延伸推身體"""
    a = np.asarray(frame)[..., 3].astype(float)
    h = a.shape[0]; band = a[int(h*0.35):int(h*0.75)]
    if band.sum() == 0: return frame.width/2
    return float((band.sum(0)*np.arange(a.shape[1])).sum()/band.sum())

def place(frame, scale, align):
    if frame is None: return Image.new('RGBA', (CELL, CELL))
    w = max(1, round(frame.width*scale)); h = max(1, round(frame.height*scale))
    im = frame.resize((w, h), Image.LANCZOS)
    canvas = Image.new('RGBA', (CELL, CELL))
    if align in ('proj', 'effect-center'):
        x, y = round(192-w/2), round(200-h/2)
    elif align == 'effect-ground':
        x, y = round(192-w/2), BASE_Y-h
    else:
        x = round(192 - anchor_cx(frame)*scale)
        y = (362-h) if align == 'hover' else (BASE_Y-h)
    canvas.alpha_composite(im, (x, y))
    return canvas

def margins(frames):
    out = []
    for f in frames:
        bb = f.split()[3].getbbox()
        out.append(None if not bb else min(bb[0], bb[1], CELL-bb[2]))
    return out

def save_atlas(frames, d, key, frame_w=CELL):
    n = len(frames); atlas = Image.new('RGBA', (frame_w*n, CELL))
    for i, f in enumerate(frames): atlas.alpha_composite(f, (i*frame_w, 0))
    os.makedirs(os.path.join(d, 'preview'), exist_ok=True)
    png = f'atlas-{key}-{frame_w*n}x384.png'
    atlas.save(os.path.join(d, 'preview', png))
    q = atlas.quantize(colors=256, method=Image.FASTOCTREE)
    buf = io.BytesIO(); q.save(buf, 'PNG', optimize=True)
    open(os.path.join(d, png+'.b64'), 'w').write(base64.b64encode(buf.getvalue()).decode())
    return png

def save_gif(frames, d, key, dur):
    bg = Image.new('RGBA', frames[0].size, (16, 14, 28, 255)); ims = []
    for f in frames:
        c = bg.copy(); c.alpha_composite(f); ims.append(c.convert('RGB'))
    ims[0].save(os.path.join(d, 'preview', key+'.gif'), save_all=True,
                append_images=ims[1:], duration=int(dur*1000/len(ims)), loop=0)

# action: (key, name, frames, dur, loop, extra) extra: proj/effect/contactFrame/releaseFrame/death/hover
def A(key, name, n, dur, loop=False, **kw): return (key, name, n, dur, loop, kw or None)
BASE = lambda mv, mvd: [A('idle','靜態',8,1.4,True),
    A('move-a',f'移動A {mv}（暫定定版）',8,mvd,True), A('move-b','移動B（未選）',8,mvd,True),
    A('move-c','移動C（未選）',8,mvd,True)]
DEATH = lambda n=12, dur=2.1: A('death','死亡 消散',n,dur,death=True)

MONSTERS = {
 'void-larva': dict(id='void1', name='虛空幼體', role='melee', tier='weak', points=7, align='ground', concept='void1-larva.png',
   notes='弱小7點=基礎包5(移動+死亡+裂隙閃爍+星光標記+普攻)+技能2。體質以6計。四足小獸無手,胸口星核。閃爍/標記Phase0共用特效。移動A暫定定版B/C未選。',
   actions=BASE('爬行',0.98)+[A('attack','普通攻擊 虛空撕咬',8,0.84,contactFrame=5),
     A('skill-pounce','技能 裂隙撲擊',12,1.12,contactFrame=7),
     A('skill-tentacle','技能 虛空觸手（動作版）',12,1.26,releaseFrame=6),
     A('skill-tentacle-projectile','技能 虛空觸手（投射物版）',8,0.7,True,proj=True), DEATH()],
   combined=[('skill-tentacle-combined','技能 虛空觸手（組合預覽）','skill-tentacle','skill-tentacle-projectile',6,220)]),
 'void-beholder': dict(id='void2', name='眼魔', role='ranged', tier='weak', points=7, align='hover', concept='void2-beholder.png',
   notes='弱小7點=基礎包5+技能2。體質以6計。懸浮大眼球,觸手6條對稱,虹膜星圖。移動A暫定定版B/C未選。',
   actions=BASE('懸浮漂移',0.98)+[A('attack','普通攻擊 星光射線（動作版）',10,1.12,releaseFrame=6),
     A('attack-projectile','普通攻擊 星光射線（投射物版）',8,0.7,True,proj=True),
     A('skill-gaze','技能 多重凝視（動作版）',12,1.4,releaseFrame=7),
     A('skill-gaze-projectile','技能 多重凝視（投射物版）',8,0.7,True,proj=True),
     A('skill-stasis','技能 凝滯凝視（施法動作）',12,1.4,castFrame=7),
     A('skill-stasis-effect','技能 凝滯凝視（特效）',12,1.4,True,effect='center'), DEATH()],
   combined=[('attack-combined','普通攻擊 星光射線（組合預覽）','attack','attack-projectile',6,200),
             ('skill-gaze-combined','技能 多重凝視（組合預覽）','skill-gaze','skill-gaze-projectile',7,200)]),
 'void-shadow-bug': dict(id='void3', name='影子蟲', role='assassin', tier='weak', points=7, align='ground', concept='void3-shadow-bug.png',
   notes='弱小7點=基礎包5+技能2。體質以6計。前肢影刃一對,半透明星雲翅一對。移動A暫定定版B/C未選。',
   actions=BASE('低伏疾行',0.98)+[A('attack','普通攻擊 影刃連切',8,0.7,contactFrame=4),
     A('skill-backstab','技能 背刺瞬襲',12,0.98,contactFrame=6),
     A('skill-clone','技能 影分身（施法動作）',12,1.12,castFrame=6),
     A('skill-clone-effect','技能 影分身（特效）',12,1.12,True,effect='ground'), DEATH()],
   combined=[]),
 'void-jellyfish': dict(id='void4', name='虛空水母', role='mage', tier='weak', points=7, align='hover', concept='void4-jellyfish.png',
   notes='弱小7點=基礎包5+技能2。體質以6計。懸浮傘蓋內星核,長觸手。移動A暫定定版B/C未選。',
   actions=BASE('漂浮',0.98)+[A('attack','普通攻擊 星雲法球（動作版）',10,1.26,releaseFrame=6),
     A('attack-projectile','普通攻擊 星雲法球（投射物版）',8,0.7,True,proj=True),
     A('skill-mist','技能 虛空霧場（施法動作）',12,1.4,castFrame=7),
     A('skill-mist-effect','技能 虛空霧場（地面特效）',12,1.4,True,effect='ground'),
     A('skill-bind','技能 觸手纏繞（動作版）',12,1.26,releaseFrame=6),
     A('skill-bind-projectile','技能 觸手纏繞（投射物版）',8,0.7,True,proj=True), DEATH()],
   combined=[('attack-combined','普通攻擊 星雲法球（組合預覽）','attack','attack-projectile',6,210),
             ('skill-bind-combined','技能 觸手纏繞（組合預覽）','skill-bind','skill-bind-projectile',6,230)]),
 'void-walker': dict(id='void5', name='虛空行者', role='assassin', tier='lesser', points=9, align='ground', concept='void5-walker.png',
   notes='中等9點=基礎包5+技能4。體質以8計。怪物左手(畫面右)正握影刃主攻,怪物右手(畫面左)反握影刃,不換手。標記收割者。移動A暫定定版B/C未選。',
   actions=BASE('疾行',1.12)+[A('attack','普通攻擊 雙影刃斬',8,0.84,contactFrame=5),
     A('skill-backstab','技能 裂隙背刺',12,0.98,contactFrame=6),
     A('skill-combo','技能 影襲連斬',16,1.4,contactFrame=13),
     A('skill-trap','技能 裂隙陷阱（施法動作）',12,1.12,castFrame=7),
     A('skill-trap-effect','技能 裂隙陷阱（地面特效）',12,1.12,True,effect='ground'),
     A('skill-execute','技能 星光處決',12,1.26,contactFrame=7), DEATH()],
   combined=[]),
 'void-priest': dict(id='void6', name='星界祭司', role='healer', tier='lesser', points=8, align='ground', concept='void6-priest.png',
   notes='中等8點=基礎包5(星光標記例外改星光回響)+技能3。體質以7計。怪物右手(畫面左)持星杖,怪物左手(畫面右)空手施法永不碰杖。移動A暫定定版B/C未選。',
   actions=BASE('行走',1.12)+[A('attack','普通攻擊 星光彈（動作版）',10,1.12,releaseFrame=6),
     A('attack-projectile','普通攻擊 星光彈（投射物版）',8,0.7,True,proj=True),
     A('skill-echo','種族例外技能 星光回響（施法動作）',12,1.4,castFrame=7),
     A('skill-echo-effect','種族例外技能 星光回響（特效）',12,1.4,True,effect='center'),
     A('skill-heal','技能 群星治癒（施法動作）',16,1.68,castFrame=9),
     A('skill-heal-effect','技能 群星治癒（特效）',16,1.68,True,effect='center'),
     A('skill-shield','技能 星界護盾（施法動作）',12,1.12,castFrame=6),
     A('skill-shield-effect','技能 星界護盾（特效）',12,1.12,True,effect='center'),
     A('skill-meteor','技能 隕星審判（動作版）',16,1.68,releaseFrame=8),
     A('skill-meteor-projectile','技能 隕星審判（投射物版）',8,0.7,True,proj=True),
     A('skill-meteor-warning','技能 隕星審判（預警框）',8,0.84,True,effect='ground'), DEATH()],
   combined=[('attack-combined','普通攻擊 星光彈（組合預覽）','attack','attack-projectile',6,210),
             ('skill-meteor-combined','技能 隕星審判（組合預覽）','skill-meteor','skill-meteor-projectile',8,120)]),
 'void-guardian': dict(id='void7', name='虛空守衛', role='tank', tier='lesser', points=9, align='ground', concept='void7-guardian.png',
   notes='中等9點=基礎包5(裂隙閃爍例外改裂隙壁壘)+技能4。體質以8計。怪物左手(畫面右)持裂隙巨盾,怪物右手(畫面左)持星核戰錘。移動A暫定定版B/C未選。',
   actions=BASE('重步',1.12)+[A('attack','普通攻擊 星核重擊',10,1.26,contactFrame=6),
     A('skill-wall','種族例外技能 裂隙壁壘（施法動作）',12,1.4,castFrame=6),
     A('skill-wall-effect','種族例外技能 裂隙壁壘（特效）',12,1.4,True,effect='ground'),
     A('skill-gravity','技能 引力場（施法動作）',16,1.68,castFrame=8),
     A('skill-gravity-effect','技能 引力場（特效）',16,1.68,True,effect='ground'),
     A('skill-shield','技能 星核護盾（施法動作）',12,1.12,castFrame=6),
     A('skill-shield-effect','技能 星核護盾（特效）',12,1.12,True,effect='center'),
     A('skill-quake','技能 裂隙震地',12,1.4,contactFrame=7),
     A('skill-quake-effect','技能 裂隙震地（地面特效）',12,1.4,True,effect='ground'),
     A('skill-counter','技能 吞噬反擊',12,1.12,contactFrame=8), DEATH()],
   combined=[]),
 'void-archer': dict(id='void8', name='裂隙射手', role='sniper', tier='lesser', points=8, align='ground', concept='void8-archer.png',
   notes='中等8點=基礎包5+技能3,單發傷害高。體質以7計。形象圖定版:弓在畫面右(怪物左手持弓),畫面左手拉弦搭箭,箭朝右。移動A暫定定版B/C未選。',
   actions=BASE('疾行',1.12)+[A('attack','普通攻擊 裂隙箭（動作版）',10,1.26,releaseFrame=6),
     A('attack-projectile','普通攻擊 裂隙箭（投射物版）',8,0.7,True,proj=True),
     A('skill-snipe','技能 穿星狙擊（動作版）',16,1.68,releaseFrame=9),
     A('skill-snipe-projectile','技能 穿星狙擊（投射物版）',8,0.7,True,proj=True),
     A('skill-backjump','技能 裂隙後跳',12,1.12,releaseFrame=7),
     A('skill-rain','技能 星光箭雨（動作版）',16,1.68,releaseFrame=8),
     A('skill-rain-projectile','技能 星光箭雨（投射物版）',8,0.7,True,proj=True),
     A('skill-rain-warning','技能 星光箭雨（預警框）',8,0.84,True,effect='ground'), DEATH()],
   combined=[('attack-combined','普通攻擊 裂隙箭（組合預覽）','attack','attack-projectile',6,220),
             ('skill-snipe-combined','技能 穿星狙擊（組合預覽）','skill-snipe','skill-snipe-projectile',9,220)]),
 'void-devourer': dict(id='void9', name='虛空吞噬者', role='brute', tier='strong', points=10, align='ground', concept='void9-devourer.png',
   notes='菁英10點=基礎包5+技能5。體質以9計。軀幹中央巨口,雙臂粗長,無武器。移動A暫定定版B/C未選。',
   actions=BASE('重步',1.26)+[A('attack','普通攻擊 巨爪橫掃',10,1.26,contactFrame=6),
     A('skill-devour','技能 巨口吞噬',16,1.4,contactFrame=9),
     A('skill-roar','技能 引力咆哮（施法動作）',16,1.68,castFrame=8),
     A('skill-roar-effect','技能 引力咆哮（特效）',16,1.68,True,effect='center'),
     A('skill-quake','技能 星核震地',12,1.4,contactFrame=7),
     A('skill-quake-effect','技能 星核震地（地面特效）',12,1.4,True,effect='ground'),
     A('skill-charge','技能 裂隙衝撞',12,1.26,contactFrame=8),
     A('skill-spit','技能 虛空噴吐（動作版）',12,1.4,releaseFrame=7),
     A('skill-spit-projectile','技能 虛空噴吐（投射物版）',8,0.7,True,proj=True), DEATH(12,2.52)],
   combined=[('skill-spit-combined','技能 虛空噴吐（組合預覽）','skill-spit','skill-spit-projectile',7,230)]),
 'void-knight': dict(id='void10', name='暗星騎士', role='charger', tier='strong', points=9, align='ground', concept='void10-knight.png',
   notes='菁英9點=基礎包5+技能4,傷害體質高於吞噬者。體質以8計。怪物左手(畫面右)持裂隙長槍,怪物右手(畫面左)持暗星小盾。移動A暫定定版B/C未選。',
   actions=BASE('疾行',1.26)+[A('attack','普通攻擊 裂隙長槍刺',8,1.12,contactFrame=5),
     A('skill-charge','技能 暗星衝鋒',12,1.26,contactFrame=8),
     A('skill-throw','技能 裂隙槍投擲（動作版）',12,1.26,releaseFrame=6),
     A('skill-throw-projectile','技能 裂隙槍投擲（投射物版）',8,0.7,True,proj=True),
     A('skill-stomp','技能 星光踐踏',12,1.4,contactFrame=7),
     A('skill-stomp-effect','技能 星光踐踏（地面特效）',12,1.4,True,effect='ground'),
     A('skill-domain','技能 暗星領域（施法動作）',16,1.68,castFrame=8),
     A('skill-domain-effect','技能 暗星領域（地面特效）',16,1.68,True,effect='ground'), DEATH(12,2.52)],
   combined=[('skill-throw-combined','技能 裂隙槍投擲（組合預覽）','skill-throw','skill-throw-projectile',6,220)]),
 'void-sovereign': dict(id='void11', name='虛空君王', role='boss', tier='boss', points=14, align='ground', concept='void11-sovereign.png',
   notes='BOSS14點=基礎包5+變身2+技能7(變身前4+變身後專用3)。體質以12計。怪物左手(畫面右)持裂隙大劍,怪物右手(畫面左)托星核施法永不碰劍。HP<50%真變身星雲巨獸20格,星光轉金白;變身後召喚威壓鎖定,星核炮改胸口發射。移動A暫定定版B/C未選。',
   actions=BASE('君王步',1.26)+[A('attack','普通攻擊 裂隙大劍斬',10,1.4,contactFrame=6),
     A('skill-summon','技能 裂隙召喚（施法動作）',16,1.68,castFrame=8),
     A('skill-summon-effect','技能 裂隙召喚（特效）',16,1.68,True,effect='ground'),
     A('skill-domain','技能 星雲領域（施法動作）',16,1.68,castFrame=8),
     A('skill-domain-effect','技能 星雲領域（地面特效）',16,1.68,True,effect='ground'),
     A('skill-cannon','技能 星核炮（動作版）',16,1.68,releaseFrame=8),
     A('skill-cannon-projectile','技能 星核炮（投射物版）',8,0.7,True,proj=True),
     A('skill-roar','技能 君王威壓（施法動作）',16,1.68,castFrame=8),
     A('skill-roar-effect','技能 君王威壓（特效）',16,1.68,True,effect='center'),
     A('transform','變身 星雲巨獸',20,2.8,castFrame=14),
     A('form-idle','變身後 靜態',8,1.4,True), A('form-move','變身後 移動',8,1.4,True),
     A('form-attack','變身後 普通攻擊 星雲巨爪',10,1.4,contactFrame=6),
     A('form-cannon','變身後 星核炮（胸口發射動作版）',12,1.68,releaseFrame=7),
     A('skill-maw','變身後專用 吞天巨口',16,1.68,contactFrame=9),
     A('skill-breath','變身後專用 星雲吐息（動作版）',16,1.68,releaseFrame=7),
     A('skill-breath-projectile','變身後專用 星雲吐息（投射物版）',8,0.7,True,proj=True),
     A('skill-collapse','變身後專用 裂隙崩塌（施法動作）',20,2.1,castFrame=10),
     A('skill-collapse-effect','變身後專用 裂隙崩塌（地面特效）',20,2.1,True,effect='ground'),
     A('form-death','變身後 死亡 消散',16,2.52,death=True), DEATH(12,2.52)],
   combined=[('skill-cannon-combined','技能 星核炮（組合預覽）','skill-cannon','skill-cannon-projectile',8,220),
             ('skill-breath-combined','變身後專用 星雲吐息（組合預覽）','skill-breath','skill-breath-projectile',7,230)]),
}
EFFECTS = [
 ('blink','裂隙閃爍特效（消失＋出現）',16,0.84,False,'effect-center'),
 ('mark','星光標記特效（層數＋引爆）',16,1.12,False,'effect-center'),
 ('ground','裂隙地面／預警特效',12,1.4,True,'effect-ground')]

def build_effects(report):
    slug = 'void-effects'; d = os.path.join(ROOT, slug); actions = {}
    for key, name, n, dur, loop, align in EFFECTS:
        frames = extract_frames(os.path.join(d,'src',key+'.webp'), n)
        mw = max(f.width for f in frames if f); mh = max(f.height for f in frames if f)
        scale = min((CELL-2*MARGIN)/mw, (CELL-2*MARGIN)/mh)
        out = [place(f, scale, align) for f in frames]
        mg = margins(out); assert all(m is None or m >= MARGIN for m in mg), (key, mg)
        png = save_atlas(out, d, key); save_gif(out, d, key, dur)
        actions[key] = dict(name=name, atlas=png, frames=n, durationSec=dur, loop=loop,
                            phases=[name]*n, align='center', pivot=[0.5,0.5], anchor=[192,200])
        report.append(f'{slug}/{key} scale={scale:.3f} minMargin={min(m for m in mg if m is not None)}')
    meta = dict(id='void-effects', name='裂隙閃爍＋星光標記＋裂隙地面', family='void', role='racial-effect',
                tier='effect', frameSize=384, points=0, slug=slug,
                notes='Phase0共用特效3份:裂隙閃爍(消失8格+出現8格,落點0.4秒預警)、星光標記(1-5層+引爆星爆)、裂隙地面/預警。全家族疊加播放不畫死在角色圖集。邊距>=40。',
                actions=actions)
    json.dump(meta, open(os.path.join(d,'monster.json'),'w'), ensure_ascii=False, indent=2)

def build_monster(slug, cfg, report):
    d = os.path.join(ROOT, slug); raw = {}
    for key, name, n, dur, loop, extra in cfg['actions']:
        raw[key] = extract_frames(os.path.join(d,'src',key+'.webp'), n)
        missing = [i+1 for i,f in enumerate(raw[key]) if f is None]
        if missing: report.append(f'{slug}/{key} MISSING frames {missing}')
    # 整隻單一縮放: idle中位高目標 + 全部角色格最大寬高基底邊距40
    char_keys = [k for k,_,_,_,_,e in cfg['actions'] if not (e and (e.get('proj') or e.get('effect')))]
    idle_h = statistics.median([f.height for f in raw['idle'] if f])
    target_h = {'weak':250,'lesser':270,'strong':295,'boss':310}[cfg['tier']]
    scale = target_h / idle_h
    for _ in range(60):
        ok = True
        for k in char_keys:
            for f in raw[k]:
                if not f: continue
                x = 192 - anchor_cx(f)*scale; w = f.width*scale; h = f.height*scale
                top = (362-h) if cfg['align']=='hover' else (BASE_Y-h)
                if x < MARGIN or x+w > CELL-MARGIN or top < MARGIN:
                    ok = False; break
            if not ok: break
        if ok: break
        scale *= 0.98
    built, actions = {}, {}
    for key, name, n, dur, loop, extra in cfg['actions']:
        extra = extra or {}; frames = list(raw[key])
        if extra.get('death'): frames = frames[:-1] + [None]
        if extra.get('proj'):
            mw = max(f.width for f in frames if f); mh = max(f.height for f in frames if f)
            sc = min(240/mw, 200/mh); align = 'proj'
        elif extra.get('effect'):
            mw = max(f.width for f in frames if f); mh = max(f.height for f in frames if f)
            sc = min((CELL-2*MARGIN)/mw, (CELL-2*MARGIN)/mh)
            align = 'effect-ground' if extra['effect']=='ground' else 'effect-center'
        else:
            sc = scale; align = cfg['align']
        out = [place(f, sc, align) for f in frames]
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
        hs = [round(f.height*sc) for f in frames if f]
        report.append(f'{slug}/{key} {n}f scale={sc:.3f} hMed={statistics.median(hs):.0f} minMargin={min(m for m in mg if m is not None)}')
    for ckey, cname, akey, pkey, rel, spawn_y in cfg['combined']:
        aframes, pframes = built[akey], built[pkey]; n = len(aframes); out = []
        for i in range(n):
            canvas = Image.new('RGBA', (768, CELL)); canvas.alpha_composite(aframes[i], (0,0))
            if i+1 > rel:
                proj = pframes[i % len(pframes)]; bb = proj.split()[3].getbbox()
                if bb:
                    pc = proj.crop(bb)
                    cx = min(768-MARGIN-pc.width//2, 430+(i+1-rel-1)*62)
                    canvas.alpha_composite(pc, (cx-pc.width//2, spawn_y-pc.height//2))
            out.append(canvas)
        dur = round(actions[akey]['durationSec']+1.4, 2)
        png = save_atlas(out, d, ckey, frame_w=768); save_gif(out, d, ckey, dur)
        actions[ckey] = dict(name=cname, atlas=png, frames=n, durationSec=dur, loop=False,
                             phases=[cname]*n, frameWidth=768, releaseFrame=rel,
                             releaseTimeSec=round(dur*(rel-1)/n,3))
    import shutil
    src = actions['move-a']['atlas']; alias = src.replace('atlas-move-a-','atlas-move-')
    shutil.copy(os.path.join(d,'preview',src), os.path.join(d,'preview',alias))
    shutil.copy(os.path.join(d,src+'.b64'), os.path.join(d,alias+'.b64'))
    actions['move'] = dict(name='移動（暫定A）', atlas=alias, frames=8,
                           durationSec=actions['move-a']['durationSec'], loop=True, phases=['移動（暫定A）']*8)
    meta = dict(id=cfg['id'], name=cfg['name'], family='void', role=cfg['role'], tier=cfg['tier'],
                frameSize=384, points=cfg['points'], slug=slug,
                notes=cfg['notes']+f' 整隻單一縮放scale={scale:.3f}(最大寬高基底,邊距>=40),身體核心錨點x=192,基準y=374,格數依難易度。',
                selectedMove=dict(key='A', label='移動A（暫定定版）', atlas=actions['move-a']['atlas'],
                                  provisional=True, retainedCandidates=['A（暫定定版）','B（未選）','C（未選）']),
                actions=actions)
    json.dump(meta, open(os.path.join(d,'monster.json'),'w'), ensure_ascii=False, indent=2)

if __name__ == '__main__':
    report = []; only = sys.argv[1:] or None
    if only is None or 'effects' in only: build_effects(report)
    for slug, cfg in MONSTERS.items():
        if only is None or slug in only: build_monster(slug, cfg, report)
    print('\n'.join(report))
