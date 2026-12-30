/** "z624hp" -> "Z-624-HP": streepje bij elke wissel tussen letters en cijfers, en vier dezelfde worden twee aan twee. */
function kentekenNetjes(ruw) {
  const s = ruw.toUpperCase().replace(/[^A-Z0-9]/g, '').slice(0, 6);
  return (s.match(/[A-Z]+|[0-9]+/g) || []).flatMap((g) => (g.length === 4 ? [g.slice(0, 2), g.slice(2)] : [g])).join('-');
}

function berichtTekst(opening, regels) {
  return [opening, '', ...regels.map(([k, v]) => `${k}: ${v}`)].join('\n');
}

/** Past een auto bij alle gekozen filters? Een leeg filter telt niet mee, `tot` is een maximum. */
function autoPast(auto, filters) {
  return filters.every(({ sleutel, waarde, tot }) => !waarde || (tot ? Number(auto[sleutel]) <= Number(waarde) : auto[sleutel] === waarde));
}

/** Minstens 10 cijfers, dus 06-nummers, vaste nummers en +31 of +32 mogen allemaal. */
function telefoonCompleet(nummer) {
  return nummer.replace(/\D/g, '').length >= 10;
}

function emailGoed(adres) {
  return /^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(adres.trim());
}

/** Zelfde aanpak als lib/foto-verkleinen.ts op de live site: 1600 pixels is ruim genoeg. Lukt het niet, dan gaat het origineel mee. */
async function verkleinFoto(bestand) {
  try {
    const bitmap = await createImageBitmap(bestand);
    const schaal = Math.min(1, 1600 / Math.max(bitmap.width, bitmap.height));
    if (schaal === 1 && bestand.size < 900000) return bestand;
    const canvas = document.createElement('canvas');
    canvas.width = Math.round(bitmap.width * schaal);
    canvas.height = Math.round(bitmap.height * schaal);
    canvas.getContext('2d').drawImage(bitmap, 0, 0, canvas.width, canvas.height);
    bitmap.close();
    const blob = await new Promise((klaar) => canvas.toBlob(klaar, 'image/jpeg', 0.82));
    if (!blob || blob.size >= bestand.size) return bestand;
    return new File([blob], `${bestand.name.replace(/\.[^.]+$/, '')}.jpg`, { type: 'image/jpeg' });
  } catch { return bestand; }
}

/** Zelfde regels als de planner op de live site: van morgen tot 60 dagen vooruit, niet op zondag. */
function dagVrij(dag, vandaag) {
  const plus = (n) => new Date(vandaag.getFullYear(), vandaag.getMonth(), vandaag.getDate() + n);
  return dag >= plus(1) && dag <= plus(60) && dag.getDay() !== 0;
}

if (typeof module !== 'undefined') module.exports = { kentekenNetjes, berichtTekst, dagVrij, autoPast, telefoonCompleet, emailGoed };

if (typeof document !== 'undefined') {
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const rustig = matchMedia('(prefers-reduced-motion:reduce)').matches;
  const query = new URLSearchParams(location.search);
  const WA = 'https://wa.me/31621331374?text=';

  // Kop: doorzichtig bovenaan de hero, weg bij omlaag scrollen, terug bij omhoog.
  const bar = $('.bar');
  new IntersectionObserver(([e]) => bar.classList.toggle('vast', !e.isIntersecting)).observe($('#wacht'));
  let vorige = 0, wacht = false;
  addEventListener('scroll', () => {
    if (wacht) return;
    wacht = true;
    requestAnimationFrame(() => {
      const y = scrollY;
      if (Math.abs(y - vorige) > 6) {
        bar.classList.toggle('weg', y > vorige && y > 140);
        vorige = y;
      }
      wacht = false;
    });
  }, { passive: true });

  // Op een telefoon is er geen hover: laat de animatie eerst zien en ga dan pas naar het aanbod.
  const wisser = $('.wisser');
  wisser.addEventListener('click', (e) => {
    if (rustig || matchMedia('(hover:hover)').matches || e.ctrlKey || e.metaKey || e.shiftKey) return;
    e.preventDefault();
    wisser.classList.add('aan');
    setTimeout(() => { location.href = wisser.href; }, 380);
  });
  addEventListener('pageshow', () => wisser.classList.remove('aan'));

  // Vensters (menu, foto's, cookies): de browser regelt focus en Escape zelf.
  document.addEventListener('click', (e) => {
    const open = e.target.closest('[data-open]');
    if (open) {
      $$('dialog[open]').forEach((d) => d.close());
      const venster = $('#' + open.dataset.open);
      // De menuknop kleurt eerst vanaf het klikpunt donker, dan schuift het menu erin.
      if (open.matches('.menuknop') && !rustig) {
        const r = open.getBoundingClientRect();
        open.style.setProperty('--x', `${e.detail ? e.clientX - r.left : r.width / 2}px`);
        open.style.setProperty('--y', `${e.detail ? e.clientY - r.top : r.height / 2}px`);
        open.classList.add('open');
        venster.addEventListener('close', () => open.classList.remove('open'), { once: true });
        setTimeout(() => { if (!venster.open) venster.showModal(); }, 320);
      } else venster.showModal();
      return;
    }
    if (e.target.closest('[data-dicht]')) { e.target.closest('dialog').close(); return; }
    if (e.target.matches('dialog')) {
      const r = e.target.getBoundingClientRect();
      if (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom) e.target.close();
    }
  });

  // Cookiekeuze: kaart en calculator laden pas na toestemming, en verdwijnen als je die intrekt.
  const JAAR = 365 * 864e5;
  const leesKeuze = () => {
    try {
      const k = JSON.parse(localStorage.getItem('jg-cookies'));
      return k && k.v === 1 && Date.now() - k.op < JAAR ? k : null;
    } catch { return null; }
  };
  const vakken = $$('[data-extern]').map((vak) => [vak, vak.firstElementChild]);
  const pasToe = (extern) => {
    vakken.forEach(([vak, uitleg]) => {
      if (!extern) { vak.replaceChildren(uitleg); return; }
      if ($('iframe', vak)) return;
      const f = document.createElement('iframe');
      Object.assign(f, { src: vak.dataset.extern, title: vak.dataset.titel, loading: 'lazy', referrerPolicy: 'no-referrer-when-downgrade', allowFullscreen: true });
      vak.replaceChildren(f);
    });
    $('[data-externe-inhoud]').checked = extern;
  };
  const kies = (extern) => {
    try { localStorage.setItem('jg-cookies', JSON.stringify({ v: 1, op: Date.now(), extern })); } catch { /* prive-venster: keuze geldt voor deze pagina */ }
    pasToe(extern);
    $('[data-cookies]').hidden = true;
    $('#cookiekeuze').close();
  };
  const eerder = leesKeuze();
  pasToe(Boolean(eerder && eerder.extern));
  $('[data-cookies]').hidden = Boolean(eerder);
  $$('[data-keuze]').forEach((b) => b.addEventListener('click', () => kies(b.dataset.keuze === 'eigen' ? $('[data-externe-inhoud]').checked : b.dataset.keuze === 'alles')));
  $$('[data-sta-toe]').forEach((b) => b.addEventListener('click', () => kies(true)));

  // Bedrijfsnaam op de zijkant van de bus: lange namen worden kleiner, zodat ze op de deur passen.
  const busveld = $('[data-busveld]');
  if (busveld) {
    const naam = $('[data-busnaam]'), invoer = $('input', busveld);
    const zetNaam = () => {
      naam.textContent = invoer.value.trim().toUpperCase() || 'JOUW NAAM';
      naam.setAttribute('font-size', 50);
      naam.setAttribute('font-size', Math.min(50, (50 * 186) / naam.getComputedTextLength()));
    };
    busveld.hidden = false;
    invoer.addEventListener('input', zetNaam);
    document.fonts.ready.then(zetNaam);
  }

  const contour = $('[data-contour]');
  $('.voet').addEventListener('pointermove', (e) => {
    const r = contour.getBoundingClientRect();
    contour.style.setProperty('--x', `${e.clientX - r.left}px`);
    contour.style.setProperty('--y', `${e.clientY - r.top}px`);
  }, { passive: true });

  const podium = $('[data-podium]');
  if (podium) {
    if (!rustig) {
      $$('[data-tel]', podium).forEach((b) => {
        const eind = Number(b.dataset.tel), cijfers = b.dataset.tel.includes('.') ? 1 : 0, t0 = performance.now() + 500;
        const tel = (t) => {
          const p = Math.min(1, Math.max(0, (t - t0) / 1400));
          b.textContent = (eind * (1 - (1 - p) ** 4)).toFixed(cijfers).replace('.', ',');
          if (p < 1) requestAnimationFrame(tel);
        };
        requestAnimationFrame(tel);
      });
    }
    // Vaste balk met prijs en proefrit: tussen het podium en de footer.
    const lijn = $('[data-kooplijn]'), zicht = new Map();
    const io = new IntersectionObserver((es) => {
      es.forEach((e) => zicht.set(e.target, e.isIntersecting));
      const aan = ![...zicht.values()].some(Boolean);
      lijn.classList.toggle('zichtbaar', aan);
      lijn.inert = !aan;
    });
    [podium, $('.voet')].forEach((el) => io.observe(el));
  }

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
    const spoor = $('.spoor', g), fotos = [...spoor.children], mini = $$('.mini button', g), teller = $('.bediening span', g), venster = g.closest('dialog');
    let nu = 0;
    const plek = (i) => fotos[i].offsetLeft - fotos[0].offsetLeft;
    const toon = (i) => spoor.scrollTo({ left: plek((i + fotos.length) % fotos.length), behavior: rustig ? 'instant' : 'smooth' });
    const zet = (i) => {
      nu = i;
      teller.textContent = `${i + 1} / ${fotos.length}`;
      mini.forEach((m, k) => (k === i ? m.setAttribute('aria-current', 'true') : m.removeAttribute('aria-current')));
      if (mini.length) mini[i].parentNode.scrollTo({ left: mini[i].offsetLeft - 150, behavior: rustig ? 'instant' : 'smooth' });
    };
    // Op een breed scherm komt de laatste foto nooit helemaal links, dus telt het einde van de balk als de laatste.
    const lees = () => {
      const x = spoor.scrollLeft, eind = x >= spoor.scrollWidth - spoor.clientWidth - 2;
      const i = eind ? fotos.length - 1 : fotos.reduce((b, _, k) => (Math.abs(plek(k) - x) < Math.abs(plek(b) - x) ? k : b), 0);
      if (i !== nu) zet(i);
    };
    zet(0);
    spoor.addEventListener('scroll', lees, { passive: true });
    $$('[data-stap]', g).forEach((b) => b.addEventListener('click', () => toon(nu + Number(b.dataset.stap))));
    mini.forEach((m, i) => m.addEventListener('click', () => toon(i)));
    (venster || g).addEventListener('keydown', (e) => { const d = { ArrowRight: 1, ArrowLeft: -1 }[e.key]; if (d) { e.preventDefault(); toon(nu + d); } });
    if (!venster) return;

    // Groot venster: scrollen bladert, klikken of de knop zoomt in, slepen schuift de vergrote foto.
    $$('[data-foto]').forEach((b) => b.addEventListener('click', () => requestAnimationFrame(() => {
      spoor.scrollTo({ left: Number(b.dataset.foto) * spoor.clientWidth, behavior: 'instant' });
      lees();
    })));
    const knop = $('[data-zoom]', g);
    const zoom = (aan, x = 0.5, y = 0.5) => {
      fotos.forEach((li, i) => li.classList.toggle('zoom', aan && i === nu));
      knop.setAttribute('aria-pressed', aan);
      knop.setAttribute('aria-label', aan ? 'Uitzoomen' : 'Inzoomen');
      const li = fotos[nu];
      if (aan) li.scrollTo({ left: x * li.scrollWidth - li.clientWidth / 2, top: y * li.scrollHeight - li.clientHeight / 2, behavior: 'instant' });
    };
    const groot = () => fotos[nu].classList.contains('zoom');
    let gesleept = false, wacht = 0;
    knop.addEventListener('click', () => zoom(!groot()));
    venster.addEventListener('close', () => zoom(false));
    spoor.addEventListener('scroll', () => { if ($('.zoom', spoor) && !groot()) zoom(false); }, { passive: true });
    spoor.addEventListener('dragstart', (e) => e.preventDefault());
    spoor.addEventListener('pointerdown', () => { gesleept = false; });
    spoor.addEventListener('pointermove', (e) => {
      if (e.pointerType !== 'mouse' || !(e.buttons & 1) || !groot()) return;
      if (Math.abs(e.movementX) + Math.abs(e.movementY) > 1) gesleept = true;
      fotos[nu].scrollBy({ left: -e.movementX, top: -e.movementY, behavior: 'instant' });
    });
    spoor.addEventListener('click', (e) => {
      if (gesleept) return;
      const r = fotos[nu].getBoundingClientRect();
      zoom(!groot(), (e.clientX - r.left) / r.width, (e.clientY - r.top) / r.height);
    });
    spoor.addEventListener('wheel', (e) => {
      if (e.ctrlKey) { e.preventDefault(); if (groot() !== e.deltaY < 0) zoom(e.deltaY < 0); return; }
      if (groot() || Math.abs(e.deltaX) > Math.abs(e.deltaY)) return;
      e.preventDefault();
      if (e.timeStamp < wacht) return;
      wacht = e.timeStamp + 450;
      toon(Math.min(fotos.length - 1, Math.max(0, nu + Math.sign(e.deltaY))));
    }, { passive: false });
  });

  $$('[data-kenteken]').forEach((k) => k.addEventListener('input', () => {
    // Midden in de tekst typen niet verstoren: alleen opmaken als de cursor achteraan staat.
    if (k.selectionStart === k.value.length) k.value = kentekenNetjes(k.value);
  }));

  // Video met eigen omslag: pas laden en afspelen na een klik.
  $$('[data-reel]').forEach((r) => {
    const v = $('video', r), knop = $('button', r);
    v.controls = false;
    knop.hidden = false;
    knop.addEventListener('click', () => { knop.hidden = true; v.controls = true; v.play().catch(() => {}); v.focus(); });
    v.addEventListener('ended', () => { v.controls = false; v.load(); knop.hidden = false; });
  });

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
        rdw.dispatchEvent(new Event('change', { bubbles: true }));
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
  $$('[data-autofilter]').forEach((blok) => {
    const velden = $$('[data-filter]', blok), autos = $$('[data-merk]', blok), wis = $('[data-wis]', blok), telling = $('.telling p', blok), meer = $('[data-meer]', blok);
    const EERST = 5;
    let alles = false;
    const filter = () => {
      const filters = velden.map((v) => ({ sleutel: v.dataset.filter, waarde: v.value, tot: 'tot' in v.dataset }));
      const passend = autos.filter((a) => autoPast(a.dataset, filters)), n = passend.length;
      // Een weggefilterde auto mag niet ongemerkt gekozen blijven.
      if (autos.some((a) => !passend.includes(a) && $('input', a).checked)) $('label:not([data-merk]) input[name=auto]', blok).checked = true;
      autos.forEach((a) => { a.hidden = !passend.includes(a) || !(alles || passend.indexOf(a) < EERST || $('input', a).checked); });
      meer.hidden = !passend.some((a) => a.hidden);
      meer.textContent = `Toon alle ${n} auto's`;
      telling.textContent = n ? `${n} ${n === 1 ? 'auto' : "auto's"} gevonden` : "Geen auto's met deze filters";
      wis.hidden = !velden.some((v) => v.value);
    };
    velden.forEach((v) => v.addEventListener('change', filter));
    wis.addEventListener('click', () => { velden.forEach((v) => { v.value = ''; }); filter(); velden[0].focus(); });
    meer.addEventListener('click', () => {
      const eerste = autos.find((a) => a.hidden && autoPast(a.dataset, velden.map((v) => ({ sleutel: v.dataset.filter, waarde: v.value, tot: 'tot' in v.dataset }))));
      alles = true;
      filter();
      $('input', eerste).focus();
    });
    $('.filters', blok).hidden = !velden.length;
    telling.hidden = false;
    filter();
  });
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

  const statussen = $$('[data-status]');
  if (statussen.length) {
    const uur = Number(new Intl.DateTimeFormat('en-GB', { hour: '2-digit', hourCycle: 'h23', timeZone: 'Europe/Amsterdam' }).format());
    statussen.forEach((s) => { s.textContent = uur >= 10 && uur < 21 ? 'Nu bereikbaar, tot 21:00' : 'Weer bereikbaar vanaf 10:00'; });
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
    const fotos = [], fotovak = $('[data-fotos]', f), MAX_FOTOS = 30;
    let bezig = 0;
    if (fotovak) {
      const kies = $('input', fotovak), lijst = $('.fotolijst', fotovak), stand = $('.fotostand', fotovak);
      const teken = (melding = '') => {
        lijst.replaceChildren(...fotos.map((foto, i) => {
          const li = document.createElement('li'), img = document.createElement('img'), weg = document.createElement('button');
          img.src = foto.url; img.alt = `Foto ${i + 1}: ${foto.bestand.name}`;
          weg.type = 'button'; weg.textContent = '×'; weg.setAttribute('aria-label', `Verwijder foto ${i + 1}`);
          weg.addEventListener('click', () => { URL.revokeObjectURL(foto.url); fotos.splice(fotos.indexOf(foto), 1); teken(); kies.focus(); });
          li.append(img, weg);
          return li;
        }));
        stand.textContent = [bezig ? "Foto's worden klaargemaakt…" : fotos.length ? `${fotos.length} van maximaal ${MAX_FOTOS} foto's toegevoegd.` : '', melding].filter(Boolean).join(' ');
      };
      kies.addEventListener('change', async () => {
        const gekozenFotos = [...kies.files], goed = gekozenFotos.filter((b) => /^image\/(jpeg|png|webp)$/.test(b.type));
        kies.value = '';
        let teveel = 0;
        bezig += 1;
        teken();
        for (const b of goed) {
          if (fotos.length >= MAX_FOTOS) { teveel += 1; continue; }
          const bestand = await verkleinFoto(b);
          if (fotos.length >= MAX_FOTOS) { teveel += 1; continue; }
          fotos.push({ bestand, url: URL.createObjectURL(bestand) });
        }
        bezig -= 1;
        const fout_ = gekozenFotos.length - goed.length;
        teken([teveel && `${teveel} niet toegevoegd: het maximum is ${MAX_FOTOS}.`, fout_ && `${fout_} overgeslagen: alleen JPG, PNG of WebP.`].filter(Boolean).join(' '));
      });
    }
    // De site heeft hier geen server. Foto's gaan via het deelvenster van het apparaat, dat er hooguit 10 per keer aanneemt.
    const zetDeel = (titel) => {
      const deel = $('[data-deel]', klaar), knop = $('button', deel), uitleg = $('p', deel);
      deel.hidden = !fotos.length;
      if (!fotos.length) return;
      const kan = navigator.canShare && navigator.canShare({ files: [fotos[0].bestand] });
      knop.hidden = !kan;
      uitleg.textContent = kan
        ? 'Verstuur eerst je aanvraag hierboven. Deel daarna je foto\'s in hetzelfde WhatsApp-gesprek, of mail ze naar info@jgmobility.nl.'
        : `Je foto's gaan op dit apparaat niet vanzelf mee. Voeg ze toe in WhatsApp of in je e-mail, nadat je hierboven op versturen hebt geklikt.`;
      let gedeeld = 0;
      const label = () => {
        const tot = Math.min(gedeeld + 10, fotos.length);
        knop.disabled = gedeeld >= fotos.length;
        $('span', knop).textContent = knop.disabled ? "Alle foto's gedeeld" : fotos.length > 10 ? `Deel foto ${gedeeld + 1} t/m ${tot}` : "Deel je foto's";
      };
      knop.onclick = async () => {
        const groep = fotos.slice(gedeeld, gedeeld + 10).map((x) => x.bestand);
        try { await navigator.share({ files: groep, title: titel }); gedeeld += groep.length; label(); } catch (e) {
          if (e.name !== 'AbortError') uitleg.textContent = "Delen lukte niet. Voeg je foto's zelf toe in WhatsApp of in je e-mail.";
        }
      };
      label();
    };
    const antwoorden = () => {
      const regels = $$('[data-label]', f).filter((v) => !v.matches(':disabled') && gekozen(v)).map((v) => [v.dataset.label, v.dataset.tekst || v.value.trim()]);
      const k = regels.findIndex(([naam]) => naam === 'Kenteken');
      if (gevonden && k >= 0) regels.splice(k + 1, 0, ['Auto', gevonden]);
      if (fotos.length) regels.push(["Foto's", `${fotos.length} ${fotos.length === 1 ? 'foto' : "foto's"}, stuur ik mee`]);
      return regels;
    };
    if (bon) {
      const bij = () => vulLijst(bon, antwoorden().filter(([k]) => !['Naam', 'Telefoon', 'E-mail'].includes(k)));
      f.addEventListener('stap', bij);
      f.addEventListener('change', bij);
      bij();
    }
    f.addEventListener('input', (e) => { if (e.target.value.trim()) e.target.removeAttribute('aria-invalid'); });
    // Meldt wat er nog leeg is binnen `deel` en zet de cursor daar. Geeft true als alles klopt.
    const compleet = (deel) => {
      const gehad = new Set();
      const leeg = $$('[required],[type=email]', deel).filter((v) => {
        if (v.matches(':disabled') || gehad.has(v.name)) return false;
        gehad.add(v.name);
        const mis = v.type === 'radio' ? !$$('input', f).some((r) => r.name === v.name && r.checked) : v.type === 'tel' ? !telefoonCompleet(v.value) : v.type === 'email' ? Boolean(v.value.trim()) && !emailGoed(v.value) : !v.value.trim();
        if (v.type !== 'radio') v.setAttribute('aria-invalid', mis);
        return mis;
      });
      fout.hidden = !leeg.length;
      if (!leeg.length) return true;
      fout.textContent = `Vul nog in: ${leeg.map((v) => (v.type === 'tel' ? 'volledig telefoonnummer' : v.type === 'email' ? 'geldig e-mailadres' : v.dataset.label.toLowerCase())).join(', ')}.`;
      const eerste = leeg.find((v) => v.offsetParent) || leeg[0];
      eerste.focus({ preventScroll: true });
      eerste.closest('fieldset').scrollIntoView({ block: 'nearest' });
      return false;
    };

    // Stap voor stap: steeds één blok in beeld. Zonder JavaScript staat alles gewoon onder elkaar.
    const blokken = $$('[data-stap-blok]', f);
    let bijStap = 0, verder;
    if (blokken.length) {
      const knoppen = blokken.map((b, i) => {
        const li = document.createElement('li'), k = document.createElement('button');
        k.type = 'button';
        k.textContent = `${i + 1}. ${b.dataset.stapBlok}`;
        k.addEventListener('click', () => naar(i));
        li.append(k);
        $('[data-voortgang]', f).append(li);
        return k;
      });
      const naar = (n, focus = true) => {
        bijStap = n;
        blokken.forEach((b, i) => { b.hidden = i !== n; });
        knoppen.forEach((k, i) => {
          k.disabled = i > n;
          k.className = i < n ? 'gehad' : '';
          if (i === n) k.setAttribute('aria-current', 'step'); else k.removeAttribute('aria-current');
        });
        $('[data-bon]', f).hidden = n === 0;
        fout.hidden = true;
        f.dispatchEvent(new Event('stap'));
        if (!focus) return;
        blokken[n].focus({ preventScroll: true });
        const top = f.getBoundingClientRect().top;
        if (top < 0 || top > innerHeight / 2) f.scrollIntoView({ block: 'start' });
      };
      verder = () => { if (compleet(blokken[bijStap])) naar(bijStap + 1); };
      $$('[data-verder]', f).forEach((b) => b.addEventListener('click', verder));
      $$('[data-terug]', f).forEach((b) => b.addEventListener('click', () => naar(bijStap - 1)));
      // Wie van een autopagina komt, heeft de auto al gekozen.
      naar(auto ? 1 : 0, false);
    }

    f.addEventListener('submit', (e) => {
      e.preventDefault();
      // Enter in een eerdere stap betekent verder, niet versturen.
      if (blokken.length && bijStap < blokken.length - 1) { verder(); return; }
      if (!compleet(f)) return;
      if (bezig) { fout.textContent = "Je foto's worden nog klaargemaakt. Probeer het zo nog eens."; fout.hidden = false; return; }
      const regels = antwoorden(), tekst = berichtTekst(f.dataset.aanvraag, regels);
      const wa = WA + encodeURIComponent(tekst);
      const mail = `mailto:info@jgmobility.nl?subject=${encodeURIComponent('Bericht via de website')}&body=${encodeURIComponent(tekst.replace(/\n/g, '\r\n'))}`;
      if ('direct' in f.dataset) {
        const viaMail = e.submitter && e.submitter.dataset.via === 'mail';
        if (viaMail) location.href = mail; else window.open(wa, '_blank', 'noopener');
        $('[data-na]', f).textContent = `${viaMail ? 'Je mailprogramma' : 'WhatsApp'} opent met je afspraak. Druk daar op verzenden, dan bevestigt Jimi hem. Gaat er niets open? Bel +31 6 21331374.`;
        return;
      }
      vulLijst($('dl', klaar), regels);
      $('[data-wa]', klaar).href = wa;
      $('[data-mail]', klaar).href = mail;
      zetDeel(`Foto's bij aanvraag ${(regels.find(([k]) => k === 'Kenteken') || ['', ''])[1]}`.trim());
      f.hidden = true; klaar.hidden = false;
      klaar.focus({ preventScroll: true });
      klaar.scrollIntoView({ block: 'center' });
    });
    if (klaar) $('[data-aanpassen]', klaar).addEventListener('click', () => { klaar.hidden = true; f.hidden = false; f.scrollIntoView({ block: 'start' }); });
  });
}
