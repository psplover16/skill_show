#!/usr/bin/env python3
"""魔神v17:脫殼後普攻第6格偏移修正。
第6格怪物右腳被砸地火焰遮住,v16以鄰格dx內插使身體左偏。
量測:軀幹帶(y200-300,x80-260)alpha平均x第5格181.8/第6格173.0/第7格179.3;
光環x範圍第5格129-231/第6格121-223/第7格125-228。
第6格整格右移6px:軀幹179.0、光環127-229,與鄰格連續;
推估右腳回到158附近(form-idle基準158.5)。其餘7格不動。"""
import os
import numpy as np
__file__ = os.path.abspath('tools/x.py')
src = open('tools/fix-lava-overlord-height-centroid.py').read()
exec(src.split("o = Mon('lava-overlord')")[0])
o = Mon('lava-overlord')

def torso(f):
    a = alpha(f)[200:300, 80:260]
    return float(np.where(a)[1].mean() + 80)

fs = o.frames('form-attack')
print('torso before', [round(torso(f), 1) for f in fs])
new = list(fs)
nf = Image.new('RGBA', (384, 384), (0, 0, 0, 0))
nf.alpha_composite(fs[5], (6, 0))
new[5] = nf
print('torso after', [round(torso(f), 1) for f in new])
print('bbox f6', bbox(new[5]))
assert bbox(new[5])[0] >= 40 and 384 - bbox(new[5])[2] >= 40
sheet('脫殼後 普通攻擊 熔岩重錘（右腳質心・第6格修正）', new,
      '~/workspace/your_files/lava-overlord-form-attack-frames-v7.jpg')
results = {'form-attack': o.save('form-attack', new)}
o.finish(' 2026-12-19 魔神v17:脫殼後普攻第6格偏移修正(右腳被火焰遮住,'
         '鄰格內插使身體左偏;以軀幹/光環錨點量測整格右移6px對齊鄰格,'
         '右腳推估回form-idle基準158.5,其餘7格不動)。',
         results, '~/workspace/your_files/lava-check-11-v16.html',
         '~/workspace/your_files/lava-check-11-v17.html')
print('DONE')
