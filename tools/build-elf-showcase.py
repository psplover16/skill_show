#!/usr/bin/env python3
"""Integrate fallen-elf family into index.html showcase + assets chunks."""
import base64
import io
import json
import pathlib
import re

from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
ORDER = ["elf-scout", "elf-assassin", "elf-vine", "elf-owl",
         "elf-swordsman", "elf-priest", "elf-thorn-guard",
         "elf-shadow-dancer", "elf-ranger", "elf-nightmare-knight",
         "elf-queen", "elf-moon-shield"]


def label(key, spec):
    if key == "idle":
        return "靜態"
    if key == "move-a":
        return "移動A（定版）"
    if key == "move-b":
        return "移動B（未選）"
    if key == "move-c":
        return "移動C（未選）"
    if key == "death":
        return "死亡"
    name = spec.get("name", key)
    if key.endswith("-combined"):
        return name + "（組合版・預覽）"
    if key.endswith("-projectile"):
        return name + "（投射物版）"
    return name


def main():
    entries, atlases = [], {}
    for slug in ORDER:
        d = ROOT / "families/elf" / slug
        meta = json.loads((d / "monster.json").read_text())
        keys = [k for k in meta["actions"] if k != "move"]
        keys.sort(key=lambda k: (k == "death",))
        actions = []
        for key in keys:
            spec = meta["actions"][key]
            atlas_file = d / spec["atlas"]
            akey = f"elf-{slug}-{key}"
            im = Image.open(atlas_file).convert("RGBA")
            buf = io.BytesIO()
            im.save(buf, "WEBP", quality=82, method=4)
            atlases[akey] = "data:image/webp;base64," + \
                base64.b64encode(buf.getvalue()).decode()
            actions.append({
                "key": key, "label": label(key, spec), "atlas": akey,
                "frames": spec["frames"],
                "phases": spec.get("phases", []),
                "contactFrame": spec.get("contactFrame")
                or spec.get("releaseFrame"),
                "durationSec": spec.get("durationSec"),
            })
        entries.append({
            "slug": slug, "id": meta["id"], "name": meta["name"],
            "family": "elf", "role": meta.get("role", "effect"),
            "tier": meta.get("tier", "effect"),
            "notes": meta.get("notes", ""), "actions": actions,
        })
    # chunk atlases into ~4MB js files
    chunks, cur, size = [], {}, 0
    for k, v in atlases.items():
        if size + len(v) > 4_000_000 and cur:
            chunks.append(cur)
            cur, size = {}, 0
        cur[k] = v
        size += len(v)
    if cur:
        chunks.append(cur)
    chunk_files = []
    for i, chunk in enumerate(chunks, 1):
        fn = f"friend-elf-{i}.js"
        (ROOT / "assets" / fn).write_text(
            "window.FRIEND_SHEET_ATLASES=Object.assign("
            "window.FRIEND_SHEET_ATLASES||{},"
            + json.dumps(chunk, ensure_ascii=False) + ");")
        chunk_files.append(f"assets/{fn}")
    print("chunks", chunk_files, "atlases", len(atlases))
    # patch index.html
    html = (ROOT / "index.html").read_text()
    m = re.search(r"window\.FRIEND_NEW_ENTRIES=(\[.*?\]);</script>", html, re.S)
    old = [e for e in json.loads(m.group(1)) if e["family"] != "elf"]
    new_entries = old + entries
    html = html[:m.start(1)] + json.dumps(new_entries, ensure_ascii=False) \
        + html[m.end(1):]
    html = html.replace(
        "var names={undead:'亡靈（新版）',demon:'惡魔（新版）',mech:'機械（新版）'};",
        "var names={undead:'亡靈（新版）',demon:'惡魔（新版）',mech:'機械（新版）',elf:'墮落精靈（新版）'};")
    html = html.replace(
        "if(fam.id==='undead'||fam.id==='demon'||fam.id==='mech')",
        "if(fam.id==='undead'||fam.id==='demon'||fam.id==='mech'||fam.id==='elf')")
    html = html.replace(
        "var removedGroups=['goblin','undead','undead-hd','demon','demon-hd','mech','mech-hd'];",
        "var removedGroups=['goblin','undead','undead-hd','demon','demon-hd','mech','mech-hd','elf','elf-hd'];")
    html = html.replace(
        "var hasNew=(fam.id==='undead'||fam.id==='demon'||fam.id==='mech');",
        "var hasNew=(fam.id==='undead'||fam.id==='demon'||fam.id==='mech'||fam.id==='elf');")
    lazy = "'elf-new-sheet':" + json.dumps(chunk_files) + ","
    if "'elf-new-sheet'" not in html:
        html = html.replace("'orc-hd':'assets/hd-orc.js',",
                            lazy + "'orc-hd':'assets/hd-orc.js',")
    else:
        html = re.sub(r"'elf-new-sheet':\[.*?\],", lazy, html, count=1)
    html = html.replace(
        "(a.key==='death-only'?1.4:a.key==='revive-only'?1.8:a.key==='death-revive'?3.2:Math.max(1.2,a.frames/8))",
        "(a.durationSec||(a.key==='death-only'?1.4:a.key==='revive-only'?1.8:a.key==='death-revive'?3.2:Math.max(1.2,a.frames/8)))")
    (ROOT / "index.html").write_text(html)
    print("entries", len(new_entries), "elf", len(entries))


if __name__ == "__main__":
    main()
