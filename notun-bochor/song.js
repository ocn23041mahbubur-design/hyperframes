// THE SONG: every sound is synthesized from the score into out/music.wav. No voice anywhere.
const path = require('path');
const { SR, Bus, reverb, pingpong, rng, SVF } = require('./engine/audio/dsp');
const I = require('./engine/audio/instruments');
const MIX = require('./engine/audio/mix');
const sc = require('./score');
const { T, BEAT, DURATION, m, ev, clock } = sc;
const N = Math.ceil(DURATION * SR), bus = () => new Bus(N);
const drums = bus(), bass = bus(), pad = bus(), keys = bus(), str = bus(), fx = bus(), rainB = bus(), verb = bus(), dly = bus();

// rain: only in the old year, thins out when mother comes
{
  const n = Math.floor(T(7, 2.5) * SR), L = new Float32Array(n), R = new Float32Array(n);
  for (const [b, s] of [[L, 5], [R, 6]]) {
    const r = rng(s), f = new SVF(), g = new SVF();
    for (let i = 0; i < n; i++) {
      const t = i / SR, loud = t > T(3) && t < T(4) ? 1.8 : t > T(5) ? Math.max(0.25, 1 - (t - T(5)) / 3) : 1, fade = Math.min(1, t / 1.5, (n - i) / SR / 0.8);
      const w = r(); b[i] = (f.bp(w, 2600, 0.6) * 0.5 + g.lp(w, 500, 0.7) * 0.35) * loud * fade;
    }
  }
  rainB.addStereo(L, R, 0, 0.09);
}
// pads + strings
for (const c of sc.chords) {
  const late = c.t0 >= ev.drop, t1 = c.t0 >= T(7) && !late ? ev.hush : c.t1, big = late && c.t0 < T(12) || (c.t0 >= T(14) && c.t0 < T(16));
  c.notes.forEach((n, i) => { const { L, R } = I.padNote(n, t1 - c.t0, { cutoff: big ? 2200 : 850, attack: late ? 0.08 : 0.6, release: 1.4 }); pad.addStereo(L, R, c.t0, 0.085); });
  if (c.t0 >= T(5) && (late || c.t0 < T(7))) for (const n of [...c.notes, c.bass + 12]) {
    const { L, R } = I.strings(n + (big ? 12 : 0), t1 - c.t0, { attack: late ? 0.09 : 0.7, release: 0.7, bright: big ? 1 : 0.6, seed: n });
    str.addStereo(L, R, c.t0, big ? 0.085 : 0.06); verb.addStereo(L, R, c.t0, 0.03);
  }
  if (c.t0 >= T(2)) { const d = t1 - c.t0; bass.addMono(I.bass(c.bass + 12, d, { bright: late ? 0.5 : 0.2, sub: 1 }), c.t0, late ? 0.5 : 0.25); }
  // broken-chord keys
  if (c.t0 >= T(5) && c.t0 < T(16) && !(c.t0 >= T(7) && !late)) {
    const beats = Math.round((c.t1 - c.t0) / BEAT * 2);
    for (let k = 0; k < beats; k++) { const n = [c.notes[0], c.notes[1], c.notes[2], c.notes[1]][k % 4] + (k % 8 > 3 ? 12 : 0); const g = I.guitar(n, 1.6, { seed: k + 1 }); keys.addMono(g, c.t0 + k * BEAT / 2, late ? 0.17 : 0.13, k % 2 ? 0.3 : -0.3); verb.addMono(g, c.t0 + k * BEAT / 2, 0.05); }
  }
}
// the lonely theme: felt keys and a music box
for (const n of sc.sad) {
  const e = I.epiano(n.midi, n.dur + 0.8, { index: 0.7, decay: 2 }), b = I.musicBox(n.midi + 12);
  keys.addMono(e, n.t, 0.23, -0.08); verb.addMono(e, n.t, 0.22); keys.addMono(b, n.t, 0.07, 0.2); dly.addMono(b, n.t, 0.07);
}
// after midnight: the same theme, open and major, on strings and brass
for (const n of sc.joy) {
  const big = n.t < T(12) - 1e-3 || (n.t >= T(14) - 1e-3 && n.t < T(16) - 1e-3);
  if (big) {
    const s = I.strings(n.midi + 12, n.dur * 0.98, { attack: 0.05, bright: 1.1, seed: n.midi }), b = I.brassNote(n.midi, n.dur * 0.95, { bright: 0.7 });
    str.addStereo(s.L, s.R, n.t, 0.17); verb.addStereo(s.L, s.R, n.t, 0.07); str.addStereo(b.L, b.R, n.t, 0.13); verb.addStereo(b.L, b.R, n.t, 0.05);
  }
  const e = I.epiano(n.midi, n.dur + 0.8, { index: 0.8, decay: 2 }); keys.addMono(e, n.t, big ? 0.2 : 0.38); verb.addMono(e, n.t, 0.2);
  if (n.t >= T(16) - 1e-3) { const b = I.musicBox(n.midi + 12); keys.addMono(b, n.t, 0.2); verb.addMono(b, n.t, 0.25); }
}
// every stair rings
for (const s of sc.steps) { const x = I.marimba(s.midi), y = I.musicBox(s.midi + 12); keys.addMono(x, s.t, 0.32, 0.1); keys.addMono(y, s.t, 0.12, 0.2); verb.addMono(y, s.t, 0.16); }
// drums
const K = I.kick(), CL = I.clap(), SH = [I.shaker(1, 3), I.shaker(1, 4)], CR = I.crash(18), kicks = [];
clock.eachStep(8, 16, 8, (t, b, s) => {
  if (b === 12 || b === 13) { if (s % 2 === 0) drums.addMono(SH[0], t, 0.1, 0.3); return; }
  if (s === 0 || s === 4 || s === 5) { drums.addMono(K, t, s === 5 ? 0.4 : 0.75); if (s !== 5) kicks.push(t); }
  if (s === 2 || s === 6) { drums.addMono(CL, t, 0.32); verb.addMono(CL, t, 0.16); }
  drums.addMono(SH[s % 2], t, s % 2 ? 0.16 : 0.1, 0.35);
});
for (const t of [T(8), T(10), T(14), T(16)]) drums.addMono(I.timpani(sc.chordAt(t + 0.01).bass + 12), t, 0.5);
drums.addMono(CR, T(8), 0.42, -0.2); drums.addMono(CR, T(14), 0.32, 0.2); drums.addMono(CR, T(15), 0.16);
for (const t of [T(4), T(4, 1), T(4, 2), T(4, 3)]) fx.addMono(I.heartbeat(), t, 0.26);
// picture events
sc.papers.forEach((p, i) => { fx.addMono(I.paperFwip(0.8 + i * 0.1), p.t, 0.4, (p.x / 540 - 1) * 0.5); fx.addMono(I.thud(95, 0.05), p.t, 0.22); });
{ const d = I.musicBox(m('E6')); fx.addMono(d, ev.tear, 0.4); verb.addMono(d, ev.tear, 0.5); }
fx.addMono(I.noiseSweep(1.4, 300, 1600, { q: 0.8, pink: true }), ev.door - 0.2, 0.12);
ev.ticks.forEach((t, i) => { fx.addMono(I.woodTick(1 + i * 0.06), t, 0.75); verb.addMono(I.woodTick(1), t, 0.25); fx.addMono(I.heartbeat(), t, 0.32); });
fx.addMono(I.subBoom(2.4), ev.drop, 0.65);
sc.fireworks.forEach((f, i) => { if (i) { fx.addMono(I.fireworkBurst(f.seed, 0.8), f.t, 0.2, f.x / 540 - 1); } else fx.addMono(I.fireworkBurst(f.seed, 1.2), f.t, 0.4); });
fx.addMono(I.scribble(0.4, 3), ev.found, 0.3);
for (const [i, n] of ['C6', 'E6', 'G6', 'C7'].entries()) { const b = I.musicBox(m(n)); keys.addMono(b, ev.found + i * 0.07, 0.16); verb.addMono(b, ev.found + i * 0.07, 0.2); }
for (const t of [T(15), T(15, 1)]) fx.addMono(I.thud(80, 0.09), t, 0.45);

MIX.sidechain([pad, bass], kicks, { depth: 0.3 });
const stems = { drums, bass, pad, keys, str, fx, rain: rainB, verb: reverb(verb, { room: 0.88, damp: 0.3 }), dly: pingpong(dly, BEAT * 0.75, 0.4, 3200) };
const GAIN = { drums: 0.5, bass: 0.6, pad: 2.0, keys: 1.1, str: 1.5, fx: 0.8, rain: 1, verb: 1, dly: 1 };
const out = path.join(__dirname, 'out');
const mix = MIX.mixdown(stems, GAIN, { stemDir: process.env.STEMS ? out : null });
MIX.highpass(mix, 24); MIX.gate(mix, ev.hush + 0.3, ev.drop); MIX.fadeOut(mix, DURATION - 2.2, DURATION);
const M = MIX.master(mix, 0.8, undefined, { lufs: parseFloat(process.env.LUFS || '-14') });
MIX.writeWav(path.join(out, 'music.wav'), mix);
console.log(`music.wav ${DURATION.toFixed(2)}s ${M.lufs.toFixed(1)} LUFS`);
