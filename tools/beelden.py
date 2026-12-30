"""Eenmalig: maakt de webbeelden uit de originele JG-foto's.
Draaien: uv run --with pillow --with fonttools --with brotli python tools/beelden.py <map met src/ cut/ autos.json>"""
import json, sys
from pathlib import Path
from PIL import Image, ImageOps
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

BRON, UIT = Path(sys.argv[1]), Path('img')
autos = {a['id']: a for a in json.loads((BRON / 'autos.json').read_text(encoding='utf8'))}

# id: (merk, naam, woord achter de auto)
KAART = {25: ('Seat', 'Leon ST', 'LEON'), 24: ('Fiat', '500C Hybrid', '500C'), 10: ('BMW', '330e iPerformance', '330e'),
         16: ('Volkswagen', 'Golf Variant', 'GOLF'), 15: ('Mini', 'Cooper S', 'COOPER'), 20: ('Renault', 'Clio', 'CLIO'),
         21: ('Mercedes-Benz', 'AMG GLC 43', 'GLC 43'), 22: ('Mercedes-Benz', 'GLA 200', 'GLA'), 14: ('Fiat', '500 Hybrid', '500'),
         17: ('BMW', 'X5 xDrive45e', 'X5'), 13: ('Dodge', 'RAM 1500', 'RAM'), 4: ('Volkswagen', 'Tiguan R-Line', 'TIGUAN')}

breed = {}
def grootte(woord, doel=86, maximaal=40):
    """Lettergrootte in cqw waarbij het woord `doel` procent van de kaart vult."""
    if not breed:
        f = instantiateVariableFont(TTFont('fonts/archivo.woff2'), {'wght': 800, 'wdth': 118})
        breed.update({chr(c): f['hmtx'][g][0] / f['head'].unitsPerEm for c, g in f.getBestCmap().items()})
    return round(min(maximaal, doel / (sum(breed[c] for c in woord) - .03 * len(woord))), 1)

def bewaar(im, naam, q=80):
    im.save(UIT / naam, quality=q, method=6)

data = []
for i, (merk, naam, woord) in KAART.items():
    a = autos[i]
    foto, los = Image.open(BRON / f'src/{i}-00.img').convert('RGB'), Image.open(BRON / f'cut/{i}.png')
    x0, y0, x1, y1 = los.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox()
    w = min((x1 - x0) / .78, foto.width, foto.height * 4 / 3); h = w * 3 / 4
    l = min(max((x0 + x1) / 2 - w / 2, 0), foto.width - w)
    t = min(max(y1 + h * .1 - h, 0), foto.height - h)
    vak = tuple(round(v) for v in (l, t, l + w, t + h))
    maat = (1200, 900) if i in (24, 25) else (800, 600)
    bewaar(foto.crop(vak).resize(maat, Image.LANCZOS), f'auto/{i}.webp')
    bewaar(los.crop(vak).resize(maat, Image.LANCZOS), f'auto/{i}-los.webp')
    data.append(dict(id=i, merk=merk, naam=naam, woord=woord, cqw=grootte(woord), jaar=a['bouwjaar'], km=a['km'],
                     brandstof=a['brandstof'], bak=a['transmissie'], prijs=a['prijs'], verkocht=bool(a.get('verkocht')),
                     verkocht_op=(a.get('verkocht_op') or '')[:10]))
data.sort(key=lambda a: a['verkocht_op'], reverse=True)

# Galerij van de twee beschikbare auto's; foto's van papieren blijven eruit.
for i in (24, 25):
    for k in range(17):
        im = ImageOps.exif_transpose(Image.open(BRON / f'src/{i}-{k:02}.img')).convert('RGB')
        bewaar(ImageOps.fit(im, (1400, 1050)), f'auto/{i}-{k:02}.webp', 78)
        bewaar(ImageOps.fit(im, (240, 180)), f'auto/{i}-{k:02}-s.webp', 70)

# Breed toneel voor consignatie (X5).
vak = (0, 130, 1672, 880)
bewaar(Image.open(BRON / 'src/17-00.img').convert('RGB').crop(vak), 'breed-17.webp', 84)
bewaar(Image.open(BRON / 'cut/17.png').crop(vak), 'breed-17-los.webp', 84)

P = Path('C:/Projects/Claude Code Website/JG MOBILITY/website/public')
jimi = Image.open('C:/Users/Gebruiker/OneDrive - Q4S/Documenten/Opdrachten/Funnelbricks/Projecten/JG Mobility/Afbeeldingen/jimi-bmw.png').convert('RGB')
bewaar(jimi.crop((160, 20, 1204, 1180)), 'jimi-bmw.webp', 86)
alfa = Image.open(P / 'JG Mobility Transparant.png').convert('RGBA').getchannel('A')
alfa = alfa.crop(alfa.getbbox()); alfa.thumbnail((400, 400))
for naam, kleur in (('logo-wit', (255, 255, 255)), ('logo-navy', (0, 19, 55))):
    m = Image.new('RGBA', alfa.size, kleur + (0,)); m.putalpha(alfa); m.save(UIT / f'{naam}.png', optimize=True)
Image.open(P / 'Favicon.png').save(UIT / 'favicon.png')
Path('data.json').write_text(json.dumps(dict(autos=data, verkocht_totaal=sum(bool(a.get('verkocht')) for a in autos.values())), ensure_ascii=False, indent=1), encoding='utf8')
print(alfa.size, [(d['woord'], d['cqw']) for d in data])
bus = Image.open('C:/Users/Gebruiker/OneDrive - Q4S/Documenten/Opdrachten/Funnelbricks/Projecten/JG Mobility/Afbeeldingen/ford-transit-custom.png').convert('RGB')
vak = (0, 205, 1448, 995)  # bovenkant eraf, net genoeg muur voor het woord achter de bus
bewaar(bus.crop(vak), 'bus.webp', 86)
bewaar(Image.open(BRON / 'ford-los.png').crop(vak), 'bus-los.webp', 86)  # uitsnede met rembg isnet-general-use
