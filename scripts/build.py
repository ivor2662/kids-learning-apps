#!/usr/bin/env python3
"""
建置國小學習 App：把全字庫正楷體切成子集、內嵌進樣板，輸出可離線使用的單檔 HTML。

用法（在 repo 根目錄執行）：
    pip install fonttools brotli
    bash scripts/fetch-font.sh          # 第一次：下載字型原檔到 fonts/
    python3 scripts/build.py            # 建置全部 App
    python3 scripts/build.py guoyu      # 只建置指定的 App（可列多個）

每個 App 在 apps/<名稱>/ 下有：
    app.template.html   樣板（教材 DATA、畫面、程式都在這裡）
    app.json            輸出檔名、標題、字型名稱

改了題目、按鈕或任何畫面文字後都要重跑，否則新字會改用系統字型顯示。
"""
import base64
import io
import json
import pathlib
import sys

from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
APPS = ROOT / "apps"
FONT = ROOT / "fonts" / "TW-Kai.ttf"
DIST = ROOT / "dist"
PLACEHOLDER = "/*__FONT_FACE__*/"

# 一定保留的字元：注音、聲調、常用全形標點、英數
ALWAYS = (
    "".join(chr(c) for c in range(0x3105, 0x312F + 1))  # 注音符號
    + "ˊˇˋ˙ˉ"
    + "，。、！？：；「」『』（）《》〈〉…—～／％"
    + "".join(chr(c) for c in range(0x20, 0x7F))
)


def is_emoji_part(cp: int) -> bool:
    """emoji 會用到的字元。正楷體裡有它們的黑白文字版，收進來會蓋掉系統彩色 emoji。"""
    return (0xFE00 <= cp <= 0xFE0F or cp in (0x200D, 0x20E3)
            or 0x2190 <= cp <= 0x21FF or 0x2300 <= cp <= 0x23FF
            or 0x2600 <= cp <= 0x27BF or 0x2B00 <= cp <= 0x2BFF
            or cp >= 0x1F000)


def collect_text(html: str) -> set:
    chars = set(ALWAYS)
    for ch in html:
        cp = ord(ch)
        if cp < 0x20 or 0xD800 <= cp <= 0xDFFF or is_emoji_part(cp):
            continue
        chars.add(ch)
    return chars


def build(app_dir: pathlib.Path) -> bool:
    cfg = json.loads((app_dir / "app.json").read_text(encoding="utf-8"))
    html = (app_dir / "app.template.html").read_text(encoding="utf-8")
    if PLACEHOLDER not in html:
        print(f"[{app_dir.name}] 樣板缺少 {PLACEHOLDER}", file=sys.stderr)
        return False

    wanted = collect_text(html)
    font = TTFont(str(FONT))
    cmap = font.getBestCmap()
    covered = {c for c in wanted if ord(c) in cmap}
    missing = sorted(c for c in wanted - covered if not c.isspace() and ord(c) > 0x7F)

    options = subset.Options()
    options.flavor = "woff2"
    options.hinting = False
    options.desubroutinize = True
    options.layout_features = ["kern", "vert", "vrt2"]
    options.name_IDs = [0, 1, 2, 3, 4, 5, 6]  # 保留著作權與字型名稱
    options.notdef_outline = True
    sub = subset.Subsetter(options=options)
    sub.populate(unicodes=[ord(c) for c in covered])
    sub.subset(font)
    buf = io.BytesIO()
    font.flavor = "woff2"
    font.save(buf)
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")

    face = (
        '@font-face{font-family:"%s";'
        'src:url(data:font/woff2;base64,%s) format("woff2");'
        "font-weight:400 700;font-style:normal;font-display:block}" % (cfg["fontFamily"], b64)
    )
    out = DIST / cfg["output"]
    out.write_text(html.replace(PLACEHOLDER, face), encoding="utf-8")
    print(f"[{app_dir.name}] {cfg['title']}：{len(covered)} 字，輸出 {out.relative_to(ROOT)}（{out.stat().st_size / 1024:.0f} KB）")
    if missing:
        print(f"[{app_dir.name}] 字型沒有、會改用系統字型：" + "".join(missing))
    return True


def main(argv: list) -> int:
    if not FONT.exists():
        print("找不到 fonts/TW-Kai.ttf，請先執行 bash scripts/fetch-font.sh", file=sys.stderr)
        return 1
    DIST.mkdir(exist_ok=True)
    names = argv or sorted(p.name for p in APPS.iterdir() if (p / "app.json").exists())
    ok = True
    for name in names:
        d = APPS / name
        if not (d / "app.json").exists():
            print(f"沒有這個 App：{name}", file=sys.stderr)
            ok = False
            continue
        ok = build(d) and ok
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
