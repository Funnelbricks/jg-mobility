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
NAV = [("aanbod", "Aanbod"), ("taxatie", "Taxatie"), ("inruilen", "Inruilen"), ("consignatie", "Consignatie"), ("leasen", "Leasen"),
       ("over-ons", "Over ons"), ("contact", "Contact")]
EXTRA = [("zoekopdracht", "Laat Jimi zoeken"), ("verkocht", "Verkochte auto's"), ("reviews", "Reviews"), ("veelgestelde-vragen", "Veelgestelde vragen"), ("privacy", "Privacy en cookies")]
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


def plaat(id_, label, knop, doel="taxatie", auto=""):
    """Kentekeninvoer die naar het formulier op de pagina `doel` gaat."""
    extra = f'<input type="hidden" name="auto" value="{auto}">' if auto else ""
    return f"""<form class="plaatform" action="{doel}.html" method="get">{extra}
<label for="{id_}">{label}</label><div class="plaatrij"><span class="plaat"><i aria-hidden="true">NL</i>
<input id="{id_}" name="kenteken" data-kenteken placeholder="AB-123-C" autocomplete="off" autocapitalize="characters" spellcheck="false" maxlength="10" required></span>
<button class="knop" type="submit">{knop}{icon('arrow-right')}</button></div></form>"""


def chips(naam, label, opties, gekozen="", eis=False):
    """Rij keuzeknoppen. Een optie is een tekst, of (id, tekst)."""
    uit = ""
    for o in opties:
        id_, tekst = o if isinstance(o, tuple) else ("", o)
        uit += f'<label><input type="radio" name="{naam}" value="{tekst}" data-label="{label}"{f" id={id_}" if id_ else ""}{" checked" if tekst == gekozen else ""}{" required" if eis else ""}><span>{tekst}</span></label>'
    return f'<div class="chips">{uit}</div>'


def welke():
    return chips("auto", "Interesse in", [(f"auto-{a['id']}", f"{a['merk']} {a['naam']}") for a in TE_KOOP] + ["Weet ik nog niet"], "Weet ik nog niet")


def kentekenveld():
    return """<label for="kenteken">Kenteken</label><span class="plaat groot"><i aria-hidden="true">NL</i><input id="kenteken" name="kenteken" data-kenteken data-rdw data-label="Kenteken" placeholder="AB-123-C" autocomplete="off" autocapitalize="characters" spellcheck="false" maxlength="10" required></span>
<div class="rdw" data-rdw-uit role="status">We zoeken je auto er automatisch bij in het register van de RDW.</div>"""


BEREIK = """<fieldset><legend>Hoe bereiken we je?</legend><div class="velden">
<div><label for="naam">Naam</label><input id="naam" name="naam" autocomplete="name" data-label="Naam" required></div>
<div><label for="tel">Telefoonnummer</label><input id="tel" name="tel" type="tel" autocomplete="tel" data-label="Telefoon" required></div></div></fieldset>"""


def formulier(opening, velden, knop, noot):
    """Elk formulier: velden, dan een controlescherm, dan versturen via WhatsApp of e-mail."""
    return f"""<div><form class="aanvraag" data-aanvraag="{opening}" novalidate>{velden}
<p class="fout" role="alert" hidden></p><button class="knop" type="submit">{knop}{icon('arrow-right')}</button><p class="klein">{noot}</p></form>
<div class="klaar" data-klaar tabindex="-1" hidden><h3>Klopt dit?</h3><p>Er is nog niets verstuurd. Kies hoe je het naar Jimi stuurt.</p><dl></dl><div class="knoppen"><a class="knop" data-wa target="_blank" rel="noopener">{icon('whatsapp-logo')}Verstuur via WhatsApp</a><a class="knop lijn" data-mail>{icon('envelope-simple')}Verstuur per e-mail</a></div><button type="button" class="tekst">Nog iets aanpassen</button></div></div>"""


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
<div><label for="wens">Bedrag in gedachten <small>mag leeg</small></label><input id="wens" name="wens" inputmode="numeric" data-label="In gedachten" placeholder="bijv. 8.500"></div>
<div class="vol"><label for="staat">Bijzonderheden <small>mag leeg</small></label><textarea id="staat" name="staat" rows="3" data-label="Bijzonderheden" placeholder="Opties, onderhoud, schade"></textarea></div></div></fieldset>{BEREIK}"""
    return formulier("Hoi Jimi, ik wil graag mijn auto aanbieden.", velden, "Controleer je aanvraag", "Je stuurt je aanvraag via WhatsApp of e-mail. Daar kun je meteen foto's toevoegen.")


REVIEWS = [
    ("Yoshua Sietaram", "Hier mijn eerste auto gekocht, heel fijn en netjes geholpen. Geduldig tot ik de juiste keuze had gemaakt en mij daarbij begeleid. Top ervaring gehad!"),
    ("Nigel No Name", "Super vriendelijk geholpen met het kopen van mijn Opel Rocks e. Netjes ook een nieuw slot ingezet en naar afspraak voor de deur geleverd. Ik raad dit bedrijf met een jonge ondernemer zeer aan"),
    ("Sem de Snoo", "Zeer tevreden over JG Mobility. Vriendelijk, eerlijk en een goede service. Aanrader!"),
]
REVIEWBLOK = '<div class="reviews">' + "".join(f'<figure><blockquote>{t}</blockquote><figcaption>{n}, via Google</figcaption></figure>' for n, t in REVIEWS) + "</div>"
VERKOCHTSTRIP = f'<ul class="strip" data-strip aria-label="Recent verkochte auto\'s">{"".join(map(verkochtkaart, VERKOCHT))}</ul>'
BREED = """<div class="breed"><img src="img/breed-17.webp" alt="Zwarte BMW X5, verkocht door JG Mobility" width="1672" height="750" loading="lazy">
<span class="woord" style="--g:16.3cqw" aria-hidden="true">VERKOCHT</span><img class="los" src="img/breed-17-los.webp" alt="" width="1672" height="750" loading="lazy"></div>"""
STAPLIJST = stappen(STAPPEN)
ZOEKT = "".join(f'<a href="zoekopdracht.html?model={m}">{m}</a>' for m in ("Sprinter", "Master", "Crafter", "Transit", "Vito"))
ZOEKMEE = f"""<section class="wrap meezoek"><div><h2>Zoek je een bus of een andere auto?</h2><p>Jimi zoekt met je mee in zijn netwerk. Kies een model of geef je eigen wensen door.</p></div>
<div class="modellen">{ZOEKT}<a href="zoekopdracht.html">Iets anders</a></div></section>"""

INDEX = f"""<section class="hero"><video autoplay muted loop playsinline preload="none" poster="img/hero.jpg" data-hero aria-hidden="true"></video>
<div class="hero-t wrap"><h1>Auto kopen of verkopen? <span>Jimi regelt het.</span></h1><p>Bedrijfswagens en geselecteerde occasions in Barendrecht, met één vast aanspreekpunt.</p></div>
<div class="deuren"><div class="deur koop"><h2>Ik zoek een auto</h2><p>Er staan er nu {len(TE_KOOP)} klaar, en Jimi zoekt graag mee.</p>{link('Bekijk het aanbod', 'aanbod.html')}</div>
<div class="deur verkoop"><h2>Ik wil van mijn auto af</h2>{plaat('k-hero', 'Vul je kenteken in, je hoort binnen 24 uur wat hij waard is.', 'Start taxatie')}<a class="stil" href="consignatie.html">Liever laten verkopen? Zo werkt consignatie</a></div></div></section>
<section class="wrap blok"><h2>Nu te koop</h2><div class="koop2">{''.join(koopkaart(a) for a in TE_KOOP)}</div><a class="stil na" href="aanbod.html">Bekijk het hele aanbod</a></section>
{ZOEKMEE}
<section class="navy blok" id="verkopen"><div class="wrap"><h2>Drie manieren om je auto te verkopen</h2><p class="lede">Kies wat het best bij je past. Twijfel je, dan denkt Jimi mee.</p>{kiezer()}</div></section>
<section class="consig"><div class="wrap kop"><h2>Jij rijdt door. Wij verkopen.</h2><p class="lede">Dat is consignatie: je auto staat te koop, maar gewoon bij jou voor de deur.</p></div>{BREED}
<div class="wrap">{STAPLIJST}{link('Meld je auto aan', 'consignatie.html#aanmelden')}</div></section>
<section class="blok"><div class="wrap"><h2>{DATA['verkocht_totaal']} auto's vonden al een nieuwe eigenaar</h2></div>{VERKOCHTSTRIP}<div class="wrap"><a class="stil na" href="verkocht.html">Bekijk wat we verkochten</a></div></section>
<section class="wrap jimi"><img src="img/jimi.webp" alt="Jimi Gaillard naast een zwarte BMW" width="902" height="946" loading="lazy">
<div><h2>Je hebt altijd Jimi aan de lijn</h2><p>Geen gladde verkooppraatjes en geen standaard scripts, maar oprecht advies van iemand die van auto's houdt.</p>
<ul class="vink"><li>{icon('check')}De prijs die je ziet, is de prijs</li><li>{icon('check')}Inruil van je auto of bus is mogelijk</li><li>{icon('check')}Papieren, kenteken en aflevering geregeld</li></ul>{link('Maak kennis met Jimi', 'over-ons.html', 'knop lijn')}</div></section>
<section class="wrap blok"><h2>5,0 op Google, uit 3 reviews</h2>{REVIEWBLOK}<a class="stil na" href="reviews.html">Naar alle reviews</a></section>
<section class="lease" id="leasen"><div class="wrap"><div><h2>Zakelijk rijden met financial lease</h2><p class="lede">De auto staat vanaf dag één op naam van je onderneming. Wij verzorgen de aanvraag bij In Lease Auto's.</p>{link('Bereken je maandbedrag', 'leasen.html')}</div>
<ul class="vink"><li>{icon('check')}Meestal binnen 24 uur uitslag</li><li>{icon('check')}Geen jaarcijfers nodig</li><li>{icon('check')}Geen kilometerbeperking</li><li>{icon('check')}Je wordt eigenaar van de auto</li></ul></div></section>"""

AANBOD = f"""<section class="kopblok wrap"><h1>Aanbod</h1><p class="lede">{len(TE_KOOP)} auto's te koop. Bekijken en proefrijden gaat op afspraak.</p></section>
<section class="wrap"><div class="koop2">{''.join(koopkaart(a, True) for a in TE_KOOP)}</div></section>{ZOEKMEE}
<section class="blok"><div class="wrap"><h2>Al verkocht</h2></div>{VERKOCHTSTRIP}<div class="wrap"><a class="stil na" href="verkocht.html">Bekijk wat we verkochten</a></div></section>"""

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
<section class="wrap tweeluik" id="aanmelden"><div><h2>Meld je auto aan</h2><p class="lede">Vul je kenteken in, dan staat je auto er meteen bij. Binnen 24 uur hoor je of hij in ons aanbod past.</p></div>{aanvraag('consignatie')}</section>
<section class="blok"><div class="wrap"><h2>Deze verkochten we eerder</h2></div>{VERKOCHTSTRIP}</section>
<section class="wrap blok vragen"><h2>Wat mensen vooraf vragen</h2>{vragen(VRAGEN)}</section>"""

TAXATIE = f"""<section class="wrap tweeluik kopblok"><div class="plak"><h1>Wat is je auto waard?</h1><p class="lede">Je kenteken en kilometerstand zijn genoeg. Jimi bekijkt elke auto zelf en laat binnen 24 uur iets horen.</p>
<ul class="vink"><li>{icon('check')}Gratis en vrijblijvend</li><li>{icon('check')}Alle merken en modellen</li><li>{icon('check')}Ook met schade of veel kilometers</li><li>{icon('check')}Betaling direct na overdracht</li></ul></div>{aanvraag()}</section>
<section class="navy blok"><div class="wrap"><h2>Nog niet zeker wat je wilt?</h2><p class="lede">Zet de drie manieren naast elkaar.</p>{kiezer()}</div></section>"""

OVER = f"""<section class="wrap jimi kopblok"><img src="img/jimi.webp" alt="Jimi Gaillard naast een zwarte BMW" width="902" height="946"><div><h1>Van liefhebber tot liefhebber</h1>
<p>Zolang ik me kan herinneren, draait bij mij alles om auto's. Als kind stond ik al met mijn neus tegen het raam van showrooms gedrukt. Als tiener ging elke verdiende euro in een potje voor mijn eerste eigen wagen.</p>
<p>Ik leerde het vak bij verschillende dealers en ontdekte waar mijn hart ligt: mensen eerlijk vooruithelpen. Daarom doe ik het nu anders. Vanuit Barendrecht help ik je bij de aankoop of verkoop van je auto, met alle tijd en aandacht voor jou.</p><p><b>Jimi Gaillard</b>, oprichter en eigenaar</p></div></section>
<section class="wrap blok"><h2>Wat klanten zeggen</h2>{REVIEWBLOK}<a class="stil na" href="reviews.html">Naar alle reviews</a></section>"""

INRUILEN = f"""<section class="wrap tweeluik kopblok"><div class="plak"><h1>Ruil je auto in</h1><p class="lede">De waarde van je huidige auto of bus gaat direct van de volgende af. Je hoort binnen 24 uur een voorstel.</p>
{vink('Gratis en vrijblijvend', 'Alle merken en modellen', 'Ook met schade of veel kilometers', 'Papieren en kenteken geregeld')}</div>{aanvraag('inruilen')}</section>
<section class="navy blok"><div class="wrap"><h2>Zo gaat inruilen</h2>{stappen([("Je geeft je auto door", "Kenteken en kilometerstand zijn genoeg. Foto's helpen om de waarde goed in te schatten."), ("Jij krijgt een voorstel", "Jimi bekijkt je auto zelf en laat binnen 24 uur weten wat hij waard is."), ("Je rijdt weg in je volgende", "Akkoord? Dan verrekenen we het bedrag en regelen wij de papieren.")])}</div></section>
<section class="wrap blok"><h2>Waar je op kunt inruilen</h2><div class="koop2">{''.join(koopkaart(a) for a in TE_KOOP)}</div></section>"""

CALC = "https://calculator.inleaseautos.nl/?dealer_id=13504&amp;ref=" + quote(LIVE + "/financial-lease", safe="")
LEASEN = f"""<section class="wrap tweeluik kopblok"><div class="plak"><h1>Zakelijk leasen</h1><p class="lede">Je betaalt in termijnen en de auto staat vanaf dag één op naam van je onderneming. Met de calculator reken je meteen je maandbedrag uit.</p>
{vink('Meestal binnen 24 uur uitslag', 'Geen jaarcijfers nodig', 'Geen kilometerbeperking', 'Je wordt eigenaar van de auto')}</div>
<div><iframe class="calc" src="{CALC}" title="Leasecalculator van In Lease Auto's" loading="lazy"></iframe><p class="klein">Berekening van onze leasepartner In Lease Auto's. Aan de uitkomst kun je geen rechten ontlenen.</p></div></section>
<section class="lease"><div class="wrap enkel"><h2>Wat financial lease is</h2><p class="lede">Een financiering, geen huur. Onderhoud, verzekering en wegenbelasting regel je zelf, dus je kiest ook zelf je garage.</p>
<dl class="uitleg"><div><dt>Op naam van je bedrijf</dt><dd>De auto staat op je balans. Na de laatste termijn is hij helemaal van jou.</dd></div><div><dt>Btw terugvragen</dt><dd>Bij een btw-auto kun je de btw verrekenen en financier je het bedrag exclusief btw. Bij een marge-auto kan dat niet.</dd></div>
<div><dt>Looptijd</dt><dd>Gebruikelijk is 12 tot 72 maanden. Wat voor jou kan, hangt af van de auto en je aanvraag.</dd></div><div><dt>Aanbetaling en slottermijn</dt><dd>Daarmee bepaal je zelf je maandbedrag. De slottermijn betaal je aan het eind in één keer.</dd></div></dl></div></section>
<section class="wrap blok"><h2>Van aanvraag tot sleutel</h2>{stappen([("Kies en reken", "Zoek een auto uit en vraag via de calculator een offerte aan. Of bespreek het eerst met Jimi."), ("Wij dienen de aanvraag in", "Dat loopt via In Lease Auto's. Meestal weet je binnen 24 uur waar je aan toe bent."), ("Rijden", "Na het tekenen regelen wij de aflevering en het kenteken.")])}{link('Bespreek het met Jimi', 'contact.html?soort=leasen#afspraak')}</section>"""

ZOEK = f"""<section class="wrap tweeluik kopblok"><div class="plak"><h1>Laat Jimi zoeken</h1><p class="lede">Staat jouw auto of bus er niet bij? Geef je wensen door, dan kijkt Jimi mee in zijn netwerk.</p>
{vink("Bedrijfswagens en personenauto's", 'Je hebt direct contact met Jimi', 'Inruil van je huidige auto is mogelijk')}</div>
{formulier("Hoi Jimi, ik zoek een auto. Kun je met me meezoeken?", f"""<fieldset><legend>Wat zoek je?</legend>{chips("type", "Soort", ["Bedrijfswagen", "Personenauto"], "Bedrijfswagen")}<div class="velden"><div class="vol"><label for="model">Merk en model</label><input id="model" name="model" data-label="Zoekt" placeholder="bijv. Mercedes Sprinter" required></div>
<div><label for="budget">Budget <small>mag leeg</small></label><input id="budget" name="budget" inputmode="numeric" data-label="Budget" placeholder="bijv. 15.000"></div><div><label for="maxkm">Maximale kilometerstand <small>mag leeg</small></label><input id="maxkm" name="maxkm" inputmode="numeric" data-label="Maximaal km" placeholder="bijv. 150.000"></div></div></fieldset>
<fieldset><legend>Brandstof</legend>{chips("brandstof", "Brandstof", ["Maakt niet uit", "Benzine", "Diesel", "Hybride", "Elektrisch"], "Maakt niet uit")}</fieldset>
<fieldset><legend>Nog iets belangrijks?</legend><label for="extra">Extra wensen <small>mag leeg</small></label><textarea id="extra" name="extra" rows="3" data-label="Extra wensen" placeholder="Trekhaak, automaat, laadruimte"></textarea></fieldset>{BEREIK}""", "Controleer je zoekopdracht", "Je stuurt je zoekopdracht via WhatsApp of e-mail.")}</section>"""

VERKOCHTP = f"""<section class="kopblok wrap"><h1>Verkocht</h1><p class="lede">{DATA['verkocht_totaal']} auto's vonden via Jimi al een nieuwe eigenaar. Dit is een greep daaruit.</p></section>
<section class="wrap"><ul class="raster">{''.join(map(verkochtkaart, VERKOCHT))}</ul></section>
<section class="navy blok naar-voet"><div class="wrap inruil"><div><h2>Staat die van jou hier straks ook?</h2><p class="lede">Verkoop hem direct of laat hem verkopen terwijl je doorrijdt.</p></div>{plaat('k-verkocht', 'Vul je kenteken in, je hoort binnen 24 uur wat hij waard is.', 'Start taxatie')}</div></section>"""

REVIEWP = f"""<section class="kopblok wrap"><h1>5,0 op Google</h1><p class="lede">Uit 3 reviews. Dit schreven klanten zelf.</p></section>
<section class="wrap reviews groot">{''.join(f'<figure><blockquote>{t}</blockquote><figcaption>{n}, via Google</figcaption></figure>' for n, t in REVIEWS)}</section>
<section class="wrap blok"><h2>Ook klant geweest?</h2><p class="lede">Je helpt Jimi en de volgende koper met een eerlijke review.</p>{link('Naar Google', 'https://www.google.com/maps/search/?api=1&amp;query=JG+Mobility+Barendrecht', 'knop lijn')}</section>"""

FAQ = [
    ("Je auto verkopen", [
        ("Hoe bepalen jullie wat mijn auto waard is?", "We kijken naar de actuele marktwaarde, de staat, het onderhoud, de kilometerstand en bijzonderheden. De taxatie is gratis en vrijblijvend."),
        ("Welke auto's kopen jullie?", "In principe alle merken. De nadruk ligt op goed onderhouden personenauto's en bestelbussen, maar twijfel je, vraag het gewoon."),
        ("Kan ik mijn auto ook direct verkopen?", "Ja. Je krijgt binnen 24 uur een bod op basis van de marktwaarde. Ga je akkoord, dan betalen we direct na de overdracht."),
        ("Komen jullie ook naar mij toe?", "Ja, voor een taxatie rijden we graag naar je toe, bijvoorbeeld in Rotterdam, Ridderkerk, Dordrecht, Spijkenisse of Capelle aan den IJssel."),
    ]),
    ("Consignatie", [("Wat is consignatie?", "Wij verkopen je auto in jouw opdracht. Jij blijft erin rijden tot hij verkocht is. Foto's, advertenties, bezichtigingen, onderhandelen en papieren doen wij.")] + VRAGEN),
    ("Kopen en leasen", [
        ("Kan ik mijn huidige auto inruilen?", "Ja, dat kan met een auto en met een bus. De waarde gaat direct van je volgende auto af."),
        ("Kan ik zakelijk leasen?", "Ja, via financial lease. Wij verzorgen de aanvraag bij In Lease Auto's. Op de pagina Leasen reken je zelf je maandbedrag uit."),
        ("Kan ik als particulier financieren?", "We werken samen met financieringspartners. Bespreek met Jimi wat er in jouw situatie kan."),
    ]),
    ("Langskomen", [
        ("Waar zitten jullie?", "Arnhemseweg 10a, 2994 LA Barendrecht. Op de contactpagina staat de kaart met een routeknop."),
        ("Wanneer kan ik terecht?", "Een bezoek gaat op afspraak, van maandag tot en met zaterdag. Telefonisch en via WhatsApp zijn we elke dag bereikbaar van 10:00 tot 21:00."),
        ("Hoe snel krijg ik antwoord?", "Binnen 24 uur. Bellen of appen gaat het snelst."),
    ]),
]
FAQP = f"""<section class="kopblok wrap"><h1>Veelgestelde vragen</h1><p class="lede">Staat jouw vraag er niet bij? <a href="contact.html#vraag">Stel hem aan Jimi</a>.</p></section>
<div class="wrap faq">{''.join(f'<section class="vragen"><h2>{t}</h2>{vragen(l)}</section>' for t, l in FAQ)}</div>"""

PRIVACY = f"""<article class="wrap kopblok lees"><h1>Privacy en cookies</h1><p>Laatst bijgewerkt: 29 december 2026</p>
<h2>Wie is verantwoordelijk?</h2><p>JG Mobility, Arnhemseweg 10a, 2994 LA Barendrecht. KvK 42042275. Vragen over je gegevens stel je via <a href="mailto:info@jgmobility.nl">info@jgmobility.nl</a> of <a href="{TEL}">{TEL_TXT}</a>.</p>
<h2>Welke gegevens krijgen we?</h2><p>Alleen wat je zelf geeft. Een formulier op deze site zet je antwoorden klaar in een bericht. Pas als jij dat via WhatsApp of e-mail verstuurt, komt het bij ons binnen.</p>
<ul><li>Bij een afspraak: je naam, telefoonnummer, gekozen dag en tijd, en om welke auto het gaat.</li><li>Bij een taxatie, inruil of consignatie: je naam, telefoonnummer, kenteken, kilometerstand en wat je over de auto vertelt.</li><li>Bij een zoekopdracht of vraag: je naam, telefoonnummer en je wensen of vraag.</li></ul>
<p>We gebruiken dit om je te antwoorden, de afspraak te plannen of een voorstel te doen.</p>
<h2>Welke andere partijen zijn betrokken?</h2><ul><li>RDW: vul je een kenteken in, dan vraagt je browser de openbare voertuiggegevens op bij de RDW.</li><li>WhatsApp: verstuur je je bericht via WhatsApp, dan gelden ook de voorwaarden van WhatsApp.</li><li>Google Maps: de kaart op de contactpagina komt van Google. Google kan daarbij je IP-adres en browsergegevens ontvangen en cookies plaatsen.</li><li>In Lease Auto's: de calculator op de leasepagina is van In Lease Auto's. Wat je daar invult, gaat naar hen.</li></ul>
<p>We verkopen je gegevens niet en gebruiken ze niet voor advertenties.</p>
<h2>Cookies</h2><p>Deze site plaatst zelf geen cookies en houdt geen bezoekersstatistieken bij. De kaart van Google en de calculator van In Lease Auto's kunnen dat wel doen.</p>
<h2>Hoe lang bewaren we gegevens?</h2><ul><li>Vragen en berichten: tot ze zijn afgehandeld, en daarna maximaal twee jaar.</li><li>Taxaties, inruil en consignatie: zolang het loopt, en daarna maximaal twee jaar.</li><li>Gegevens bij een koop of verkoop: zeven jaar, omdat de Belastingdienst dat voorschrijft.</li></ul>
<h2>Jouw rechten</h2><p>Je mag je gegevens inzien, laten verbeteren, laten verwijderen of overdragen. Ook kun je de verwerking laten beperken of er bezwaar tegen maken. Mail daarvoor naar <a href="mailto:info@jgmobility.nl">info@jgmobility.nl</a>. We reageren binnen een maand.</p>
<p>Kom je er met ons niet uit, dan kun je een klacht indienen bij de <a href="https://www.autoriteitpersoonsgegevens.nl/" target="_blank" rel="noopener">Autoriteit Persoonsgegevens</a>.</p></article>"""

SOORT = [("bekijken", "Auto bekijken", "Met tijd voor een proefrit."), ("taxatie", "Auto laten taxeren", "Voor verkoop, inruil of consignatie."), ("leasen", "Zakelijk leasen", "Bespreek wat er kan."), ("kennismaken", "Iets anders", "Even kennismaken of overleggen.")]
TIJD = [("Ochtend", range(20, 24)), ("Middag", range(24, 36)), ("Avond", range(36, 42))]  # in halve uren
PLANNER = formulier("Hoi Jimi, ik wil graag een afspraak maken.", f"""<fieldset><legend>Waarvoor kom je?</legend><div class="keuzes twee">{''.join(f'<label class="keuze"><input type="radio" name="soort" value="{k}" data-label="Waarvoor" data-tekst="{t}"{" checked" if k == "bekijken" else ""}><span><b>{t}</b>{o}</span></label>' for k, t, o in SOORT)}</div></fieldset>
<fieldset data-bij="bekijken leasen"><legend>Om welke auto gaat het?</legend>{welke()}</fieldset>
<fieldset data-bij="taxatie" hidden disabled><legend>Welke auto heb je?</legend>{kentekenveld()}</fieldset>
<fieldset><legend>Welke dag?</legend><div class="kalender" data-kalender><p>De agenda werkt met JavaScript. Bel of app Jimi om een dag af te spreken.</p></div></fieldset>
<fieldset><legend>Hoe laat?</legend>{''.join(f'<p class="dagdeel">{d}</p>' + chips("tijd", "Tijd", [f"{h // 2}:{h % 2 * 3}0" for h in uren], eis=True) for d, uren in TIJD)}</fieldset>{BEREIK}""", "Controleer je afspraak", "Je afspraak staat vast zodra Jimi hem heeft bevestigd.")
CONTACT = f"""<section class="kaartkop"><div><h1>Kom langs in Barendrecht</h1><p class="lede">Bekijken, proefrijden en taxeren gaat op afspraak. Dan staat alles klaar en heeft Jimi de tijd voor je.</p>
<address>Arnhemseweg 10a<br>2994 LA Barendrecht</address><p class="klein">Vlak bij knooppunt Vaanplein, waar de A15 en de A29 samenkomen.</p>
<div class="knoppen"><a class="knop" href="#afspraak">{icon('calendar-check')}Plan je afspraak</a><a class="knop lijn" href="https://www.google.com/maps/dir/?api=1&amp;destination={ADRES}" target="_blank" rel="noopener">{icon('navigation-arrow')}Start route</a></div>
<p class="routes"><a href="https://waze.com/ul?q={ADRES}&amp;navigate=yes" target="_blank" rel="noopener">Waze</a><a href="https://maps.apple.com/?daddr={ADRES}" target="_blank" rel="noopener">Apple Kaarten</a><button type="button" data-kopieer="Arnhemseweg 10a, 2994 LA Barendrecht">Kopieer adres</button></p></div>
<iframe src="https://www.google.com/maps?q={ADRES}&amp;z=15&amp;hl=nl&amp;output=embed" title="Google Maps: JG Mobility, Arnhemseweg 10a in Barendrecht" referrerpolicy="no-referrer-when-downgrade" allowfullscreen></iframe></section>
<section class="direct" aria-label="Direct contact"><a href="{TEL}">{icon('phone')}<b>{TEL_TXT}</b><span data-status>Elke dag van 10:00 tot 21:00</span></a><a href="{WA}" target="_blank" rel="noopener">{icon('whatsapp-logo')}<b>WhatsApp</b><span>Stuur gerust foto's mee</span></a><a href="mailto:info@jgmobility.nl">{icon('envelope-simple')}<b>info@jgmobility.nl</b><span>Antwoord binnen 24 uur</span></a></section>
<section class="wrap planner blok" id="afspraak"><div><h2>Plan je afspraak</h2>{PLANNER}</div>
<aside class="bon" data-bon><img src="img/jimi.webp" alt="Jimi Gaillard" width="902" height="946" loading="lazy"><div><h3>Je afspraak met Jimi</h3><dl></dl><p>Arnhemseweg 10a, Barendrecht</p></div></aside></section>
<section class="lease"><div class="wrap enkel"><h2>Handig om mee te nemen</h2><dl class="uitleg"><div><dt>Voor een proefrit</dt><dd>Je geldige rijbewijs.</dd></div><div><dt>Voor een taxatie of inruil</dt><dd>De auto zelf, het kentekenbewijs, de onderhoudsboekjes en alle sleutels.</dd></div></dl></div></section>
<section class="wrap tweeluik" id="vraag"><div><h2>Alleen een vraag?</h2><p class="lede">Je krijgt binnen 24 uur antwoord. Misschien staat het al bij de <a href="veelgestelde-vragen.html">veelgestelde vragen</a>.</p></div>
{formulier("Hoi Jimi, ik heb een vraag.", """<fieldset><legend>Wat wil je weten?</legend><label for="v-vraag">Je vraag</label><textarea id="v-vraag" name="vraag" rows="5" data-label="Vraag" required></textarea><div class="velden"><div><label for="v-naam">Naam</label><input id="v-naam" name="naam" autocomplete="name" data-label="Naam" required></div><div><label for="v-tel">Telefoonnummer <small>mag leeg</small></label><input id="v-tel" name="tel" type="tel" autocomplete="tel" data-label="Telefoon"></div></div></fieldset>""", "Controleer je vraag", "Je stuurt je vraag via WhatsApp of e-mail.")}</section>"""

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
{link('Plan een bezichtiging', f'contact.html?auto={i}#afspraak')}<a class="knop lijn" href="{wa(f'Hoi Jimi, ik heb een vraag over de {volledig}.')}" target="_blank" rel="noopener">{icon('whatsapp-logo')}Stel een vraag</a>
<p class="klein">Lease-indicatie: 72 maanden, geen aanbetaling, slottermijn 15%.</p></div></section>
<section class="wrap blok"><h2>De feiten</h2><dl class="feiten">{''.join(f'<div><dt>{k}</dt><dd>{v}</dd></div>' for k, v in d['feiten'])}</dl></section>{opties}
<section class="navy blok"><div class="wrap inruil"><div><h2>Je huidige auto inruilen?</h2><p class="lede">De waarde gaat direct van de {volledig} af.</p></div>{plaat('k-auto', 'Vul je kenteken in, je hoort binnen 24 uur een voorstel.', 'Vraag voorstel aan', 'inruilen', i)}</div></section>
<section class="wrap blok"><h2>Ook te koop</h2><div class="koop2">{koopkaart(ander)}<a class="tegel" href="zoekopdracht.html"><h3>Toch iets anders in gedachten?</h3><p>Vertel Jimi wat je zoekt, dan kijkt hij mee in zijn netwerk.</p><span class="knop wit">Laat Jimi meezoeken{icon('arrow-right')}</span></a></div></section>"""


def pagina(slug, titel, oms, body):
    menu = lambda lijst: "".join(f'<a href="{s}.html"{" aria-current=page" if s == slug else ""}>{t}</a>' for s, t in lijst)
    nav = menu(NAV)
    hero = slug == "index"
    slot = "" if slug in ("contact", "taxatie", "inruilen", "zoekopdracht", "leasen", "verkocht") else f'<div class="wrap slot"><p>Even overleggen met Jimi?</p>{link("Maak een afspraak", "contact.html#afspraak", "knop wit")}</div>'
    return f"""<!doctype html>
<html lang="nl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="only light"><meta name="theme-color" content="#001337">
<meta name="robots" content="noindex"><title>{titel} | JG Mobility</title><meta name="description" content="{oms}"><link rel="icon" href="img/favicon.png">
<link rel="preload" href="fonts/archivo.woff2" as="font" type="font/woff2" crossorigin>
<style>{CSS}</style></head><body{' class="op-hero"' if hero else ''}><a class="skip" href="#inhoud">Naar de inhoud</a><div id="wacht"></div>
<header class="bar"><a class="logo" href="index.html" aria-label="JG Mobility, naar home"><img class="l-wit" src="img/logo-wit.png" alt="" width="400" height="364"><img class="l-navy" src="img/logo-navy.png" alt="" width="400" height="364"></a>
<nav id="menu" aria-label="Hoofdmenu">{nav}</nav><a class="bel" href="{TEL}">{icon('phone')}<span>{TEL_TXT}</span></a><button class="burger" type="button" aria-expanded="false" aria-controls="menu" aria-label="Menu">{icon('list')}{icon('x')}</button></header>
<main id="inhoud">{body}</main>
<footer class="voet">{slot}<div class="wrap voet-g"><div><img src="img/logo-wit.png" alt="JG Mobility" width="400" height="364" loading="lazy"><p>Bedrijfswagens en geselecteerde occasions in Barendrecht.</p></div>
<nav aria-label="Voetmenu">{nav}</nav><nav aria-label="Meer pagina's">{menu(EXTRA)}</nav>
<div><p>Arnhemseweg 10a<br>2994 LA Barendrecht</p><p><a href="{TEL}">{TEL_TXT}</a><a href="mailto:info@jgmobility.nl">info@jgmobility.nl</a></p></div>
<div><p>Elke dag van 10:00 tot 21:00<br>Bezoek op afspraak</p><p class="soc"><a href="https://www.instagram.com/jgmobility/" aria-label="Instagram">{icon('instagram-logo')}</a><a href="https://www.facebook.com/profile.php?id=61588831825340" aria-label="Facebook">{icon('facebook-logo')}</a><a href="https://www.tiktok.com/@jg.mobility" aria-label="TikTok">{icon('tiktok-logo')}</a></p></div></div>
<div class="wrap onder"><span>© 2026 JG Mobility, KvK 42042275, btw NL005450398B70</span><a class="fb" href="https://funnelbricks.com" target="_blank" rel="noopener">Powered by <img src="img/funnelbricks.svg" alt="" width="18" height="18">Funnelbricks</a></div></footer>
<nav class="duim" aria-label="Snel contact"><a href="{TEL}">{icon('phone')}Bellen</a><a href="{WA}" target="_blank" rel="noopener">{icon('whatsapp-logo')}WhatsApp</a><a href="taxatie.html">Taxatie{icon('arrow-right')}</a></nav>
<script src="site.js?v={VER}" defer></script></body></html>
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
    "privacy": ("Privacy en cookies", "Hoe JG Mobility met je gegevens omgaat.", PRIVACY),
    "contact": ("Contact en afspraak maken", "Maak een afspraak bij JG Mobility, Arnhemseweg 10a in Barendrecht.", CONTACT),
    **{SLUG[a["id"]]: (f"{a['merk']} {a['naam']} uit {a['jaar']}", f"{a['merk']} {a['naam']}, {getal(a['km'])} km, € {getal(a['prijs'])}.", autopagina(a)) for a in TE_KOOP},
}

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
        assert h.count("<h1") == 1, f"{s}: niet precies één h1"
        for doel in re.findall(r'(?:href|src|action|poster)="(?!https?:|tel:|mailto:|#)([^"#?]+)', h):
            assert doel in {f"{x}.html" for x in html} or (ROOT / doel).exists(), f"{s}: dode link {doel}"
    assert not re.search(r"border-radius:(?!0)", CSS), "JG wil vierkante hoeken"
    for s, h in html.items():
        (ROOT / f"{s}.html").write_text(h, encoding="utf8", newline="\n")
    (ROOT / "robots.txt").write_text("User-agent: *\nDisallow: /\n", encoding="utf8", newline="\n")
    print(len(html), "pagina's gebouwd")
