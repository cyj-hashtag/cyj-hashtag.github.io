"""Rebuild the two Resource Han Rounded CN subsets used by the personal site.

The site subset holds every character at or above U+2000 that the site's own pages
(top-level HTML, storage/*.html, work/*.html and site.js) use; the other subset holds the rest of
the font's characters at or above U+2000. Latin text is set in Jost and is not part of
either subset. The two unicode-range lists in styles.css are rewritten to match, so
they stay disjoint and pages only download the small site subset.

Usage (from the repository root):
    python tools/build_fonts.py path/to/ResourceHanRoundedCN-Regular.ttf [--check]

--check only reports whether the current site subset already covers every character.
"""
import argparse
import html
import re
import sys
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
FONT_DIR = ROOT / "assets" / "fonts"
SITE_FONT = FONT_DIR / "resource-han-rounded-cn-regular-site.woff2"
OTHER_FONT = FONT_DIR / "resource-han-rounded-cn-regular-other.woff2"
STYLES = ROOT / "styles.css"
FIRST = 0x2000  # Below this, text is Latin and uses Jost.
# The features the published subsets keep: composition, localized forms, kerning,
# proportional and half-width East Asian spacing, and vertical forms.
FEATURES = ["ccmp", "locl", "kern", "halt", "palt", "vert", "vrt2", "vhal", "vkrn", "vpal"]


def site_sources():
    files = sorted(ROOT.glob("*.html"))
    for folder in ("storage", "work"):
        files += sorted((ROOT / folder).glob("*.html"))
    files.append(ROOT / "site.js")
    return files


def used_codepoints():
    used = set()
    for path in site_sources():
        text = html.unescape(path.read_text(encoding="utf-8"))
        used.update(ord(ch) for ch in text if ord(ch) >= FIRST)
    return used


def unicode_range(codepoints):
    cps = sorted(codepoints)
    parts, start = [], None
    for i, cp in enumerate(cps):
        if start is None:
            start = cp
        if i + 1 == len(cps) or cps[i + 1] != cp + 1:
            parts.append(f"U+{start:X}" if start == cp else f"U+{start:X}-{cp:X}")
            start = None
    return ", ".join(parts)


def current_site_range():
    css = STYLES.read_text(encoding="utf-8")
    block = re.search(r"@font-face\s*\{[^}]*site\.woff2[^}]*\}", css).group(0)
    out = set()
    for a, b in re.findall(r"U\+([0-9A-F]+)(?:-([0-9A-F]+))?", block):
        out.update(range(int(a, 16), int(b or a, 16) + 1))
    return out


def build(source, codepoints, target):
    options = subset.Options()
    options.layout_features = FEATURES
    options.name_IDs = ["*"]
    options.flavor = "woff2"
    font = TTFont(source)
    subsetter = subset.Subsetter(options=options)
    subsetter.populate(unicodes=codepoints)
    subsetter.subset(font)
    subset.save_font(font, str(target), options)  # applies the WOFF2 flavor
    font.close()


def replace_range(css, font_file, codepoints):
    pattern = re.compile(r"(@font-face\s*\{[^}]*" + re.escape(font_file) + r"[^}]*?unicode-range:\s*)[^;]+(;)")
    css, count = pattern.subn(lambda m: m.group(1) + unicode_range(codepoints) + m.group(2), css)
    if count != 1:
        sys.exit(f"Could not find the unicode-range for {font_file} in styles.css")
    return css


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("source", help="ResourceHanRoundedCN-Regular.ttf (release 0.990)")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()

    supported = {cp for cp in TTFont(args.source, lazy=True).getBestCmap() if cp >= FIRST}
    used = used_codepoints()
    missing = sorted(used - supported)
    site = used & supported
    other = supported - site
    if missing:
        print("Not in the font (falls back to system fonts):", "".join(map(chr, missing)))
    if args.check:
        uncovered = sorted(site - current_site_range())
        print("Site subset is up to date." if not uncovered else "Not in the site subset: " + "".join(map(chr, uncovered)))
        return 1 if uncovered else 0

    build(args.source, site, SITE_FONT)
    build(args.source, other, OTHER_FONT)
    css = STYLES.read_text(encoding="utf-8")
    css = replace_range(css, OTHER_FONT.name, other)
    css = replace_range(css, SITE_FONT.name, site)
    STYLES.write_text(css, encoding="utf-8", newline="\n")
    print(f"site subset: {len(site)} characters, {SITE_FONT.stat().st_size:,} bytes")
    print(f"other subset: {len(other)} characters, {OTHER_FONT.stat().st_size:,} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
