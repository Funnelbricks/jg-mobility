/** "z624hp" -> "Z-624-HP": streepje bij elke wissel tussen letters en cijfers, en vier dezelfde worden twee aan twee. */
function kentekenNetjes(ruw) {
  const s = ruw.toUpperCase().replace(/[^A-Z0-9]/g, '').slice(0, 6);
  return (s.match(/[A-Z]+|[0-9]+/g) || []).flatMap((g) => (g.length === 4 ? [g.slice(0, 2), g.slice(2)] : [g])).join('-');
}

function berichtTekst(opening, regels) {
  return [opening, '', ...regels.map(([k, v]) => `${k}: ${v}`)].join('\n');
}

/** Zelfde regels als de planner op de live site: van morgen tot 60 dagen vooruit, niet op zondag. */
function dagVrij(dag, vandaag) {
  const plus = (n) => new Date(vandaag.getFullYear(), vandaag.getMonth(), vandaag.getDate() + n);
  return dag >= plus(1) && dag <= plus(60) && dag.getDay() !== 0;
}

if (typeof module !== 'undefined') module.exports = { kentekenNetjes, berichtTekst, dagVrij };

if (typeof document !== 'undefined') {
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const rustig = matchMedia('(prefers-reduced-motion:reduce)').matches;
  const query = new URLSearchParams(location.search);
  const WA = 'https://wa.me/31621331374?text=';

  // Kop: doorzichtig bovenaan de hero, weg bij omlaag scrollen, terug bij omhoog.
  const bar = $('.bar'), burger = $('.burger');
  new IntersectionObserver(([e]) => bar.classList.toggle('vast', !e.isIntersecting)).observe($('#wacht'));
  let vorige = 0, wacht = false;
  addEventListener('scroll', () => {
    if (wacht) return;
    wacht = true;
    requestAnimationFrame(() => {
      const y = scrollY;
      if (Math.abs(y - vorige) > 6) {
        bar.classList.toggle('weg', y > vorige && y > 140 && !bar.classList.contains('open'));
        vorige = y;
      }
      wacht = false;
    });
  }, { passive: true });
  const menu = (open) => {
    bar.classList.toggle('open', open);
    burger.setAttribute('aria-expanded', open);
    document.body.style.overflow = open ? 'hidden' : '';
  };
  burger.addEventListener('click', () => menu(!bar.classList.contains('open')));
  $('#menu').addEventListener('click', (e) => e.target.closest('a') && menu(false));
  addEventListener('keydown', (e) => { if (e.key === 'Escape' && bar.classList.contains('open')) { menu(false); burger.focus(); } });

  // Hero-video: telefoon krijgt het staande bestand, en wie rust wil krijgt alleen het beeld.
  const video = $('[data-hero]');
  if (video) {
    const mobiel = innerWidth < 760;
    if (mobiel) video.poster = 'img/hero-m.jpg';
    if (!rustig) {
      video.muted = true;
      video.src = mobiel ? 'video/hero-m.mp4' : 'video/hero.mp4';
      const speel = () => video.paused && video.play().catch(() => {});
      speel();
      // iOS in spaarstand start pas na een aanraking.
      addEventListener('touchstart', speel, { passive: true, once: true });
    }
  }

  $$('[data-tabs]').forEach((t) => {
    const tabs = $$('[role=tab]', t);
    const kies = (tab) => tabs.forEach((x) => {
      const aan = x === tab;
      x.setAttribute('aria-selected', aan);
      x.tabIndex = aan ? 0 : -1;
      $('#' + x.getAttribute('aria-controls')).hidden = !aan;
    });
    tabs.forEach((tab, i) => {
      tab.addEventListener('click', () => kies(tab));
      tab.addEventListener('keydown', (e) => {
        const d = { ArrowDown: 1, ArrowRight: 1, ArrowUp: -1, ArrowLeft: -1 }[e.key];
        if (!d) return;
        e.preventDefault();
        const n = tabs[(i + d + tabs.length) % tabs.length];
        kies(n);
        n.focus();
      });
    });
  });

  // Verkochte auto's schuiven rustig door, eindeloos, en stoppen zodra iemand ze aanraakt.
  $$('[data-strip]').forEach((s) => {
    if (rustig) return;
    const echt = [...s.children];
    echt.forEach((k) => { const c = k.cloneNode(true); c.setAttribute('aria-hidden', 'true'); s.append(c); });
    let stil = false, zicht = false;
    ['pointerenter', 'touchstart'].forEach((e) => s.addEventListener(e, () => { stil = true; }, { passive: true }));
    s.addEventListener('pointerleave', () => { stil = false; });
    s.addEventListener('touchend', () => setTimeout(() => { stil = false; }, 6000), { passive: true });
    new IntersectionObserver(([e]) => { zicht = e.isIntersecting; }).observe(s);
    setInterval(() => {
      if (stil || !zicht || document.hidden) return;
      const lus = s.children[echt.length].offsetLeft - echt[0].offsetLeft;
      if (s.scrollLeft >= lus) s.scrollTo({ left: s.scrollLeft - lus, behavior: 'instant' });
      s.scrollBy({ left: echt[1].offsetLeft - echt[0].offsetLeft, behavior: 'smooth' });
    }, 3500);
  });

  $$('[data-galerij]').forEach((g) => {
    const spoor = $('.spoor', g), mini = $$('.mini button', g), teller = $('.bediening span', g);
    let nu = 0;
    const toon = (i) => spoor.scrollTo({ left: ((i + mini.length) % mini.length) * spoor.clientWidth, behavior: rustig ? 'instant' : 'smooth' });
    const zet = (i) => {
      nu = i;
      teller.textContent = `${i + 1} / ${mini.length}`;
      mini.forEach((m, k) => (k === i ? m.setAttribute('aria-current', 'true') : m.removeAttribute('aria-current')));
      mini[i].parentNode.scrollTo({ left: mini[i].offsetLeft - 150, behavior: rustig ? 'instant' : 'smooth' });
    };
    const io = new IntersectionObserver((es) => es.forEach((e) => e.isIntersecting && zet([...spoor.children].indexOf(e.target))), { root: spoor, threshold: 0.6 });
    [...spoor.children].forEach((li) => io.observe(li));
    $$('[data-stap]', g).forEach((b) => b.addEventListener('click', () => toon(nu + Number(b.dataset.stap))));
    mini.forEach((m, i) => m.addEventListener('click', () => toon(i)));
  });

  $$('[data-kenteken]').forEach((k) => k.addEventListener('input', () => {
    // Midden in de tekst typen niet verstoren: alleen opmaken als de cursor achteraan staat.
    if (k.selectionStart === k.value.length) k.value = kentekenNetjes(k.value);
  }));

  // Kenteken opzoeken bij de RDW (open data, geen sleutel nodig).
  const rdw = $('[data-rdw]');
  let gevonden = '';
  if (rdw) {
    const uit = $('[data-rdw-uit]'), start = uit.textContent;
    let beurt = 0, timer;
    const zeg = (vet, tekst) => {
      uit.replaceChildren();
      if (vet) { const b = document.createElement('b'); b.textContent = vet; uit.append(b); }
      uit.append(tekst);
    };
    const zoek = async () => {
      const mijn = ++beurt, k = rdw.value.replace(/[^A-Z0-9]/gi, '').toUpperCase();
      gevonden = '';
      if (k.length !== 6) { zeg('', start); return; }
      zeg('', 'Even zoeken bij de RDW...');
      try {
        const haal = async (set) => {
          const r = await fetch(`https://opendata.rdw.nl/resource/${set}.json?kenteken=${k}`, { signal: AbortSignal.timeout(8000) });
          if (!r.ok) throw new Error(r.status);
          return r.json();
        };
        const [[v], brandstof] = await Promise.all([haal('m9d7-ebf2'), haal('8ys7-d773').catch(() => [])]);
        if (mijn !== beurt) return;
        if (!v) { zeg('Niet gevonden', 'Controleer je kenteken. Klopt het, dan kun je gewoon verder.'); return; }
        const klein = (t = '') => t.toLowerCase();
        const naam = (t = '') => (t.length <= 3 ? t : klein(t).replace(/(^|[\s-])[a-z]/g, (c) => c.toUpperCase()));
        const model = (v.handelsbenaming || '').replace(new RegExp(`^${v.merk}\\s+`, 'i'), '');
        gevonden = `${naam(v.merk)} ${model}`.trim();
        const jaar = (v.datum_eerste_toelating || '').slice(0, 4), a = v.vervaldatum_apk;
        const extra = [jaar, klein(v.eerste_kleur), brandstof.map((b) => klein(b.brandstof_omschrijving)).join(' en '),
          a && `APK tot ${a.slice(6, 8)}-${a.slice(4, 6)}-${a.slice(0, 4)}`].filter((x) => x && x !== 'n.v.t.' && x !== 'niet geregistreerd');
        zeg(gevonden, extra.join(', '));
        if (jaar) gevonden += ` uit ${jaar}`;
      } catch {
        if (mijn === beurt) zeg('', 'De RDW reageert nu niet. Je kunt gewoon verder, wij zoeken je auto op.');
      }
    };
    rdw.addEventListener('input', () => { clearTimeout(timer); beurt++; gevonden = ''; timer = setTimeout(zoek, 450); });
    if (query.get('kenteken')) { rdw.value = kentekenNetjes(query.get('kenteken')); zoek(); }
  }
  const route = $$('input[name=route][type=radio]').find((r) => r.value === query.get('route'));
  if (route) route.checked = true;
  const auto = $$('input[name=auto]').find((r) => r.id === 'auto-' + query.get('auto'));
  if (auto) auto.checked = true;
  const model = $('#model');
  if (model && query.get('model')) model.value = query.get('model').slice(0, 60);

  // Agenda: alle maanden staan klaar, je bladert er alleen doorheen. Zo blijft je keuze staan.
  $$('[data-kalender]').forEach((k) => {
    const nu = new Date(), maanden = [], aantal = [];
    const el = (naam, klas, tekst = '') => { const e = document.createElement(naam); e.className = klas; e.textContent = tekst; return e; };
    for (let m = 0; m < 3; m++) {
      const blok = el('div', 'maand');
      const eerste = new Date(nu.getFullYear(), nu.getMonth() + m, 1);
      blok.setAttribute('role', 'group');
      blok.setAttribute('aria-label', eerste.toLocaleDateString('nl-NL', { month: 'long', year: 'numeric' }));
      let vrij = 0;
      for (let d = new Date(eerste); d.getMonth() === eerste.getMonth(); d.setDate(d.getDate() + 1)) {
        const label = el('label', ''), r = document.createElement('input');
        const voluit = d.toLocaleDateString('nl-NL', { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' });
        Object.assign(r, { type: 'radio', name: 'dag', value: voluit, disabled: !dagVrij(d, nu) });
        r.required = !r.disabled;
        r.dataset.label = 'Dag';
        r.setAttribute('aria-label', voluit);
        if (!r.disabled) vrij++;
        if (d.getDate() === 1) label.style.gridColumnStart = ((d.getDay() + 6) % 7) + 1;
        label.append(r, el('span', '', d.getDate()));
        blok.append(label);
      }
      if (vrij) { maanden.push(blok); aantal.push(vrij); }
    }
    const kop = el('div', 'maandkop'), titel = el('b', ''), knoppen = el('div', ''), week = el('div', 'weekdagen');
    titel.setAttribute('aria-live', 'polite');
    week.setAttribute('aria-hidden', 'true');
    ['ma', 'di', 'wo', 'do', 'vr', 'za', 'zo'].forEach((w) => week.append(el('span', '', w)));
    let nummer = 0;
    const pijlen = [['Vorige maand', -1, '\u2039'], ['Volgende maand', 1, '\u203a']].map(([naam, stap, teken]) => {
      const b = el('button', '', teken);
      b.type = 'button';
      b.setAttribute('aria-label', naam);
      b.addEventListener('click', () => toon(nummer + stap));
      return b;
    });
    const toon = (n) => {
      nummer = n;
      maanden.forEach((b, i) => { b.hidden = i !== n; });
      titel.textContent = maanden[n].getAttribute('aria-label');
      pijlen[0].disabled = n === 0;
      pijlen[1].disabled = n === maanden.length - 1;
    };
    knoppen.append(...pijlen);
    kop.append(titel, knoppen);
    k.replaceChildren(kop, week, ...maanden);
    // Eind van de maand: begin bij de volgende, terugbladeren kan.
    toon(aantal[0] < 4 ? 1 : 0);
  });

  // Vragen die alleen bij een bepaald soort afspraak horen.
  const soorten = $$('input[name=soort]');
  const perSoort = () => {
    const nu = soorten.find((r) => r.checked).value;
    $$('[data-bij]').forEach((v) => { v.hidden = v.disabled = !v.dataset.bij.split(' ').includes(nu); });
  };
  if (soorten.length) {
    const vraag = soorten.find((r) => r.value === query.get('soort'));
    if (vraag) vraag.checked = true;
    soorten.forEach((r) => r.addEventListener('change', perSoort));
    perSoort();
  }

  const status = $('[data-status]');
  if (status) {
    const uur = Number(new Intl.DateTimeFormat('en-GB', { hour: '2-digit', hourCycle: 'h23', timeZone: 'Europe/Amsterdam' }).format());
    status.textContent = uur >= 10 && uur < 21 ? 'Nu bereikbaar, tot 21:00' : 'Weer bereikbaar vanaf 10:00';
  }
  $$('[data-kopieer]').forEach((b) => b.addEventListener('click', async () => {
    const eerst = b.textContent;
    try { await navigator.clipboard.writeText(b.dataset.kopieer); b.textContent = 'Adres gekopieerd'; } catch { b.textContent = 'Kopiëren lukte niet'; }
    setTimeout(() => { b.textContent = eerst; }, 2500);
  }));

  // Eén afhandeling voor alle formulieren: controleren, samenvatten, klaarzetten voor WhatsApp of e-mail.
  const vulLijst = (dl, regels) => dl.replaceChildren(...regels.map(([k, v]) => {
    const d = document.createElement('div'), dt = document.createElement('dt'), dd = document.createElement('dd');
    dt.textContent = k; dd.textContent = v; d.append(dt, dd);
    return d;
  }));
  $$('[data-aanvraag]').forEach((f) => {
    const klaar = f.parentNode.querySelector('[data-klaar]'), fout = $('.fout', f);
    const bon = $('[data-bon] dl', f.closest('section'));
    const gekozen = (v) => (v.type === 'radio' ? v.checked : v.value.trim());
    const antwoorden = () => {
      const regels = $$('[data-label]', f).filter((v) => !v.matches(':disabled') && gekozen(v)).map((v) => [v.dataset.label, v.dataset.tekst || v.value.trim()]);
      const k = regels.findIndex(([naam]) => naam === 'Kenteken');
      if (gevonden && k >= 0) regels.splice(k + 1, 0, ['Auto', gevonden]);
      return regels;
    };
    if (bon) {
      const bij = () => vulLijst(bon, antwoorden().filter(([k]) => !['Naam', 'Telefoon'].includes(k)));
      f.addEventListener('change', bij);
      bij();
    }
    f.addEventListener('submit', (e) => {
      e.preventDefault();
      const gehad = new Set();
      const leeg = $$('[required]', f).filter((v) => {
        if (v.matches(':disabled') || gehad.has(v.name)) return false;
        gehad.add(v.name);
        const mis = v.type === 'radio' ? !$$('input', f).some((r) => r.name === v.name && r.checked) : !v.value.trim();
        if (v.type !== 'radio') v.setAttribute('aria-invalid', mis);
        return mis;
      });
      fout.hidden = !leeg.length;
      if (leeg.length) {
        fout.textContent = `Vul nog in: ${leeg.map((v) => v.dataset.label.toLowerCase()).join(', ')}.`;
        leeg[0].focus({ preventScroll: true });
        leeg[0].closest('fieldset').scrollIntoView({ block: 'center' });
        return;
      }
      const regels = antwoorden(), tekst = berichtTekst(f.dataset.aanvraag, regels);
      vulLijst($('dl', klaar), regels);
      $('[data-wa]', klaar).href = WA + encodeURIComponent(tekst);
      $('[data-mail]', klaar).href = `mailto:info@jgmobility.nl?subject=${encodeURIComponent('Bericht via de website')}&body=${encodeURIComponent(tekst.replace(/\n/g, '\r\n'))}`;
      f.hidden = true; klaar.hidden = false;
      klaar.focus({ preventScroll: true });
      klaar.scrollIntoView({ block: 'center' });
    });
    $('.tekst', klaar).addEventListener('click', () => { klaar.hidden = true; f.hidden = false; f.scrollIntoView({ block: 'start' }); });
  });
}
