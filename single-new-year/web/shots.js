const SHOTS = []; const S = (start, end, tr, draw) => SHOTS.push({ start, end, tr, draw });
// silent gag between narration lines: `at` is where the voice pauses, `sec` is real seconds on screen
const GAG = (at, sec, tr, draw) => SHOTS.push({ start: at, end: at, sec, tr, draw });
const FY = 1290; // feet line
const dance = (t, p = 0) => ({ L: [2.3 + Math.sin(t * 9 + p) * .3, .3], R: [2.3 - Math.sin(t * 9 + p) * .3, .3] });
function roof(ctx, t) { grad(ctx, '#141044', '#7a3a9a', 0, 1300); fireworks(ctx, t + .6); skyline(ctx, 1200, t); floor(ctx, 1190, '#4a3a5e', '#6b5684'); }
// 0 party
S(0, 1.72, 'whip', (ctx, lt, t) => {
  cam(ctx, t, 1 + lt * .04); roof(ctx, t);
  const b = pop(t, .05, .4); at(ctx, 540, 470, b || .01, Math.sin(t * 6) * .03, () => { T(ctx, '২০২৭', 0, 0, 330, '#ffd23a', 34); T(ctx, '২০২৭', -5, -6, 330, '#ffe88a'); });
  const j = p => Math.abs(Math.sin(t * 9 + p)) * -.06;
  drawStick(ctx, C(GIRL('#ff5fa2'), { x: 170, y: FY - 30, s: 560, bob: j(0), arms: dance(t), face: { eyes: 'happy', mouth: 'grin' }, blush: 1 }));
  drawStick(ctx, C(BOY('#2f63c9'), { x: 400, y: FY, s: 600, bob: j(.6), arms: dance(t, 1), face: { eyes: 'happy', mouth: 'grin' }, deco: partyHat('#35b8e0') }));
  drawStick(ctx, C(BOY('#3fa35b'), { x: 690, y: FY, s: 600, bob: j(1.4), arms: dance(t, 2), face: { eyes: 'happy', mouth: 'grin' }, deco: partyHat() }));
  drawStick(ctx, C(GIRL('#ffd23a'), { x: 920, y: FY - 30, s: 560, bob: j(2), arms: dance(t, 3), face: { eyes: 'happy', mouth: 'grin' }, blush: 1 }));
  hearts(ctx, t, 290, 720); hearts(ctx, t + .5, 800, 720); confetti(ctx, t);
});
// 1 alone
S(1.72, 4.18, 'whip', (ctx, lt, t) => {
  const z = kf(t, [[2.75, 1.02], [3.0, 1.32]]); cam(ctx, t, z, 540, lerp(960, 900, inv(2.75, 3, t)), t > 3.28 && t < 3.6 ? 14 : 0);
  grad(ctx, '#0e0c26', '#2c2350', 0, 1300); skyline(ctx, 1200, t); floor(ctx, 1190, '#2d2540', '#40355a');
  path(ctx, [[440, -300], [640, -300], [880, FY + 40], [200, FY + 40]]); ctx.fillStyle = 'rgba(255,240,190,.2)'; ctx.fill(); ellipse(ctx, 540, FY + 20, 340, 70); ctx.fillStyle = 'rgba(255,240,190,.3)'; ctx.fill();
  const bl = t > 3.7 && t < 3.85 ? 1 : 0;
  drawStick(ctx, C(HERO, { x: 540, y: FY, s: 760, face: { eyes: t < 2.7 ? 'normal' : 'half', look: t < 2.2 ? [-.9, 0] : t < 2.7 ? [.9, 0] : [0, .1], mouth: 'flat', blink: bl, browUp: -.3 }, headTilt: t < 2.7 ? 0 : .06, deco: partyHat(), arms: { L: [.2, -.1], R: [.55, .9] },
    prop: (c, k, p, a, s) => { if (k === 'R') { c.save(); c.translate(p[0], p[1]); c.scale(1 / 760, 1 / 760); T(c, '', 0, 0, 10); path(c, [[0, 10], [95, -50], [120, 5]]); fillStroke(c, '#5fe0ff', 8); c.restore(); } } }));
  // tumbleweed
  const x = lerp(-200, 1250, (lt) / 2.4), y = FY + 40 - Math.abs(Math.sin(lt * 6)) * 60; ctx.save(); ctx.translate(x, y); ctx.rotate(lt * 7); ctx.lineWidth = 7; ctx.strokeStyle = '#c79a5a'; for (let i = 0; i < 7; i++) { ellipse(ctx, 0, 0, 68, 24 + i * 6, i * .5); ctx.stroke(); } ctx.restore();
  const mx = kf(t, [[1.8, 1250], [2.35, 835]]), my = 640 + Math.sin(t * 5) * 18; mosquito(ctx, mx, my, 1.15, t, -1); mosquito(ctx, mx + 135, my + 12, 1.15, t + 1, 1, 1); heart(ctx, mx + 66, my - 85, 26 + Math.sin(t * 12) * 5);
  if (t < 3.2) at(ctx, 800, 455, pop(t, 2.3), .04, () => T(ctx, 'মশাও জোড়ায়!', 0, 0, 72, '#ffe14d', 18));
  stamp(ctx, 'সিঙ্গেল', 540, 470, 140, inv(3.26, 3.42, t), -.09, '#e0392f');
});
// 2 title
S(4.18, 9.3, 'whip', (ctx, lt, t) => {
  cam(ctx, t, 1 + lt * .012, 540, 960, t > 7.5 && t < 7.75 ? 12 : 0); sunburst(ctx, t, '#ffc928', '#ffb400', 540, 1000);
  ellipse(ctx, 540, FY + 30, 480, 80); fillStroke(ctx, '#ff7a3a', 8);
  const p = t > 5.1; const g = p ? [2.55 + Math.sin(t * 7) * .1, .1] : [.6, .4];
  drawStick(ctx, C(HERO, { x: 540, y: FY, s: 650, bob: -Math.abs(Math.sin(t * 5.5)) * .025, arms: { L: p ? [.9, -2.2] : [1.2 + Math.sin(t * 14) * .15, .8], R: p ? g : [1.2 - Math.sin(t * 14) * .15, .8] }, face: { eyes: t < 5.1 ? 'happy' : 'normal', look: [0, -.6], mouth: 'grin', browUp: 1 }, deco: partyHat(), headTilt: Math.sin(t * 5.5) * .06 }));
  at(ctx, 540, 305, pop(t, 6.12, .3), -.04, () => T(ctx, 'সিঙ্গেলদের', 0, 0, 165, '#fff', 30));
  at(ctx, 200, 520, .82 * pop(t, 7.5, .35), -.12 + Math.sin(t * 6) * .04, () => { burst(ctx, 0, 0, 165, 14, '#e0392f', 8, .8); T(ctx, '৫টা', 0, 14, 165, '#fff', 22); });
  at(ctx, 665, 505, .78 * pop(t, 8.05, .3), .03, () => { T(ctx, 'জরুরি কাজ', 0, 0, 150, '#e0392f', 30, '#fff'); });
});
// 3 bolster
S(9.3, 15.68, 'whip', (ctx, lt, t) => {
  cam(ctx, t, 1 + lt * .012); ctx.fillStyle = '#33427f'; ctx.fillRect(-900, -900, 2900, 3800); ctx.fillStyle = '#3b4b8e'; for (let i = -4; i < 16; i++) ctx.fillRect(i * 130, -900, 8, 3800);
  rrect(ctx, 110, 300, 860, 1500, 50); fillStroke(ctx, '#8a5228', 10); rrect(ctx, 145, 345, 790, 1450, 40); fillStroke(ctx, '#f4f1ff', 8);
  rrect(ctx, 200, 440, 440, 300, 80); fillStroke(ctx, '#ffffff', 8); 
  const hug = ease(inv(11.9, 12.35, t)), shiver = t < 11.9 ? Math.sin(t * 60) * 6 : 0, by = 1010, bx = lerp(830, 712, hug);
  const s = 860;
  bolster(ctx, bx, by, 230, 860, t > 12.2);
  drawStick(ctx, C(HERO, { x: 420 + shiver + hug * 40, y: 1360, s, shadow: false, headTilt: hug * .2, armLen: 1.35, blush: t > 12, arms: { L: [.3, .2], R: hug > .1 ? { ik: [lerp(.2, .36, hug), -.42], bend: -1 } : [.2, -2] }, face: t < 11.9 ? { eyes: t < 11 ? 'squint' : 'normal', look: [1, .2], mouth: 'teeth' } : { eyes: 'happy', mouth: 'grin' } }));
  ctx.beginPath(); ctx.moveTo(125, 1120); ctx.quadraticCurveTo(540, 1070 + Math.sin(t * 2) * 8, 955, 1120); ctx.lineTo(975, 1900); ctx.lineTo(105, 1900); ctx.closePath(); fillStroke(ctx, '#d94f4f', 10);
  ctx.save(); ctx.clip(); ctx.fillStyle = '#f2b52a'; for (let i = 0; i < 6; i++) ctx.fillRect(100 + i * 160, 1000, 40, 1000); ctx.fillStyle = 'rgba(255,255,255,.25)'; for (let i = 0; i < 6; i++) ctx.fillRect(100, 1200 + i * 130, 900, 30); ctx.restore();
  if (t < 11.9) { const R = rng(5); for (let i = 0; i < 26; i++) { circle(ctx, R() * 1080 + Math.sin(t * 2 + i) * 30, (R() * 1900 + t * 160) % 1900, 6 + R() * 7); ctx.fillStyle = 'rgba(255,255,255,.75)'; ctx.fill(); } }
  if (t > 12.1) hearts(ctx, t, 610, 480, 7, 330, 240);
  at(ctx, 700, 330, pop(t, 13.4, .3), .05, () => { rrect(ctx, -300, -120, 600, 240, 40); fillStroke(ctx, '#fff', 9); rrect(ctx, -265, -90, 330, 90, 40); fillStroke(ctx, '#3a8bff', 0); T(ctx, 'কী করো?', -100, -42, 58, '#fff'); T(ctx, 'সিন ✓✓', 120, 62, 58, '#8a8f9c'); cross(ctx, 0, 0, 100, inv(14.5, 14.75, t)); });
  badge(ctx, t, 9.32, '১');
});
// 3b bolster breaks up
GAG(15.68, 1.45, 'whip', (ctx, l) => {
  cam(ctx, l, 1 + l * .03); grad(ctx, '#ffb347', '#ff8f4d', 0, 1200); floor(ctx, 1190, '#a8623a', '#c47a4c');
  for (let i = 0; i < 12; i++) { const a = i / 12 * TAU + l; line(ctx, 170 + Math.cos(a) * 125, 330 + Math.sin(a) * 125, 170 + Math.cos(a) * 165, 330 + Math.sin(a) * 165, 14, '#fff0a0'); } circle(ctx, 170, 330, 100); fillStroke(ctx, '#ffe14d', 8); T(ctx, 'গরম!', 170, 340, 78, '#e0392f');
  rrect(ctx, 760, 560, 270, 635, 12); fillStroke(ctx, '#6b3f22', 10); rrect(ctx, 790, 590, 210, 600, 8); fillStroke(ctx, '#ffe9b8', 6);
  drawStick(ctx, C(HERO, { x: 235, y: FY + 10, s: 620, armLen: 1.3, lean: .16, arms: { L: { ik: [-.1, -.35] }, R: { ik: [.36, -.66 + Math.sin(l * 20) * .02] } }, legs: { L: [.5, -1.2], R: [.5, -1.2] }, face: { eyes: 'squint', mouth: 'none', browAng: -.5 }, deco: (c, hx, hy) => { ellipse(c, hx, hy + .1, .05, .04 + Math.sin(l * 40) * .008); fillStroke(c, '#5a1e24', .012); for (const k of [-1, 1]) for (let i = 0; i < 3; i++) { const p = (l * 2.5 + i / 3) % 1; sweat(c, hx + k * (.11 + p * .13), hy + .02 + p * p * .2, .035, 1 - p); } } }));
  const x = lerp(560, 760, l / 1.45), b = Math.abs(Math.sin(l * 11)) * -26;
  for (const k of [-1, 1]) line(ctx, x + k * 45, 1130 + b, x + k * 45 + Math.sin(l * 11 + (k > 0 ? 3.1 : 0)) * 70, FY, 20);
  ctx.save(); ctx.translate(x, 900 + b); ctx.rotate(.05 * Math.sin(l * 11)); bolster(ctx, 0, 0, 210, 520, false); const fy = -105; for (const k of [-1, 1]) { line(ctx, k * 45 - 24, fy, k * 45 + 24, fy, 9); line(ctx, k * 45 - 26, fy - 34 + k * -10, k * 45 + 26, fy - 34 + k * 10, 9); } line(ctx, -18, fy + 58, 22, fy + 50, 9); ctx.restore();
  line(ctx, x + 95, 930 + b, x + 160, 1030 + b, 18); at(ctx, x + 165, 1105 + b, 1, Math.sin(l * 11) * .08, () => { rrect(ctx, -26, -88, 52, 40, 12); fillStroke(ctx, null, 12); rrect(ctx, -85, -62, 170, 125, 16); fillStroke(ctx, '#8a4a2a', 9); line(ctx, -45, -58, -45, 58, 9, '#e8c04a'); line(ctx, 45, -58, 45, 58, 9, '#e8c04a'); });
  at(ctx, 640, 400, pop(l, .12), .02, () => { bubble(ctx, 0, 0, 700, 230, -20, 185); T(ctx, 'আমার একটু', 0, -45, 84, INK); T(ctx, 'স্পেস দরকার!', 0, 48, 100, '#e0392f'); });
  at(ctx, 540, 1455, pop(l, .55), -.02, () => T(ctx, 'কোলবালিশও ব্রেকআপ!', 0, 0, 92, '#ffe14d', 22));
});
// 4 gym
S(15.68, 19.3, 'whip', (ctx, lt, t) => {
  const f = t > 18.8 ? Math.max(0, 1 - (t - 18.8) / .3) : 0, sel = t > 18.12;
  cam(ctx, t, sel ? 1.12 : 1, 540, sel ? 900 : 960); grad(ctx, '#19a7a0', '#0e7f86', 0, 1200);
  rrect(ctx, 90, 420, 900, 640, 20); fillStroke(ctx, '#bfeef0', 14, '#e8f7f7'); path(ctx, [[200, 1050], [420, 430], [540, 430], [320, 1050]]); ctx.fillStyle = 'rgba(255,255,255,.4)'; ctx.fill();
  T(ctx, 'জিম', 800, 320, 150, '#ffe14d', 24); floor(ctx, 1180, '#3b3f4c', '#565b6c');
  for (const x of [120, 960]) { for (let i = 0; i < 3; i++) { rrect(ctx, x - 80, 1110 - i * 62, 160, 56, 12); fillStroke(ctx, ['#e0392f', '#2f63c9', '#f2b52a'][i], 7); } }
  if (!sel) {
    const up = kf(t, [[16.7, .0], [17.2, 1, backOut]]), fall = easeIn(inv(17.66, 17.8, t)), q = up > .5 && !fall ? Math.sin(t * 55) * 6 : 0, s = 760, by = FY - s * lerp(lerp(.56, 1.02, up), .4, fall);
    const tr = -.03;
    drawStick(ctx, C(HERO, { x: 540 + q, y: FY, s, squash: 1 - .58 * fall, armLen: 1.75, arms: fall > .35 ? { L: [1.6, 0], R: [1.6, 0] } : { L: { ik: [-.27, (by - FY) / s] }, R: { ik: [.27, (by - FY) / s] } }, legs: { L: [.35 + fall, -.35], R: [.35 + fall, -.35] }, face: { eyes: fall > .35 ? 'x' : 'squint', mouth: 'teeth', browAng: .4 }, blush: 1 }));
    ctx.save(); ctx.translate(540 + q, by); ctx.rotate(Math.sin(t * 23) * .03 * up); line(ctx, -390, 0, 390, 0, 22); line(ctx, -390, 0, 390, 0, 10, '#cfd4df'); for (const k of [-1, 1]) { rrect(ctx, k * 350 - 24, -72, 48, 144, 14); fillStroke(ctx, '#e0392f', 8); } T(ctx, '১ কেজি', 0, -70, 78, '#fff', 16); ctx.restore();
    if (t > 17.2) mosquito(ctx, kf(t, [[17.2, 1200], [17.62, 660]]), kf(t, [[17.2, 380], [17.62, by - 45]]) + (fall ? by - (FY - s * 1.02) : 0) * (t > 17.62 ? 0 : 1), 1.1, t, -1);
    if (fall) { for (let i = 0; i < 6; i++) puff(ctx, 540 + (i - 2.5) * 150 * (1 + fall * .3), FY, 60, t, '#e6e2da', i + 1, t < 17.76 ? 0 : 1 - inv(17.85, 18.1, t)); at(ctx, 540, 640, pop(t, 17.74, .15), -.06, () => { burst(ctx, 0, 0, 215, 14, '#ffd23a', 5, .75); T(ctx, 'ধপাস!', 0, 12, 140, '#e0392f', 24, '#fff'); }); }
    if (up > .5 && !fall) for (let i = 0; i < 4; i++) { const p = (t * 2 + i / 4) % 1; sweat(ctx, 540 + (i - 1.5) * 150 + (i < 2 ? -1 : 1) * p * 70, 640 + p * 100, 32, 1 - p); }
  } else {
    ctx.save(); rrect(ctx, 97, 427, 886, 626, 16); ctx.clip(); ctx.globalAlpha = .85; const up = pop(t, 18.4, .3); drawStick(ctx, C(AUNTY, { x: 185, y: lerp(1700, 1190, up), s: 640, shadow: false, armLen: 1.2, arms: { L: [.4, .2], R: { ik: [.25, -.9 + Math.sin(t * 18) * .04] } }, face: { eyes: 'happy', mouth: 'grin' } })); ctx.restore();
    drawStick(ctx, C(HERO, { x: 560, y: FY, s: 800, armLen: 1.25, headTilt: .1, arms: { L: [.9, -2.2], R: { ik: [.36, -.73], bend: -1 } }, face: { eyes: 'smug', mouth: 'smirk', browOne: 1 }, over: HERO.over }));
    
    at(ctx, 560 + 800 * .37, FY - 800 * .78, 1, .12, () => { phone(ctx, 110, 200, null, '#2d2a38'); circle(ctx, -22, -62, 13); ctx.fillStyle = '#9fd8ff'; ctx.fill(); });
    sparkle(ctx, 850, 610, 130 * Math.min(1, f * 1.5), f);
  }
  badge(ctx, t, 15.7, '২', '#7a4bc4'); flash(ctx, f * .9);
});
// 5 biryani
S(19.3, 21.7, 'whip', (ctx, lt, t) => {
  cam(ctx, t, 1 + lt * .03); sunburst(ctx, t, '#ff8f3a', '#ff7d1f', 540, 900);
  const ch = Math.sin(t * 22), sp = (Math.sin(t * 11) + 1) / 2, s = 800;
  const belly = lerp(.1, .235, ease(inv(19.6, 21.4, t)));
  drawStick(ctx, C(HERO, { x: 540, y: 1330, s, shadow: false, blush: 1, over: c => { ellipse(c, 0, -.4, belly, .15 + belly * .25); fillStroke(c, '#ff8420', .017); circle(c, 0, -.36, .012); c.fillStyle = INK; c.fill(); }, armLen: 1.25, headTilt: Math.sin(t * 11) * .06, arms: { L: { ik: [-.3, -.33] }, R: { ik: [lerp(.3, .1, sp), lerp(-.35, -.66, sp)], bend: 1 } }, face: { eyes: 'happy', mouth: ch > 0 ? 'grin' : 'o' },
    prop: (c, k, p) => { if (k === 'R') { line(c, p[0], p[1], p[0] - .05, p[1] - .06, .025, '#cfd4df'); } },
    deco: c => { const hx = lerp(.3, .1, sp), hy = lerp(-.35, -.66, sp); line(c, hx, hy, hx - .05, hy - .02, .028, '#aab0be'); ellipse(c, hx - .08, hy - .03, .05, .032, .2); fillStroke(c, '#e8ebf2', .01); ellipse(c, hx - .08, hy - .045, .036, .02, .2); ctx.fillStyle = '#ffc64a'; c.fill(); circle(c, hx, hy, .032); c.fillStyle = INK; c.fill(); } }));
  ctx.fillStyle = '#9a4f22'; ctx.fillRect(-900, 1190, 2900, 1200); ctx.fillStyle = '#b9652f'; ctx.fillRect(-900, 1190, 2900, 40); line(ctx, -900, 1190, 2000, 1190, 9);
  // rice mountain on plate
  ellipse(ctx, 430, 1240, 330, 70); fillStroke(ctx, '#fff', 9); ctx.beginPath(); ctx.moveTo(180, 1232); ctx.quadraticCurveTo(300, 985, 430, 1000); ctx.quadraticCurveTo(570, 985, 680, 1232); ctx.quadraticCurveTo(430, 1290, 180, 1232); fillStroke(ctx, '#ffc64a', 9);
  const R = rng(4); for (let i = 0; i < 46; i++) { const a = R(), x = 250 + a * 360, y = 1235 - R() * 190 * Math.sin(Math.PI * a); ctx.save(); ctx.translate(x, y); ctx.rotate(R() * 3); ellipse(ctx, 0, 0, 14, 5); ctx.fillStyle = ['#fff6d8', '#ff9d2e', '#fff'][i % 3]; ctx.fill(); ctx.restore(); }
  drumstick(ctx, 420, 1085, 1.35, -.45); ellipse(ctx, 560, 1165, 48, 36, .3); fillStroke(ctx, '#fff', 7); circle(ctx, 562, 1165, 18); ctx.fillStyle = '#ffb02e'; ctx.fill();
  // handi, with aunty inside
  { const up = pop(t, 20.85, .25); if (up) { ctx.save(); ctx.beginPath(); ctx.rect(600, 0, 700, 1045); ctx.clip(); drawStick(ctx, C(AUNTY, { x: 885, y: lerp(1560, 1330, up), s: 490, shadow: false, arms: { L: [.5, .3], R: [2.5 + Math.sin(t * 18) * .2, .2] }, face: { eyes: 'happy', mouth: 'grin' } })); ctx.restore(); } }
  ctx.beginPath(); ctx.moveTo(765, 1060); ctx.bezierCurveTo(690, 1290, 1080, 1290, 1005, 1060); ctx.closePath(); fillStroke(ctx, '#c9ced9', 9); rrect(ctx, 745, 1025, 280, 45, 20); fillStroke(ctx, '#e64a3a', 9);
  for (let i = 0; i < 4; i++) { const p = (t * .8 + i / 4) % 1; ctx.save(); ctx.globalAlpha = (1 - p) * .6; circle(ctx, 885 + Math.sin(p * 7 + i) * 40, 1000 - p * 260, t > 20.85 ? .1 : 26 + p * 34); ctx.fillStyle = '#fff'; ctx.fill(); ctx.restore(); }
  at(ctx, 300, 330, pop(t, 19.9), -.05, () => { rrect(ctx, -230, -95, 460, 190, 36); fillStroke(ctx, '#fff', 9); T(ctx, 'বার্ন করেছি', 0, -40, 62, '#1b8f8a'); T(ctx, '১০ ক্যালরি', 0, 42, 78, '#1b8f8a'); });
  at(ctx, 770, 330, pop(t, 20.4), .05, () => { rrect(ctx, -240, -95, 480, 190, 36); fillStroke(ctx, '#fff', 9); T(ctx, 'খেয়েছি', 0, -40, 62, '#e0392f'); T(ctx, Math.round(2000 * inv(20.4, 21.2, t)).toLocaleString('bn-BD', { useGrouping: false }) + ' ক্যালরি', 0, 42, 78, '#e0392f'); });
});
// 6 3am stalking
S(21.7, 25.3, 'cut', (ctx, lt, t) => {
  cam(ctx, t, 1 + lt * .035, 540, 900); grad(ctx, '#0a0c22', '#151a3e');
  rrect(ctx, 90, 330, 330, 420, 14); fillStroke(ctx, '#0f1c4c', 14, '#2a2350'); circle(ctx, 310, 450, 52); ctx.fillStyle = '#fff3b8'; ctx.fill(); circle(ctx, 334, 436, 46); ctx.fillStyle = '#0f1c4c'; ctx.fill(); line(ctx, 255, 335, 255, 745, 10, '#2a2350');
  at(ctx, 800, 330, 1 + .12 * pop(t, 22.8) , 0, () => { rrect(ctx, -190, -90, 380, 180, 30); fillStroke(ctx, '#170d14', 10, '#4a4468'); T(ctx, 'রাত ৩:০০', 0, 8, 78, '#ff4545'); });
  const s = 1150, X = 540, Y = 1590, nerv = Math.sin(t * 40) * 2;
  drawStick(ctx, C(HERO, { x: X + nerv, y: Y, s, shadow: false, armLen: 1.05, arms: { L: { ik: [-.09, -.42] }, R: { ik: [.09, -.42] } }, face: { eyes: 'wide', look: [Math.sin(t * 5) * .4, .8], mouth: t < 24.6 ? 'smirk' : 'o', browUp: 1 } }));
  const g = ctx.createRadialGradient(540, 1000, 60, 540, 900, 700); g.addColorStop(0, 'rgba(120,200,255,.32)'); g.addColorStop(1, 'rgba(10,10,50,.3)'); ctx.fillStyle = g; ctx.fillRect(-900, -900, 2900, 3800);
  at(ctx, 540, 1130, 1, Math.sin(t * 3) * .02, () => { phone(ctx, 230, 350, null, '#2b2838'); heart(ctx, 0, 10, 38, '#6b6780', 1, .05); T(ctx, 'এক্স', 0, 85, 58, '#a9a3c4'); });
  const n = pop(t, 24.55, .25); at(ctx, 540, 1130, n, 0, () => { circle(ctx, 0, 0, 215); ctx.lineWidth = 58; ctx.strokeStyle = INK; ctx.stroke(); line(ctx, -140, -140, 140, 140, 58); circle(ctx, 0, 0, 215); ctx.lineWidth = 42; ctx.strokeStyle = '#ff2d2d'; ctx.stroke(); line(ctx, -140, -140, 140, 140, 42, '#ff2d2d'); });
  badge(ctx, t, 21.72, '৩', '#2f63c9');
});
// 7 the accidental like
S(25.3, 27.08, 'cut', (ctx, lt, t) => {
  const L = 26.84, hit = t > L; cam(ctx, t, 1 + lt * .06, 540, 960, hit ? 16 : 0); grad(ctx, '#10122e', '#2a2350');
  ctx.save(); ctx.translate(540, 850); phone(ctx, 800, 1120, () => {
    circle(ctx, -285, -430, 52); fillStroke(ctx, '#ff9ec4', 6); T(ctx, 'এক্স 💔', -210, -450, 66, INK, 0, INK, 'left'); T(ctx, '৭ বছর আগে', -210, -388, 48, '#8a8f9c', 0, INK, 'left');
    ctx.save(); ctx.beginPath(); ctx.rect(-400, -340, 800, 590); ctx.clip(); ctx.translate(0, 0); ctx.fillStyle = '#8fdcff'; ctx.fillRect(-400, -340, 800, 360); ctx.fillStyle = '#2f9fd0'; ctx.fillRect(-400, 0, 800, 90); ctx.fillStyle = '#ffe2a0'; ctx.fillRect(-400, 80, 800, 300); circle(ctx, 240, -220, 60); ctx.fillStyle = '#ffd23a'; ctx.fill();
    { const up = pop(t, 26.3, .3); if (up) drawStick(ctx, C(AUNTY, { x: lerp(560, 235, up), y: 235, s: 470, lean: -.12, armLen: 1.2, arms: { L: { ik: [-.3, -.75] }, R: [.9, -2.2] }, face: { eyes: 'normal', look: [-.6, 0], mouth: 'grin' } })); }
    drawStick(ctx, C(GIRL('#ff5fa2'), { x: -30, y: 215, s: 520, arms: { L: [2.4, .3], R: [.9, -2.2] }, face: { eyes: 'happy', mouth: 'grin' }, blush: 1 })); ctx.restore();
    heart(ctx, -280, 345, hit ? 62 * pop(t, L, .2) : 48, hit ? '#ff2d55' : '#fff'); T(ctx, hit ? 'তুমি লাইক দিয়েছ!' : 'লাইক', hit ? 85 : -140, 335, hit ? 66 : 66, hit ? '#ff2d55' : INK); 
  }); ctx.restore();
  // thumb
  const p = kf(t, [[25.4, [900, 1750]], [26.1, [640, 1400]], [26.5, [560, 1390]], [L, [285, 1215], easeIn], [27.08, [330, 1290]]]); at(ctx, p[0], p[1], 1.25, -.45 + (hit ? 0 : Math.sin(t * 38) * .03), () => { ctx.beginPath(); ctx.roundRect(-62, -20, 124, 700, 62); fillStroke(ctx, HEAD, 11); ctx.beginPath(); ctx.roundRect(-34, 0, 68, 70, 30); fillStroke(ctx, '#ffdcd2', 6); });
  if (hit) { const q = inv(L, L + .24, t); for (let i = 0; i < 9; i++) { const a = i / 9 * TAU; heart(ctx, 260 + Math.cos(a) * 280 * q, 1195 + Math.sin(a) * 280 * q, 30, '#ff2d55', 1 - q * .7); } }
});
// 8 scream
S(27.08, 27.88, 'whip', (ctx, lt, t) => {
  cam(ctx, t, 1 + lt * .35, 540, 900, 20); sunburst(ctx, t * 5, '#e0202f', '#ff5a3a', 540, 800);
  drawStick(ctx, C(HERO, { x: 540, y: 2090, s: 1650, shadow: false, armLen: 1.3, arms: { L: { ik: [-.2, -.72], bend: 1 }, R: { ik: [.2, -.72], bend: 1 } }, face: { eyes: 'wide', eyeR: .05, mouth: 'none', browUp: 1.4 }, deco: (c, hx, hy) => { ellipse(c, hx, hy + .105, .045, .062 + Math.sin(t * 50) * .006); fillStroke(c, '#5a1e24', .013); ellipse(c, hx, hy + .14, .028, .02); c.fillStyle = '#e8707a'; c.fill(); } }));
  for (let i = 0; i < 4; i++) sweat(ctx, [150, 250, 830, 940][i], 470 + i % 2 * 160 + lt * 160, 60);
  at(ctx, 540, 260, pop(t, 27.1, .15), -.05, () => T(ctx, 'নাআআআ!', 0, 0, 172, '#ffe14d', 34));
});
// 8b flee to the moon
GAG(27.88, 2.1, 'cut', (ctx, l) => {
  const moon = l > .75; cam(ctx, l, 1, 540, 960, moon ? 0 : 12); grad(ctx, '#070a24', '#1d1a52');
  const R = rng(31); for (let i = 0; i < 70; i++) { const y = (R() * 2000 + (moon ? 0 : l * 2600)) % 2000; circle(ctx, R() * 1080, y, 2 + R() * 5); ctx.fillStyle = '#fff'; ctx.fill(); }
  if (!moon) {
    const y = lerp(1250, 620, ease(l / .75)); at(ctx, 540, y, 1.25, Math.sin(l * 30) * .03, () => {
      for (let i = 0; i < 3; i++) { ctx.beginPath(); ctx.moveTo(-70 + i * 18, 290); ctx.quadraticCurveTo(0, 620 - i * 90 + Math.sin(l * 70) * 50, 70 - i * 18, 290); ctx.closePath(); ctx.fillStyle = ['#ff5a2a', '#ffb02e', '#fff3a0'][i]; ctx.fill(); }
      for (const k of [-1, 1]) { path(ctx, [[k * 125, 100], [k * 235, 300], [k * 100, 260]]); fillStroke(ctx, '#e0392f', 10); }
      ctx.beginPath(); ctx.moveTo(0, -390); ctx.bezierCurveTo(200, -210, 170, 120, 105, 295); ctx.lineTo(-105, 295); ctx.bezierCurveTo(-170, 120, -200, -210, 0, -390); fillStroke(ctx, '#f3f1fa', 11); ctx.beginPath(); ctx.moveTo(0, -390); ctx.quadraticCurveTo(100, -300, 125, -210); ctx.lineTo(-125, -210); ctx.quadraticCurveTo(-100, -300, 0, -390); fillStroke(ctx, '#e0392f', 9);
      circle(ctx, 0, -40, 118); fillStroke(ctx, '#8fdcff', 14); ctx.save(); circle(ctx, 0, -40, 111); ctx.clip(); drawStick(ctx, C(HERO, { x: 0, y: 330, s: 470, shadow: false, face: { eyes: 'wide', mouth: 'teeth' } })); ctx.restore(); });
    at(ctx, 540, 1455, pop(l, .08, .15), -.02, () => T(ctx, 'পালাও!!', 0, 0, 150, '#ffe14d', 26));
  } else {
    circle(ctx, 180, 400, 120); fillStroke(ctx, '#3a8bff', 9); ctx.save(); circle(ctx, 180, 400, 115); ctx.clip(); for (const q of [[140, 360, 55], [235, 440, 48], [130, 480, 36]]) { circle(ctx, ...q); ctx.fillStyle = '#4fc36a'; ctx.fill(); } ctx.restore();
    ellipse(ctx, 540, 2050, 1150, 900); fillStroke(ctx, '#d9d7e3', 11); for (const q of [[180, 1400, 90, 26], [560, 1600, 130, 36], [900, 1500, 70, 20]]) { ellipse(ctx, ...q); fillStroke(ctx, '#b9b6c9', 6); }
    const up = pop(l, 1.05, .25), sc = l > 1.1; const helm = c => { circle(c, 0, -.765, .27); c.lineWidth = .02; c.strokeStyle = '#dff3ff'; c.stroke(); c.beginPath(); c.arc(0, -.765, .235, Math.PI * 1.08, Math.PI * 1.35); c.lineWidth = .018; c.strokeStyle = 'rgba(255,255,255,.85)'; c.stroke(); };
    ellipse(ctx, 780, 1265, 220, 48); fillStroke(ctx, '#6e6a85', 9);
    ctx.save(); ctx.beginPath(); ctx.rect(400, 0, 800, 1268); ctx.clip(); if (up) drawStick(ctx, C(AUNTY, { x: 780, y: lerp(1950, 1390, up), s: 720, shadow: false, armLen: 1.2, arms: { L: { ik: [-.3, -.62 + Math.sin(l * 22) * .04] }, R: [.9, -2.2] }, face: { eyes: 'happy', mouth: 'grin' }, deco: (c, a, b, h) => { AUNTY.deco(c, a, b, h); helm(c); } })); ctx.restore();
    drawStick(ctx, C(HERO, { x: 290, y: 1290 - (sc ? Math.abs(Math.sin((l - 1.1) * 7)) * 60 : 0), s: 660, arms: sc ? POSE.handsUp.arms : { L: [.4, -.1], R: [1.2, 1.4] }, face: sc ? { eyes: 'wide', look: [.8, 0], mouth: 'o', browUp: 1.3 } : { eyes: 'happy', mouth: 'smile' }, deco: helm }));
    at(ctx, 640, 450, pop(l, 1.18, .18), .02, () => { bubble(ctx, 0, 0, 700, 220, 110, 185); T(ctx, 'বাবা, বিয়ে কবে?', 0, 8, 92, '#8e24aa'); });
    at(ctx, 540, 1455, pop(l, l < 1.05 ? .78 : 1.05, .15), -.02, () => T(ctx, l < 1.05 ? 'এখানে শান্তি...' : 'আন্টি এখানেও!', 0, 0, 112, '#ffe14d', 22));
  }
});
// 9 wedding aunty
function wedding(ctx, off = 0) {
  grad(ctx, '#8e1238', '#c2255c', 0, 1200); const o = ((off % 360) + 360) % 360;
  for (let i = -2; i < 6; i++) { const x = i * 360 - o; ctx.beginPath(); ctx.moveTo(x, 200); ctx.quadraticCurveTo(x + 180, 470, x + 360, 200); ctx.lineTo(x + 360, -300); ctx.lineTo(x, -300); ctx.closePath(); fillStroke(ctx, '#ffd23a', 9); for (let k = 0; k <= 10; k++) { const u = k / 10, y = 200 * (1 - u) * (1 - u) + 2 * 470 * u * (1 - u) + 200 * u * u; circle(ctx, x + u * 360, y, 24); fillStroke(ctx, k % 2 ? '#ff8a1f' : '#ffb52e', 6); } line(ctx, x, 200, x, 1190, 40); line(ctx, x, 200, x, 1190, 26, '#ffe7b0'); for (let y = 260; y < 1180; y += 110) { circle(ctx, x, y, 26); fillStroke(ctx, '#ff8a1f', 6); } }
  floor(ctx, 1190, '#7a1f2b', '#a33242');
}
S(27.88, 31.9, 'cut', (ctx, lt, t) => {
  const say = t > 30.6; cam(ctx, t, say ? 1.06 : 1, 540, 960, t > 30.6 && t < 30.85 ? 10 : 0); wedding(ctx);
  const s = 640; const fe = say ? { eyes: 'wide', look: [.9, 0], mouth: 'o', browUp: 1 } : { eyes: 'happy', mouth: Math.sin(t * 20) > 0 ? 'grin' : 'smile' };
  drawStick(ctx, C(HERO, { x: 290 - (say ? 25 : 0), y: FY, s, armLen: 1.2, lean: say ? -.07 : 0, arms: { L: [.3, -.1], R: { ik: [.24, -.46] } }, face: fe, blush: !say })); plate(ctx, 290 + 640 * .27 - (say ? 40 : 0), FY - 640 * .47, .95);
  const ax = kf(t, [[29.3, 1350], [30.0, 800]]);
  drawStick(ctx, C(AUNTY, { x: ax, y: FY, s: 680, bob: t < 30 ? -Math.abs(Math.sin(t * 14)) * .03 : 0, lean: say ? -.06 : 0, armLen: 1.2, arms: { L: say ? { ik: [-.34, -.58 + Math.sin(t * 16) * .03] } : [.4, .3], R: [.9, -2.2] }, face: { eyes: 'happy', mouth: 'grin', browUp: say ? 1 : 0 } }));
  at(ctx, 600, 470, pop(t, 30.62), 0, () => { bubble(ctx, 0, 0, 780, 220, 210, 215); T(ctx, 'এবার তোমার পালা!', 0, 8, 92, '#c2185b'); });
  if (say) sweat(ctx, 160, 690 + (t - 30.6) * 60, 40);
  badge(ctx, t, 27.95, '৪', '#1b8f5a');
});
// 10 run
S(31.9, 33.47, 'whip', (ctx, lt, t) => {
  cam(ctx, t, 1.02, 540, 960, 5); wedding(ctx, lt * 1500);
  for (let i = 0; i < 10; i++) { const x = 1400 - ((lt * 3200 + i * 397) % 1900); line(ctx, x, 560 + i * 73, x + 240, 560 + i * 73, 8, 'rgba(255,255,255,.5)'); }
  const x = 690 + lt * 40, y = FY - Math.abs(Math.sin(t * 13)) * 40, s = 640;
  for (let i = 0; i < 4; i++) { const p = (t * 3 + i / 4) % 1; puff(ctx, x - 130 - p * 200, FY - 10 - p * 50, 30 + p * 40, t, '#f3d9c8', i + 2, 1 - p); }
  drawStick(ctx, C(AUNTY, { x: 260 + lt * 40, y: FY - Math.abs(Math.sin(t * 12)) * 30, s: 620, lean: .2, legs: run(t), armLen: 1.2, arms: { L: [.6, -.6], R: { ik: [.35, -.62] } }, face: { eyes: 'normal', look: [1, 0], mouth: 'grin', browAng: .3 } }));
  drawStick(ctx, C(HERO, { x, y, s, lean: .22, legs: run(t, 17, .95), armLen: 1.95, arms: { L: { ik: [-.13, -1.02], bend: 1 }, R: { ik: [.13, -1.02], bend: 1 } }, face: { eyes: 'wide', look: [-.6, 0], mouth: 'teeth' } })); plate(ctx, x + 148, y - 655, 1.45);
  at(ctx, 330, 440, pop(t, 32.3), -.04, () => { bubble(ctx, 0, 0, 520, 170, -20, 190); T(ctx, 'বাবা, দাঁড়াও!', 0, 8, 82, '#8e24aa'); });
});
// 11 piggy bank
S(33.47, 36.9, 'whip', (ctx, lt, t) => {
  cam(ctx, t, 1 + lt * .02); sunburst(ctx, t, '#58c4b8', '#4ab6aa', 640, 900); floor(ctx, 1190, '#2f8f86', '#3fa79d');
  const c = ((t - 34.3) * 2.2), on = c > 0, p = c % 1, sq = on ? 1 + Math.max(0, .06 - (p < .3 ? p * .2 : .06)) : 1, X = 700, Y = 1000;
  ctx.save(); ctx.translate(X, Y + 230); ctx.scale(1 / sq, sq); ctx.translate(0, -230);
  for (const x of [-150, -60, 80, 160]) { rrect(ctx, x - 32, 150, 64, 95, 14); fillStroke(ctx, '#f084a8', 9); }
  ellipse(ctx, 0, 0, 270, 200); fillStroke(ctx, '#ff9dbd', 11); ellipse(ctx, -60, -70, 110, 50, -.3); ctx.fillStyle = 'rgba(255,255,255,.3)'; ctx.fill();
  path(ctx, [[-170, -150], [-190, -265], [-80, -190]]); fillStroke(ctx, '#f084a8', 9); ellipse(ctx, -245, 10, 62, 52); fillStroke(ctx, '#f084a8', 9); for (const k of [-22, 16]) { ellipse(ctx, -248 + k, 10, 9, 15); ctx.fillStyle = INK; ctx.fill(); }
  ctx.beginPath(); ctx.arc(-150, -45, 24, Math.PI * 1.1, Math.PI * 1.9); ctx.lineWidth = 11; ctx.strokeStyle = INK; ctx.stroke(); rrect(ctx, -30, -196, 130, 20, 10); ctx.fillStyle = INK; ctx.fill();
  ctx.beginPath(); ctx.arc(290, -20, 28, 0, 5); ctx.lineWidth = 12; ctx.strokeStyle = INK; ctx.stroke(); T(ctx, t < 35.6 ? 'বিয়ের' : 'বিরিয়ানি', 45, 0, t < 35.6 ? 96 : 96 * pop(t, 35.6), t < 35.6 ? '#fff' : '#ffe14d', 18); T(ctx, 'ফান্ড', 45, 95, 84, '#fff', 16); ctx.restore();
  if (on) coin(ctx, X + 35, lerp(480, 800, easeIn(Math.min(1, p * 1.25))), p < .78 ? 58 : .01, Math.cos(t * 12) * .5 + .6);
  drawStick(ctx, C(HERO, { x: 260, y: FY, s: 700, armLen: 1.3, bob: -Math.abs(Math.sin(t * 7)) * .02, arms: { L: [.9, -2.2], R: { ik: [.37, -.7 - (on ? Math.sin(p * Math.PI) * .12 : 0)] } }, face: { eyes: t > 35.6 ? 'smug' : 'normal', look: [.8, 0], mouth: t > 35.6 ? 'smirk' : 'grin' } }));
  at(ctx, 800, 450, pop(t, 35.62), Math.sin(t * 5) * .04, () => { rrect(ctx, -125, -80, 250, 200, 14); fillStroke(ctx, '#e0392f', 9); ctx.fillStyle = '#ffd23a'; ctx.fillRect(-20, -78, 40, 196); rrect(ctx, -145, -115, 290, 62, 12); fillStroke(ctx, '#ff5a4d', 9); for (const k of [-1, 1]) { ellipse(ctx, k * 48, -140, 48, 26, k * -.4); fillStroke(ctx, '#ffd23a', 8); } cross(ctx, 0, 0, 125, inv(36.2, 36.45, t)); });
  badge(ctx, t, 33.5, '৫', '#e0392f');
});
// 12 rich
S(36.9, 39.42, 'whip', (ctx, lt, t) => {
  const r = t > 38.65; cam(ctx, t, 1 + lt * .03, 540, 960, r && t < 38.95 ? 12 : 0); sunburst(ctx, t, '#7a3fc4', '#8c50d6', 540, 900); floor(ctx, 1190, '#4f2790', '#6a3cb0');
  at(ctx, 855, 420, pop(t, 37.25), .06, () => { rrect(ctx, -150, -160, 300, 320, 24); fillStroke(ctx, '#fff', 9); rrect(ctx, -150, -160, 300, 100, 24); fillStroke(ctx, '#ff3d6e', 9); T(ctx, 'ফেব্রুয়ারি', 0, -103, 64, '#fff'); T(ctx, '১৪', 0, 60, 190, '#ff3d6e'); });
  // broke couple
  for (const [x, B] of [[150, BOY('#2f63c9')], [930, BOY('#3fa35b')]]) { drawStick(ctx, C(B, { x, y: FY - 30, s: 370, arms: { L: [.9, .4], R: [.9, .4] }, face: { eyes: 'normal', look: [x < 500 ? 1 : -1, -.4], mouth: 'frown', browAng: -.4 } })); T(ctx, 'পকেট ০৳', x, FY - 425, 48, '#fff', 13); }
  const R = rng(12); for (let i = 0; i < 26; i++) note(ctx, 540 + (R() - .5) * 560, FY + 30 - R() * 190 * (1 - Math.abs(i - 13) / 20), .95, (R() - .5) * 1.2);
  const y = 1160;
  drawStick(ctx, C(HERO, { x: 540, y, s: 690, shadow: false, armLen: 1.1, arms: r ? POSE.handsUp.arms : { L: [.9, -2.2], R: [.9, -2.2] }, legs: { L: [.35, -.2], R: [.35, -.2] }, face: { eyes: 'normal', mouth: r ? 'grin' : 'smirk', brow: false }, deco: (c, a, b, h) => { shades(c, a, b - (1 - easeOut(inv(37.7, 38, t))) * .5); if (t > 38.2) crown(c, a, b - (1 - easeOut(inv(38.2, 38.45, t))) * .3, h); } }));
  for (let i = 0; i < 12; i++) note(ctx, 540 + (R() - .5) * 500, FY + 45 - R() * 90, .95, (R() - .5) * 1.2);
  if (t > 37.9) for (let i = 0; i < 14; i++) { const v = 500 + R() * 400, x = R() * 1080; note(ctx, x + Math.sin(t * 4 + i) * 40, ((t - 37.9) * v - R() * 900), .75, t * 2 + i); }
});
// 13 limited edition toy box
S(39.42, 43.32, 'whip', (ctx, lt, t) => {
  const g = t > 42.0; cam(ctx, t, 1 + lt * .015, 540, 960, t > 42.05 && t < 42.35 ? 14 : 0); sunburst(ctx, t, g ? '#ffcf3a' : '#3aa0ff', g ? '#ffbe14' : '#2f93f2', 540, 850);
  at(ctx, 540, 800, lerp(.6, 1, pop(t, 39.42, .4)), Math.sin(t * 2.2) * .025, () => {
    path(ctx, [[-380, -540], [-60, -540], [-60, -600], [60, -600], [60, -540], [380, -540], [380, 540], [-380, 540]]); fillStroke(ctx, g ? '#e0392f' : '#7a4bc4', 13);
    rrect(ctx, -300, -300, 600, 700, 40); fillStroke(ctx, '#fff4d6', 11);
    ctx.save(); rrect(ctx, -300, -300, 600, 700, 40); ctx.clip(); ctx.fillStyle = '#ffe3a0'; ctx.fillRect(-300, 290, 600, 200);
    drawStick(ctx, C(HERO, { x: 0, y: 355, s: 650, arms: g ? { L: [.9, -2.2], R: [2.5, .3] } : { L: [.35, -.1], R: [.35, -.1] }, face: { eyes: t < 40.5 ? 'normal' : g ? 'normal' : 'happy', mouth: g ? 'grin' : 'smile', look: [0, 0] }, blush: 1, deco: g ? shades : null }));
    for (const k of [-190, -40]) { } ctx.restore();
    path(ctx, [[-250, 380], [-60, -290], [30, -290], [-160, 380]]); ctx.fillStyle = 'rgba(255,255,255,.16)'; ctx.fill();
    T(ctx, g ? 'লিমিটেড এডিশন' : 'সিঙ্গেল', 0, -410, g ? 96 : 175, g ? '#ffe14d' : '#fff', 24); if (g) at(ctx, 285, 235, 1.12 * pop(t, 42.5, .25), .12, () => { burst(ctx, 0, 0, 165, 16, '#2f63c9', 33, .84); T(ctx, '৯০% ছাড়!', 0, -28, 66, '#ffe14d', 12); T(ctx, 'তবু কেউ নেয়নি', 0, 34, 42, '#fff', 9); }); if (!g) cross(ctx, 0, -415, 105, inv(41.1, 41.35, t));
    T(ctx, g ? 'স্টক: মাত্র ১ পিস' : 'মডেল ২০২৭', 0, 470, 84, '#fff', 14);
  });
  if (g) { confetti(ctx, t, 40, 420); for (let i = 0; i < 6; i++) sparkle(ctx, [150, 930, 100, 970, 80, 840][i], [330, 420, 800, 700, 1050, 250][i], 80 * Math.abs(Math.sin(t * 5 + i)), 1); }
});
let FIN = 0; // seconds into the closing gag
// 14 sim company
S(43.32, 47.2, 'cut', (ctx, lt, t) => {
  const sad = t > 45.2, end = FIN > .75; cam(ctx, t, sad ? 1.08 : 1, 540, 960, t > 44 && t < 44.5 ? 6 : 0);
  grad(ctx, sad ? '#4a5a78' : '#ffd9e6', sad ? '#6b7a96' : '#ffb3cc', 0, 1200); floor(ctx, 1190, sad ? '#3c475e' : '#c9738f', sad ? '#55627d' : '#e08ba6');
  // sofa, aunty rises behind it
  if (FIN > 0) drawStick(ctx, C(AUNTY, { x: 770, y: lerp(1720, 1190, pop(FIN, .1, .3)), s: 720, shadow: false, armLen: 1.2, arms: { L: { ik: [-.3, -.62 + Math.sin(FIN * 18) * .03] }, R: [.9, -2.2] }, face: { eyes: 'normal', look: [-.8, 0], mouth: 'grin', browUp: 1 } }));
  const so = sad ? '#3a6ea5' : '#3f8fe0'; rrect(ctx, 130, 800, 820, 400, 70); fillStroke(ctx, so, 11); for (const x of [90, 850]) { rrect(ctx, x, 920, 140, 330, 60); fillStroke(ctx, so, 11); }
  const hop = !sad && t > 44 ? Math.abs(Math.sin(t * 12)) * -.05 : 0;
  drawStick(ctx, C(HERO, { x: 420, y: FY, s: 780, bob: hop, armLen: 1.25, lean: sad ? -.02 : 0, headTilt: sad ? -.1 : 0, blush: !sad, arms: FIN > .25 ? { L: { ik: [-.19, -.7] }, R: { ik: [.19, -.7] } } : { L: sad ? [.15, 0] : [2.3 + Math.sin(t * 16) * .2, .4], R: FIN ? [.2, 0] : { ik: [.33, -.6] } }, face: FIN > .25 ? { eyes: 'wide', look: [.8, 0], mouth: 'teeth', browUp: 1 } : sad ? { eyes: 'half', look: t < 46.6 ? [.8, .1] : [0, 0], mouth: 'flat', browUp: -.4, blink: t > 46.75 && t < 46.95 ? 1 : 0 } : { eyes: t > 44 ? 'wide' : 'normal', look: [.8, 0], mouth: 'grin', browUp: 1 } }));
  if (!sad) { hearts(ctx, t, 760, 620, 7, 330, 260); at(ctx, 420 + 780 * .37, FY - 780 * .64, 1, t > 44.05 ? Math.sin(t * 80) * .1 : 0, () => { phone(ctx, 150, 260, () => heart(ctx, 0, 0, 40), '#fff'); if (t > 44.05) { circle(ctx, 70, -125, 36); fillStroke(ctx, '#ff2d2d', 7); T(ctx, '১', 70, -120, 52); } }); }
  else if (!FIN) { const k = pop(t, 45.2, .3); at(ctx, lerp(709, 765, k), lerp(790, 680, k), lerp(.4, 1, k), .04, () => { phone(ctx, 480, 760, () => { ctx.fillStyle = '#1b8f5a'; ctx.fillRect(-300, -400, 600, 150); T(ctx, 'সিম কোম্পানি', 0, -285, 72, '#fff'); rrect(ctx, -200, -200, 400, 480, 36); ctx.fillStyle = '#e8ecf3'; ctx.fill(); ['প্রিয় গ্রাহক,', 'কেউ আপনাকে', 'মিস করেনি।', 'তাই ৫ জিবি', 'মাত্র ৪৯৳!'].forEach((s, i) => T(ctx, s, 0, -140 + i * 92, i === 1 || i === 2 ? 64 : 60, i === 1 || i === 2 ? '#e0392f' : INK)); }); }); }
  if (FIN > 0) at(ctx, 480, 380, pop(FIN, .3), -.02, () => { bubble(ctx, 0, 0, 840, 230, 200, 235); T(ctx, 'মেয়েটা কিন্তু ডাক্তার!', 0, 8, 92, '#8e24aa'); });
  if (end) { const k = pop(FIN, .75, .3); confetti(ctx, t, 60, 380); at(ctx, 540, 1430, k * .92, -.02, () => { rrect(ctx, -490, -145, 980, 290, 50); fillStroke(ctx, '#ffd23a', 12); T(ctx, 'হ্যাপি নিউ ইয়ার ২০২৭', 0, -52, 106, '#e0392f', 16, '#fff'); T(ctx, 'সিঙ্গেল সমাজ জিন্দাবাদ!', 0, 65, 92, INK); }); }
});
GAG(47.2, 1.95, 'cut', (ctx, l) => { FIN = l + 1e-3; SHOTS.find(s => s.start === 43.32).draw(ctx, 3.9, 47.2 + l); FIN = 0; });
