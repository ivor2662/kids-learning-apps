#!/usr/bin/env python3
"""取全字庫正楷體子集，輸出 woff2 的 base64 與報告。

用法：python3 font_subset.py <字型> <字元檔> <輸出 base64 檔>
規則參考 V1：保留注音與直排特性（vert、vrt2），排除 emoji 相關字元。
"""
import base64
import io
import json
import sys

from fontTools import subset
from fontTools.ttLib import TTFont

ALWAYS = (
    "".join(chr(c) for c in range(0x3105, 0x3129 + 1))
    + "ˊˇˋ˙ˉ"
    + "，。、！？：；「」『』（）《》〈〉…—～／％"
    + "".join(chr(c) for c in range(0x20, 0x7F))
)


def is_emoji_part(cp: int) -> bool:
    return (0xFE00 <= cp <= 0xFE0F or cp in (0x200D, 0x20E3)
            or 0x2190 <= cp <= 0x21FF or 0x2300 <= cp <= 0x23FF
            or 0x2600 <= cp <= 0x27BF or 0x2B00 <= cp <= 0x2BFF
            or cp >= 0x1F000)


def main(font_path: str, chars_path: str, out_path: str) -> None:
    text = open(chars_path, encoding="utf-8").read()
    wanted = set(ALWAYS)
    for ch in text:
        cp = ord(ch)
        if cp < 0x20 or 0xD800 <= cp <= 0xDFFF or is_emoji_part(cp):
            continue
        wanted.add(ch)
    font = TTFont(font_path)
    cmap = font.getBestCmap()
    covered = {c for c in wanted if ord(c) in cmap}
    missing = sorted(c for c in wanted - covered if not c.isspace() and ord(c) > 0x7F)

    opts = subset.Options()
    opts.flavor = "woff2"
    opts.hinting = False
    opts.desubroutinize = True
    opts.layout_features = ["kern", "vert", "vrt2"]
    opts.name_IDs = [0, 1, 2, 3, 4, 5, 6]
    opts.notdef_outline = True
    sub = subset.Subsetter(options=opts)
    sub.populate(unicodes=[ord(c) for c in covered])
    sub.subset(font)
    buf = io.BytesIO()
    font.flavor = "woff2"
    font.save(buf)
    raw = buf.getvalue()
    with open(out_path, "w", encoding="ascii") as f:
        f.write(base64.b64encode(raw).decode("ascii"))
    print(json.dumps({"chars": len(covered), "woff2Bytes": len(raw), "missing": "".join(missing)}, ensure_ascii=False))


if __name__ == "__main__":
    main(*sys.argv[1:4])
