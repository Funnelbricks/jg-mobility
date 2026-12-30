const test = require('node:test'), assert = require('node:assert');
const { kentekenNetjes, berichtTekst, dagVrij, autoPast, telefoonCompleet, emailGoed } = require('./site.js');
test('kenteken krijgt streepjes op de juiste plek', () => {
  for (const [i, u] of [['z624hp', 'Z-624-HP'], ['HL-574-V', 'HL-574-V'], ['12abcd', '12-AB-CD'], ['1kbb00', '1-KBB-00'], ['gb001b', 'GB-001-B'], ['', ''], ['ab', 'AB']]) assert.equal(kentekenNetjes(i), u);
});
test('bericht zet elke regel onder elkaar', () => assert.equal(berichtTekst('Hoi', [['Naam', 'A'], ['Km', '1']]), 'Hoi\n\nNaam: A\nKm: 1'));
test('afspraak kan van morgen tot 60 dagen vooruit, nooit op zondag', () => {
  const nu = new Date(2026, 11, 29, 15), dag = (n) => new Date(2026, 11, 29 + n);
  assert.deepEqual([0, 1, 5, 6, 60, 61].map((n) => dagVrij(dag(n), nu)), [false, true, false, true, true, false]);
});
test('autofilter combineert merk en maximum, en leeg telt niet mee', () => {
  const seat = { merk: 'Seat', prijs: '5950', km: '201578' };
  const past = (merk, prijs) => autoPast(seat, [{ sleutel: 'merk', waarde: merk }, { sleutel: 'prijs', waarde: prijs, tot: true }]);
  assert.deepEqual([past('', ''), past('Seat', '10000'), past('Fiat', ''), past('Seat', '5000'), past('', '5950')], [true, true, false, false, true]);
});
test('telefoonnummer moet compleet zijn', () => {
  assert.deepEqual(['0612345678', '+31 6 12345678', '010-1234567', '', '06', 'geen nummer'].map(telefoonCompleet), [true, true, true, false, false, false]);
});
test('e-mailadres heeft een apenstaart en een punt', () => {
  assert.deepEqual(['a@b.nl', ' jan.de.wit@bedrijf.com ', 'a@b', 'a b@c.nl', 'geen'].map(emailGoed), [true, true, false, false, false]);
});
