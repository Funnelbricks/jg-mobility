"""Voorproefje nieuwe JG Mobility-site. Inhoud hier aanpassen, dan `python build.py`, daarna de HTML committen."""
import hashlib
import json
import re
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).parent
DATA = json.loads((ROOT / "data.json").read_text(encoding="utf8"))
CSS = (ROOT / "site.css").read_text(encoding="utf8")
VER = hashlib.md5((ROOT / "site.js").read_bytes().replace(b"\r\n", b"\n")).hexdigest()[:8]
NR = "31621331374"
TEL, TEL_TXT, WA = f"tel:+{NR}", "+31 6 21331374", f"https://wa.me/{NR}"
LIVE = "https://www.jgmobility.nl"
NAV = [("aanbod", "Aanbod"), ("taxatie", "Taxatie"), ("consignatie", "Consignatie"), ("index#leasen", "Leasen"),
       ("over-ons", "Over ons"), ("contact", "Contact")]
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


def plaat(id_, label, knop, route=""):
    """Kentekeninvoer die naar de taxatiepagina gaat."""
    extra = f'<input type="hidden" name="route" value="{route}">' if route else ""
    return f"""<form class="plaatform" action="taxatie.html" method="get">{extra}
<label for="{id_}">{label}</label><div class="plaatrij"><span class="plaat"><i aria-hidden="true">NL</i>
<input id="{id_}" name="kenteken" data-kenteken placeholder="AB-123-C" autocomplete="off" autocapitalize="characters" spellcheck="false" maxlength="10" required></span>
<button class="knop" type="submit">{knop}{icon('arrow-right')}</button></div></form>"""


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
{link({'inruilen': 'Vraag een inruilvoorstel aan', 'verkopen': 'Vraag een bod aan', 'consignatie': 'Bekijk hoe consignatie werkt'}[k], 'consignatie.html' if k == 'consignatie' else f'taxatie.html?route={k}', 'knop wit')}</div>"""
                      for n, (k, t, _, feiten) in enumerate(ROUTES))
    return f'<div class="kiezer" data-tabs><div class="kies" role="tablist" aria-label="Manieren om je auto te verkopen">{tabs}</div><div class="panelen">{panelen}</div></div>'


def aanvraag(route=""):
    """Eén formulier voor taxatie, inruil en consignatie."""
    keuzes = "".join(f'<label class="keuze"><input type="radio" name="route" value="{k}" data-label="Wens" data-tekst="{t}"{" checked" if k == (route or "verkopen") else ""}><span><b>{t}</b>{s}</span></label>' for k, t, s, _ in ROUTES)
    return f"""<form class="aanvraag" data-aanvraag="Hoi Jimi, ik wil graag mijn auto aanbieden." novalidate>
<fieldset><legend>Welke auto heb je?</legend>
<label for="kenteken">Kenteken</label><span class="plaat groot"><i aria-hidden="true">NL</i><input id="kenteken" name="kenteken" data-kenteken data-rdw data-label="Kenteken" placeholder="AB-123-C" autocomplete="off" autocapitalize="characters" spellcheck="false" maxlength="10" required></span>
<div class="rdw" data-rdw-uit role="status">We zoeken je auto er automatisch bij in het register van de RDW.</div></fieldset>
<fieldset><legend>Wat wil je ermee?</legend><div class="keuzes">{keuzes}</div></fieldset>
<fieldset><legend>Vertel ons iets meer</legend><div class="velden">
<div><label for="km">Kilometerstand</label><input id="km" name="km" inputmode="numeric" data-label="Kilometerstand" placeholder="bijv. 145.000" required></div>
<div><label for="wens">Bedrag dat je in gedachten hebt <small>mag leeg</small></label><input id="wens" name="wens" inputmode="numeric" data-label="In gedachten" placeholder="bijv. 8.500"></div>
<div class="vol"><label for="staat">Bijzonderheden <small>mag leeg</small></label><textarea id="staat" name="staat" rows="3" data-label="Bijzonderheden" placeholder="Opties, onderhoud, schade"></textarea></div></div></fieldset>
<fieldset><legend>Hoe bereiken we je?</legend><div class="velden">
<div><label for="naam">Naam</label><input id="naam" name="naam" autocomplete="name" data-label="Naam" required></div>
<div><label for="tel">Telefoonnummer</label><input id="tel" name="tel" type="tel" autocomplete="tel" data-label="Telefoon" required></div></div></fieldset>
<p class="fout" role="alert" hidden></p>
<button class="knop" type="submit">Controleer en verstuur{icon('arrow-right')}</button>
<p class="klein">Je aanvraag opent als kant-en-klaar bericht in WhatsApp. Daar kun je meteen foto's toevoegen.</p></form>
<div class="klaar" data-klaar tabindex="-1" hidden><h3>Klopt dit?</h3><dl></dl><a class="knop" target="_blank" rel="noopener">Verstuur via WhatsApp{icon('arrow-right')}</a><button type="button" class="tekst">Nog iets aanpassen</button></div>"""


REVIEWS = [
    ("Yoshua Sietaram", "Hier mijn eerste auto gekocht, heel fijn en netjes geholpen. Geduldig tot ik de juiste keuze had gemaakt en mij daarbij begeleid. Top ervaring gehad!"),
    ("Nigel No Name", "Super vriendelijk geholpen met het kopen van mijn Opel Rocks e. Netjes ook een nieuw slot ingezet en naar afspraak voor de deur geleverd. Ik raad dit bedrijf met een jonge ondernemer zeer aan"),
    ("Sem de Snoo", "Zeer tevreden over JG Mobility. Vriendelijk, eerlijk en een goede service. Aanrader!"),
]
REVIEWBLOK = '<div class="reviews">' + "".join(f'<figure><blockquote>{t}</blockquote><figcaption>{n}, via Google</figcaption></figure>' for n, t in REVIEWS) + "</div>"
VERKOCHTSTRIP = f'<ul class="strip" data-strip aria-label="Recent verkochte auto\'s">{"".join(map(verkochtkaart, VERKOCHT))}</ul>'
BREED = """<div class="breed"><img src="img/breed-17.webp" alt="Zwarte BMW X5, verkocht door JG Mobility" width="1672" height="750" loading="lazy">
<span class="woord" style="--g:16.3cqw" aria-hidden="true">VERKOCHT</span><img class="los" src="img/breed-17-los.webp" alt="" width="1672" height="750" loading="lazy"></div>"""
STAPLIJST = '<ol class="stappen">' + "".join(f"<li><h3>{t}</h3><p>{p}</p></li>" for t, p in STAPPEN) + "</ol>"
ZOEKT = "".join(f'<a href="{wa(f"Hoi Jimi, ik zoek een {m}. Kun je met me meezoeken?")}" target="_blank" rel="noopener">{m}</a>' for m in ("Sprinter", "Master", "Crafter", "Transit", "Vito"))
ZOEKMEE = f"""<section class="wrap meezoek"><div><h2>Zoek je een bus of een andere auto?</h2><p>Jimi zoekt met je mee in zijn netwerk. Kies een model, dan staat je bericht al klaar.</p></div>
<div class="modellen">{ZOEKT}<a href="{wa('Hoi Jimi, ik zoek een auto. Kun je met me meezoeken?')}" target="_blank" rel="noopener">Iets anders</a></div></section>"""

INDEX = f"""<section class="hero"><video autoplay muted loop playsinline preload="none" poster="img/hero.jpg" data-hero aria-hidden="true"></video>
<div class="hero-t wrap"><h1>Auto kopen of verkopen? <span>Jimi regelt het.</span></h1><p>Bedrijfswagens en geselecteerde occasions in Barendrecht, met één vast aanspreekpunt.</p></div>
<div class="deuren"><div class="deur koop"><h2>Ik zoek een auto</h2><p>Er staan er nu {len(TE_KOOP)} klaar, en Jimi zoekt graag mee.</p>{link('Bekijk het aanbod', 'aanbod.html')}</div>
<div class="deur verkoop"><h2>Ik wil van mijn auto af</h2>{plaat('k-hero', 'Vul je kenteken in, je hoort binnen 24 uur wat hij waard is.', 'Start taxatie')}<a class="stil" href="consignatie.html">Liever laten verkopen? Zo werkt consignatie</a></div></div></section>
<section class="wrap blok"><h2>Nu te koop</h2><div class="koop2">{''.join(koopkaart(a) for a in TE_KOOP)}</div></section>
{ZOEKMEE}
<section class="navy blok" id="verkopen"><div class="wrap"><h2>Drie manieren om je auto te verkopen</h2><p class="lede">Kies wat het best bij je past. Twijfel je, dan denkt Jimi mee.</p>{kiezer()}</div></section>
<section class="consig"><div class="wrap kop"><h2>Jij rijdt door. Wij verkopen.</h2><p class="lede">Dat is consignatie: je auto staat te koop, maar gewoon bij jou voor de deur.</p></div>{BREED}
<div class="wrap">{STAPLIJST}{link('Meld je auto aan', 'consignatie.html#aanmelden')}</div></section>
<section class="blok"><div class="wrap"><h2>{DATA['verkocht_totaal']} auto's vonden al een nieuwe eigenaar</h2></div>{VERKOCHTSTRIP}</section>
<section class="wrap jimi"><img src="img/jimi.webp" alt="Jimi Gaillard naast een zwarte BMW" width="902" height="946" loading="lazy">
<div><h2>Je hebt altijd Jimi aan de lijn</h2><p>Geen gladde verkooppraatjes en geen standaard scripts, maar oprecht advies van iemand die van auto's houdt.</p>
<ul class="vink"><li>{icon('check')}De prijs die je ziet, is de prijs</li><li>{icon('check')}Inruil van je auto of bus is mogelijk</li><li>{icon('check')}Papieren, kenteken en aflevering geregeld</li></ul>{link('Maak kennis met Jimi', 'over-ons.html', 'knop lijn')}</div></section>
<section class="wrap blok"><h2>5,0 op Google, uit 3 reviews</h2>{REVIEWBLOK}</section>
<section class="lease" id="leasen"><div class="wrap"><div><h2>Zakelijk rijden met financial lease</h2><p class="lede">De auto staat vanaf dag één op naam van je onderneming. Wij verzorgen de aanvraag bij In Lease Auto's.</p>{link('Bereken je maandbedrag', LIVE + '/financial-lease#calculator')}</div>
<ul class="vink"><li>{icon('check')}Meestal binnen 24 uur uitslag</li><li>{icon('check')}Geen jaarcijfers nodig</li><li>{icon('check')}Geen kilometerbeperking</li><li>{icon('check')}Je wordt eigenaar van de auto</li></ul></div></section>"""

AANBOD = f"""<section class="kopblok wrap"><h1>Aanbod</h1><p class="lede">{len(TE_KOOP)} auto's te koop. Bekijken kan zeven dagen per week, op afspraak.</p></section>
<section class="wrap"><div class="koop2">{''.join(koopkaart(a, True) for a in TE_KOOP)}</div></section>{ZOEKMEE}
<section class="wrap blok"><h2>Al verkocht</h2><ul class="raster">{''.join(map(verkochtkaart, VERKOCHT))}</ul></section>"""

VRAGEN = [
    ("Mag ik in mijn auto blijven rijden?", "Ja. Je auto blijft bij jou tot hij verkocht is."),
    ("Wat kost het?", "Vooraf niets: geen instapkosten en geen advertentiekosten. Onze vergoeding betaal je alleen als de auto verkocht is. De hoogte bespreken we vooraf."),
    ("Hoe lang duurt het?", "Dat hangt af van het merk, de vraagprijs en de markt. Wat je auto nu doet, bespreken we bij de taxatie."),
    ("Nemen jullie elke auto aan?", "We beoordelen elke aanmelding en laten binnen 24 uur weten of je auto in ons aanbod past. Zo niet, dan kun je nog steeds een direct bod vragen."),
]
CONSIG = f"""<section class="consig eerst"><div class="wrap kop"><h1>Jij rijdt door. Wij verkopen.</h1><p class="lede">Bij consignatie verkopen wij je auto terwijl jij er gewoon in blijft rijden. Je betaalt pas als hij verkocht is.</p>{link('Meld je auto aan', '#aanmelden')}</div>{BREED}<div class="wrap"><h2>Zo gaat het</h2>{STAPLIJST}</div></section>
<section class="navy blok"><div class="wrap"><h2>Consignatie of een direct bod?</h2><div class="tegen"><table><thead><tr><td></td><th scope="col">Consignatie</th><th scope="col">Direct bod</th></tr></thead><tbody>
<tr><th scope="row">Past bij je als</th><td>je er meer uit wilt halen</td><td>je er snel van af wilt</td></tr><tr><th scope="row">Prijs</th><td>samen bepaald</td><td>bod op marktwaarde</td></tr>
<tr><th scope="row">Je geld</th><td>na verkoop</td><td>direct na overdracht</td></tr><tr><th scope="row">Je auto</th><td>blijft bij jou tot verkoop</td><td>draag je over bij verkoop</td></tr><tr><th scope="row">Kosten</th><td>vergoeding na verkoop</td><td>geen</td></tr></tbody></table></div>
<a class="stil" href="taxatie.html?route=verkopen">Toch liever een direct bod? Naar de taxatie</a></div></section>
<section class="wrap tweeluik" id="aanmelden"><div><h2>Meld je auto aan</h2><p class="lede">Vul je kenteken in, dan staat je auto er meteen bij. Binnen 24 uur hoor je of hij in ons aanbod past.</p></div><div>{aanvraag('consignatie')}</div></section>
<section class="blok"><div class="wrap"><h2>Deze verkochten we eerder</h2></div>{VERKOCHTSTRIP}</section>
<section class="wrap blok vragen"><h2>Wat mensen vooraf vragen</h2><div>{''.join(f'<details><summary>{v}</summary><p>{a}</p></details>' for v, a in VRAGEN)}</div></section>"""

TAXATIE = f"""<section class="wrap tweeluik kopblok"><div class="plak"><h1>Wat is je auto waard?</h1><p class="lede">Je kenteken en kilometerstand zijn genoeg. Jimi bekijkt elke auto zelf en laat binnen 24 uur iets horen.</p>
<ul class="vink"><li>{icon('check')}Gratis en vrijblijvend</li><li>{icon('check')}Alle merken en modellen</li><li>{icon('check')}Ook met schade of veel kilometers</li><li>{icon('check')}Betaling direct na overdracht</li></ul></div><div>{aanvraag()}</div></section>
<section class="navy blok"><div class="wrap"><h2>Nog niet zeker wat je wilt?</h2><p class="lede">Zet de drie manieren naast elkaar.</p>{kiezer()}</div></section>"""

OVER = f"""<section class="wrap jimi kopblok"><img src="img/jimi.webp" alt="Jimi Gaillard naast een zwarte BMW" width="902" height="946"><div><h1>Van liefhebber tot liefhebber</h1>
<p>Zolang ik me kan herinneren, draait bij mij alles om auto's. Als kind stond ik al met mijn neus tegen het raam van showrooms gedrukt. Als tiener ging elke verdiende euro in een potje voor mijn eerste eigen wagen.</p>
<p>Ik leerde het vak bij verschillende dealers en ontdekte waar mijn hart ligt: mensen eerlijk vooruithelpen. Daarom doe ik het nu anders. Vanuit Barendrecht help ik je bij de aankoop of verkoop van je auto, met alle tijd en aandacht voor jou.</p><p><b>Jimi Gaillard</b>, oprichter en eigenaar</p></div></section>
<section class="wrap blok"><h2>Wat klanten zeggen</h2>{REVIEWBLOK}</section>"""

DAGEN = "".join(f'<label><input type="radio" name="dag" value="{d}" data-label="Dag"{" checked" if d == "Zaterdag" else ""}><span>{d}</span></label>' for d in ("Maandag", "Dinsdag", "Woensdag", "Donderdag", "Vrijdag", "Zaterdag", "Zondag"))
TIJDEN = "".join(f'<label><input type="radio" name="tijd" value="{d}" data-label="Moment"{" checked" if n == 1 else ""}><span>{d}</span></label>' for n, d in enumerate(("Ochtend", "Middag", "Avond")))
WELKE = "".join(f'<label><input type="radio" name="auto" value="{a["merk"]} {a["naam"]}" data-label="Auto" id="auto-{a["id"]}"><span>{a["merk"]} {a["naam"]}</span></label>' for a in TE_KOOP) + '<label><input type="radio" name="auto" value="Nog geen specifieke auto" data-label="Auto" checked><span>Nog geen</span></label>'
CONTACT = f"""<section class="wrap tweeluik kopblok"><div><h1>Kom langs in Barendrecht</h1><p class="lede">Bekijken en taxeren gaat op afspraak. Dan staat de auto klaar en is er tijd voor je.</p>
<ul class="contact"><li><a href="{TEL}">{icon('phone')}<b>{TEL_TXT}</b><span>Elke dag van 10:00 tot 21:00</span></a></li><li><a href="{WA}" target="_blank" rel="noopener">{icon('whatsapp-logo')}<b>WhatsApp</b><span>Stuur gerust foto's mee</span></a></li>
<li><a href="mailto:info@jgmobility.nl">{icon('envelope-simple')}<b>info@jgmobility.nl</b><span>Voor alles wat niet hoeft te haasten</span></a></li><li><a href="https://www.google.com/maps/search/?api=1&amp;query=Arnhemseweg+10a+Barendrecht" target="_blank" rel="noopener">{icon('map-pin')}<b>Arnhemseweg 10a</b><span>2994 LA Barendrecht</span></a></li></ul></div>
<div><form class="aanvraag" data-aanvraag="Hoi Jimi, ik wil graag langskomen." novalidate><fieldset><legend>Welke auto wil je zien?</legend><div class="chips">{WELKE}</div></fieldset><fieldset><legend>Welke dag?</legend><div class="chips">{DAGEN}</div></fieldset><fieldset><legend>Welk moment?</legend><div class="chips">{TIJDEN}</div></fieldset>
<fieldset><legend>Hoe heet je?</legend><label for="naam">Naam</label><input id="naam" name="naam" autocomplete="name" data-label="Naam" required></fieldset><p class="fout" role="alert" hidden></p><button class="knop" type="submit">Controleer je afspraak{icon('arrow-right')}</button><p class="klein">Jimi bevestigt het exacte tijdstip via WhatsApp.</p></form>
<div class="klaar" data-klaar tabindex="-1" hidden><h3>Klopt dit?</h3><dl></dl><a class="knop" target="_blank" rel="noopener">Verstuur via WhatsApp{icon('arrow-right')}</a><button type="button" class="tekst">Nog iets aanpassen</button></div></div></section>"""

# Gegevens per auto. De Fiat volgt de RDW: de omschrijving op de live site hoort bij een andere (elektrische) uitvoering.
DETAIL = {
    24: dict(tekst="Fiat 500C Dolcevita met stoffen dak, CarPlay, navigatie en airco. Een benzinemotor met lichte hybride ondersteuning, dus zonder stekker. Boekjes en 2 sleutels zijn aanwezig.",
             feiten=[("Bouwjaar", "2022"), ("Kilometerstand", "41.049 km"), ("Vermogen", "70 pk"), ("Brandstof", "Benzine, mild hybrid"), ("Transmissie", "Handgeschakeld"), ("APK tot", "juni 2028"), ("Kleur", "Grijs"), ("Btw", "Marge")], opties=[]),
    25: dict(tekst="Ruime stationwagen met een zuinige turbomotor. Met navigatie, climate control, cruise control, CarPlay en 16 inch lichtmetalen velgen. Boekjes en 2 sleutels zijn aanwezig.",
             feiten=[("Bouwjaar", "2016"), ("Kilometerstand", "201.578 km"), ("Tellerstand RDW", "Logisch"), ("Vermogen", "116 pk"), ("Brandstof", "Benzine"), ("Transmissie", "Handgeschakeld"), ("APK tot", "mei 2027"), ("Btw", "Marge")],
             opties=[("Buitenkant", ["Lichtmetalen velgen 16 inch", "LED-dagrijverlichting", "Mistlampen voor", "Getint glas achter", "Parkeersensoren achter"]),
                     ("Binnenkant", ["Climate control", "Armsteun voor", "Leren stuurwiel", "Elektrische ramen voor en achter", "Achterbank neerklapbaar in delen"]),
                     ("Techniek", ["Navigatie", "Apple CarPlay en Android Auto", "DAB+ radio", "Cruise control", "Regensensor"])]),
}


def autopagina(a):
    d, i = DETAIL[a["id"]], a["id"]
    n = 17
    volledig = f"{a['merk']} {a['naam']}"
    fotos = "".join(f'<li><img src="img/auto/{i}-{k:02}.webp" alt="{volledig}, foto {k + 1} van {n}" width="1400" height="1050"{"" if k == 0 else " loading=lazy"}></li>' for k in range(n))
    mini = "".join(f'<button type="button" aria-label="Toon foto {k + 1}"><img src="img/auto/{i}-{k:02}-s.webp" alt="" width="240" height="180" loading="lazy"></button>' for k in range(n))
    opties = f'<section class="wrap blok"><h2>Wat zit erop</h2><div class="opties">{"".join(f"<div><h3>{t}</h3><ul>" + "".join(f"<li>{o}</li>" for o in l) + "</ul></div>" for t, l in d["opties"])}</div></section>' if d["opties"] else ""
    ander = next(b for b in TE_KOOP if b["id"] != i)
    return f"""<section class="autokop"><div class="galerij" data-galerij><ul class="spoor" tabindex="0" aria-label="Foto's van de {volledig}">{fotos}</ul>
<div class="bediening"><button type="button" data-stap="-1" aria-label="Vorige foto">{icon('caret-left')}</button><span aria-live="polite">1 / {n}</span><button type="button" data-stap="1" aria-label="Volgende foto">{icon('caret-right')}</button></div><div class="mini">{mini}</div></div>
<div class="koopvak"><a class="stil" href="aanbod.html">Terug naar aanbod</a><h1>{volledig}</h1><p>{d['tekst']}</p><div class="prijs"><b>€ {getal(a['prijs'])}</b><span>of € {lease(a['prijs'])} p/m met zakelijke lease</span></div>
{link('Plan een bezichtiging', f'contact.html?auto={i}')}<a class="knop lijn" href="{wa(f'Hoi Jimi, ik heb een vraag over de {volledig}.')}" target="_blank" rel="noopener">{icon('whatsapp-logo')}Stel een vraag</a>
<p class="klein">Lease-indicatie: 72 maanden, geen aanbetaling, slottermijn 15%.</p></div></section>
<section class="wrap blok"><h2>De feiten</h2><dl class="feiten">{''.join(f'<div><dt>{k}</dt><dd>{v}</dd></div>' for k, v in d['feiten'])}</dl></section>{opties}
<section class="navy blok"><div class="wrap inruil"><div><h2>Je huidige auto inruilen?</h2><p class="lede">De waarde gaat direct van de {volledig} af.</p></div>{plaat('k-auto', 'Vul je kenteken in, je hoort binnen 24 uur een voorstel.', 'Vraag voorstel aan', 'inruilen')}</div></section>
<section class="wrap blok"><h2>Ook te koop</h2><div class="koop2">{koopkaart(ander)}<a class="tegel" href="{wa('Hoi Jimi, ik zoek een auto. Kun je met me meezoeken?')}" target="_blank" rel="noopener"><h3>Toch iets anders in gedachten?</h3><p>Vertel Jimi wat je zoekt, dan kijkt hij mee in zijn netwerk.</p><span class="knop wit">Laat Jimi meezoeken{icon('arrow-right')}</span></a></div></section>"""


def pagina(slug, titel, oms, body):
    nav = "".join(f'<a href="{s.replace("#", ".html#") if "#" in s else s + ".html"}"{" aria-current=page" if s == slug else ""}>{t}</a>' for s, t in NAV)
    hero = slug == "index"
    slot = "" if slug in ("contact", "taxatie") else f'<div class="wrap slot"><p>Even overleggen met Jimi?</p>{link("Maak een afspraak", "contact.html", "knop wit")}</div>'
    return f"""<!doctype html>
<html lang="nl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="only light"><meta name="theme-color" content="#001337">
<meta name="robots" content="noindex"><title>{titel} | JG Mobility</title><meta name="description" content="{oms}"><link rel="icon" href="img/favicon.png">
<link rel="preload" href="fonts/archivo.woff2" as="font" type="font/woff2" crossorigin>
<style>{CSS}</style></head><body{' class="op-hero"' if hero else ''}><a class="skip" href="#inhoud">Naar de inhoud</a><div id="wacht"></div>
<header class="bar"><a class="logo" href="index.html" aria-label="JG Mobility, naar home"><img class="l-wit" src="img/logo-wit.png" alt="" width="400" height="364"><img class="l-navy" src="img/logo-navy.png" alt="" width="400" height="364"></a>
<nav id="menu" aria-label="Hoofdmenu">{nav}</nav><a class="bel" href="{TEL}">{icon('phone')}<span>{TEL_TXT}</span></a><button class="burger" type="button" aria-expanded="false" aria-controls="menu" aria-label="Menu">{icon('list')}{icon('x')}</button></header>
<main id="inhoud">{body}</main>
<footer class="voet">{slot}<div class="wrap voet-g"><div><img src="img/logo-wit.png" alt="JG Mobility" width="400" height="364" loading="lazy"><p>Bedrijfswagens en geselecteerde occasions in Barendrecht.</p></div>
<nav aria-label="Voetmenu">{nav}<a href="{LIVE}/faq">Veelgestelde vragen</a></nav>
<div><p>Arnhemseweg 10a<br>2994 LA Barendrecht</p><p><a href="{TEL}">{TEL_TXT}</a><a href="mailto:info@jgmobility.nl">info@jgmobility.nl</a></p></div>
<div><p>Elke dag van 10:00 tot 21:00<br>Bezoek op afspraak</p><p class="soc"><a href="https://www.instagram.com/jgmobility/" aria-label="Instagram">{icon('instagram-logo')}</a><a href="https://www.facebook.com/profile.php?id=61588831825340" aria-label="Facebook">{icon('facebook-logo')}</a><a href="https://www.tiktok.com/@jg.mobility" aria-label="TikTok">{icon('tiktok-logo')}</a></p></div></div>
<div class="wrap onder"><span>© 2026 JG Mobility, KvK 42042275, btw NL005450398B70</span><a href="{LIVE}/privacy">Privacy en cookies</a><a class="fb" href="https://funnelbricks.com" target="_blank" rel="noopener">Powered by <img src="img/funnelbricks.svg" alt="" width="18" height="18">Funnelbricks</a></div></footer>
<nav class="duim" aria-label="Snel contact"><a href="{TEL}">{icon('phone')}Bellen</a><a href="{WA}" target="_blank" rel="noopener">{icon('whatsapp-logo')}WhatsApp</a><a href="taxatie.html">Taxatie{icon('arrow-right')}</a></nav>
<script src="site.js?v={VER}" defer></script></body></html>
"""


PAGINAS = {
    "index": ("Auto kopen, inruilen of laten verkopen in Barendrecht", "Bedrijfswagens en geselecteerde occasions in Barendrecht. Gratis taxatie op kenteken, inruil en consignatie.", INDEX),
    "aanbod": ("Occasions en bedrijfswagens", "Bekijk de auto's die nu te koop staan bij JG Mobility in Barendrecht.", AANBOD),
    "taxatie": ("Gratis taxatie op kenteken", "Vul je kenteken in en hoor binnen 24 uur wat je auto waard is.", TAXATIE),
    "consignatie": ("Auto laten verkopen via consignatie", "Jij blijft rijden, wij verkopen je auto. Geen kosten vooraf.", CONSIG),
    "over-ons": ("Over Jimi", "Maak kennis met Jimi Gaillard van JG Mobility in Barendrecht.", OVER),
    "contact": ("Plan een bezichtiging", "Maak een afspraak bij JG Mobility, Arnhemseweg 10a in Barendrecht.", CONTACT),
    **{SLUG[a["id"]]: (f"{a['merk']} {a['naam']} uit {a['jaar']}", f"{a['merk']} {a['naam']}, {getal(a['km'])} km, € {getal(a['prijs'])}.", autopagina(a)) for a in TE_KOOP},
}

if __name__ == "__main__":
    assert (lease(5950), lease(11950), lease(4000)) == (111, 223, None), "leasebedrag wijkt af van de live site"
    html = {s: pagina(s, *p) for s, p in PAGINAS.items()}
    for s, h in html.items():
        zonder_css = re.sub(r"<style>.*?</style>", "", h, flags=re.S)
        assert not re.search("[\u2013\u2014]", zonder_css), f"{s}: gedachtestreepje"
        assert "garantie" not in zonder_css.lower(), f"{s}: garantie mag niet op de site"
        assert h.count("<h1") == 1, f"{s}: niet precies één h1"
        for doel in re.findall(r'(?:href|src|action|poster)="(?!https?:|tel:|mailto:|#)([^"#?]+)', h):
            assert doel in {f"{x}.html" for x in html} or (ROOT / doel).exists(), f"{s}: dode link {doel}"
    assert not re.search(r"border-radius:(?!0)", CSS), "JG wil vierkante hoeken"
    for s, h in html.items():
        (ROOT / f"{s}.html").write_text(h, encoding="utf8", newline="\n")
    (ROOT / "robots.txt").write_text("User-agent: *\nDisallow: /\n", encoding="utf8", newline="\n")
    print(len(html), "pagina's gebouwd")
