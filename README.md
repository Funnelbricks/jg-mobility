# JG Mobility, voorproefje nieuwe website

Los voorproefje, de live site (jgmobility.nl) is niet aangepast.

- `python build.py` bouwt en controleert alle pagina's (dode links, gedachtestreepjes, leasebedragen).
- `node --test site.test.js` test de kentekenopmaak en het WhatsApp-bericht.
- `data.json` is een momentopname van de voorraad op 29-12-2026, geen koppeling met het dashboard.
- Formulieren zetten een bericht klaar voor WhatsApp of e-mail; er wordt niets naar een server gestuurd.
- De afspraakagenda volgt de regels van de live planner (morgen tot 60 dagen vooruit, niet op zondag) maar kent de agenda van Jimi niet.
- `tools/draai.py` maakt het draaiplateau: 8 studiofoto's rondom plus uitsnedes, en de contourtekst voor de footer.
- De afspraak gaat in drie stappen, met alleen hele uren. De G63-video (`video/g63.mp4`, omslag `img/g63.webp`) komt van Instagram-post DgnHYcjo4YC en staat op de site zelf, dus zonder cookies.
- Kaart en leasecalculator laden pas na toestemming (`jg-cookies` in localStorage).
- Algemene voorwaarden en disclaimer zijn een opzet en moeten voor livegang juridisch worden nagekeken.
- Privacytekst beschrijft dit voorproefje; bij livegang aanvullen met hosting, mail, database en statistieken.
