#!/usr/bin/env python3
"""把 repo 內 .b64 圖集還原成 PNG（執行一次即可）：python3 tools/decode-assets.py"""
import base64, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
for p in root.rglob('*.png.b64'):
    out = p.with_suffix('')
    out.write_bytes(base64.b64decode(p.read_bytes()))
    print('restored', out.relative_to(root))
