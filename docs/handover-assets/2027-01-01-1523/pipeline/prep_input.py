#!/usr/bin/env python3
"""prep_input.py <monster-dir> <out.png>: idle frame1 -> 1024 magenta, char height ~88%"""
import base64, io, pathlib, sys
from PIL import Image
d = pathlib.Path(sys.argv[1]).expanduser(); out = pathlib.Path(sys.argv[2]).expanduser()
b64 = next(d.glob("atlas-idle-*.png.b64"))
im = Image.open(io.BytesIO(base64.b64decode(b64.read_text()))).convert("RGBA")
fr = im.crop((0, 0, 384, 384))
bb = fr.getchannel("A").getbbox()
char = fr.crop(bb)
scale = 900 / char.height
if char.width * scale > 870: scale = 870 / char.width
char = char.resize((round(char.width*scale), round(char.height*scale)), Image.LANCZOS)
canvas = Image.new("RGB", (1024, 1024), (255, 0, 255))
canvas.paste(char, ((1024-char.width)//2, 1024-40-char.height), char)
out.parent.mkdir(parents=True, exist_ok=True); canvas.save(out)
print(out, char.size)
