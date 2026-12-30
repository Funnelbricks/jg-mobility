"""Eenmalig: studiofoto van de Renault Master met de lege studio naar links opgerekt, zodat er tekst naast past.
Draaien: uv run --with pillow python tools/bus.py <foto>"""
import sys
from PIL import Image, ImageFilter

foto = Image.open(sys.argv[1]).convert("RGB").crop((0, 40, 1448, 1080))
B, H = foto.size
LINKS = 2500 - B
kolom = foto.crop((0, 0, 40, H)).filter(ImageFilter.GaussianBlur(6)).resize((1, H), Image.BOX)
uit = kolom.resize((2500, H))
masker = Image.new("L", (B, H), 255)
masker.paste(Image.linear_gradient("L").rotate(90).resize((90, H)), (0, 0))
uit.paste(foto, (LINKS, 0), masker)
uit.save("img/bus.webp", quality=84, method=6)
foto.save("img/bus-m.webp", quality=82, method=6)
