"""JG Mobility-site. Inhoud hier aanpassen.
`python build.py` bouwt het voorproefje, `python build.py live <map van de website-repo>` zet het ontwerp klaar voor jgmobility.nl.
Live vult Next de plekken `<!--NAAM-->` met de auto's uit het dashboard (website/lib/site)."""
import functools
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).parent
DATA = json.loads((ROOT / "data.json").read_text(encoding="utf8"))
CSS = (ROOT / "site.css").read_text(encoding="utf8")
VER = hashlib.md5((ROOT / "site.js").read_bytes().replace(b"\r\n", b"\n")).hexdigest()[:8]
NR = "31621331374"
TEL, TEL_TXT, WA = f"tel:+{NR}", "+31 6 21331374", f"https://wa.me/{NR}"
LIVE = "https://www.jgmobility.nl"
VOOR_LIVE = "live" in sys.argv
# Pagina -> (adres, titel, omschrijving) op jgmobility.nl. Adressen die Google al kent blijven zoals ze zijn.
PAD = {
    "index": ("/", "Autobedrijf Barendrecht: bedrijfswagens & occasions | JG Mobility", "Autobedrijf in Barendrecht voor bedrijfswagens en occasions. Koop, ruil in of verkoop je auto bij JG Mobility. Eén vast aanspreekpunt, vlak bij Rotterdam."),
    "aanbod": ("/aanbod", "Occasions en bedrijfswagens te koop in Barendrecht | JG Mobility", "Bekijk alle occasions en bedrijfswagens die nu te koop staan bij JG Mobility in Barendrecht. Inruil mogelijk, zakelijke lease en een proefrit op afspraak."),
    "taxatie": ("/diensten/inkoop-taxatie", "Auto verkopen in Barendrecht: gratis taxatie | JG Mobility", "Wat is je auto waard? Vul je kenteken in en je hoort binnen 24 uur een bod van JG Mobility in Barendrecht. Gratis, vrijblijvend, ook met schade."),
    "inruilen": ("/inruilen", "Auto inruilen in Barendrecht: voorstel in 24 uur | JG Mobility", "Je auto of bus inruilen in Barendrecht? Geef je kenteken door en je krijgt binnen 24 uur een inruilvoorstel van JG Mobility. Gratis en vrijblijvend."),
    "consignatie": ("/consignatie", "Auto consignatie Barendrecht en Rotterdam | JG Mobility", "Laat je auto verkopen via consignatie bij JG Mobility in Barendrecht. Je blijft rijden, betaalt niets vooraf en wij regelen foto's, kopers en papieren."),
    "leasen": ("/financial-lease", "Financial lease bedrijfswagen of occasion | JG Mobility", "Een bedrijfswagen of occasion via financial lease. Meestal binnen 24 uur uitslag, geen jaarcijfers nodig. Bereken je maandbedrag bij JG Mobility in Barendrecht."),
    "zoekopdracht": ("/zoekopdracht", "Auto of bedrijfswagen laten zoeken | JG Mobility", "Staat jouw auto of bestelbus er niet bij? Geef je wensen door en Jimi van JG Mobility zoekt mee in zijn netwerk. Je hoort binnen 24 uur iets."),
    "over-ons": ("/over-ons", "Over Jimi Gaillard, autobedrijf in Barendrecht | JG Mobility", "Maak kennis met Jimi Gaillard, oprichter van JG Mobility in Barendrecht. Persoonlijk advies bij het kopen, inruilen of verkopen van je auto of bus."),
    "contact": ("/contact", "Contact en afspraak in Barendrecht | JG Mobility", "Plan een bezichtiging, proefrit of taxatie bij JG Mobility, Arnhemseweg 10a in Barendrecht. Bel of app +31 6 21331374, elke dag van 09:00 tot 21:00."),
    "reviews": ("/reviews", "Reviews en ervaringen | JG Mobility Barendrecht", "Lees wat klanten op Google schrijven over JG Mobility in Barendrecht."),
    "veelgestelde-vragen": ("/faq", "Veelgestelde vragen over kopen en verkopen | JG Mobility", "Antwoorden op vragen over auto kopen, APK, inruilen, consignatie, financial lease en langskomen bij JG Mobility in Barendrecht."),
    "verkocht": ("/recent-verkocht", "Recent verkochte auto's | JG Mobility Barendrecht", "Een greep uit de auto's en bussen die JG Mobility in Barendrecht verkocht. Zoek je iets vergelijkbaars, dan zoekt Jimi met je mee."),
    "privacy": ("/privacy", "Privacyverklaring | JG Mobility", "Hoe JG Mobility met je gegevens omgaat."),
    "cookies": ("/cookies", "Cookies | JG Mobility", "Welke cookies deze site gebruikt en hoe je je keuze aanpast."),
    "disclaimer": ("/disclaimer", "Disclaimer | JG Mobility", "Wat je van de informatie op deze site mag verwachten."),
    "algemene-voorwaarden": ("/algemene-voorwaarden", "Algemene voorwaarden | JG Mobility", "De voorwaarden van JG Mobility voor koop, inruil, taxatie en consignatie."),
}
# Pagina's die alleen live bestaan; Next maakt ze.
ALLEEN_LIVE = {"bedrijfswagens": "/bedrijfswagens", "personenautos": "/personenautos", "blog": "/blog", **{f"bedrijfswagens-{m}": f"/bedrijfswagens/{m}" for m in ("sprinter", "master", "crafter", "transit", "vito")},
              **{f"auto-inkoop-{s}": f"/auto-inkoop/{s}" for s in ("rotterdam", "ridderkerk", "dordrecht", "spijkenisse", "capelle-aan-den-ijssel", "zwijndrecht", "hendrik-ido-ambacht")}}
NAV = [("aanbod", "Aanbod"), ("taxatie", "Taxatie"), ("inruilen", "Inruilen"), ("consignatie", "Consignatie"), ("leasen", "Leasen"),
       ("over-ons", "Over ons"), ("contact", "Contact")]
VOET = [
    ("Auto's", [("aanbod", "Aanbod"), ("zoekopdracht", "Laat Jimi zoeken"), ("leasen", "Zakelijk leasen"), ("verkocht", "Verkochte auto's")]),
    ("Je auto verkopen", [("taxatie", "Gratis taxatie"), ("inruilen", "Inruilen"), ("consignatie", "Consignatie")]),
    ("JG Mobility", [("over-ons", "Over Jimi"), ("reviews", "Reviews"), ("veelgestelde-vragen", "Veelgestelde vragen"), ("contact", "Contact")]),
]
if VOOR_LIVE:
    VOET[0][1][1:1] = [("bedrijfswagens", "Bedrijfswagens"), ("personenautos", "Personenauto's")]
    VOET[2][1].insert(3, ("blog", "Blog"))
JURIDISCH = [("algemene-voorwaarden", "Algemene voorwaarden"), ("disclaimer", "Disclaimer"), ("privacy", "Privacyverklaring"), ("cookies", "Cookies")]
CONTOUR = json.loads((ROOT / "contour.json").read_text(encoding="utf8"))
ADRES = "Arnhemseweg+10a,+2994+LA+Barendrecht"
SLUG = {24: "auto-fiat-500c", 25: "auto-seat-leon-st"}
TE_KOOP = [a for a in DATA["autos"] if not a["verkocht"]]
VERKOCHT = [a for a in DATA["autos"] if a["verkocht"]]


def icon(naam):
    return (ROOT / f"icons/{naam}.svg").read_text(encoding="utf8").replace("<svg ", '<svg class="i" aria-hidden="true" ', 1)


def getal(n):
    return f"{n:,}".replace(",", ".")


def lease(prijs):
    """Zelfde som als lib/lease.ts op de live site: marge-auto, 72 mnd, geen aanbetaling, slottermijn 15%."""
    if prijs < 5000:
        return None
    i = (10.49 if prijs > 25000 else 12.99) / 1200
    r = (1 + i) ** 72
    return round((prijs * i * r - round(prijs * .15) * i) / (r - 1))


def link(tekst, href, klas="knop"):
    extern = ' target="_blank" rel="noopener"' if href.startswith("http") else ""
    return f'<a class="{klas}" href="{href}"{extern}>{tekst}{icon("arrow-right")}</a>'


def wa(tekst):
    return f"{WA}?text={quote(tekst)}"


def toneel(a, eager=False):
    """Foto, daarop het woord, daarop dezelfde auto uitgesneden: het woord staat achter de auto."""
    lui = "" if eager else ' loading="lazy"'
    return f"""<div class="toneel"><img src="img/auto/{a['id']}.webp" alt="{a['merk']} {a['naam']} uit {a['jaar']}" width="1200" height="900"{lui}>
<span class="woord" style="--g:{a['cqw']}cqw" aria-hidden="true">{a['woord']}</span>
<img class="los" src="img/auto/{a['id']}-los.webp" alt="" width="1200" height="900"{lui}></div>"""


def koopkaart(a, eager=False):
    return f"""<a class="kaart" href="{SLUG[a['id']]}.html">{toneel(a, eager)}
<div class="kaart-t"><div><h3>{a['merk']} {a['naam']}</h3><p>{a['jaar']}, {getal(a['km'])} km, {a['brandstof'].lower()}, {a['bak'].lower()}</p></div>
<div class="prijs"><b>€ {getal(a['prijs'])}</b><span>of € {lease(a['prijs'])} p/m zakelijk</span></div></div></a>"""


def verkochtkaart(a):
    return f"""<li class="vk">{toneel(a)}<p><b>{a['merk']} {a['naam']}</b><span>{a['jaar']}, {getal(a['km'])} km</span></p></li>"""


KOOP = "<!--KOOP-->" if VOOR_LIVE else "".join(map(koopkaart, TE_KOOP))
KOOP_EERST = "<!--KOOP_EERST-->" if VOOR_LIVE else "".join(koopkaart(a, True) for a in TE_KOOP)
WEG = "<!--VERKOCHT-->" if VOOR_LIVE else "".join(map(verkochtkaart, VERKOCHT))
AANTAL = "<!--AANTAL-->" if VOOR_LIVE else len(TE_KOOP)
TOTAAL = "<!--TOTAAL-->" if VOOR_LIVE else DATA["verkocht_totaal"]


def plaat(id_, label, knop, doel="taxatie", auto=""):
    """Kentekeninvoer die naar het formulier op de pagina `doel` gaat."""
    extra = f'<input type="hidden" name="auto" value="{auto}">' if auto else ""
    return f"""<form class="plaatform" action="{doel}.html" method="get">{extra}
<label for="{id_}">{label}</label><div class="plaatrij"><span class="plaat"><i aria-hidden="true">NL</i>
<input id="{id_}" name="kenteken" data-kenteken placeholder="AB-123-C" autocomplete="off" autocapitalize="characters" spellcheck="false" maxlength="10" required></span>
<button class="knop" type="submit">{knop}{icon('arrow-right')}</button></div></form>"""


def extern(naam, src, titel, uitleg, knop, klas=""):
    """Inhoud van een ander bedrijf: laadt pas na toestemming. site.js zet het iframe erin."""
    return f"""<div class="extern {klas}" data-extern="{src}" data-titel="{titel}"><div><h3>{naam}</h3><p>{uitleg}</p><button class="knop" type="button" data-sta-toe>{knop}</button><button class="tekst" type="button" data-open="cookiekeuze">Cookie-instellingen</button></div></div>"""


def contour(tekst, klas):
    c = CONTOUR[tekst]
    return f'<svg class="{klas}" viewBox="{c["box"]}"><path d="{c["d"]}"/></svg>'


def chips(naam, label, opties, gekozen="", eis=False):
    """Rij keuzeknoppen. Een optie is een tekst, of (id, tekst)."""
    uit = ""
    for o in opties:
        id_, tekst = o if isinstance(o, tuple) else ("", o)
        uit += f'<label><input type="radio" name="{naam}" value="{tekst}" data-label="{label}"{f" id={id_}" if id_ else ""}{" checked" if tekst == gekozen else ""}{" required" if eis else ""}><span>{tekst}</span></label>'
    return f'<div class="chips">{uit}</div>'


def welke():
    """Autokeuze met filters. Een filter staat er alleen als er in de voorraad iets te kiezen valt."""
    if VOOR_LIVE:
        return "<!--WELKE-->"

    def keuze(sleutel, naam, opties, tot=""):
        return f'<label>{naam}<select data-filter="{sleutel}"{tot}><option value="">Alles</option>{opties}</select></label>' if opties else ""

    def waarden(sleutel):
        lijst = sorted({a[sleutel] for a in TE_KOOP})
        return "".join(f"<option>{w}</option>" for w in lijst) if len(lijst) > 1 else ""

    def grenzen(sleutel, treden, voor="", na=""):
        return "".join(f'<option value="{t}">{voor}{getal(t)}{na}</option>' for t in treden if 0 < sum(a[sleutel] <= t for a in TE_KOOP) < len(TE_KOOP))

    filters = (keuze("merk", "Merk", waarden("merk")) + keuze("prijs", "Prijs tot", grenzen("prijs", (5000, 7500, 10000, 15000, 20000, 30000, 50000), "€ "), " data-tot")
               + keuze("km", "Kilometers tot", grenzen("km", (50000, 100000, 150000, 200000), na=" km"), " data-tot")
               + keuze("brandstof", "Brandstof", waarden("brandstof")) + keuze("bak", "Schakeling", waarden("bak")))
    autos = "".join(f'''<label class="autorij" data-merk="{a["merk"]}" data-prijs="{a["prijs"]}" data-km="{a["km"]}" data-brandstof="{a["brandstof"]}" data-bak="{a["bak"]}"><input type="radio" name="auto" id="auto-{a["id"]}" value="{a["merk"]} {a["naam"]}" data-label="Interesse in"><img src="img/auto/{a["id"]}.webp" alt="" width="1200" height="900" loading="lazy"><span class="autonaam"><b>{a["merk"]} {a["naam"]}</b>{a["jaar"]}, {getal(a["km"])} km, {a["brandstof"].lower()}, {a["bak"].lower()}</span><span class="autoprijs"><b>€ {getal(a["prijs"])}</b></span></label>''' for a in sorted(TE_KOOP, key=lambda a: a["prijs"]))
    return f'''<div class="autokies" data-autofilter><div class="filters" hidden>{filters}</div><div class="telling"><p role="status" hidden></p><button class="tekst" type="button" data-wis hidden>Wis filters</button></div>
{autos}<button class="tekst meer" type="button" data-meer hidden></button><label class="autorij"><input type="radio" name="auto" value="Weet ik nog niet" data-label="Interesse in" checked><span class="autonaam"><b>Weet ik nog niet</b>Jimi denkt met je mee.</span></label></div>'''


def kentekenveld():
    return """<label for="kenteken">Kenteken</label><span class="plaat groot"><i aria-hidden="true">NL</i><input id="kenteken" name="kenteken" data-kenteken data-rdw data-label="Kenteken" placeholder="AB-123-C" autocomplete="off" autocapitalize="characters" spellcheck="false" maxlength="10" required></span>
<div class="rdw" data-rdw-uit role="status">We zoeken je auto er automatisch bij in het register van de RDW.</div>"""


BEREIK = """<fieldset><legend>Hoe bereiken we je?</legend><div class="velden">
<div><label for="naam">Naam <small>verplicht</small></label><input id="naam" name="naam" autocomplete="name" data-label="Naam" required></div>
<div><label for="tel">Telefoonnummer <small>verplicht</small></label><input id="tel" name="tel" type="tel" autocomplete="tel" data-label="Telefoon" required></div>
<div class="vol"><label for="email">E-mailadres <small>mag leeg</small></label><input id="email" name="email" type="email" autocomplete="email" data-label="E-mail"></div></div></fieldset>"""


# Verborgen veld dat een mens niet ziet. Vult een bot het in, dan gooit de server de aanvraag weg.
HONING = '<input class="honing" name="website" tabindex="-1" autocomplete="off" aria-hidden="true">'


def melding(knop):
    """Onder elk formulier: wat er mist, hoe ver het versturen is, en WhatsApp als het echt niet lukt."""
    return f'''{HONING}<p class="fout" role="alert" hidden></p>{knop}<a class="knop lijn nood" href="{WA}" data-nood target="_blank" rel="noopener" hidden>{icon("whatsapp-logo")}Stuur via WhatsApp</a><p class="klein" data-stand role="status" hidden></p>'''


def ontvangen(titel, tekst):
    """Komt pas in beeld als de server heeft bevestigd dat alles binnen is."""
    return f'''<div class="klaar" data-klaar tabindex="-1" hidden>{icon("check")}<h3>{titel}</h3><p>{tekst}</p><p data-fotomis hidden></p><dl></dl><a class="knop lijn" href="{WA}" target="_blank" rel="noopener">{icon("whatsapp-logo")}App Jimi</a></div>'''


def formulier(soort, opening, velden, knop, noot):
    """Elk formulier: velden invullen en in één keer versturen naar de mail en het dashboard van Jimi."""
    knop = f'''<button class="knop" type="submit">{knop}{icon("arrow-right")}</button>'''
    return f'''<div><form class="aanvraag" data-aanvraag="{opening}" data-soort="{soort}" novalidate>{velden}
{melding(knop)}<p class="klein">{noot}</p></form>{ontvangen("Je aanvraag is binnen", "Jimi neemt binnen 24 uur contact met je op.")}</div>'''


def vragen(lijst):
    return "<div>" + "".join(f"<details><summary>{v}</summary><p>{a}</p></details>" for v, a in lijst) + "</div>"


def vink(*punten):
    return '<ul class="vink">' + "".join(f"<li>{icon('check')}{p}</li>" for p in punten) + "</ul>"


def stappen(lijst):
    return f'<ol class="stappen n{len(lijst)}">' + "".join(f"<li><h3>{t}</h3><p>{p}</p></li>" for t, p in lijst) + "</ol>"


ROUTES = [
    ("inruilen", "Inruilen", "Je wilt meteen een andere auto of bus.",
     [("Wat krijg je", "De waarde gaat direct van je volgende auto af."), ("Hoe snel", "Een voorstel binnen 24 uur."),
      ("Wat kost het", "Niets, de taxatie is gratis."), ("Wat doe jij", "Kenteken en kilometerstand doorgeven. Foto's helpen.")]),
    ("verkopen", "Direct verkopen", "Je wilt er snel en zonder gedoe van af.",
     [("Wat krijg je", "Een bod op basis van de marktwaarde. Betaling direct na overdracht."), ("Hoe snel", "Een bod binnen 24 uur."),
      ("Wat kost het", "Niets. Je beslist zelf of je het bod accepteert."), ("Wat doe jij", "Kenteken en kilometerstand doorgeven. Ook met schade of veel kilometers.")]),
    ("consignatie", "Laten verkopen", "Je wilt er meer uithalen en hebt geen haast.",
     [("Wat krijg je", "Samen bepalen we de vraagprijs. Na verkoop ontvang je het afgesproken bedrag."), ("Hoe snel", "Reactie binnen 24 uur. De verkoop zelf hangt af van de markt."),
      ("Wat kost het", "Niets vooraf. Je betaalt alleen een vergoeding als hij verkocht is."), ("Wat doe jij", "Gewoon blijven rijden. Wij doen foto's, advertenties, bezichtigingen en papieren.")]),
]

STAPPEN = [
    ("Aanmelden en taxeren", "Je geeft je kenteken door. Wij taxeren de auto en bepalen samen een realistische vraagprijs."),
    ("Foto's en advertentie", "Wij fotograferen de auto, schrijven de tekst en plaatsen hem op de grote autoplatformen."),
    ("Wij verkopen", "Bezichtigingen, onderhandelen en administratie nemen wij over. Jij blijft rijden."),
    ("Uitbetaling", "Na verkoop ontvang je het afgesproken bedrag. Wij regelen betaling, kenteken en papieren."),
]


def kiezer():
    tabs = "".join(f'<button type="button" role="tab" id="t-{k}" aria-controls="p-{k}" aria-selected="{"true" if n == 0 else "false"}" tabindex="{0 if n == 0 else -1}"><b>{t}</b><span>{s}</span></button>'
                   for n, (k, t, s, _) in enumerate(ROUTES))
    panelen = "".join(f"""<div role="tabpanel" id="p-{k}" aria-labelledby="t-{k}"{'' if n == 0 else ' hidden'}><dl>{''.join(f'<div><dt>{a}</dt><dd>{b}</dd></div>' for a, b in feiten)}</dl>
{link({'inruilen': 'Vraag een inruilvoorstel aan', 'verkopen': 'Vraag een bod aan', 'consignatie': 'Bekijk hoe consignatie werkt'}[k], 'consignatie.html' if k == 'consignatie' else 'inruilen.html' if k == 'inruilen' else f'taxatie.html?route={k}', 'knop wit')}</div>"""
                      for n, (k, t, _, feiten) in enumerate(ROUTES))
    return f'<div class="kiezer" data-tabs><div class="kies" role="tablist" aria-label="Manieren om je auto te verkopen">{tabs}</div><div class="panelen">{panelen}</div></div>'


FOTOS = f"""<fieldset data-fotos><legend>Foto's van je auto <small>mag leeg</small></legend>
<p>Hoe completer het plaatje, hoe beter Jimi je auto kan inschatten. Denk aan:</p><ul class="fototips">{"".join(f"<li>{icon('check')}{t}</li>" for t in ("Voorkant en achterkant", "Beide zijkanten", "Interieur", "Kilometerstand", "Velgen en banden", "Schade of krassen", "Onderhoudsboekje"))}</ul>
<div class="fotovak">{icon("camera")}<label for="fotos"><b>Kies foto's of sleep ze hierheen</b>Selecteer ze in één keer, tot 30 foto's</label><input id="fotos" type="file" accept="image/jpeg,image/png,image/webp" multiple></div>
<p class="fotostand" role="status"></p><ul class="fotolijst"></ul></fieldset>"""


def aanvraag(route="verkopen"):
    """Eén formulier voor taxatie, inruil en consignatie. Bij inruil kies je meteen de nieuwe auto."""
    if route == "inruilen":
        wens = f'<fieldset><legend>Welke auto wil je ervoor terug?</legend><input type="hidden" value="Inruilen" data-label="Wens">{welke()}</fieldset>'
    else:
        keuzes = "".join(f'<label class="keuze"><input type="radio" name="route" value="{k}" data-label="Wens" data-tekst="{t}"{" checked" if k == route else ""}><span><b>{t}</b>{s}</span></label>' for k, t, s, _ in ROUTES)
        wens = f'<fieldset><legend>Wat wil je ermee?</legend><div class="keuzes">{keuzes}</div></fieldset>'
    velden = f"""<fieldset><legend>Welke auto heb je?</legend>{kentekenveld()}</fieldset>{wens}
<fieldset><legend>Vertel ons iets meer</legend><div class="velden">
<div><label for="km">Kilometerstand</label><input id="km" name="km" inputmode="numeric" data-label="Kilometerstand" placeholder="bijv. 145.000" required></div>
<div><label for="wens">Bedrag in gedachten <small>mag leeg</small></label><input id="wens" name="wens" inputmode="numeric" data-label="In gedachten" placeholder="bijv. 8.500"></div></div></fieldset>
<fieldset><legend>Versnellingsbak</legend>{chips("bak", "Versnellingsbak", ["Handgeschakeld", "Automaat"], eis=True)}</fieldset>
<fieldset><legend>Hoe is de staat?</legend>{chips("conditie", "Staat", ["Netjes", "Gebruikssporen", "Schade of gebrek"], eis=True)}</fieldset>
<fieldset><legend>Onderhoud</legend>{chips("onderhoud", "Onderhoud", ["Volledig met boekjes", "Deels bekend", "Weet ik niet"], eis=True)}
<div class="velden"><div class="vol"><label for="staat">Bijzonderheden <small>mag leeg</small></label><textarea id="staat" name="staat" rows="3" data-label="Bijzonderheden" placeholder="Uitvoering, opties, schade of gebreken"></textarea></div></div></fieldset>{FOTOS}{BEREIK.replace("mag leeg", "hierop krijg je het bod")}"""
    return formulier("inruil" if route == "inruilen" else "auto", "Hoi Jimi, ik wil graag mijn auto aanbieden.", velden, "Verstuur je aanvraag", "Gratis en vrijblijvend. Je krijgt binnen 24 uur antwoord.")


# Letterlijk overgenomen van Google (30-12-2026). Maand in plaats van "3 weken geleden", want dat veroudert.
REVIEWS = [
    ("tonny van santen", "2 reviews", "december 2026", "#ab47bc", "Zeer tevreden over JG Mobility. Vriendelijk, eerlijk en een goede service.een Aanrader Mvg"),
    ("Nathalie Kerdel", "7 reviews · 2 foto's", "oktober 2026", "#33691e", "Fiat 500 cabrio gekocht, prachtige auto goede service."),
    ("Nigel No Name", "Local Guide · 26 reviews", "september 2026", "#5d4037", "Super vriendelijk geholpen met het kopen van mijn Opel Rocks e.<br>Netjes ook een nieuw slot ingezet en naar afspraak voor de deur geleverd.<br>Ik raad dit bedrijf met een jonge ondernemer zeer aan"),
    ("Yoshua Sietaram", "3 reviews", "juni 2026", "#00695c", "Hier mijn eerste auto gekocht, heel fijn en netjes geholpen. Geduldig tot ik de juiste keuze had gemaakt en mij daarbij begeleid. Top ervaring gehad!"),
]
GOOGLE = "https://www.google.com/maps/search/?api=1&amp;query=JG+Mobility+Barendrecht"
G_LOGO = '<svg class="g" viewBox="0 0 48 48" aria-hidden="true"><path fill="#EA4335" d="M24 9.5c3.54 0 6.71 1.22 9.21 3.6l6.85-6.85C35.9 2.38 30.47 0 24 0 14.62 0 6.51 5.38 2.56 13.22l7.98 6.19C12.43 13.72 17.74 9.5 24 9.5z"/><path fill="#4285F4" d="M46.98 24.55c0-1.57-.15-3.09-.38-4.55H24v9.02h12.94c-.58 2.96-2.26 5.48-4.78 7.18l7.73 6c4.51-4.18 7.09-10.36 7.09-17.65z"/><path fill="#FBBC05" d="M10.53 28.59c-.48-1.45-.76-2.99-.76-4.59s.27-3.14.76-4.59l-7.98-6.19C.92 16.46 0 20.12 0 24c0 3.88.92 7.54 2.56 10.78l7.97-6.19z"/><path fill="#34A853" d="M24 48c6.48 0 11.93-2.13 15.89-5.81l-7.73-6c-2.15 1.45-4.92 2.3-8.16 2.3-6.26 0-11.57-4.22-13.47-9.91l-7.98 6.19C6.51 42.62 14.62 48 24 48z"/></svg>'
STERREN = f'<span class="sterren" role="img" aria-label="5 van 5 sterren">{icon("star-fill") * 5}</span>'
REVIEWKAARTEN = '<ul class="greviews" tabindex="0" aria-label="Google-reviews">' + "".join(f'<li><div class="gkop"><i style="background:{kleur}" aria-hidden="true">{naam[0]}</i><p><b>{naam}</b><span>{profiel}</span></p>{G_LOGO}</div><p class="gster">{STERREN}<span>{maand}</span></p><blockquote>{tekst}</blockquote></li>' for naam, profiel, maand, kleur, tekst in REVIEWS) + "</ul>"


def reviewblok(kop="h2", meer=True):
    knop = link("Alle reviews", "reviews.html", "knop lijn") if meer else link("Bekijk op Google", GOOGLE, "knop lijn")
    return f'<section class="wrap blok gblok"><{kop}>Wat klanten zeggen</{kop}><p class="gscore">{G_LOGO}<b>5,0</b>{STERREN}<span>op Google</span></p>{REVIEWKAARTEN}{knop}</section>'


VERKOCHTSTRIP = f'<ul class="strip" data-strip aria-label="Recent verkochte auto\'s">{WEG}</ul>'
BREED = """<div class="breed"><img src="img/breed-17.webp" alt="Donkerblauwe BMW X5, verkocht door JG Mobility" width="1448" height="1086" loading="lazy">
<span class="woord" style="--g:16.3cqw" aria-hidden="true">VERKOCHT</span><img class="los" src="img/breed-17-los.webp" alt="" width="1448" height="1086" loading="lazy"></div>"""
STAPLIJST = stappen(STAPPEN)
BUSSEN = [
    ("Sprinter", "Mercedes-Benz", "Voor installateurs, koeriers en een werkplaats op wielen."),
    ("Master", "Renault", "Voor verhuizers en de bouw. Veel ruimte en een lage laadvloer."),
    ("Crafter", "Volkswagen", "Voor lange dagen op de weg. Rijdt bijna als een personenauto."),
    ("Transit", "Ford", "Voor elk vak een maat, van compacte Custom tot grote bus."),
    ("Vito", "Mercedes-Benz", "Voor monteurs en hoveniers in de stad. Parkeert makkelijk."),
]
BUSRIJEN = "".join(f'<li><a href="{f"bedrijfswagens-{m.lower()}.html" if VOOR_LIVE else f"zoekopdracht.html?model={quote(f'{merk} {m}')}"}"><b>{m}</b><span>{t}</span>{icon("arrow-right")}</a></li>' for m, merk, t in BUSSEN)
BUS = f"""<section class="bus" id="bedrijfsbussen"><div class="navy busduo"><div><h2>Gespecialiseerd in bedrijfswagens</h2><p class="lede">Je bus moet elke dag voor je klaarstaan. Jimi helpt je aan een bedrijfswagen die past bij je werk, je lading en je budget.</p>
<ul class="vink"><li>{icon("check")}Btw meestal terug te vragen bij een btw-bus</li><li>{icon("check")}<a href="leasen.html">Betalen per maand met financial lease</a></li><li>{icon("check")}<a href="inruilen.html">Je oude bus direct inruilen</a></li></ul>
<div class="knoppen">{link("Laat Jimi je bus zoeken", "zoekopdracht.html", "knop wit")}{link("App je wensen", wa("Hoi Jimi, ik zoek een bedrijfswagen. Dit heb ik nodig: "), "knop lijn")}</div></div>
<img src="img/bus.webp" alt="Zwarte Ford Transit Custom in de studio" width="1000" height="850" loading="lazy"></div>
<div class="wrap busonder"><div><h3>Welke bus past bij je werk?</h3><ul class="busrij">{BUSRIJEN}<li><a href="zoekopdracht.html"><b>Iets anders</b><span>Vertel wat erin moet, dan denkt Jimi mee over de maat.</span>{icon("arrow-right")}</a></li></ul></div></div></section>"""

INDEX = f"""<section class="hero"><video autoplay muted loop playsinline preload="none" poster="img/hero.jpg" data-hero aria-hidden="true"></video>
<div class="hero-t wrap"><h1>Auto kopen of verkopen? <span>JG Mobility regelt het.</span></h1><p>Autobedrijf in Barendrecht voor bedrijfswagens en geselecteerde occasions, met één vast aanspreekpunt.</p>{link('Bekijk het aanbod', 'aanbod.html', 'knop wit heroknop')}</div>
<div class="deuren"><div class="deur koop"><h2>Ik zoek een auto</h2><p>Er staan er nu {AANTAL} klaar, en Jimi zoekt graag mee.</p>{link('Bekijk het aanbod', 'aanbod.html')}</div>
<div class="deur verkoop"><h2>Ik wil van mijn auto af</h2>{plaat('k-hero', 'Vul je kenteken in, je hoort binnen 24 uur wat hij waard is.', 'Start taxatie')}<a class="stil" href="consignatie.html">Liever laten verkopen? Zo werkt consignatie</a></div></div></section>
<section class="wrap blok"><h2>Nu te koop</h2><div class="koop2">{KOOP}</div><a class="stil na" href="aanbod.html">Bekijk het hele aanbod</a></section>
{BUS}
<section class="navy blok" id="verkopen"><div class="wrap"><h2>Drie manieren om je auto te verkopen</h2><p class="lede">Kies wat het best bij je past. Twijfel je, dan denkt Jimi mee.</p>{kiezer()}</div></section>
<section class="consig"><div class="wrap kop"><h2>Jij rijdt door. Wij verkopen.</h2><p class="lede">Dat is consignatie: je auto staat te koop, maar gewoon bij jou voor de deur.</p></div>{BREED}
<div class="wrap">{STAPLIJST}{link('Meld je auto aan', 'consignatie.html#aanmelden')}</div></section>
<section class="blok"><div class="wrap"><h2>{TOTAAL} auto's vonden al een nieuwe eigenaar</h2></div>{VERKOCHTSTRIP}<div class="wrap"><a class="stil na" href="verkocht.html">Bekijk wat we verkochten</a></div></section>
{reviewblok()}
<section class="lease" id="leasen"><div class="wrap"><div><h2>Zakelijk rijden met financial lease</h2><p class="lede">De auto staat vanaf dag één op naam van je onderneming. Wij verzorgen de aanvraag bij In Lease Auto's.</p>{link('Bereken je maandbedrag', 'leasen.html')}</div>
<ul class="vink"><li>{icon('check')}Meestal binnen 24 uur uitslag</li><li>{icon('check')}Geen jaarcijfers nodig</li><li>{icon('check')}Geen kilometerbeperking</li><li>{icon('check')}Je wordt eigenaar van de auto</li></ul></div></section>"""

AANBOD = f"""<section class="kopblok wrap"><h1>Occasions en bedrijfswagens in Barendrecht</h1><p class="lede">{AANTAL} auto's te koop. Bekijken en proefrijden gaat op afspraak.</p></section>
<section class="wrap"><div class="koop2">{KOOP_EERST}</div></section>{BUS}
<section class="blok"><div class="wrap"><h2>Al verkocht</h2></div>{VERKOCHTSTRIP}<div class="wrap"><a class="stil na" href="verkocht.html">Bekijk wat we verkochten</a></div></section>"""

VRAGEN = [
    ("Mag ik in mijn auto blijven rijden?", "Ja. Je auto blijft bij jou tot hij verkocht is."),
    ("Wat kost het?", "Vooraf niets: geen instapkosten en geen advertentiekosten. Onze vergoeding betaal je alleen als de auto verkocht is. De hoogte bespreken we vooraf."),
    ("Hoe lang duurt het?", "Dat hangt af van het merk, de vraagprijs en de markt. Wat je auto nu doet, bespreken we bij de taxatie."),
    ("Nemen jullie elke auto aan?", "We beoordelen elke aanmelding en laten binnen 24 uur weten of je auto in ons aanbod past. Zo niet, dan kun je nog steeds een direct bod vragen."),
]
CONSIG = f"""<section class="consig eerst"><div class="wrap kop"><h1>Je auto in consignatie verkopen</h1><p class="lede">Jij rijdt door, wij verkopen. Bij consignatie verkopen wij je auto terwijl jij er gewoon in blijft rijden. Je betaalt pas als hij verkocht is.</p>{link('Meld je auto aan', '#aanmelden')}</div>{BREED}<div class="wrap"><h2>Zo gaat het</h2>{STAPLIJST}</div></section>
<section class="navy blok"><div class="wrap"><h2>Consignatie of een direct bod?</h2><div class="tegen"><table><thead><tr><td></td><th scope="col">Consignatie</th><th scope="col">Direct bod</th></tr></thead><tbody>
<tr><th scope="row">Past bij je als</th><td>je er meer uit wilt halen</td><td>je er snel van af wilt</td></tr><tr><th scope="row">Prijs</th><td>samen bepaald</td><td>bod op marktwaarde</td></tr>
<tr><th scope="row">Je geld</th><td>na verkoop</td><td>direct na overdracht</td></tr><tr><th scope="row">Je auto</th><td>blijft bij jou tot verkoop</td><td>draag je over bij verkoop</td></tr><tr><th scope="row">Kosten</th><td>vergoeding na verkoop</td><td>geen</td></tr></tbody></table></div>
<a class="stil" href="taxatie.html?route=verkopen">Toch liever een direct bod? Naar de taxatie</a></div></section>
<section class="wrap tweeluik" id="aanmelden"><div><h2>Meld je auto aan</h2><p class="lede">Vul je kenteken in, dan staat je auto er meteen bij. Binnen 24 uur hoor je of hij in ons aanbod past.</p></div>{aanvraag('consignatie')}</section>
<section class="blok"><div class="wrap"><h2>Deze verkochten we eerder</h2></div>{VERKOCHTSTRIP}</section>
<section class="wrap blok vragen"><h2>Wat mensen vooraf vragen</h2>{vragen(VRAGEN)}</section>"""

TAXVRAGEN = [
    ("Waarom is het bod lager dan de prijzen die ik online zie?", "Online zie je vraagprijzen van auto's die al verkoopklaar zijn. Wij maken de auto nog in orde en nemen de verkoop, de btw en het risico over. Wil je er meer uithalen en heb je geen haast, dan past consignatie beter."),
    ("Is het bod definitief?", "Het bod is vrijblijvend. Het wordt definitief nadat we de auto hebben gezien. Klopt alles met wat je hebt doorgegeven, dan weet je dus vooraf al waar je aan toe bent."),
    ("Kan ik mijn auto verkopen zonder APK?", "Ja, dat kan. Geef het erbij aan, want een keuring en eventuele reparaties tellen mee in het bod."),
    ("Kopen jullie ook auto's met schade?", "Ja, je kunt elke auto aanbieden. Beschrijf de schade en stuur foto's mee, dan is het bod nauwkeuriger. Bij schade kijkt Jimi er eerst zelf naar."),
    ("Kan ik ook een bestelbus verkopen?", "Ja. Bedrijfswagens zijn onze specialiteit. Geef door of het een btw-bus of een marge-bus is, want dat maakt uit voor de prijs."),
    ("Wanneer krijg ik mijn geld?", "Direct na de overdracht van de auto."),
]
STEDEN = [("rotterdam", "Rotterdam"), ("ridderkerk", "Ridderkerk"), ("dordrecht", "Dordrecht"), ("spijkenisse", "Spijkenisse"), ("capelle-aan-den-ijssel", "Capelle aan den IJssel"), ("zwijndrecht", "Zwijndrecht"), ("hendrik-ido-ambacht", "Hendrik-Ido-Ambacht")]
OMGEVING = ", ".join(f'<a href="auto-inkoop-{s}.html">{n}</a>' if VOOR_LIVE else n for s, n in STEDEN)
PRIJSUITLEG = f"""<section class="lease"><div class="wrap enkel"><h2>Zo bepalen we wat je auto waard is</h2><dl class="uitleg">
<div><dt>Wat er nu te koop staat</dt><dd>We vergelijken je auto met auto's van hetzelfde model die op dit moment worden aangeboden.</dd></div><div><dt>Kilometers en leeftijd</dt><dd>De tellerstand en de datum van eerste toelating wegen zwaar mee. De gegevens halen we uit het register van de RDW.</dd></div>
<div><dt>Staat en onderhoud</dt><dd>Een compleet onderhoudsboekje helpt. Schade, versleten banden en een APK die bijna afloopt gaan van het bod af.</dd></div><div><dt>Uitvoering</dt><dd>Een automaat, trekhaak of luxere uitvoering kan verschil maken. Vermeld het dus bij je aanvraag.</dd></div></dl></div></section>
<section class="wrap blok"><h2>Van aanvraag tot vrijwaring</h2>{stappen([("Geef je auto door", "Kenteken, kilometerstand en staat. Met foto's wordt het bod nauwkeuriger."), ("Je krijgt een bod", "Binnen 24 uur, per mail of telefoon. Je beslist zelf of je het aanneemt."), ("We bekijken de auto", "Op afspraak in Barendrecht, of in de buurt bij jou thuis."), ("Papieren en betaling", "Je krijgt een vrijwaringsbewijs. Daarmee bewijs je dat de auto niet meer op jouw naam staat.")])}</section>
<section class="wrap blok lees"><h2>Wat neem je mee als je je auto verkoopt?</h2><ul><li>De kentekencard en de complete tenaamstellingscode, of het papieren kentekenbewijs.</li><li>Een geldig identiteitsbewijs.</li><li>Alle sleutels, ook de reservesleutel.</li><li>Het onderhoudsboekje en facturen, als je die hebt.</li></ul><p>Ben je de code of de kentekencard kwijt? Vraag eerst een nieuwe aan bij de <a href="https://www.rdw.nl/kopen-of-verkopen/een-voertuig-verkopen" target="_blank" rel="noopener">RDW</a>.</p>
<h2>Je auto verkopen in de regio</h2><p>Naast Barendrecht kopen we auto's uit de hele omgeving, zoals {OMGEVING}.</p></section>
<section class="wrap blok vragen"><h2>Vragen over je auto verkopen</h2>{vragen(TAXVRAGEN)}</section>"""
TAXATIE = f"""<section class="wrap tweeluik kopblok"><div class="plak"><h1>Je auto verkopen in Barendrecht</h1><p class="lede">Benieuwd wat je auto waard is? Geef je kenteken, kilometerstand en de staat door, dan krijg je binnen 24 uur een inkoopbod.</p>
<ul class="vink"><li>{icon('check')}Gratis en vrijblijvend</li><li>{icon('check')}Alle merken en modellen</li><li>{icon('check')}Ook met schade of veel kilometers</li><li>{icon('check')}Betaling direct na overdracht</li></ul></div>{aanvraag()}</section>
<section class="navy blok"><div class="wrap"><h2>Nog niet zeker wat je wilt?</h2><p class="lede">Zet de drie manieren naast elkaar.</p>{kiezer()}</div></section>
{PRIJSUITLEG}"""

OVER = f"""<section class="wrap jimi kopblok"><img src="img/jimi-bmw.webp" alt="Jimi Gaillard naast een zwarte BMW" width="1044" height="1160"><div><h1>Van liefhebber tot liefhebber</h1>
<p>Zolang ik me kan herinneren, draait bij mij alles om auto's. Als kind stond ik al met mijn neus tegen het raam van showrooms gedrukt. Als tiener ging elke verdiende euro in een potje voor mijn eerste eigen wagen.</p>
<p>Ik leerde het vak bij verschillende dealers en ontdekte waar mijn hart ligt: mensen eerlijk vooruithelpen. Daarom doe ik het nu anders. Vanuit Barendrecht help ik je bij de aankoop of verkoop van je auto, met alle tijd en aandacht voor jou.</p><p><b>Jimi Gaillard</b>, oprichter en eigenaar</p></div></section>
{reviewblok()}"""

INRUILEN = f"""<section class="wrap tweeluik kopblok"><div class="plak"><h1>Auto inruilen in Barendrecht</h1><p class="lede">De waarde van je huidige auto of bus gaat direct van de volgende af. Je hoort binnen 24 uur een voorstel.</p>
{vink('Gratis en vrijblijvend', 'Alle merken en modellen', 'Ook met schade of veel kilometers', 'Papieren en kenteken geregeld')}</div>{aanvraag('inruilen')}</section>
<section class="navy blok"><div class="wrap"><h2>Zo gaat inruilen</h2>{stappen([("Je geeft je auto door", "Kenteken en kilometerstand zijn genoeg. Foto's helpen om de waarde goed in te schatten."), ("Jij krijgt een voorstel", "Jimi bekijkt je auto zelf en laat binnen 24 uur weten wat hij waard is."), ("Je rijdt weg in je volgende", "Akkoord? Dan verrekenen we het bedrag en regelen wij de papieren.")])}</div></section>
<section class="wrap blok"><h2>Waar je op kunt inruilen</h2><div class="koop2">{KOOP}</div></section>"""

CALC = "https://calculator.inleaseautos.nl/?dealer_id=13504&amp;ref=" + quote(LIVE + "/financial-lease", safe="")
LEASEN = f"""<section class="wrap kopblok leasekop"><div><h1>Financial lease voor je auto of bus</h1><p class="lede">Je betaalt in termijnen en de auto staat vanaf dag één op naam van je onderneming. Met de calculator reken je meteen je maandbedrag uit.</p></div>
{vink('Meestal binnen 24 uur uitslag', 'Geen jaarcijfers nodig', 'Geen kilometerbeperking', 'Je wordt eigenaar van de auto')}
<div class="calcvak">{extern("Leasecalculator", CALC, "Leasecalculator van In Lease Auto's", "De calculator is van onze leasepartner In Lease Auto's. Die kan cookies plaatsen.", "Toon de calculator", "calc")}<p class="klein">Berekening van onze leasepartner In Lease Auto's. Aan de uitkomst kun je geen rechten ontlenen.</p></div></section>
<section class="lease"><div class="wrap enkel"><h2>Wat financial lease is</h2><p class="lede">Een financiering, geen huur. Onderhoud, verzekering en wegenbelasting regel je zelf, dus je kiest ook zelf je garage.</p>
<dl class="uitleg"><div><dt>Op naam van je bedrijf</dt><dd>De auto staat op je balans. Na de laatste termijn is hij helemaal van jou.</dd></div><div><dt>Btw terugvragen</dt><dd>Bij een btw-auto kun je de btw verrekenen en financier je het bedrag exclusief btw. Bij een marge-auto kan dat niet.</dd></div>
<div><dt>Looptijd</dt><dd>Gebruikelijk is 12 tot 72 maanden. Wat voor jou kan, hangt af van de auto en je aanvraag.</dd></div><div><dt>Aanbetaling en slottermijn</dt><dd>Daarmee bepaal je zelf je maandbedrag. De slottermijn betaal je aan het eind in één keer.</dd></div></dl></div></section>
<section class="wrap blok"><h2>Van aanvraag tot sleutel</h2>{stappen([("Kies en reken", "Zoek een auto uit en vraag via de calculator een offerte aan. Of bespreek het eerst met Jimi."), ("Wij dienen de aanvraag in", "Dat loopt via In Lease Auto's. Meestal weet je binnen 24 uur waar je aan toe bent."), ("Rijden", "Na het tekenen regelen wij de aflevering en het kenteken.")])}{link('Bespreek het met Jimi', 'contact.html?soort=leasen#afspraak')}</section>"""

ZOEK = f"""<section class="wrap tweeluik kopblok"><div class="plak"><h1>Laat Jimi zoeken</h1><p class="lede">Staat jouw auto of bus er niet bij? Geef je wensen door, dan kijkt Jimi mee in zijn netwerk.</p>
{vink("Bedrijfswagens en personenauto's", 'Je hebt direct contact met Jimi', 'Inruil van je huidige auto is mogelijk')}</div>
{formulier("zoekopdracht", "Hoi Jimi, ik zoek een auto. Kun je met me meezoeken?", f"""<fieldset><legend>Wat zoek je?</legend>{chips("type", "Soort", ["Bedrijfswagen", "Personenauto"], "Bedrijfswagen")}<div class="velden"><div class="vol"><label for="model">Merk en model</label><input id="model" name="model" data-label="Zoekt" placeholder="bijv. Mercedes Sprinter" required></div>
<div><label for="budget">Budget <small>mag leeg</small></label><input id="budget" name="budget" inputmode="numeric" data-label="Budget" placeholder="bijv. 15.000"></div><div><label for="maxkm">Maximale kilometerstand <small>mag leeg</small></label><input id="maxkm" name="maxkm" inputmode="numeric" data-label="Maximaal km" placeholder="bijv. 150.000"></div></div></fieldset>
<fieldset><legend>Brandstof</legend>{chips("brandstof", "Brandstof", ["Maakt niet uit", "Benzine", "Diesel", "Hybride", "Elektrisch"], "Maakt niet uit")}</fieldset>
<fieldset><legend>Nog iets belangrijks?</legend><label for="extra">Extra wensen <small>mag leeg</small></label><textarea id="extra" name="extra" rows="3" data-label="Extra wensen" placeholder="Trekhaak, automaat, laadruimte"></textarea></fieldset>{BEREIK}""", "Verstuur je zoekopdracht", "Je krijgt binnen 24 uur antwoord.")}</section>"""

VERKOCHTP = f"""<section class="kopblok wrap"><h1>Verkocht</h1><p class="lede">{TOTAAL} auto's vonden via Jimi al een nieuwe eigenaar. Dit is een greep daaruit.</p></section>
<section class="wrap"><ul class="raster">{WEG}</ul></section>
<section class="navy blok naar-voet"><div class="wrap inruil"><div><h2>Staat die van jou hier straks ook?</h2><p class="lede">Verkoop hem direct of laat hem verkopen terwijl je doorrijdt.</p></div>{plaat('k-verkocht', 'Vul je kenteken in, je hoort binnen 24 uur wat hij waard is.', 'Start taxatie')}</div></section>"""

REVIEWP = reviewblok("h1", False)

FAQ = [
    ("Je auto verkopen", [
        ("Hoe bepalen jullie wat mijn auto waard is?", "We kijken naar de actuele marktwaarde, de staat, het onderhoud, de kilometerstand en bijzonderheden. De taxatie is gratis en vrijblijvend."),
        ("Welke auto's kopen jullie?", "In principe alle merken. De nadruk ligt op goed onderhouden personenauto's en bestelbussen, maar twijfel je, vraag het gewoon."),
        ("Kan ik mijn auto ook direct verkopen?", "Ja. Je krijgt binnen 24 uur een bod op basis van de marktwaarde. Ga je akkoord, dan betalen we direct na de overdracht."),
        ("Komen jullie ook naar mij toe?", "Ja, voor een taxatie rijden we graag naar je toe, bijvoorbeeld in Rotterdam, Ridderkerk, Dordrecht, Spijkenisse of Capelle aan den IJssel."),
    ]),
    ("Consignatie", [("Wat is consignatie?", "Wij verkopen je auto in jouw opdracht. Jij blijft erin rijden tot hij verkocht is. Foto's, advertenties, bezichtigingen, onderhandelen en papieren doen wij.")] + VRAGEN),
    ("Kopen en leasen", [
        ("Krijg ik een nieuwe APK bij mijn auto?", "Ja, als de APK bij verkoop is verlopen. Loopt hij nog, dan neem je de resterende looptijd over. Bij elke auto staat tot wanneer de APK geldig is."),
        ("Kan ik mijn huidige auto inruilen?", "Ja, dat kan met een auto en met een bus. De waarde gaat direct van je volgende auto af."),
        ("Kan ik zakelijk leasen?", "Ja, via financial lease. Wij verzorgen de aanvraag bij In Lease Auto's. Op de pagina Leasen reken je zelf je maandbedrag uit."),
        ("Kan ik als particulier financieren?", "We werken samen met financieringspartners. Bespreek met Jimi wat er in jouw situatie kan."),
    ]),
    ("Langskomen", [
        ("Waar zitten jullie?", "Arnhemseweg 10a, 2994 LA Barendrecht. Op de contactpagina staat de kaart met een routeknop."),
        ("Wanneer kan ik terecht?", "Een bezoek gaat op afspraak, van maandag tot en met zaterdag. De laatste afspraak is om 20:00. Telefonisch en via WhatsApp zijn we elke dag bereikbaar van 09:00 tot 21:00."),
        ("Hoe snel krijg ik antwoord?", "Binnen 24 uur. Bellen of appen gaat het snelst."),
    ]),
]
FAQP = f"""<section class="kopblok wrap"><h1>Veelgestelde vragen</h1><p class="lede">Staat jouw vraag er niet bij? <a href="contact.html#vraag">Stel hem aan Jimi</a>.</p></section>
<div class="wrap faq">{''.join(f'<section class="vragen"><h2>{t}</h2>{vragen(l)}</section>' for t, l in FAQ)}</div>"""

def lees(titel, inhoud):
    return f'<article class="wrap kopblok lees"><h1>{titel}</h1><p>Laatst bijgewerkt: 30 december 2026</p>{inhoud}</article>'


MAIL = '<a href="mailto:info@jgmobility.nl">info@jgmobility.nl</a>'
INSTEL = '<button class="knop" type="button" data-open="cookiekeuze">Cookie-instellingen</button>'
PRIVACY = lees("Privacyverklaring", f"""<h2>Wie is verantwoordelijk?</h2><p>JG Mobility, Arnhemseweg 10a, 2994 LA Barendrecht. KvK 42042275. Vragen over je gegevens stel je via {MAIL} of <a href="{TEL}">{TEL_TXT}</a>.</p>
<h2>Welke gegevens krijgen we?</h2><p>Alleen wat je zelf geeft. Verstuur je een formulier, dan komen je antwoorden en foto's binnen in onze mail en in ons eigen klantsysteem.</p>
<ul><li>Bij een afspraak: je naam, telefoonnummer, eventueel je e-mailadres, gekozen dag en tijd, en om welke auto het gaat.</li><li>Bij een taxatie, inruil of consignatie: je naam, telefoonnummer, eventueel je e-mailadres, kenteken, kilometerstand, wat je over de auto vertelt en de foto's die je meestuurt.</li><li>Bij een zoekopdracht of vraag: je naam, telefoonnummer, eventueel je e-mailadres en je wensen of vraag.</li></ul>
<p>We gebruiken dit om je te antwoorden, de afspraak te plannen of een voorstel te doen. Een inkoopbod kan automatisch zijn berekend. Het is vrijblijvend, en je kunt altijd vragen of Jimi er zelf naar kijkt.</p>
<h2>Welke andere partijen zijn betrokken?</h2><ul><li>RDW: vul je een kenteken in, dan vraagt je browser de openbare voertuiggegevens op bij de RDW.</li><li>Vercel, Neon en Resend: zij verzorgen voor ons de opslag van aanvragen en foto's, de database en het versturen van e-mail.</li><li>Anthropic: bij een taxatie beoordeelt hun AI de foto's en wat je over de auto vertelt. Je naam, telefoonnummer en e-mailadres sturen we niet mee.</li>{'<li>Google Analytics: alleen als je toestemming geeft voor statistieken. Vercel telt bezoeken zonder cookies.</li>' if VOOR_LIVE else ''}<li>WhatsApp: app je ons, dan gelden ook de voorwaarden van WhatsApp.</li><li>Google Maps en In Lease Auto's: alleen als je hun kaart of calculator laat laden. Zij ontvangen dan je IP-adres en browsergegevens, en wat je zelf in de calculator invult.</li></ul>
<p>We verkopen je gegevens niet en gebruiken ze niet voor advertenties. Hoe het met cookies zit, lees je op de pagina <a href="cookies.html">Cookies</a>.</p>
<h2>Hoe lang bewaren we gegevens?</h2><ul><li>Vragen en berichten: tot ze zijn afgehandeld, en daarna maximaal twee jaar.</li><li>Taxaties, inruil en consignatie: zolang het loopt, en daarna maximaal twee jaar.</li><li>Gegevens bij een koop of verkoop: zeven jaar, omdat de Belastingdienst dat voorschrijft.</li></ul>
<h2>Jouw rechten</h2><p>Je mag je gegevens inzien, laten verbeteren, laten verwijderen of overdragen. Ook kun je de verwerking laten beperken of er bezwaar tegen maken. Mail daarvoor naar {MAIL}. We reageren binnen een maand.</p>
<p>Kom je er met ons niet uit, dan kun je een klacht indienen bij de <a href="https://www.autoriteitpersoonsgegevens.nl/" target="_blank" rel="noopener">Autoriteit Persoonsgegevens</a>.</p>""")

METEN = "<h2>Statistieken</h2><p>Geef je toestemming, dan meten we met Google Analytics hoe de site wordt gebruikt. Google plaatst daarvoor cookies die beginnen met _ga. Zonder toestemming laadt Google Analytics niet. Daarnaast telt onze hostingpartij Vercel bezoeken zonder cookies.</p>" if VOOR_LIVE else ""
COOKIES = lees("Cookies", f"""<p>{"We volgen je niet voor advertenties. Statistieken van Google en inhoud" if VOOR_LIVE else "Deze site houdt geen bezoekersstatistieken bij en volgt je niet voor advertenties. Inhoud"} van andere bedrijven {"laden" if VOOR_LIVE else "laadt"} pas als jij dat goedvindt.</p>
<h2>Noodzakelijk</h2><p>We bewaren je cookiekeuze in je eigen browser, onder de naam jg-cookies. Dat is nodig om je keuze te onthouden. Na 12 maanden vragen we het opnieuw.</p>
{METEN}<h2>Externe inhoud</h2><ul><li>Google Maps: de kaart op de contactpagina. Google kan je IP-adres ontvangen en eigen cookies plaatsen.</li><li>In Lease Auto's: de calculator op de leasepagina. Zij kunnen je IP-adres ontvangen en eigen cookies plaatsen.</li></ul>
<p>Zeg je nee, dan werkt de rest van de site gewoon. Het adres en de routeknoppen blijven altijd zichtbaar.</p>
<h2>Je keuze aanpassen</h2><p>Dat kan altijd, hier of onderaan elke pagina. Cookies die Google Maps of In Lease Auto's al heeft geplaatst, verwijder je via de instellingen van je browser.</p>{INSTEL}""")

DISCLAIMER = lees("Disclaimer", f"""<p>JG Mobility stelt deze site met zorg samen. Toch kan er iets niet kloppen of verouderd zijn. Zie je een fout, laat het weten via {MAIL}.</p>
<h2>Auto's en prijzen</h2><p>Een auto kan net verkocht of gereserveerd zijn. Foto's, uitvoering en opties zijn een zo goed mogelijke weergave. Controleer wat voor jou belangrijk is bij de bezichtiging. Wat we samen in de koopovereenkomst vastleggen, geldt.</p>
<h2>Technische gegevens</h2><p>Gegevens zoals gewicht, vermogen en APK komen uit het register van de RDW. De topsnelheid en de sprint van 0 naar 100 zijn opgaven van de fabrikant voor een nieuwe auto.</p>
<h2>Leasebedragen en taxaties</h2><p>Een maandbedrag op deze site is een indicatie en geen aanbod. De leasemaatschappij beoordeelt elke aanvraag. Een taxatie is een inschatting op basis van wat jij doorgeeft, tot we de auto hebben gezien.</p>
<h2>Links naar andere sites</h2><p>We verwijzen soms naar andere bedrijven. Voor wat er op hun site staat, zijn zij zelf verantwoordelijk.</p>
<h2>Teksten en beeld</h2><p>Gebruik onze teksten, foto's en logo's niet zonder toestemming.</p>""")

VOORWAARDEN = lees("Algemene voorwaarden", f"""<h2>1. Wie we zijn</h2><p>JG Mobility, Arnhemseweg 10a, 2994 LA Barendrecht. KvK 42042275, btw NL005450398B70. Bereikbaar via {MAIL} en <a href="{TEL}">{TEL_TXT}</a>.</p>
<h2>2. Wanneer deze voorwaarden gelden</h2><p>Ze gelden voor elke aankoop, verkoop, inruil, taxatie en bemiddeling via JG Mobility. Spreken we schriftelijk iets anders af, dan gaat die afspraak voor. Ben je consument, dan houd je altijd de rechten die de wet je geeft.</p>
<h2>3. Aanbod en prijs</h2><p>Een aanbieding geldt zolang de auto beschikbaar is. Bij elke auto staat of het een btw-auto of een marge-auto is. Bij een marge-auto kun je geen btw terugvragen. Een duidelijke vergissing in een prijs of omschrijving bindt ons niet.</p>
<h2>4. Bezichtiging en proefrit</h2><p>Een proefrit kan op afspraak en met een geldig rijbewijs. Verkeersboetes tijdens de proefrit zijn voor de bestuurder.</p>
<h2>5. Koop, betaling en levering</h2><p>De koop is rond als we allebei de koopovereenkomst hebben bevestigd. Daarin staan de auto, de prijs en de leverafspraak. Je krijgt de auto mee zodra het hele bedrag is betaald. Tot dat moment blijft de auto van JG Mobility.</p>
<h2>6. Inruil</h2><p>Ons inruilvoorstel gaat uit van de staat en gegevens die jij doorgeeft. Blijkt de auto bij inlevering anders, dan passen we het voorstel in overleg aan. Meld schade, een lening op de auto en andere bijzonderheden vooraf. Tot de overdracht blijft de auto voor jouw risico.</p>
<h2>7. Taxatie en inkoop</h2><p>Een taxatie is gratis en vrijblijvend. Een bod wordt definitief nadat we de auto hebben gezien.</p>
<h2>8. Consignatie</h2><p>Bij consignatie sluiten we een aparte overeenkomst. Daarin staan de vraagprijs, de vergoeding, de looptijd en de uitbetaling. Zegt die overeenkomst iets anders dan deze voorwaarden, dan geldt de overeenkomst.</p>
<h2>9. Leasen en financieren</h2><p>Wij helpen bij de aanvraag. Het contract sluit je met de leasemaatschappij of geldverstrekker. Die beslist over de aanvraag en bepaalt de voorwaarden.</p>
<h2>10. Als er iets mis is</h2><p>Een auto moet zijn wat je ervan mag verwachten, gelet op de leeftijd, kilometerstand, prijs en wat we hebben verteld. Klopt er iets niet, meld het dan zo snel mogelijk en geef ons de kans om het op te lossen. Je wettelijke rechten blijven gelden.</p>
<h2>11. Kopen op afstand</h2><p>Koop je als consument volledig op afstand, bijvoorbeeld via internet of telefoon, dan heb je 14 dagen bedenktijd na ontvangst van de auto. Gebruik hem in die tijd alleen om hem te beoordelen. Waardevermindering door verder gebruik mogen we verrekenen.</p>
<h2>12. Aansprakelijkheid</h2><p>We zijn aansprakelijk voor directe schade die door onze fout ontstaat. Tegenover zakelijke klanten zijn we niet aansprakelijk voor gevolgschade, zoals gemiste omzet. Deze beperking geldt niet bij opzet of bewuste roekeloosheid.</p>
<h2>13. Klachten en recht</h2><p>Heb je een klacht, bel of mail Jimi. Je krijgt binnen 14 dagen een inhoudelijke reactie. Nederlands recht is van toepassing. Komen we er samen niet uit, dan beslist de bevoegde rechter.</p>""")

SOCIAAL = f"""<p class="soc"><a href="https://www.instagram.com/jgmobility/" aria-label="Instagram">{icon('instagram-logo')}</a><a href="https://www.facebook.com/profile.php?id=61588831825340" aria-label="Facebook">{icon('facebook-logo')}</a><a href="https://www.tiktok.com/@jg.mobility" aria-label="TikTok">{icon('tiktok-logo')}</a></p>"""

SOORT = [("bekijken", "Auto bekijken", "Met tijd voor een proefrit."), ("taxatie", "Auto laten taxeren", "Voor verkoop, inruil of consignatie."), ("leasen", "Zakelijk leasen", "Bespreek wat er kan."), ("kennismaken", "Iets anders", "Even kennismaken of overleggen.")]
def stap(n, titel, inhoud, knoppen):
    return f'<div class="stap" data-stap-blok="{titel}" role="group" aria-label="Stap {n} van 3: {titel}" tabindex="-1">{inhoud}<div class="knoppen">{knoppen}</div></div>'


VERDER = f'<button class="knop" type="button" data-verder>Verder{icon("arrow-right")}</button>'
TERUG = '<button class="tekst" type="button" data-terug>Terug</button>'
PLANNER = f"""<form class="aanvraag stapsgewijs" data-aanvraag="Hoi Jimi, ik wil graag een afspraak maken." data-soort="afspraak" novalidate><ol class="voortgang" data-voortgang></ol><div class="bon" data-bon hidden><dl></dl></div>
{stap(1, "Waarvoor", f'''<fieldset><legend>Waarvoor kom je?</legend><div class="keuzes twee">{"".join(f'<label class="keuze"><input type="radio" name="soort" value="{k}" data-label="Waarvoor" data-tekst="{t}"{" checked" if k == "bekijken" else ""}><span><b>{t}</b>{o}</span></label>' for k, t, o in SOORT)}</div></fieldset>
<fieldset data-bij="bekijken leasen"><legend>Om welke auto gaat het?</legend>{welke()}</fieldset>
<fieldset data-bij="taxatie" hidden disabled><legend>Welke auto heb je?</legend>{kentekenveld()}</fieldset>''', VERDER)}
{stap(2, "Wanneer", f'''<div class="dagtijd"><fieldset><legend>Welke dag?</legend><div class="kalender" data-kalender><p>De agenda werkt met JavaScript. Bel of app Jimi om een dag af te spreken.</p></div></fieldset>
<fieldset class="tijden"><legend>Hoe laat?</legend>{chips("tijd", "Tijd", [f"{u:02}:00" for u in range(9, 21)], eis=True)}</fieldset></div>''', VERDER + TERUG)}
{stap(3, "Gegevens", BEREIK, f'<button class="knop" type="submit">Vraag afspraak aan{icon("arrow-right")}</button>' + TERUG)}
{melding("")}<p class="klein">Je afspraak staat vast zodra Jimi hem heeft bevestigd.</p></form>{ontvangen("Je afspraak is aangevraagd", "Hij staat vast zodra Jimi hem bevestigt. Dat doet hij binnen 24 uur.")}"""
VOLG = f"""<aside class="vakjes"><section><h2>JG Mobility</h2><p>KvK: 42042275<br>Btw: NL005450398B70</p></section>
<section class="volg"><h2>Volg ons</h2>{SOCIAAL}<div class="reel" data-reel><video src="video/g63.mp4" poster="img/g63.webp" width="720" height="1280" preload="none" playsinline controls aria-label="Video: de Mercedes-AMG G63 bij JG Mobility"></video><button type="button" aria-label="Speel de video over de AMG G63 af" hidden>{icon("play-fill")}</button></div>
<a class="knop wit" href="https://www.instagram.com/jgmobility/" target="_blank" rel="noopener">{icon("instagram-logo")}Volg @jgmobility</a></section></aside>"""
CONTACT = f"""<section class="kaartkop"><div><h1>Kom langs in Barendrecht</h1><p class="lede">Bekijken, proefrijden en taxeren gaat op afspraak. Dan staat alles klaar en heeft Jimi de tijd voor je.</p>
<address>Arnhemseweg 10a<br>2994 LA Barendrecht</address><p class="klein">Vlak bij knooppunt Vaanplein, waar de A15 en de A29 samenkomen.</p>
<div class="knoppen"><a class="knop" href="#afspraak">{icon('calendar-check')}Plan je afspraak</a><a class="knop lijn" href="https://www.google.com/maps/dir/?api=1&amp;destination={ADRES}" target="_blank" rel="noopener">{icon('navigation-arrow')}Start route</a></div>
<p class="routes"><a href="https://waze.com/ul?q={ADRES}&amp;navigate=yes" target="_blank" rel="noopener">Waze</a><a href="https://maps.apple.com/?daddr={ADRES}" target="_blank" rel="noopener">Apple Kaarten</a><button type="button" data-kopieer="Arnhemseweg 10a, 2994 LA Barendrecht">Kopieer adres</button></p></div>
{extern("Arnhemseweg 10a, Barendrecht", f"https://www.google.com/maps?q={ADRES}&amp;z=15&amp;hl=nl&amp;output=embed", "Google Maps: JG Mobility, Arnhemseweg 10a in Barendrecht", "De kaart komt van Google. Google kan daarbij cookies plaatsen.", "Toon de kaart")}</section>
<section class="direct" aria-label="Direct contact"><a href="{TEL}">{icon('phone')}<b>{TEL_TXT}</b><span data-status>Elke dag van 09:00 tot 21:00</span></a><a href="{WA}" target="_blank" rel="noopener">{icon('whatsapp-logo')}<b>WhatsApp</b><span>Stuur gerust foto's mee</span></a><a href="mailto:info@jgmobility.nl">{icon('envelope-simple')}<b>info@jgmobility.nl</b><span>Antwoord binnen 24 uur</span></a></section>
<section class="wrap planner blok" id="afspraak"><h2>Plan je afspraak</h2>{PLANNER}
{VOLG}</section>
<section class="lease"><div class="wrap enkel"><h2>Handig om mee te nemen</h2><dl class="uitleg"><div><dt>Voor een proefrit</dt><dd>Je geldige rijbewijs.</dd></div><div><dt>Voor een taxatie of inruil</dt><dd>De auto zelf, het kentekenbewijs, de onderhoudsboekjes en alle sleutels.</dd></div></dl></div></section>
<section class="wrap tweeluik" id="vraag"><div><h2>Alleen een vraag?</h2><p class="lede">Je krijgt binnen 24 uur antwoord. Misschien staat het al bij de <a href="veelgestelde-vragen.html">veelgestelde vragen</a>.</p></div>
{formulier("vraag", "Hoi Jimi, ik heb een vraag.", """<fieldset><legend>Wat wil je weten?</legend><label for="v-vraag">Je vraag</label><textarea id="v-vraag" name="vraag" rows="5" data-label="Vraag" required></textarea><div class="velden"><div><label for="v-naam">Naam <small>verplicht</small></label><input id="v-naam" name="naam" autocomplete="name" data-label="Naam" required></div><div><label for="v-tel">Telefoonnummer <small>verplicht</small></label><input id="v-tel" name="tel" type="tel" autocomplete="tel" data-label="Telefoon" required></div><div class="vol"><label for="v-email">E-mailadres <small>mag leeg</small></label><input id="v-email" name="email" type="email" autocomplete="email" data-label="E-mail"></div></div></fieldset>""", "Verstuur je vraag", "Je krijgt binnen 24 uur antwoord.")}</section>"""

# Gegevens per auto: RDW-register (december 2026). Sprint en topsnelheid: fabrieksopgave via AutoWeek (Fiat) en Autowereld (Seat).
# De omschrijving van de Fiat op de live site hoort bij een andere (elektrische) uitvoering en is hier niet gebruikt.
DETAIL = {
    24: dict(bij="Deze 2022 Fiat 500e Icon", fotos=17, kenteken="Z-624-HP", pk=70, sprint=13.8, top=167,
             tekst=["Klein genoeg voor elke parkeerplek, met een stoffen dak dat open kan zodra de zon schijnt.", "Deze 500C is de Dolcevita-uitvoering met CarPlay, navigatie en airco. De benzinemotor krijgt hulp van een kleine elektromotor. Die laadt zichzelf op, dus je hebt geen stekker nodig.", "De boekjes en 2 sleutels zijn aanwezig."],
             specs=[[("Carrosserie", "Cabrio"), ("Kleur", "Grijs"), ("Kilometerstand", "41.049 km"), ("Eerste toelating", "28-04-2022"), ("APK tot", "25-06-2028"), ("Btw of marge", "Marge")],
                    [("Vermogen", "51,5 kW (70 pk)"), ("Brandstof", "Benzine, mild hybrid"), ("Transmissie", "Handgeschakeld"), ("Cilinders", "3"), ("Cilinderinhoud", "999 cc"), ("CO2-uitstoot", "108 g/km (WLTP)")],
                    [("Zitplaatsen", "4"), ("Lengte", "357 cm"), ("Breedte", "163 cm"), ("Rijklaar gewicht", "1.076 kg"), ("Maximaal gewicht", "1.338 kg"), ("Tellerstand RDW", "Geen oordeel")]],
             opties=[("Buitenkant", ["Stoffen dak", "Lichtmetalen velgen"]), ("Binnenkant", ["Airco", "Stuurwiel met knoppen"]), ("Techniek", ["Navigatie", "Apple CarPlay"])]),
    25: dict(bij="Deze 2016 SEAT Leon ST", fotos=17, kenteken="HL-574-V", pk=116, sprint=9.8, top=202,
             tekst=["Een ruime stationwagen met een zuinige turbomotor, voor wie veel meeneemt en ver rijdt.", "Je hebt navigatie, CarPlay, climate control en cruise control. Hij staat op 16 inch lichtmetalen velgen.", "De boekjes en 2 sleutels zijn aanwezig."],
             specs=[[("Carrosserie", "Stationwagen"), ("Kleur", "Grijs"), ("Kilometerstand", "201.578 km"), ("Eerste toelating", "01-03-2016"), ("APK tot", "08-05-2027"), ("Btw of marge", "Marge")],
                    [("Vermogen", "85 kW (116 pk)"), ("Brandstof", "Benzine"), ("Transmissie", "Handgeschakeld"), ("Cilinders", "3"), ("Cilinderinhoud", "999 cc"), ("Verbruik", "4,3 l/100 km (NEDC)")],
                    [("Zitplaatsen", "5"), ("Lengte", "454 cm"), ("Rijklaar gewicht", "1.236 kg"), ("Trekgewicht geremd", "1.000 kg"), ("Energielabel", "A"), ("Tellerstand RDW", "Logisch")]],
             opties=[("Buitenkant", ["Lichtmetalen velgen 16 inch", "LED-dagrijverlichting", "Mistlampen voor", "Getint glas achter", "Parkeersensoren achter"]),
                     ("Binnenkant", ["Climate control", "Armsteun voor", "Leren stuurwiel", "Elektrische ramen voor en achter", "Achterbank neerklapbaar in delen"]),
                     ("Techniek", ["Navigatie", "Apple CarPlay en Android Auto", "DAB+ radio", "Cruise control", "Regensensor"])]),
}
APK = "Is de APK verlopen als je de auto koopt? Dan krijg je een nieuwe."
# Auto's die er na de momentopname bij kwamen. De foto's en gegevens haalt de live site uit het dashboard en bij de RDW.
KAART_LIVE = [dict(id=26, merk="Ford", naam="Transit Custom", woord="TRANSIT", cqw=16.3)]
DETAIL_LIVE = {26: dict(bij="Deze Ford Transit Custom uit 2019 is een krachtige",
    tekst=["Een zwarte Transit Custom met dubbele cabine: vijf zitplaatsen, met daarachter een aparte laadruimte.", "De 2.0 dieselmotor levert 170 pk en schakelt automatisch. Je hebt navigatie, cruise control en een trekhaak.", "Het is een btw-bus. Als ondernemer kun je de btw dus meestal terugvragen."],
    opties=[("Buitenkant", ["Lichtmetalen velgen", "Trekhaak", "Zijschuifdeur rechts", "LED-dagrijverlichting", "Mistlampen voor"]), ("Binnenkant", ["Dubbele cabine", "Airco", "Leren stuurwiel met knoppen", "Beschermde laadvloer"]), ("Techniek", ["Navigatie", "Bluetooth", "DAB+ radio", "Cruise control", "Parkeersensoren voor en achter"])])}
MOZAIEK = {24: (4, 6, 9), 25: (4, 7, 10)}


def meter(waarde, schaal, eenheid):
    tekst = str(waarde).replace(".", ",")
    return f'<div class="meter" role="img" aria-label="{tekst} {eenheid}"><svg viewBox="0 0 100 100" aria-hidden="true"><circle cx="50" cy="50" r="45" pathLength="100"/><circle class="w" cx="50" cy="50" r="45" pathLength="100" style="--v:{waarde / schaal * 75:.1f}"/></svg><p aria-hidden="true"><b data-tel="{waarde}">{tekst}</b><span>{eenheid}</span></p></div>'


def autopagina(a):
    d, i, n = DETAIL[a["id"]], a["id"], 17
    volledig = f"{a['merk']} {a['naam']}"
    afspraak = f"contact.html?auto={i}#afspraak"
    alt = lambda k: f"{volledig}, foto {k + 1} van {n}"
    fotos = "".join(f'<li><img src="img/auto/{i}-{k:02}.webp" alt="{alt(k)}" width="1400" height="1050" loading="lazy"></li>' for k in range(n))
    balk = "".join(f'<li><button type="button" data-open="fotos" data-foto="{k}" aria-label="Vergroot foto {k + 1} van {n}"><img src="img/auto/{i}-{k:02}.webp" alt="{alt(k)}" width="1400" height="1050" {'loading="lazy"' if k else 'fetchpriority="high"'}></button></li>' for k in range(n))
    bladeren = lambda extra="": f'<div class="bediening">{extra}<button type="button" data-stap="-1" aria-label="Vorige foto">{icon("caret-left")}</button><span aria-live="polite">1 / {n}</span><button type="button" data-stap="1" aria-label="Volgende foto">{icon("caret-right")}</button></div>'
    zoomknop = f'<button type="button" data-zoom aria-pressed="false" aria-label="Inzoomen">{icon("magnifying-glass-plus")}</button>'
    mini = "".join(f'<button type="button" aria-label="Toon foto {k + 1}"><img src="img/auto/{i}-{k:02}-s.webp" alt="" width="240" height="180" loading="lazy"></button>' for k in range(n))
    mozaiek = "".join(f'<button type="button" data-open="fotos" data-foto="{k}" aria-label="Open foto {k + 1} groot"><img src="img/auto/{i}-{k:02}.webp" alt="" width="1400" height="1050" loading="lazy"></button>' for k in MOZAIEK[i])
    specs = '<div class="specs">' + "".join("<dl>" + "".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in kolom) + "</dl>" for kolom in d["specs"]) + f'</div><p class="klein">Gegevens uit het register van de RDW voor kenteken {d["kenteken"]}. Sprint en topsnelheid zijn fabrieksopgaven. {APK}</p>'
    beschrijving = '<div class="beschrijving">' + "".join(f"<p>{p}</p>" for p in d["tekst"]) + "</div>"
    opties = '<div class="opties">' + "".join(f"<div><h4>{t}</h4><ul>" + "".join(f"<li>{icon('check')}{o}</li>" for o in l) + "</ul></div>" for t, l in d["opties"]) + "</div>"
    financieren = f'<div class="financ"><p class="bedrag"><b>€ {lease(a["prijs"])}</b> per maand</p><p>Zakelijke lease over 72 maanden, zonder aanbetaling en met een slottermijn van € {getal(round(a["prijs"] * .15))}. Dit is een indicatie. In de meeste gevallen heb je binnen 24 uur uitslag.</p><div class="knoppen">{link("Reken zelf verder", "leasen.html")}{link("Bespreek het met Jimi", "contact.html?soort=leasen&amp;auto=" + str(i) + "#afspraak", "knop lijn")}</div></div>'
    ander = next(b for b in TE_KOOP if b["id"] != i)
    return f"""<section class="podium" data-podium><div class="galerij" data-galerij><ul class="spoor">{balk}</ul>{bladeren()}</div>
<div class="dash"><div class="dash-naam"><h1>{volledig}</h1><p>{a['jaar']}, {getal(a['km'])} km, {a['bak'].lower()}</p></div>
<div class="meters">{meter(d['pk'], 200, 'pk')}{meter(d['sprint'], 20, 'sec 0-100')}{meter(d['top'], 240, 'km/u')}</div>
<div class="tegels"><p><span>Verkoopprijs</span><b>€ {getal(a['prijs'])}</b></p><p><span>Lease per maand</span><b>€ {lease(a['prijs'])}</b></p></div>{link('Plan een proefrit', afspraak, 'knop wit')}</div></section>
<section class="wrap blok autoinfo"><h2>Alles over deze auto</h2><div class="autokort">{beschrijving}{financieren}</div>
<h3>Specificaties</h3>{specs}<h3>Opties</h3>{opties}</section>
<section class="wrap mozaiek" aria-label="Foto's">{mozaiek}<button class="knop wit" type="button" data-open="fotos" data-foto="0">{icon('images')}Alle {n} foto's</button></section>
<section class="wrap belbalk"><h2>Vraag het Jimi</h2><div>{link('Auto inruilen', f'inruilen.html?auto={i}', 'knop wit')}<a href="mailto:info@jgmobility.nl?subject={quote(volledig)}">{icon('envelope-simple')}info@jgmobility.nl</a><a href="{TEL}">{icon('phone')}{TEL_TXT}</a><a href="{wa(f'Hoi Jimi, ik heb een vraag over de {volledig}.')}" target="_blank" rel="noopener">{icon('whatsapp-logo')}WhatsApp</a></div></section>
{reviewblok()}
<section class="navy blok"><div class="wrap inruil"><div><h2>Je huidige auto inruilen?</h2><p class="lede">De waarde gaat direct van de {volledig} af.</p></div>{plaat('k-auto', 'Vul je kenteken in, je hoort binnen 24 uur een voorstel.', 'Vraag voorstel aan', 'inruilen', i)}</div></section>
<section class="wrap blok"><h2>Ook te koop</h2><div class="koop2">{koopkaart(ander)}<a class="tegel" href="zoekopdracht.html"><h3>Toch iets anders in gedachten?</h3><p>Vertel Jimi wat je zoekt, dan kijkt hij mee in zijn netwerk.</p><span class="knop wit">Laat Jimi meezoeken{icon('arrow-right')}</span></a></div></section>
<div class="kooplijn" data-kooplijn inert><img src="img/auto/{i}-00-s.webp" alt="" width="240" height="180"><p><b>{volledig}</b><span>€ {getal(a['prijs'])}</span></p>{link('Plan een proefrit', afspraak, 'knop wit')}</div>
<dialog class="fotodialoog" id="fotos" aria-label="Alle foto's van de {volledig}"><button class="dicht" type="button" data-dicht aria-label="Sluit foto's">{icon('x')}</button><div class="galerij" data-galerij><ul class="spoor" tabindex="0">{fotos}</ul>
{bladeren(zoomknop)}<div class="mini">{mini}</div></div></dialog>"""


ZIJ = f"""<nav class="zij" aria-label="Direct contact"><a href="{WA}" target="_blank" rel="noopener">{icon('whatsapp-logo')}<span>WhatsApp</span></a><a href="mailto:info@jgmobility.nl">{icon('envelope-simple')}<span>Mailen</span></a><a href="{TEL}">{icon('phone')}<span>Bellen</span></a></nav>"""


VRAAG = "<h2>Mogen we cookies gebruiken?</h2><p>Voor bezoekersstatistieken, de kaart van Google en de calculator van In Lease Auto's." if VOOR_LIVE else "<h2>Mogen we de kaart en calculator laden?</h2><p>Die komen van Google en In Lease Auto's en kunnen cookies plaatsen."
STAT = '<label><input type="checkbox" data-statistiek><span><b>Statistieken</b>Google Analytics, zodat we zien wat er beter kan.</span></label>' if VOOR_LIVE else ""


def pagina(slug, titel, oms, body):
    menu = lambda lijst: "".join(f'<a href="{s}.html"{" aria-current=page" if s == slug else ""}>{t}</a>' for s, t in lijst)
    nav = "".join(f'<a href="{s}.html"{" aria-current=page" if s == slug else ""}><span data-t="{t}">{t}</span></a>' for s, t in [("index", "Home")] + NAV)
    hero = slug == "index"
    slot = "" if slug in ("contact", "taxatie", "inruilen", "zoekopdracht", "leasen", "verkocht", *(k for k, _ in JURIDISCH)) else f'<div class="wrap slot"><p>Even overleggen met Jimi?</p>{link("Maak een afspraak", "contact.html#afspraak", "knop wit")}</div>'
    return f"""<!doctype html>
<html lang="nl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="only light"><meta name="theme-color" content="#001337">
{"<!--KOP-->" if VOOR_LIVE else f'<meta name="robots" content="noindex"><title>{titel} | JG Mobility</title><meta name="description" content="{oms}">'}<link rel="icon" href="img/favicon.png">
<link rel="preload" href="fonts/archivo.woff2" as="font" type="font/woff2" crossorigin>
<style>{CSS}</style></head><body class="{'op-hero' if hero else 'op-auto' if slug in SLUG.values() else ''}"><a class="skip" href="#inhoud">Naar de inhoud</a><div id="wacht"></div>
<header class="bar"><a class="logo" href="index.html" aria-label="JG Mobility, naar home"><img class="l-wit" src="img/logo-wit.png" alt="" width="400" height="364"><img class="l-navy" src="img/logo-navy.png" alt="" width="400" height="364"></a>
<a class="knop kopknop wisser" href="aanbod.html"{' aria-current="page"' if slug == 'aanbod' else ''}>Aanbod</a><button class="knop kopknop wisser menuknop" type="button" data-open="menu" aria-haspopup="dialog">Menu{icon('list')}</button></header>
<dialog class="menu" id="menu" aria-label="Menu"><button class="knop kopknop" type="button" data-dicht aria-label="Menu sluiten">Menu{icon('x')}</button><nav aria-label="Hoofdmenu">{nav}</nav><div class="menu-onder">{SOCIAAL}<button type="button" class="tekst" data-open="cookiekeuze">Cookie-instellingen</button></div></dialog>
<main id="inhoud">{body}</main>
<footer class="voet">{slot}<div class="wrap voet-g"><div class="voet-merk"><img src="img/logo-wit.png" alt="JG Mobility" width="400" height="364" loading="lazy"><p>Bedrijfswagens en geselecteerde occasions. Eén aanspreekpunt, van eerste vraag tot sleutel.</p>{SOCIAAL}</div>
{"".join(f'<nav aria-labelledby="v-{n}"><h2 id="v-{n}">{kop}</h2>{menu(lijst)}</nav>' for n, (kop, lijst) in enumerate(VOET))}
<div><h2>Langskomen</h2><p>Arnhemseweg 10a<br>2994 LA Barendrecht</p><p class="open"><span data-status>Bereikbaar van 09:00 tot 21:00</span>Bezoek op afspraak, tot 20:00</p><a href="{TEL}">{TEL_TXT}</a><a href="mailto:info@jgmobility.nl">info@jgmobility.nl</a></div></div>
<div class="contour" data-contour aria-hidden="true">{contour("JG MOBILITY", "")}{contour("JG MOBILITY", "licht")}</div>
<div class="onder"><div class="wrap"><nav aria-label="Juridisch">{menu(JURIDISCH)}<button type="button" data-open="cookiekeuze">Cookie-instellingen</button></nav><p>© 2026 JG Mobility, KvK 42042275, btw NL005450398B70</p><a class="fb" href="https://funnelbricks.com" target="_blank" rel="noopener">Powered by <img src="img/funnelbricks.svg" alt="" width="18" height="18">Funnelbricks</a></div></div></footer>
{'' if slug == 'contact' else ZIJ}
<section class="cookies" data-cookies aria-label="Cookies" hidden>{VRAAG} De rest van de site werkt ook zonder. <a href="cookies.html">Lees meer</a></p><div><button class="knop" type="button" data-keuze="alles">Alles toestaan</button><button class="knop" type="button" data-keuze="nodig">Alleen noodzakelijk</button><button class="tekst" type="button" data-open="cookiekeuze">Instellingen</button></div></section>
<dialog class="cookiekeuze" id="cookiekeuze" aria-labelledby="ck"><h2 id="ck">Cookie-instellingen</h2><label><input type="checkbox" checked disabled><span><b>Noodzakelijk</b>Onthoudt je cookiekeuze. Staat altijd aan.</span></label><label><input type="checkbox" data-externe-inhoud><span><b>Externe inhoud</b>De kaart van Google Maps en de calculator van In Lease Auto's.</span></label>{STAT}<div><button class="knop" type="button" data-keuze="eigen">Keuze opslaan</button><button class="knop lijn" type="button" data-keuze="alles">Alles toestaan</button></div></dialog>
<script src="site.js?v={VER}" defer></script>{'<script src="/_vercel/insights/script.js" defer></script>' if VOOR_LIVE else ""}</body></html>
"""


PAGINAS = {
    "index": ("Auto kopen, inruilen of laten verkopen in Barendrecht", "Bedrijfswagens en geselecteerde occasions in Barendrecht. Gratis taxatie op kenteken, inruil en consignatie.", INDEX),
    "aanbod": ("Occasions en bedrijfswagens", "Bekijk de auto's die nu te koop staan bij JG Mobility in Barendrecht.", AANBOD),
    "taxatie": ("Gratis taxatie op kenteken", "Vul je kenteken in en hoor binnen 24 uur wat je auto waard is.", TAXATIE),
    "consignatie": ("Auto laten verkopen via consignatie", "Jij blijft rijden, wij verkopen je auto. Geen kosten vooraf.", CONSIG),
    "over-ons": ("Over Jimi", "Maak kennis met Jimi Gaillard van JG Mobility in Barendrecht.", OVER),
    "inruilen": ("Auto inruilen", "Ruil je auto of bus in bij JG Mobility. Binnen 24 uur een voorstel.", INRUILEN),
    "leasen": ("Financial lease voor ondernemers", "Bereken je maandbedrag en lease je bedrijfswagen of occasion via JG Mobility.", LEASEN),
    "zoekopdracht": ("Laat Jimi zoeken", "Geef je wensen door en laat Jimi meezoeken naar je volgende auto of bus.", ZOEK),
    "verkocht": ("Verkochte auto's", "Een greep uit de auto's die JG Mobility verkocht.", VERKOCHTP),
    "reviews": ("Reviews", "Lees wat klanten op Google over JG Mobility schrijven.", REVIEWP),
    "veelgestelde-vragen": ("Veelgestelde vragen", "Antwoorden over verkopen, consignatie, inruil, leasen en langskomen.", FAQP),
    "privacy": ("Privacyverklaring", "Hoe JG Mobility met je gegevens omgaat.", PRIVACY),
    "cookies": ("Cookies", "Welke cookies deze site gebruikt en hoe je je keuze aanpast.", COOKIES),
    "disclaimer": ("Disclaimer", "Wat je van de informatie op deze site mag verwachten.", DISCLAIMER),
    "algemene-voorwaarden": ("Algemene voorwaarden", "De voorwaarden van JG Mobility voor koop, inruil, taxatie en consignatie.", VOORWAARDEN),
    "contact": ("Contact en afspraak maken", "Maak een afspraak bij JG Mobility, Arnhemseweg 10a in Barendrecht.", CONTACT),
    **{SLUG[a["id"]]: (f"{a['merk']} {a['naam']} uit {a['jaar']}", f"{a['merk']} {a['naam']}, {getal(a['km'])} km, € {getal(a['prijs'])}.", autopagina(a)) for a in TE_KOOP},
}

@functools.cache
def versie(pad):
    """Plakt een vingerafdruk achter een bestand, zodat een browser na een wijziging nooit een oude foto toont."""
    return f"{pad}?v={hashlib.md5((ROOT / pad).read_bytes()).hexdigest()[:8]}"


def live(html, web):
    """Zet het ontwerp klaar in de website-repo: lib/site/ontwerp.json en public/site."""
    naar = {**{s: p[0] for s, p in PAD.items()}, **ALLEEN_LIVE}

    def om(h):
        h = re.sub(r'(?<==")(?:img|video)/[^"?]+', lambda m: versie(m[0]), h)
        h = re.sub(r'(href|action)="([\w-]+)\.html', lambda m: f'{m[1]}="{naar[m[2]]}', h)
        return re.sub(r'(?<==")(?=(?:img|video|fonts)/|site\.js)', "/site/", h).replace(CSS, "<!--CSS-->")

    uit = web / "public/site"
    shutil.rmtree(uit, ignore_errors=True)
    (uit / "img/auto").mkdir(parents=True)
    for f in [*(ROOT / "img").glob("*.*"), *(p for p in (ROOT / "img/auto").glob("*.webp") if re.fullmatch(r"\d+(-los)?", p.stem))]:
        shutil.copy2(f, uit / f.relative_to(ROOT))
    for m in ("video", "fonts"):
        shutil.copytree(ROOT / m, uit / m)
    js = (ROOT / "site.js").read_text(encoding="utf8")
    api = re.search(r"const API = .*;", js)[0]
    js = js.replace(api, "const API = '/api/aanvraag';").replace("'img/", "'/site/img/").replace("'video/", "'/site/video/")
    (uit / "site.js").write_text(js, encoding="utf8", newline="\n")
    ontwerp = dict(
        css=re.sub(r"url\((['\"]?)(?=fonts/|img/)", r"url(\1/site/", CSS), iconen={p.stem: icon(p.stem) for p in (ROOT / "icons").glob("*.svg")},
        paginas={p[0]: dict(titel=p[1], oms=p[2], html=om(html[s])) for s, p in PAD.items()},
        schil=om(pagina("schil", "", "", "<!--BODY-->")), autoschil=om(pagina(SLUG[24], "", "", "<!--BODY-->")),
        reviews=om(reviewblok()), bus=om(BUS), plaat=om(plaat("k-auto", "Vul je kenteken in, je hoort binnen 24 uur een voorstel.", "Vraag voorstel aan", "inruilen", "<!--ID-->")),
        plaatTaxatie=om(plaat("k-stad", "Vul je kenteken in, je hoort binnen 24 uur wat hij waard is.", "Start taxatie")),
        vragen=[[re.sub("<[^>]+>", "", t) for t in v] for _, l in FAQ for v in l], consignatieVragen=VRAGEN, taxatieVragen=TAXVRAGEN, apk=APK,
        kaart={a["id"]: {**{k: a[k] for k in ("merk", "naam", "woord", "cqw")}, "beeld": om(f'="img/auto/{a["id"]}.webp"')[2:-1], "los": om(f'="img/auto/{a["id"]}-los.webp"')[2:-1]} for a in DATA["autos"] + KAART_LIVE},
        detail={i: {k: d[k] for k in ("tekst", "opties", "bij", "sprint", "top", "fotos") if k in d} for i, d in {**DETAIL, **DETAIL_LIVE}.items()})
    (web / "lib/site").mkdir(exist_ok=True)
    (web / "lib/site/ontwerp.json").write_text(json.dumps(ontwerp, ensure_ascii=False, indent=1), encoding="utf8", newline="\n")
    print("ontwerp klaargezet in", web)


if __name__ == "__main__":
    assert (lease(5950), lease(11950), lease(4000)) == (111, 223, None), "leasebedrag wijkt af van de live site"
    html = {s: pagina(s, *p) for s, p in PAGINAS.items()}
    for s, h in html.items():
        zonder_css = re.sub(r"<style>.*?</style>", "", h, flags=re.S)
        assert not re.search("[\u2013\u2014]", zonder_css), f"{s}: gedachtestreepje"
        assert "garantie" not in zonder_css.lower(), f"{s}: garantie mag niet op de site"
        ids = re.findall(r'\sid="?([\w-]+)', zonder_css)
        assert len(ids) == len(set(ids)), f"{s}: dubbel id"
        for doel, anker in re.findall(r'href="([\w-]*)(?:\.html)?(?:\?[^"#]*)?#([\w-]+)"', h):
            assert f'id="{anker}"' in html[doel or s], f"{s}: dood anker {doel}#{anker}"
        for doel in re.findall(r'data-open="([\w-]+)"', h):
            assert f'<dialog class="' in h and f'id="{doel}"' in h, f"{s}: knop zonder venster {doel}"
        assert "<iframe" not in h, f"{s}: externe inhoud mag pas na toestemming laden"
        for veld in re.findall(r'<input[^>]*name="(?:naam|tel)"[^>]*>', h):
            assert " required" in veld, f"{s}: naam en telefoon moeten verplicht zijn"
        assert h.count("<h1") == 1, f"{s}: niet precies één h1"
        for doel in re.findall(r'(?:href|src|action|poster)="(?!https?:|tel:|mailto:|#)([^"#?]+)', h):
            assert doel.startswith("/_vercel") or doel in {f"{x}.html" for x in [*html, *(ALLEEN_LIVE if VOOR_LIVE else [])]} or (ROOT / doel).exists(), f"{s}: dode link {doel}"
    assert not re.search(r"border-radius:(?!0)", CSS), "JG wil vierkante hoeken"
    if VOOR_LIVE:
        live(html, Path(sys.argv[2]))
        sys.exit()
    for s, h in html.items():
        h = re.sub(r'(?<==")(?:img|video)/[^"?]+', lambda m: versie(m[0]), h)
        (ROOT / f"{s}.html").write_text(h, encoding="utf8", newline="\n")
    (ROOT / "robots.txt").write_text("User-agent: *\nDisallow: /\n", encoding="utf8", newline="\n")
    print(len(html), "pagina's gebouwd")
