const test = require('node:test'), assert = require('node:assert');
const { kentekenNetjes, berichtTekst } = require('./site.js');
test('kenteken krijgt streepjes op de juiste plek', () => {
  for (const [i, u] of [['z624hp', 'Z-624-HP'], ['HL-574-V', 'HL-574-V'], ['12abcd', '12-AB-CD'], ['1kbb00', '1-KBB-00'], ['gb001b', 'GB-001-B'], ['', ''], ['ab', 'AB']]) assert.equal(kentekenNetjes(i), u);
});
test('bericht zet elke regel onder elkaar', () => assert.equal(berichtTekst('Hoi', [['Naam', 'A'], ['Km', '1']]), 'Hoi\n\nNaam: A\nKm: 1'));
