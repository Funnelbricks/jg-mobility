"""Eenmalig: draaiplateau (8 standen per auto) en de contourtekst voor de footer.
Draaien: uv run --with pillow --with fonttools --with brotli --with skia-pathops python tools/draai.py <map met src/ en spin/>"""
import json, sys
from pathlib import Path
from PIL import Image, ImageFilter
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.ttLib.removeOverlaps import removeOverlaps
from fontTools.varLib.instancer import instantiateVariableFont

BRON = Path(sys.argv[1])
VOLGORDE = {24: (0, 11, 9, 7, 13, 5, 4, 2), 25: (0, 11, 10, 8, 13, 6, 4, 2)}  # schuin voor, dan een rondje
B, H, RAND, TOP = 1448, 1000, 290, 60


def verbreed(foto):
    """Rekt de lege studiorand aan beide kanten op, zodat het beeld schermbreed past zonder de auto te raken."""
    uit = Image.new("RGB", (B + 2 * RAND, H))
    for x, plek in ((0, 0), (B - 50, RAND + B)):
        strook = foto.crop((x, 0, x + 50, H)).filter(ImageFilter.GaussianBlur(6))
        kolom = strook.resize((1, H), Image.BOX).resize((RAND, H))
        uit.paste(kolom, (plek, 0))
    masker = Image.new("L", (B, H), 255)
    verloop = Image.linear_gradient("L").rotate(90).resize((60, H))
    masker.paste(verloop, (0, 0)); masker.paste(verloop.transpose(Image.FLIP_LEFT_RIGHT), (B - 60, 0))
    basis = Image.new("RGB", (B, H))
    basis.paste(uit.crop((0, 0, 1, H)).resize((B // 2, H)), (0, 0))
    basis.paste(uit.crop((uit.width - 1, 0, uit.width, H)).resize((B // 2, H)), (B // 2, 0))
    uit.paste(Image.composite(foto, basis, masker), (RAND, 0))
    return uit


for auto, standen in VOLGORDE.items():
    for n, k in enumerate(standen):
        vak = (0, TOP, B, TOP + H)
        verbreed(Image.open(BRON / f"src/{auto}-{k:02}.img").convert("RGB").crop(vak)).save(f"img/auto/{auto}-d{n}.webp", quality=80, method=6)
        los = Image.new("RGBA", (B + 2 * RAND, H))
        los.paste(Image.open(BRON / f"spin/{auto}-{k:02}.png").crop(vak), (RAND, 0))
        los.save(f"img/auto/{auto}-d{n}-los.webp", quality=80, method=6)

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
