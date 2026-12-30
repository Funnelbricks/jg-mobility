"""Eenmalig: de contourtekst voor de footer.
Draaien: uv run --with fonttools --with brotli --with skia-pathops python tools/contour.py"""
import json
from pathlib import Path
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.ttLib.removeOverlaps import removeOverlaps
from fontTools.varLib.instancer import instantiateVariableFont

font = instantiateVariableFont(TTFont("fonts/archivo.woff2"), {"wght": 800, "wdth": 62})
glyf, cmap = font.getGlyphSet(), font.getBestCmap()
removeOverlaps(font, [cmap[ord(c)] for c in set("JIMIREGELTHET")])
glyf = font.getGlyphSet()


def contour(tekst):
    pen, maat, x = SVGPathPen(glyf, ntos=lambda v: str(round(v))), BoundsPen(glyf), 0
    for c in tekst:
        for p in (pen, maat):
            glyf[cmap[ord(c)]].draw(TransformPen(p, (1, 0, 0, -1, x, 0)))
        x += font["hmtx"][cmap[ord(c)]][0] + 12
    x0, y0, x1, y1 = maat.bounds
    return {"d": pen.getCommands(), "box": f"{x0 - 4:.0f} {y0 - 4:.0f} {x1 - x0 + 8:.0f} {y1 - y0 + 8:.0f}"}


Path("contour.json").write_text(json.dumps({t: contour(t) for t in ("JIMI REGELT HET", "JIMI", "REGELT HET")}), encoding="utf8")
