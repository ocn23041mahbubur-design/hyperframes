// THE SCORE: one timeline read by both the music (song.js) and the picture (film.js).
(function () {
  const node = typeof require !== 'undefined';
  const U = node ? require('./engine/util') : globalThis.U;
  const MU = node ? require('./engine/music') : globalThis.MUSIC;
  const { m, makeClock, placeBar, makeChords } = MU;
  const FPS = 30, FORMAT = '9:16';
  const [W, H] = U.formatSize(FORMAT);
  const SAFE = U.safeArea(W, H);
  const clock = makeClock({ bpm: 76, offset: 0.5 }); // 1 bar = 3.16 s
  const { T, BEAT } = clock;
  const DURATION = T(17) + 1.2;

  const S = {
    room: [0, T(2)], board: [T(2), T(3)], rain: [T(3), T(4)], tear: [T(4), T(5)],
    mother: [T(5), T(7)], clock: [T(7), T(8)], stairs: [T(8), T(12)],
    success: [T(12), T(14)], sunrise: [T(14), DURATION],
  };

  const { chords, chordAt } = makeChords(clock, {
    Am: { notes: ['A3', 'C4', 'E4'], bass: 'A1' },
    F: { notes: ['A3', 'C4', 'F4'], bass: 'F1' },
    Dm: { notes: ['A3', 'D4', 'F4'], bass: 'D2' },
    E: { notes: ['G#3', 'B3', 'E4'], bass: 'E1' },
    C: { notes: ['G3', 'C4', 'E4'], bass: 'C2' },
    G: { notes: ['G3', 'B3', 'D4'], bass: 'G1' },
    Cadd9: { notes: ['G3', 'C4', 'D4', 'E4'], bass: 'C2' },
  }, [
    [0, 0, 4, 'Am'], [1, 0, 4, 'F'], [2, 0, 4, 'Dm'], [3, 0, 4, 'E'], [4, 0, 4, 'Am'],
    [5, 0, 4, 'F'], [6, 0, 2, 'C'], [6, 2, 2, 'G'], [7, 0, 4, 'G'],
    [8, 0, 4, 'C'], [9, 0, 4, 'G'], [10, 0, 4, 'Am'], [11, 0, 2, 'F'], [11, 2, 2, 'G'],
    [12, 0, 4, 'F'], [13, 0, 2, 'C'], [13, 2, 2, 'G'],
    [14, 0, 4, 'C'], [15, 0, 2, 'F'], [15, 2, 2, 'G'], [16, 0, 4, 'Cadd9'],
  ]);

  // the theme: lonely and minor first, the same shape comes back in major after midnight
  const SAD = {
    0: [['A4', 0, 2], ['C5', 2, 2], ['E5', 4, 3], ['D5', 7, 1]],
    1: [['C5', 0, 3], ['B4', 3, 1], ['A4', 4, 4]],
    2: [['A4', 0, 2], ['D5', 2, 2], ['F5', 4, 3], ['E5', 7, 1]],
    3: [['D5', 0, 3], ['C5', 3, 1], ['B4', 4, 4]],
    4: [['E5', 0, 4]],
    5: [['C5', 2, 2], ['F5', 4, 3], ['E5', 7, 1]],
    6: [['E5', 0, 3], ['D5', 3, 1], ['D5', 4, 2], ['G5', 6, 2]],
  };
  const JOY = {
    8: [['C5', 0, 2], ['E5', 2, 2], ['G5', 4, 3], ['F5', 7, 1]],
    9: [['E5', 0, 3], ['D5', 3, 1], ['D5', 4, 4]],
    10: [['C5', 0, 2], ['E5', 2, 2], ['A5', 4, 3], ['G5', 7, 1]],
    11: [['F5', 0, 3], ['E5', 3, 1], ['D5', 4, 2], ['G5', 6, 2]],
    12: [['A5', 0, 3], ['G5', 3, 1], ['F5', 4, 2], ['C5', 6, 2]],
    13: [['E5', 0, 3], ['G5', 3, 1], ['D5', 4, 2], ['G5', 6, 2]],
    14: [['C5', 0, 2], ['E5', 2, 2], ['G5', 4, 3], ['A5', 7, 1]],
    15: [['A5', 0, 3], ['G5', 3, 1], ['D5', 4, 2], ['E5', 6, 2]],
    16: [['C5', 0, 8]],
  };
  const sad = Object.entries(SAD).flatMap(([b, n]) => placeBar(clock, n, +b));
  const joy = Object.entries(JOY).flatMap(([b, n]) => placeBar(clock, n, +b));

  // rejection papers that fall in the first shot; each one lands on a beat
  const papers = [
    { t: T(0, 1), word: 'অকৃতকার্য', x: 215, y: 1440, rot: -0.2 },
    { t: T(0, 3), word: 'বাতিল', x: 845, y: 1475, rot: 0.16 },
    { t: T(1, 1), word: 'দুঃখিত…', x: 330, y: 1590, rot: 0.1 },
    { t: T(1, 2), word: 'হলো না', x: 790, y: 1610, rot: -0.12 },
  ];

  // the staircase: one step per beat for four bars, every step is an old failure that turns into a strength
  const PAIRS = [['অকৃতকার্য', 'শিক্ষা'], ['বাতিল', 'ধৈর্য'], ['দুঃখিত', 'সাহস'], ['হলো না', 'অভিজ্ঞতা'],
    ['পারবে না', 'বিশ্বাস'], ['একা', 'শক্তি'], ['হেরে গেছি', 'লড়াই'], ['অশ্রু', 'হাসি']];
  const STEPN = ['C5', 'E5', 'G5', 'C6', 'B4', 'D5', 'G5', 'B5', 'C5', 'E5', 'A5', 'C6', 'A5', 'C6', 'D6', 'G6'];
  const steps = STEPN.map((n, i) => ({ i, t: T(8, i), midi: m(n), bad: PAIRS[i % 8][0], good: PAIRS[i % 8][1] }));

  const ev = {
    tear: T(4, 2), door: T(5), touch: T(5, 2), ticks: [T(7, 0), T(7, 1), T(7, 2)], hush: T(7, 2.5),
    drop: T(8), found: T(12, 2), sun: T(14), title: T(15), end: T(16),
  };
  const rnd = U.mulberry32(2027);
  const fireworks = [];
  for (let i = 0; i < 9; i++) fireworks.push({
    t: T(8, i * 0.75 + (i ? 0.25 : 0)), launch: i ? 0.7 : 0.01, seed: 10 + i, size: 1.1 + rnd() * 0.8,
    color: ['#FFD27A', '#FF9E7A', '#FFF1C9', '#F7A9C0'][i % 4], color2: ['#FFF3D0', '#F2B84B'][i % 2],
    x: 160 + ((i * 397) % 760), y: i < 4 ? 300 + rnd() * 380 : 690 + rnd() * 230,
  });

  const markers = {
    paper1: { t: papers[0].t, sync: 'a' }, tear: { t: ev.tear, sync: 'a' },
    drop: { t: ev.drop, sync: 'av' }, found: { t: ev.found }, sun: { t: ev.sun }, title: { t: ev.title },
  };

  // on-screen words (no voice). in/out times; `lines` stack
  const captions = [
    { t: T(0, 0.4), end: T(1, 3.6), lines: ['এই বছরটা', 'সহজ ছিল না…'] },
    { t: T(2, 0.1), end: T(2, 3.8), lines: ['সবার নাম ছিল তালিকায়,', 'শুধু আমারটা ছাড়া।'] },
    { t: T(3, 0.1), end: T(3, 3.8), lines: ['কতবার একা কেঁদেছি,', 'কেউ জানেনি।'] },
    { t: T(4, 0.2), end: T(4, 3.8), lines: ['ভেবেছিলাম…', 'আর পারব না।'] },
    { t: T(5, 0.6), end: T(6, 0.4), lines: ['তখন মা এসে', 'পাশে বসলেন।'] },
    { t: T(6, 0.8), end: T(6, 3.8), lines: ['“আরেকবার চেষ্টা কর,', 'আমি তো আছি।”'], warm: true },
    { t: T(9, 0), end: T(11, 3.6), lines: ['প্রতিটা ব্যর্থতাই ছিল', 'একেকটা সিঁড়ি।'], dark: true },
    { t: T(12, 0.3), end: T(13, 0.1), lines: ['এবার তালিকায়', 'আমার নামটাও আছে।'], day: true },
    { t: T(13, 0.5), end: T(13, 3.9), lines: ['“মা, আমি পেরেছি!”'], day: true },
  ];
  const SCORE = { FPS, FORMAT, W, H, SAFE, DURATION, clock, T, BEAT, S, m, chords, chordAt, ev, markers, sad, joy, papers, steps, fireworks, captions };
  if (node) module.exports = SCORE; else globalThis.SCORE = SCORE;
})();
