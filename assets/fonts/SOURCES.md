# Jost Regular (Latin)

- Designer: Owen Earl / indestructible type
- License: SIL Open Font License 1.1; see the accompanying `OFL.txt`.
- Project: https://github.com/indestructible-type/Jost
- Google Fonts metadata: https://github.com/google/fonts/tree/main/ofl/jost
- Unmodified WOFF2 source: https://fonts.gstatic.com/s/jost/v20/92zPtBhPNqw79Ij1E865zBUv7myjJTVBNIg.woff2
- Downloaded: 2026-10-12

The website serves this font itself and does not request Google Fonts at runtime.

# Resource Han Rounded CN Regular

- Author: Cyano Hao; based on Adobe Source Han Sans.
- Official project: https://github.com/CyanoHao/Resource-Han-Rounded
- Source release: 0.990, https://github.com/CyanoHao/Resource-Han-Rounded/releases/tag/v0.990
- Original file: ResourceHanRoundedCN-Regular.ttf (14,663,464 bytes).
- Original SHA-256: 1c5c623f008eabef10c45135a48b01b46311f9369c28857355872cfe05f48dc0
- License: SIL Open Font License 1.1; see `Resource-Han-Rounded-OFL.txt`.
- Prepared: 2026-10-13, using FontTools and Brotli compression. Rebuilt: 2026-12-14 with `tools/build_fonts.py` (FontTools 4.69.1) for the new About, Work, Blog and Notes text.

The two WOFF2 subsets preserve the original glyph outlines and font metadata.
`resource-han-rounded-cn-regular-site.woff2` covers every Chinese character and supported non-Latin symbol in the current website, including switch labels.
`resource-han-rounded-cn-regular-other.woff2` covers the remaining supported non-Latin characters so future Chinese content has the same font.
The CSS Unicode ranges are disjoint, so current pages only download the small site subset.
Latin text continues to use Jost. All fonts are served from this website.

After adding Chinese text to the top-level pages, `storage/*.html`, `work/*.html` or `site.js`, rebuild both subsets and their CSS ranges from the original file:

```powershell
python tools/build_fonts.py path\to\ResourceHanRoundedCN-Regular.ttf
```

`--check` only reports characters that are missing from the site subset. Characters outside the site subset still render, but they make the browser download the 4.8 MB `other` subset.
