#!/usr/bin/env python3
"""把 repo 內 .b64 資產還原成原始檔案（執行一次即可）：python3 tools/decode-assets.py"""
import base64, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
for p in root.rglob('*.b64'):
    out = p.with_name(p.name[:-4])
    out.write_bytes(base64.b64decode(p.read_bytes()))
    print('restored', out.relative_to(root))
