// Original score, synthesised from timeline.json. usage: ENGINE=<animation-studio>/engine node song.js out.wav
const path = require('path'), E = process.env.ENGINE;
const { SR, Bus, reverb, pingpong } = require(E + '/audio/dsp'), I = require(E + '/audio/instruments'), MIX = require(E + '/audio/mix');
const { m, makeClock } = require(E + '/music.js');
const TL = require('./timeline.json'), D = TL.duration, N = Math.ceil(D * SR), clock = makeClock({ bpm: TL.bpm, offset: 0 }), T = clock.T, B = clock.BEAT;
const b = () => new Bus(N), S = { drums: b(), bass: b(), pad: b(), lead: b(), pluck: b(), fx: b() }, vb = b(), dl = b();
const st = (bus, x, t, g, v = 0) => { bus.addStereo(x.L, x.R, t, g); if (v) vb.addStereo(x.L, x.R, t, v); };
const mo = (bus, x, t, g, p = 0, v = 0) => { bus.addMono(x, t, g, p); if (v) vb.addMono(x, t, v); };
// one chord per bar, 34 bars, D major pentatonic home; minor for 1757 - 1952
const CH = { D: ['D3', 'A3', 'D4', 'F#4'], G: ['G2', 'B3', 'D4', 'G4'], A: ['A2', 'A3', 'C#4', 'E4'], Bm: ['B2', 'B3', 'D4', 'F#4'], Em: ['E3', 'G3', 'B3', 'E4'], Fm: ['F#2', 'A3', 'C#4', 'F#4'], Dm: ['D3', 'A3', 'D4', 'F4'], Bb: ['Bb2', 'Bb3', 'D4', 'F4'], Gm: ['G2', 'Bb3', 'D4', 'G4'] };
const prog = 'D D G | D Bm G A | D G A D | G D A D | Bm G A A | Bm Em Fm Bm | Dm Bb Gm Dm | Bm G Em Bm | Bm Bm A D G | D G A D | G A D'.replace(/\|/g, '').split(/\s+/);
// melodies were written in 3-bar eras; the narrated cut gives each era a 4th bar to breathe
const nb = (q) => q < 3 ? q : q < 24 ? 3 + 4 * Math.floor((q - 3) / 3) + (q - 3) % 3 : q;
prog.forEach((c, i) => {
  const n = CH[c].map(m), t = T(i), dur = 2.5, dark = i >= 19 && i < 34, big = i >= 34 && i < 40;
  n.forEach((k, j) => { st(S.pad, I.padNote(k, dur, { cutoff: dark ? 750 : big ? 2200 : 1300, attack: .35, release: 1.2 }), t, .08); if (j) st(S.pad, I.strings(k + (big ? 12 : 0), dur, { attack: .3, release: .9, bright: big ? .8 : .45 }), t, big ? .06 : .035, .02); });
  if (!dark && i > 2) n.slice(1).forEach((k) => st(S.pad, I.harmonium(k, dur * .95, { attack: .1, bright: .8 }), t, .025));
  if (i > 2 && !(i >= 27 && i < 31)) mo(S.bass, I.bass(n[0] - (n[0] > 47 ? 12 : 0), dur * .7, { bright: .3, sub: .8 }), t, .45);
  // ektara / dotara-like plucked figure
  if (!(i >= 23 && i < 34) && i < 42) [0, 3, 4, 6, 7].forEach((s, q) => mo(S.pluck, I.guitar(n[[1, 3, 2, 3, 2][q]] + 12, .8, { bright: .6, seed: i * 9 + q }), t + s * B / 2, .3, q % 2 ? .35 : -.35, .07));
  else if (i < 42) [0, 4].forEach((s, q) => mo(S.pluck, I.guitar(n[1 + q], 1.4, { bright: .35, seed: i + q }), t + s * B / 2, .3, 0, .1));
});
// melody: [bar, eighth, length, note]. Reed for the river song, solo strings for 1952
const mel = [[1, 0, 3, 'A4'], [1, 3, 1, 'B4'], [1, 4, 4, 'D5'], [2, 0, 2, 'B4'], [2, 2, 2, 'A4'], [2, 4, 4, 'G4'],
  [3, 0, 3, 'F#4'], [3, 3, 1, 'A4'], [3, 4, 4, 'B4'], [4, 0, 2, 'D5'], [4, 2, 2, 'B4'], [4, 4, 4, 'F#4'], [5, 0, 2, 'G4'], [5, 2, 2, 'B4'], [5, 4, 4, 'A4'],
  [6, 0, 3, 'A4'], [6, 3, 1, 'B4'], [6, 4, 4, 'D5'], [7, 0, 2, 'E5'], [7, 2, 2, 'D5'], [7, 4, 4, 'B4'], [8, 0, 6, 'A4'],
  [9, 0, 2, 'B4'], [9, 2, 2, 'D5'], [9, 4, 4, 'E5'], [10, 0, 3, 'F#5'], [10, 3, 1, 'E5'], [10, 4, 4, 'D5'], [11, 0, 2, 'E5'], [11, 2, 2, 'C#5'], [11, 4, 4, 'A4'],
  [12, 0, 3, 'F#5'], [12, 3, 1, 'E5'], [12, 4, 4, 'D5'], [13, 0, 2, 'B4'], [13, 2, 2, 'D5'], [13, 4, 4, 'E5'], [14, 0, 6, 'C#5'],
  [34, 0, 3, 'F#5'], [34, 3, 1, 'G5'], [34, 4, 4, 'A5'], [35, 0, 2, 'B5'], [35, 2, 2, 'A5'], [35, 4, 4, 'G5'],
  [36, 0, 3, 'A5'], [36, 3, 1, 'B5'], [36, 4, 4, 'A5'], [37, 0, 2, 'G5'], [37, 2, 2, 'F#5'], [37, 4, 4, 'D5'], [38, 0, 2, 'E5'], [38, 2, 2, 'F#5'], [38, 4, 4, 'E5'], [39, 0, 6, 'D5'],
  [40, 0, 2, 'D5'], [40, 2, 2, 'B4'], [40, 4, 4, 'G4'], [41, 0, 2, 'A4'], [41, 2, 2, 'B4'], [41, 4, 4, 'C#5'], [42, 0, 7, 'D5']];
for (const [q, e, l, n] of mel) { const t = T(nb(q)) + e * B / 2, d = l * B / 2, big = q >= 34 && q < 40; st(S.lead, I.harmonium(m(n), d * .97, { attack: .03, bright: 1.2 }), t, .1, .05); mo(S.lead, I.guitar(m(n), d + .5, { bright: .5, seed: q * 8 + e }), t, .4, .1, .12); if (big) st(S.lead, I.strings(m(n) + 0, d, { attack: .06, release: .3, bright: 1 }), t, .11, .05); }
const sad = [[15, 0, 4, 'F#4'], [15, 4, 4, 'D4'], [16, 0, 6, 'E4'], [17, 0, 4, 'F#4'], [17, 4, 4, 'C#4'], [18, 0, 4, 'F4'], [18, 4, 4, 'D4'], [19, 0, 6, 'Bb3'], [20, 0, 4, 'D4'], [20, 4, 4, 'G4'], [21, 0, 3, 'F#4'], [21, 3, 1, 'E4'], [21, 4, 4, 'D4'], [22, 0, 3, 'B4'], [22, 3, 1, 'A4'], [22, 4, 4, 'G4'], [23, 0, 7, 'E4']];
for (const [q, e, l, n] of sad) { const t = T(nb(q)) + e * B / 2, d = l * B / 2; st(S.lead, I.strings(m(n), d, { attack: .15, release: .5, bright: .7 }), t, .16, .09); if (q > 20) mo(S.lead, I.musicBox(m(n) + 12), t, .16, .2, .14); }
// tabla keherwa for the river journey, dhol for the victory
const pat = ['dha', 'ge', 'na', 'tin', 'na', 'ka', 'dha', 'na'];
clock.eachStep(3, 19, 8, (t, q, s) => mo(S.drums, I.tabla(pat[s], { midi: 62, seed: q * 8 + s }), t, s === 0 ? .6 : .4, .12, .04));
clock.eachStep(34, 41, 8, (t, q, s) => { mo(S.drums, I.tabla(pat[s], { midi: 62, seed: q * 8 + s }), t, .45, .15, .04); if (q < 40) mo(S.drums, I.dhol('B.tDtBt.'[s] === 'B' ? 'both' : 'B.tDtBt.'[s] === 'D' ? 'dagga' : 'tilli', { seed: s }), t, 'B.tDtBt.'[s] === '.' ? 0 : s ? .3 : .6, -.1, .03); });
// 1757 cannon (same times as the smoke), 1952 near-silence, 1971 pulse into victory
for (let i = 0; i < 4; i++) { const t = 47.5 + (2.5 + i * .625) * 4 / 3 - .01; mo(S.fx, I.thud(52, .28), t, .8, i * .15 - .1, .3); mo(S.fx, I.noiseSweep(.7, 1500, 120, { q: .7, pink: true, shape: (x) => (1 - x) ** 3 }), t, .5, i * .15 - .1, .15); }
for (let q = 19; q < 27; q++) mo(S.fx, I.timpani(m(CH[prog[q]][0]) - (q > 22 ? 0 : 12) + 12, { decay: 1.4 }), T(q), .4, 0, .15);
clock.eachStep(31, 34, 8, (t, q, s) => { if (s % 2 === 0) mo(S.drums, I.timpani(m('B2'), { decay: .5 }), t, .25 + .05 * (q - 31) * s * .6, 0, .08); mo(S.drums, I.dhol('dagga', { seed: s }), t, .14 + .035 * ((q - 31) * 8 + s) / 3, 0, .02); });
mo(S.fx, I.noiseSweep(2.3, 200, 7000, { q: .8, pink: true, shape: (x) => x * x }), T(34) - 2.35, .35);
mo(S.fx, I.subBoom(2.2), T(34), .6); mo(S.drums, I.crash(3), T(34), .35, .1, .1); mo(S.drums, I.crash(5), T(40), .18, -.1, .08);
for (const s of TL.shots.slice(1)) { mo(S.fx, I.noiseSweep(1.5, 300, 2200, { q: .7, pink: true, shape: (x) => Math.sin(Math.PI * x) ** 2 }), s.t0 - .7, .13, 0, .05); mo(S.fx, I.bell(m('D6') ? 1174.66 : 0, 1.6, 1.2), s.t0 + .2, .045, .3, .05); }
['D3', 'A3', 'F#4', 'D5', 'A5'].forEach((n, i) => mo(S.pluck, I.guitar(m(n), 2.4, { bright: .5, seed: 900 + i }), T(42) + i * .05, .35, 0, .15));
// river ambience under everything: slow filtered noise
for (let t = 0; t < D - 4; t += 2) mo(S.fx, I.noiseSweep(4, 500 + 180 * Math.sin(t), 420, { q: .5, pink: true, shape: (x) => Math.sin(Math.PI * x) }), t, .035, Math.sin(t) * .5);
// narration: levelled per line, music ducks under it
const fs = require('fs'), V = b(), VG = .13;
for (const s of TL.shots) { const f = path.join(__dirname, 'voice', s.id + '.mp3'); if (!fs.existsSync(f)) { console.log('MISSING voice', s.id); continue; }
  const v = MIX.loadAudio(f, { length: 13 }); let e = 0, n = 0; for (const x of v.L) if (Math.abs(x) > .01) { e += x * x; n++; } const g = VG / Math.sqrt(e / n); V.addStereo(v.L, v.R, s.t0 + s.vo, g); vb.addStereo(v.L, v.R, s.t0 + s.vo, g * .03); }
MIX.highpass(V, 80);
S.verb = reverb(vb, { room: .86, damp: .35 });
MIX.duck([S.pad, S.lead, S.pluck, S.drums, S.bass], V, { depth: .62 }); S.voice = V;
const mix = MIX.mixdown(S, { voice: 1.9, drums: .75, bass: .6, pad: 2.0, lead: 1.5, pluck: 1.5, fx: .8, verb: 1 }, { stemDir: process.env.STEMS || null });
MIX.highpass(mix, 28); MIX.fadeOut(mix, D - 2.2, D - .05); console.log(MIX.master(mix, .8, undefined, { lufs: -15 }));
MIX.writeWav(process.argv[2], mix);
