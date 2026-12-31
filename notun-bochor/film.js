// THE FILM: every frame is a pure function of t.
(function () {
  const { U, G, Ch, Studio, Shots } = globalThis, S = globalThis.SCORE;
  const { T, BEAT, ev } = S, { clamp, lerp, ease } = U, W = G.W, H = G.H;
  const BN = '"Baloo Da Bn","Baloo Da Lt"', TITLE = '"Galada Bn","Galada Lt"';
  const hero0 = { skin: '#C98F62', hair: '#1D1715', hairStyle: 'hijab', hijab: '#D98C9C', outfit: 'kameez', shirt: '#3F7C85', trim: '#F1DDB0', collar: '#F1DDB0', bottoms: 'shalwar', shorts: '#EADFC8', shoes: '#8A5A3A', sleeves: 'long', build: 'slim' }; // Nadia
  const HERO = 300;
  const person = (ctx, o) => {
    if ((o.pose === 'stand' || o.pose === 'walk') && !o.gesture) { // arms hang loosely, swinging a little with the step
      const w = o.pose === 'walk' ? Math.cos(2 * Math.PI * (o.walk || 0)) * 12 : 0;
      o = { ...o, handL: o.handL || [-100 - w, -152], handR: o.handR || [100 - w, -152] };
    }
    Ch.person(ctx, o);
  };
  const blinkAt = (t) => ((t * 0.37) % 1 < 0.04 ? 1 : 0);

  // ---------- helpers ----------
  function txt(ctx, s, x, y, { size = 60, fam = BN, w = 700, color = '#fff', align = 'center', alpha = 1, shadow = null, stroke = null, sw = 10 } = {}) {
    if (alpha <= 0) return;
    ctx.save(); ctx.globalAlpha *= alpha; ctx.font = `${w} ${size}px ${fam}`; ctx.textAlign = align; ctx.textBaseline = 'alphabetic';
    if (shadow) { ctx.shadowColor = shadow; ctx.shadowBlur = size * 0.45; }
    if (stroke) { ctx.lineJoin = 'round'; ctx.lineWidth = sw; ctx.strokeStyle = stroke; ctx.strokeText(s, x, y); }
    ctx.fillStyle = color; ctx.fillText(s, x, y); ctx.restore();
  }
  function caption(ctx, c, t) {
    if (t < c.t || t > c.end) return;
    const out = clamp((c.end - t) / 0.35), size = 84;
    const col = c.warm ? '#FFE3A8' : c.day ? '#5A2D1C' : '#FFF6E4';
    const sh = c.day ? 'rgba(255,248,225,0.95)' : 'rgba(5,6,20,0.9)';
    let n = 0;
    c.lines.forEach((line, li) => {
      const words = line.split(' ');
      ctx.font = `700 ${size}px ${BN}`;
      const sp = ctx.measureText(' ').width, ws = words.map((w) => ctx.measureText(w).width);
      let x = W / 2 - (ws.reduce((a, b) => a + b, 0) + sp * (words.length - 1)) / 2;
      words.forEach((w, i) => {
        const p = ease.outCubic(clamp((t - c.t - n * 0.16) / 0.5)); n++;
        txt(ctx, w, x, 335 + li * 112 + (1 - p) * 26, { size, color: col, align: 'left', alpha: p * out, shadow: sh, stroke: c.dark ? '#3B2A5E' : null, sw: 14 });
        x += ws[i] + sp;
      });
    });
  }
  function light(ctx, x, y, r, stops) { // multiply: the scene is drawn lit, then the dark closes in
    ctx.save(); ctx.globalCompositeOperation = 'multiply';
    const g = ctx.createRadialGradient(x, y, 0, x, y, r); stops.forEach(([p, c]) => g.addColorStop(p, c));
    ctx.fillStyle = g; ctx.fillRect(-300, -300, W + 600, H + 600); ctx.restore();
  }
  function glow(ctx, x, y, r, rgb, a) {
    if (a <= 0) return;
    ctx.save(); ctx.globalCompositeOperation = 'screen';
    const g = ctx.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, `rgba(${rgb},${a})`); g.addColorStop(0.45, `rgba(${rgb},${a * 0.35})`); g.addColorStop(1, `rgba(${rgb},0)`);
    ctx.fillStyle = g; ctx.fillRect(x - r, y - r, 2 * r, 2 * r); ctx.restore();
  }
  function grad(ctx, cols) { const g = ctx.createLinearGradient(0, 0, 0, H); cols.forEach((c, i) => g.addColorStop(i / (cols.length - 1), c)); ctx.fillStyle = g; ctx.fillRect(-300, -300, W + 600, H + 600); }
  const mix = (a, b, k) => { const p = (h, i) => parseInt(h.slice(i, i + 2), 16); return '#' + [1, 3, 5].map((i) => Math.round(lerp(p(a, i), p(b, i), clamp(k))).toString(16).padStart(2, '0')).join(''); };
  function rain(ctx, t, n, x0, y0, w, h, a = 0.35, sp = 1500, len = 46) {
    ctx.save(); ctx.beginPath(); ctx.rect(x0, y0, w, h); ctx.clip(); ctx.strokeStyle = `rgba(190,210,245,${a})`; ctx.lineWidth = 3; ctx.lineCap = 'round'; ctx.beginPath();
    for (let i = 0; i < n; i++) {
      const v = sp * (0.8 + 0.4 * U.hash(i, 3)), y = y0 - len + ((U.hash(i, 1) * h * 2 + t * v) % (h + len * 2)), x = x0 + U.hash(i, 2) * (w + 80) - (y - y0) * 0.08;
      ctx.moveTo(x, y); ctx.lineTo(x - len * 0.08, y + len);
    }
    ctx.stroke(); ctx.restore();
  }
  function sheet(ctx, x, y, w, h, rot, word, seed, o = {}) {
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); if (o.sy) ctx.scale(1, o.sy);
    G.rrect(ctx, -w / 2, -h / 2, w, h, 6, { fill: o.fill || '#EFE7D6', lw: 4, seed, hatch: { color: 'rgba(90,70,40,0.10)', gap: 10 } });
    for (let i = 0; i < 2; i++) G.line(ctx, [[-w * 0.36, h * (0.2 + i * 0.13)], [w * (0.34 - i * 0.2), h * (0.2 + i * 0.13)]], { color: 'rgba(60,50,50,0.35)', lw: 4, seed: seed + 3 + i });
    txt(ctx, word, 0, h * 0.02, { size: o.size || 46, color: o.color || '#B3362B' });
    ctx.restore();
  }

  // two open, upturned palms with fingers, side by side (the dua)
  function palms(ctx, cx, cy, k) {
    for (const s of [-1, 1]) {
      ctx.save(); ctx.translate(cx + s * 27 * k, cy); ctx.scale(s * k, k); ctx.rotate(0.12);
      for (let i = 0; i < 4; i++) G.limb(ctx, [[-15 + i * 10, -14], [-16 + i * 11, -36 - [6, 11, 9, 2][i]]], { color: hero0.skin, lw: 9, seed: 390 + i });
      G.limb(ctx, [[18, 6], [32, -12]], { color: hero0.skin, lw: 10, seed: 395 });
      G.ellipse(ctx, 0, 0, 23, 24, { fill: hero0.skin, lw: 3.5, seed: 396 });
      G.line(ctx, [[-10, -4], [2, 4], [12, 0]], { color: 'rgba(90,45,20,0.5)', lw: 2.5, seed: 397 });
      ctx.restore();
    }
  }
  // tears roll down the cheeks and fall. (hx, hy, k): the character's origin and scale; ey: its eye line
  function tears(ctx, t, hx, hy, k, ey, list) {
    const q = k / 4.1;
    for (const [side, t0] of list) {
      const a = t - t0; if (a < 0) continue;
      const x = hx + side * 40 * k, y0 = hy + ey * k, u = clamp(a / 0.55), y = y0 + (ease.inQuad(u) * 205 + Math.max(0, a - 0.55) ** 2 * 1500) * q;
      ctx.strokeStyle = 'rgba(200,225,255,0.6)'; ctx.lineWidth = Math.max(5, 12 * q); ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(x, y0); ctx.lineTo(x, Math.min(y, y0 + 190 * q)); ctx.stroke();
      const z = Math.max(0.42, q); ctx.fillStyle = '#CFE4FF'; ctx.beginPath(); ctx.moveTo(x, y - 50 * z); ctx.quadraticCurveTo(x + 42 * z, y + 14 * z, x, y + 26 * z); ctx.quadraticCurveTo(x - 42 * z, y + 14 * z, x, y - 50 * z); ctx.fill();
      glow(ctx, x, y, 70 * z, '190,220,255', 0.6);
    }
  }

  // ---------- the room ----------
  function calendar(ctx, day, x, y) {
    G.rrect(ctx, x, y, 210, 250, 10, { fill: '#F4EDE0', lw: 5, seed: 41 });
    G.rrect(ctx, x, y, 210, 66, 10, { fill: '#B23A48', lw: 5, seed: 42 });
    txt(ctx, 'ডিসেম্বর', x + 105, y + 47, { size: 40, color: '#FFF3DC' });
    txt(ctx, day, x + 105, y + 192, { size: 118, color: '#2A2320' });
    txt(ctx, '২০২৬', x + 105, y + 236, { size: 32, color: '#7A6A5A' });
  }
  function room(ctx) {
    ctx.fillStyle = '#7F8BB0'; ctx.fillRect(-300, -300, W + 600, H + 600);
    for (let i = -1; i < 9; i++) G.line(ctx, [[i * 150, -100], [i * 150, 1340]], { color: 'rgba(40,45,90,0.10)', lw: 10, seed: 20 + i });
    G.poly(ctx, [[-100, 1340], [W + 100, 1340], [W + 100, H + 100], [-100, H + 100]], { fill: '#A98263', lw: 5, seed: 30, hatch: { color: 'rgba(70,35,15,0.18)', gap: 14, angle: 0.02 } });
    G.rrect(ctx, -60, 1310, W + 120, 36, 4, { fill: '#5E668C', lw: 4, seed: 31 });
    calendar(ctx, '৩১', 120, 600);
  }
  function roomWindow(ctx, t) {
    const x = 610, y = 560, w = 330, h = 420;
    G.rrect(ctx, x, y, w, h, 8, { fill: '#26315E', lw: 6, seed: 50 });
    rain(ctx, t, 34, x + 8, y + 8, w - 16, h - 16, 0.5, 900, 34);
    G.line(ctx, [[x + w / 2, y], [x + w / 2, y + h]], { color: '#4A3428', lw: 14, seed: 51 }); G.line(ctx, [[x, y + h / 2], [x + w, y + h / 2]], { color: '#4A3428', lw: 14, seed: 52 });
    G.rrect(ctx, x - 24, y + h, w + 48, 28, 6, { fill: '#6B4A38', lw: 5, seed: 53 });
  }
  function fallenPapers(ctx, t) {
    S.papers.forEach((p, i) => {
      const u = clamp((t - (p.t - 1.5)) / 1.5); if (u <= 0) return;
      const sway = Math.sin(u * 9 + i) * 130 * (1 - u);
      sheet(ctx, lerp(p.x < 540 ? -180 : W + 180, p.x, ease.outQuad(u)) + sway * 0.5, lerp(560, p.y, ease.inQuad(u) * 0.6 + u * 0.4), 250, 190, p.rot + (1 - u) * Math.sin(u * 8 + i) * 0.7, p.word, 60 + i * 7, { sy: lerp(1, 0.72, u) });
    });
  }
  function heroSad(ctx, t, o = {}) {
    const br = Math.sin(t * 1.9);
    person(ctx, { x: 540, y: 1480, s: 1.75, pose: 'floor', style: hero0, seed: HERO, eyes: 'closed', brows: 'worried', mouth: 'flat', headRot: 0.05 + br * 0.012, headY: 26 + br * 2, sy: 1 + br * 0.006, handL: [-34, -6], handR: [34, -4], ...o });
  }
  const shotRoom = (ctx, t) => {
    room(ctx); roomWindow(ctx, t); heroSad(ctx, t); fallenPapers(ctx, t);
    light(ctx, 700, 1050, 1250, [[0, '#D2DAFA'], [0.45, '#8591C8'], [1, '#2A2F5E']]);
    glow(ctx, 775, 770, 520, '150,175,255', 0.22);
  };

  // ---------- the results board ----------
  const NAMES = ['সুমাইয়া', 'রাকিব', 'তানভীর', 'মিম', 'আরিফ'];
  function board(ctx, t, won) {
    ctx.fillStyle = won ? '#F0D7A6' : '#8D94AC'; ctx.fillRect(-300, -300, W + 600, H + 600);
    G.poly(ctx, [[-100, 1400], [W + 100, 1400], [W + 100, H + 100], [-100, H + 100]], { fill: won ? '#C99A62' : '#757A8E', lw: 5, seed: 70, hatch: { color: 'rgba(50,30,20,0.16)', gap: 13 } });
    G.rrect(ctx, 190, 540, 700, 640, 12, { fill: '#7A5234', lw: 7, seed: 71, hatch: { color: 'rgba(0,0,0,0.15)', gap: 9 } });
    G.rrect(ctx, 230, 580, 620, 560, 4, { fill: '#FBF6EA', lw: 4, seed: 72 });
    txt(ctx, 'ফলাফল', 540, 664, { size: 66, color: '#27305C' });
    G.line(ctx, [[280, 690], [800, 690]], { color: '#27305C', lw: 4, seed: 73 });
    const rows = won ? ['নাদিয়া', ...NAMES.slice(0, 4)] : NAMES;
    rows.forEach((n, i) => {
      txt(ctx, `${'১২৩৪৫'[i]}.  ${n}`, 330, 762 + i * 82, { size: 54, align: 'left', color: won && !i ? '#C2410C' : '#3A3330' });
      G.line(ctx, [[690, 745 + i * 82], [710, 765 + i * 82], [750, 718 + i * 82]], { color: '#3D8A5A', lw: 9, seed: 80 + i });
    });
  }
  const shotBoard = (ctx, t, s) => {
    board(ctx, t, false);
    const hop = (k) => -Math.abs(Math.sin(t * 4.5 + k)) * 34;
    [[185, '#D98B5F', 'ponytail', '#D9A441'], [500, '#8A5A3C', 'curlytop', '#4C9A84'], [800, '#C98F62', 'long', '#C9688A']].forEach(([x, skin, hs, shirt], i) =>
      person(ctx, { x, y: 1370 + hop(i), s: 0.92, pose: 'stand', gesture: 'cheer', eyes: 'happy', mouth: 'open', seed: 400 + i * 50, style: { skin, hairStyle: hs, hair: '#211A18', outfit: 'tee', shirt, bottoms: 'pants', shorts: '#38405E' } }));
    ctx.fillStyle = 'rgba(60,68,105,0.42)'; ctx.fillRect(-300, -300, W + 600, H + 600);
    // the hero in front, turned down, walking out of the picture
    person(ctx, { x: 640 + s.dt * 26, y: 1960, s: 1.75, pose: 'walk', walk: s.dt * 0.38, style: hero0, seed: HERO, eyes: 'closed', brows: 'worried', mouth: 'wavy', headRot: 0.1, headY: 20 });
    light(ctx, 640, 1350, 1500, [[0, '#C8CEEA'], [0.55, '#7881AE'], [1, '#2A2F58']]);
  };

  // ---------- alone in the rain ----------
  const shotRain = (ctx, t, s) => {
    grad(ctx, ['#141B3C', '#2C3968', '#4C5E8E']);
    for (let i = 0; i < 7; i++) {
      const x = -140 + i * 200 - s.dt * 14, h = 420 + U.hash(i, 8) * 420;
      G.rrect(ctx, x, 1330 - h, 180, h + 60, 4, { fill: i % 2 ? '#1F2850' : '#263160', lw: 4, seed: 90 + i });
      for (let k = 0; k < 8; k++) if (U.hash(i, k, 4) > 0.62) { ctx.fillStyle = 'rgba(255,214,140,0.6)'; ctx.fillRect(x + 30 + (k % 2) * 74, 1370 - h + Math.floor(k / 2) * 92, 42, 48); }
    }
    G.poly(ctx, [[-100, 1360], [W + 100, 1360], [W + 100, H + 100], [-100, H + 100]], { fill: '#2A3158', lw: 5, seed: 98, hatch: { color: 'rgba(160,185,240,0.12)', gap: 16, angle: 0 } });
    const lx = 850 - s.dt * 24;
    G.limb(ctx, [[lx, 1480], [lx, 1050], [lx, 740], [lx - 100, 700]], { color: '#39406A', lw: 20, seed: 99 });
    G.ellipse(ctx, lx - 118, 722, 46, 26, { fill: '#FFE3A0', lw: 5, seed: 100 });
    glow(ctx, lx - 118, 740, 640, '255,205,120', 0.42);
    person(ctx, { x: 350 + s.dt * 40, y: 1610, s: 1.55, pose: 'walk', walk: s.dt * 0.42, style: hero0, seed: HERO, eyes: 'closed', brows: 'worried', mouth: 'wavy', headRot: 0.07, headY: 18 });
    for (let i = 0; i < 16; i++) { // ripples
      const p = (t * 1.3 + U.hash(i, 5)) % 1, c = Math.floor(t * 1.3 + U.hash(i, 5));
      ctx.strokeStyle = `rgba(200,218,255,${0.45 * (1 - p)})`; ctx.lineWidth = 3; ctx.beginPath(); ctx.ellipse(U.hash(i, c, 6) * W, 1480 + U.hash(i, c, 7) * 400, 8 + p * 52, 3 + p * 15, 0, 0, 7); ctx.stroke();
    }
    rain(ctx, t, 150, 0, 0, W, H, 0.32, 1900, 74);
    light(ctx, lx - 160, 1050, 1300, [[0, '#FFFFFF'], [0.5, '#A6AFDC'], [1, '#3A4175']]);
  };

  // ---------- the tear ----------
  const shotTear = (ctx, t, s) => {
    grad(ctx, ['#10142F', '#222A56', '#141837']);
    rain(ctx, t, 60, 0, 0, W, H, 0.10, 900, 60);
    const S0 = 4.1, hx = 540, hy = 2320;
    const open = t < ev.tear - 0.5 ? 'worried' : 'closed';
    person(ctx, { x: hx, y: hy, s: S0, pose: 'floor', style: hero0, seed: HERO, eyes: open === 'closed' ? 'closed' : 'normal', lookY: 0.7, brows: 'worried', mouth: 'wavy', headRot: 0, shadow: false, sy: 1 + Math.sin(t * 7) * 0.0025 });
    light(ctx, 540, 1300, 1250, [[0, '#E4E9FF'], [0.5, '#8F9AD2'], [1, '#232855']]);
    tears(ctx, t, hx, hy, S0, -236, [[-1, ev.tear - 0.55], [1, ev.tear + 0.35]]);
  };

  // ---------- the prayer: deep night, a mat, moonlight ----------
  function nightRoom(ctx, t) {
    room(ctx);
    const x = 610, y = 560, w = 330, h = 420;
    G.rrect(ctx, x, y, w, h, 8, { fill: '#1C2654', lw: 6, seed: 50 });
    for (let i = 0; i < 14; i++) { ctx.fillStyle = `rgba(255,250,225,${0.4 + 0.5 * Math.abs(Math.sin(t + i * 2))})`; ctx.beginPath(); ctx.arc(x + 20 + U.hash(i, 41) * (w - 40), y + 20 + U.hash(i, 42) * (h - 40), 3, 0, 7); ctx.fill(); }
    glow(ctx, x + 235, y + 105, 150, '255,240,190', 0.8);
    ctx.fillStyle = '#FFF3CC'; ctx.beginPath(); ctx.arc(x + 235, y + 105, 46, 0, 7); ctx.fill();
    G.line(ctx, [[x + w / 2, y], [x + w / 2, y + h]], { color: '#4A3428', lw: 14, seed: 51 }); G.line(ctx, [[x, y + h / 2], [x + w, y + h / 2]], { color: '#4A3428', lw: 14, seed: 52 });
    G.rrect(ctx, x - 24, y + h, w + 48, 28, 6, { fill: '#6B4A38', lw: 5, seed: 53 });
  }
  function mat(ctx, y0, y1, a, b) { // a prayer mat in perspective: plain borders and a simple arch
    const P = (u, v) => { const k = Math.sqrt(v), y = lerp(y0, y1, v), hw = lerp(a, b, v); return [540 + (u - 0.5) * 2 * hw, y + k * 0]; };
    G.poly(ctx, [P(0, 0), P(1, 0), P(1, 1), P(0, 1)], { fill: '#8E2F3C', lw: 5, seed: 300, hatch: { color: 'rgba(0,0,0,0.12)', gap: 9 } });
    G.poly(ctx, [P(0.06, 0.08), P(0.94, 0.08), P(0.94, 0.92), P(0.06, 0.92)], { fill: '#B8894A', lw: 3, seed: 301 });
    G.poly(ctx, [P(0.1, 0.14), P(0.9, 0.14), P(0.9, 0.86), P(0.1, 0.86)], { fill: '#2F6B5E', lw: 3, seed: 302, hatch: { color: 'rgba(0,0,0,0.12)', gap: 9 } });
    for (let i = 0; i <= 26; i++) for (const s of [0, 1]) { const [x, y] = P(s, i / 26); G.line(ctx, [[x, y], [x + (s ? 18 : -18), y + 2]], { color: '#E8D3A2', lw: 4, seed: 303 + i }); }
  }
  const moon = (ctx, t, x, y) => {
    light(ctx, x, y, 1250, [[0, '#FFF3DC'], [0.4, '#A9A6D2'], [1, '#262B5C']]);
    ctx.save(); ctx.globalCompositeOperation = 'screen'; // a shaft of moonlight from the window
    const g = ctx.createLinearGradient(780, 700, 480, 1600); g.addColorStop(0, 'rgba(255,240,200,0.30)'); g.addColorStop(1, 'rgba(255,240,200,0.03)');
    ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(620, 570); ctx.lineTo(930, 570); ctx.lineTo(860, 1720); ctx.lineTo(150, 1720); ctx.fill(); ctx.restore();
    for (let i = 0; i < 24; i++) { const a = (t * 0.09 + U.hash(i, 1)) % 1; glow(ctx, 200 + U.hash(i, 2) * 680 + Math.sin(t + i) * 20, 1600 - a * 1000, 13, '255,235,180', 0.8 * Math.sin(a * Math.PI)); }
  };
  const shotPray = (ctx, t) => { // standing, hands folded on the chest, eyes lowered
    nightRoom(ctx, t); mat(ctx, 1450, 1690, 250, 330);
    const br = Math.sin(t * 1.7);
    person(ctx, { x: 540, y: 1590, s: 1.5, pose: 'stand', style: { ...hero0, shoes: hero0.skin }, seed: HERO, eyes: 'closed', brows: 'worried', mouth: 'flat', headY: 12 + br * 1.5, headRot: 0.02, handL: [16, -236 + br], handR: [-14, -226 + br] });
    moon(ctx, t, 540, 1150);
    tears(ctx, t, 540, 1590 + 12, 1.5, -386, [[-1, T(5, 2)], [1, T(5, 2.8)]]);
  };
  const shotSujud = (ctx, t) => { // side view: forehead, palms, knees and toes on the mat
    nightRoom(ctx, t); mat(ctx, 1500, 1690, 400, 470);
    const sob = Math.sin(t * 9) * 3 * Math.max(0, Math.sin(t * 2.1)), br = Math.sin(t * 1.8) * 4;
    ctx.save(); ctx.translate(520, 1610); ctx.scale(1.28, 1.28);
    ctx.fillStyle = 'rgba(15,10,30,0.3)'; ctx.beginPath(); ctx.ellipse(0, 8, 300, 20, 0, 0, 7); ctx.fill();
    const up = br + sob;
    // foot (toes tucked), shin, thigh
    G.ellipse(ctx, -262, -18, 17, 27, { fill: hero0.skin, lw: 4, seed: 330 });
    G.limb(ctx, [[-240, -24], [-150, -22], [-62, -24]], { color: hero0.shorts, lw: 46, seed: 331 });
    // the long kameez: hips raised, the back sloping down to the shoulders
    G.shape(ctx, G.polyPts([[-196, -34], [-214, -100], [-190, -168 + up * 0.4], [-128, -200 + up], [-50, -186 + up], [40, -146 + up], [112, -98 + up * 0.6], [128, -56], [70, -40], [10, -62], [-28, -26], [-110, -18]], 26), { fill: hero0.shirt, lw: 5, seed: 332, hatch: { color: 'rgba(0,30,40,0.18)', gap: 8 } });
    G.line(ctx, [[-206, -60], [-120, -40], [-30, -40]], { color: hero0.trim, lw: 5, seed: 333 });
    // forearm and palm on the mat beside the head
    // head in the hijab, forehead on the mat
    G.shape(ctx, G.polyPts([[52, -118 + up * 0.6], [104, -122 + up * 0.5], [168, -106], [206, -66], [204, -22], [172, 0], [126, -6], [84, -30], [48, -58]], 22), { fill: hero0.hijab, lw: 5, seed: 335, hatch: { color: 'rgba(120,30,60,0.18)', gap: 8 } });
    G.shape(ctx, G.polyPts([[200, -58], [216, -34], [204, -8], [174, -1], [150, -12], [158, -44]], 14), { fill: hero0.skin, lw: 4, seed: 336 });
    G.line(ctx, [[176, -36], [184, -29], [194, -32]], { color: '#2A2320', lw: 5, seed: 337 });
    G.limb(ctx, [[84, -82 + up * 0.5], [74, -26], [130, -12]], { color: hero0.shirt, lw: 32, seed: 334 });
    G.ellipse(ctx, 154, -8, 26, 11, { fill: hero0.skin, lw: 4, seed: 338 });
    ctx.restore();
    moon(ctx, t, 560, 1350);
    // tears drop on the mat and shine there
    for (let k = 0; k < 4; k++) { const a = t - T(6, k * 0.9 + 0.4); if (a < 0) continue; const x = 772 + k * 9, y = 1580 + Math.min(1, a / 0.22) * 40; glow(ctx, x, y, 34, '190,220,255', 0.8 * Math.exp(-a * 0.5)); ctx.fillStyle = '#DCEBFF'; ctx.beginPath(); ctx.ellipse(x, y, a < 0.22 ? 7 : 13, a < 0.22 ? 12 : 5, 0, 0, 7); ctx.fill(); }
  };
  const shotDua = (ctx, t) => { // seated, palms raised, crying
    nightRoom(ctx, t); mat(ctx, 1480, 1740, 380, 470);
    const br = Math.sin(t * 6) * 1.6 + Math.sin(t * 1.7) * 2;
    person(ctx, { x: 540, y: 1600, s: 2.0, pose: 'floor', style: hero0, seed: HERO, eyes: 'closed', brows: 'worried', mouth: 'wavy', headY: 2 + br, headRot: -0.03, handL: [-34, -100], handR: [34, -100] });
    palms(ctx, 540, 1600 - 112 * 2.0 + br, 2.0);
    moon(ctx, t, 540, 1200);
    glow(ctx, 540, 1330, 420, '255,225,150', 0.28 + 0.1 * Math.sin(t * 2));
    tears(ctx, t, 540, 1600, 2.0, -238, [[-1, T(7, 0.4)], [1, T(7, 1.2)]]);
    tears(ctx, t, 540, 1600, 2.0, -238, [[-1, T(7, 2.2)], [1, T(7, 2.9)]]);
  };

  // ---------- trying again, by herself ----------
  const shotStudy = (ctx, t, s) => {
    const n = Math.floor((t - T(8)) / BEAT + 1e-4), p2 = t > T(9);
    room(ctx);
    // the window: nights and dawns go by
    const day = (((t - T(8)) / (BEAT * 4)) % 1 + 1) % 1, dawn = Math.max(0, Math.sin((day - 0.55) / 0.45 * Math.PI));
    G.rrect(ctx, 610, 560, 330, 420, 8, { fill: mix('#1C2654', '#F3B98A', dawn), lw: 6, seed: 50 });
    ctx.save(); ctx.beginPath(); ctx.rect(616, 566, 318, 408); ctx.clip(); ctx.fillStyle = '#FFF3CC'; ctx.beginPath(); ctx.arc(600 + day * 420, 760 - Math.sin(day * Math.PI) * 120, 38, 0, 7); ctx.fill(); ctx.restore();
    G.line(ctx, [[775, 560], [775, 980]], { color: '#4A3428', lw: 14, seed: 51 }); G.line(ctx, [[610, 770], [940, 770]], { color: '#4A3428', lw: 14, seed: 52 });
    G.rrect(ctx, 586, 980, 378, 28, 6, { fill: '#6B4A38', lw: 5, seed: 53 });
    const wr = Math.sin(t * 17) * 7, nod = p2 ? 0 : 6 * Math.max(0, Math.sin(t * 1.5));
    person(ctx, { x: 540, y: 1720, s: 1.7, pose: 'stand', style: hero0, seed: HERO, eyes: 'normal', lookY: 0.9, look: 0.1, blink: blinkAt(t), brows: p2 ? 'neutral' : 'worried', mouth: p2 ? 'smile' : 'flat', headY: 14 + nod, headRot: 0.04, handL: [-62, -184], handR: [54 + wr, -186 + Math.abs(wr) * 0.4], shadow: false });
    // desk
    G.poly(ctx, [[-80, 1425], [W + 80, 1425], [W + 80, 1500], [-80, 1500]], { fill: '#B98254', lw: 6, seed: 350, hatch: { color: 'rgba(70,35,15,0.2)', gap: 10 } });
    G.poly(ctx, [[-80, 1500], [W + 80, 1500], [W + 80, H + 80], [-80, H + 80]], { fill: '#8A5A3A', lw: 6, seed: 351, hatch: { color: 'rgba(50,25,10,0.2)', gap: 12 } });
    // notebook under her hands
    G.poly(ctx, [[350, 1412], [540, 1424], [730, 1412], [770, 1478], [540, 1490], [310, 1478]], { fill: '#FBF6EA', lw: 5, seed: 352 }); G.line(ctx, [[540, 1424], [540, 1490]], { color: '#8A7A6A', lw: 4, seed: 353 });
    for (let i = 0; i < 3; i++) G.line(ctx, [[570, 1436 + i * 14], [570 + 130 * clamp(((t - T(8)) / BEAT % 3) - i), 1436 + i * 14]], { color: '#27305C', lw: 4, seed: 354 + i });
    const px = 540 + (54 + wr) * 1.7, py = 1720 + (-186 + Math.abs(wr) * 0.4) * 1.7; G.line(ctx, [[px - 8, py + 24], [px + 26, py - 58]], { color: '#F2B84B', lw: 11, seed: 358 });
    // a book joins the pile on every second beat, a crumpled try on the others
    const cols = ['#B23A48', '#3D7A74', '#F2B84B', '#4F6D8C', '#C9688A'];
    for (let i = 0; i < 5; i++) { const a = t - T(8, i * 1.5 - 0.5); if (a < 0) continue; const k = ease.outBounce(clamp(a / 0.4)); G.rrect(ctx, 60 + (i % 2) * 16, 1382 - i * 46 - (1 - k) * 160, 210, 44, 6, { fill: cols[i], lw: 5, seed: 360 + i }); G.line(ctx, [[80, 1404 - i * 46 - (1 - k) * 160], [250, 1404 - i * 46 - (1 - k) * 160]], { color: 'rgba(255,245,220,0.7)', lw: 5, seed: 366 + i }); }
    [[150, 1640], [900, 1700], [320, 1760], [740, 1620]].forEach(([x, y], i) => { const a = t - T(8, 1.5 + i * 2 - 1); if (a < 0) return; const k = clamp(a / 0.45), sx0 = 640; const X = lerp(sx0, x, k), Y = lerp(1400, y, k) - Math.sin(k * Math.PI) * 170; ctx.save(); ctx.translate(X, Y); ctx.rotate(k * 5 + i); G.poly(ctx, [[-44, -10], [-22, -42], [18, -36], [46, -8], [34, 32], [-8, 42], [-40, 24]], { fill: '#EFE7D6', lw: 4, seed: 370 + i }); G.line(ctx, [[-20, -14], [6, 4], [-8, 20]], { color: 'rgba(60,50,50,0.5)', lw: 4, seed: 376 + i }); ctx.restore(); });
    // lamp
    G.limb(ctx, [[930, 1420], [965, 1270], [880, 1140]], { color: '#39406A', lw: 16, seed: 380 }); G.poly(ctx, [[800, 1190], [860, 1100], [925, 1130], [905, 1225]], { fill: '#F2B84B', lw: 5, seed: 381 }); G.ellipse(ctx, 930, 1422, 60, 14, { fill: '#39406A', lw: 5, seed: 382 });
    light(ctx, 640, 1320, 1250, [[0, '#FFF4DA'], [0.42, '#C9A6A6'], [1, '#2E2C5C']]);
    glow(ctx, 830, 1220, 620, '255,205,120', 0.42);
  };

  // ---------- midnight ----------
  const shotClock = (ctx, t, s) => {
    grad(ctx, ['#1A1F47', '#2B2C5E', '#1A1B40']);
    const cx = 540, cy = 960, R = 370, k = ev.ticks.filter((x) => t >= x).length;
    const last = ev.ticks[Math.max(0, k - 1)], jig = Math.exp(-(t - last) * 22) * Math.cos((t - last) * 60) * 0.03;
    glow(ctx, cx, cy, 760, '255,200,120', 0.22 + 0.12 * k);
    G.ellipse(ctx, cx, cy, R + 36, R + 36, { fill: '#8A5A34', lw: 8, seed: 110, hatch: { color: 'rgba(0,0,0,0.15)', gap: 9 } });
    G.ellipse(ctx, cx, cy, R, R, { fill: '#F8F0DD', lw: 6, seed: 111 });
    ['১২', '১', '২', '৩', '৪', '৫', '৬', '৭', '৮', '৯', '১০', '১১'].forEach((n, i) => { const a = (i / 12) * Math.PI * 2 - Math.PI / 2; txt(ctx, n, cx + Math.cos(a) * R * 0.8, cy + Math.sin(a) * R * 0.8 + 26, { size: i ? 60 : 84, color: i ? '#3A3330' : '#B3362B' }); });
    const hand = (a, len, lw, col, sd) => G.line(ctx, [[cx - Math.sin(a) * 40, cy + Math.cos(a) * 40], [cx + Math.sin(a) * len, cy - Math.cos(a) * len]], { color: col, lw, seed: sd, amp: 0.6 });
    const left = 4 - k; // the second hand: 3 ticks to go
    hand(-0.02, R * 0.46, 22, '#2A2320', 112); hand(-0.012 * left, R * 0.64, 14, '#2A2320', 113);
    hand((-left * Math.PI * 2) / 60 + jig, R * 0.74, 7, '#B3362B', 114);
    G.ellipse(ctx, cx, cy, 20, 20, { fill: '#B3362B', lw: 4, seed: 115 });
    light(ctx, cx, cy, 1200, [[0, '#FFFFFF'], [0.55, '#B9B2DC'], [1, '#373266']]);
    const w = ['৩', '২', '১'][k - 1];
    if (w) { const a = t - last; txt(ctx, w, cx, 440, { size: 230 * (1 + 0.35 * Math.exp(-a * 9)), fam: TITLE, w: 400, color: '#FFE3A8', alpha: t > ev.hush ? clamp(1 - (t - ev.hush) / 0.3) : 1, shadow: 'rgba(255,170,60,0.7)' }); }
    if (t > ev.hush) { ctx.fillStyle = `rgba(6,6,18,${0.75 * clamp((t - ev.hush) / 0.3)})`; ctx.fillRect(-300, -300, W + 600, H + 600); }
  };

  // ---------- the staircase ----------
  const DX = 250, DY = 150;
  const sky = (k) => [mix(mix('#0F1438', '#3A3A7A', k * 2), '#6FA6D6', k * 2 - 1), mix(mix('#2A2A62', '#B5688A', k * 2), '#F7C58B', k * 2 - 1), mix(mix('#4A3A78', '#F2A071', k * 2), '#FFE7B0', k * 2 - 1)];
  const shotStairs = (ctx, t, s) => {
    const b = (t - ev.drop) / BEAT, i0 = Math.min(15, Math.floor(b)), f = clamp((b - i0 - 0.5) / 0.5), mv = i0 < 15 ? ease.inOutQuad(f) : 0, pos = i0 + mv;
    const dawn = ease.inOutQuad(clamp((t - T(12, 2)) / (T(15) - T(12, 2))));
    grad(ctx, sky(dawn));
    for (let i = 0; i < 70; i++) { const a = (1 - dawn * 1.4) * (0.4 + 0.6 * Math.abs(Math.sin(t * 1.5 + i))); if (a > 0) { ctx.fillStyle = `rgba(255,245,215,${a})`; ctx.beginPath(); ctx.arc(U.hash(i, 1) * W, (U.hash(i, 2) * 1200 + pos * 12) % 1300, 2 + U.hash(i, 3) * 3, 0, 7); ctx.fill(); } }
    glow(ctx, 900, 1500 - dawn * 500, 1200, '255,190,110', 0.15 + dawn * 0.6);
    for (const f1 of S.fireworks) { G.firework(ctx, f1, t, f1.x, f1.y, 1.5); }
    for (let i = 0; i < 7; i++) { // clouds drift down as we climb
      const y = ((U.hash(i, 11) * 2400 + pos * 55 * (0.6 + U.hash(i, 13))) % 2500) - 250, x = U.hash(i, 12) * W - 100;
      ctx.fillStyle = `rgba(255,${Math.round(225 + dawn * 20)},${Math.round(225 + dawn * 5)},${0.10 + dawn * 0.4})`; ctx.beginPath(); for (const [ox, oy, r] of [[0, 0, 60], [70, -26, 78], [150, 0, 62], [76, 18, 74]]) { ctx.moveTo(x + ox + r, y + oy); ctx.arc(x + ox, y + oy, r, 0, 7); } ctx.fill();
    }
    ctx.save(); ctx.translate(430 - pos * DX, 1370 + pos * DY);
    for (let i = Math.min(15, i0 + 4); i >= Math.max(-1, i0 - 3); i--) {
      const st = S.steps[((i % 16) + 16) % 16], at = T(11, i), fly = ease.outBack(clamp((t - (at - BEAT * 3.2)) / (BEAT * 1.4)), 1.1), a = t - at, lit = i < 0 ? 1 : clamp(a / 0.12);
      if (i > 1 && fly <= 0) continue;
      const k = i <= 1 ? 1 : fly, press = a > 0 ? 12 * Math.exp(-a * 7) * Math.cos(a * 14) : 0;
      ctx.save(); ctx.translate(i * DX + (1 - k) * 420, -i * DY + (1 - k) * 900 + press); ctx.rotate((1 - k) * 2.2);
      if (lit > 0 && i < 16) glow(ctx, 0, 60, 240, '255,195,90', 0.35 * lit + 0.5 * Math.max(0, a > 0 ? Math.exp(-a * 5) : 0));
      const col = mix('#C9C3BC', '#FFD98A', lit);
      G.poly(ctx, [[-134, 0], [134, 0], [150, 26], [-150, 26]], { fill: mix('#E2DDD4', '#FFF0C4', lit), lw: 4, seed: 130 + i });
      G.rrect(ctx, -150, 26, 300, 116, 6, { fill: col, lw: 4, seed: 160 + i, hatch: { color: 'rgba(90,60,20,0.12)', gap: 10 } });
      const flip = i < 0 ? 1 : clamp(a / 0.28);
      ctx.save(); ctx.translate(0, 84); ctx.scale(1, Math.max(0.02, Math.abs(Math.cos(flip * Math.PI))));
      if (i >= 0 && i < 16) txt(ctx, flip < 0.5 ? st.bad : st.good, 0, 22, { size: 58, color: flip < 0.5 ? '#A2322A' : '#8A3D05' });
      ctx.restore(); ctx.restore();
    }
    const land = Math.exp(-((t - ev.drop) - i0 * BEAT) * 9);
    const happy = i0 >= 6;
    person(ctx, { x: pos * DX, y: -pos * DY + 14 - Math.sin(Math.PI * mv) * 95 - 0, s: 1.22, pose: mv > 0 && mv < 1 ? 'walk' : 'stand', walk: 0.12 + mv * 0.26 + (i0 % 2) * 0.5, sy: 1 - 0.07 * land, sx: 1 + 0.05 * land, style: hero0, seed: HERO, eyes: happy ? 'happy' : 'normal', look: 0.7, lookY: -0.5, brows: happy ? 'up' : 'neutral', mouth: i0 < 2 ? 'flat' : happy ? 'grin' : 'smile', blush: happy ? 0.6 : 0, headRot: 0.04, shadow: false });
    ctx.restore();
    // 2027 in the sky for the first bar
    const a = t - ev.drop, al = clamp((T(11, 3.8) - t) / 0.4);
    if (al > 0) { const p = 1 + 0.6 * Math.exp(-a * 9); txt(ctx, '২০২৭', 540, 560, { size: 330 * p, fam: TITLE, w: 400, color: '#FFE09A', alpha: al, shadow: 'rgba(255,150,40,0.95)' }); }
    const fl = 0.95 * Math.exp(-a * 4.5); if (fl > 0.01) { ctx.fillStyle = `rgba(255,247,225,${fl})`; ctx.fillRect(-300, -300, W + 600, H + 600); }
  };

  // ---------- the board again ----------
  const shotWon = (ctx, t, s) => {
    board(ctx, t, true);
    const p = ease.inOutQuad(clamp((t - ev.found) / 0.4));
    if (p > 0) { ctx.save(); ctx.strokeStyle = '#D9382B'; ctx.lineWidth = 11; ctx.lineCap = 'round'; ctx.beginPath(); ctx.ellipse(455, 746, 190, 46, -0.03, -2.4, -2.4 + p * 6.6); ctx.stroke(); ctx.restore(); }
    const after = t > ev.found, dua = ease.inOutCubic(clamp((t - T(16) + 0.2) / 0.7));
    const hop = after ? Math.abs(Math.sin((t - ev.found) * Math.PI / BEAT)) * 40 * (1 - dua) : 0;
    person(ctx, { x: 540, y: 1840 - hop, s: 1.5, pose: 'stand', style: hero0, seed: HERO, eyes: after ? (dua > 0.4 ? 'closed' : 'wide') : 'normal', lookY: after ? 0 : -0.8, brows: 'up', mouth: after ? (dua > 0.4 ? 'smile' : 'open') : 'o', gesture: after && dua <= 0.02 ? 'cheer' : null, handL: dua > 0.02 ? [lerp(-120, -34, dua), lerp(-440, -240, dua)] : undefined, handR: dua > 0.02 ? [lerp(120, 34, dua), lerp(-440, -240, dua)] : undefined, headRot: 0.05 * dua, headY: 6 * dua, blush: after ? 0.7 : 0.2 });
    if (dua > 0.85) palms(ctx, 540, 1840 - 250 * 1.5, 1.5);
    tears(ctx, t, 540 - 6, 1840 + 6, 1.5, -404, [[-1, T(16, 1)], [1, T(16, 1.7)]]);
    light(ctx, 540, 1000, 1500, [[0, '#FFFFFF'], [0.6, '#FFE6C0'], [1, '#D08E6A']]);
    glow(ctx, 980, 260, 1100, '255,215,140', 0.4);
    if (after) G.confetti(ctx, t, ev.found, { n: 70, seed: 5, spawn: 1.2 });
  };

  // ---------- sunrise ----------
  const shotSun = (ctx, t, s) => {
    const u = ease.outCubic(clamp((t - ev.sun) / 5)), r = 250;
    grad(ctx, ['#5E9BD0', '#F6BE86', '#FFE9B8', '#FFE9B8']);
    const sx = 540, syy = lerp(1330, 1010, u);
    ctx.save(); ctx.translate(sx, syy); ctx.rotate(t * 0.05);
    for (let i = 0; i < 18; i++) { ctx.fillStyle = 'rgba(255,240,190,0.22)'; ctx.beginPath(); ctx.moveTo(0, 0); const a = (i / 18) * Math.PI * 2; ctx.lineTo(Math.cos(a) * 2200, Math.sin(a) * 2200); ctx.lineTo(Math.cos(a + 0.17) * 2200, Math.sin(a + 0.17) * 2200); ctx.fill(); }
    ctx.restore();
    glow(ctx, sx, syy, 900, '255,225,150', 0.9);
    G.ellipse(ctx, sx, syy, r, r, { fill: '#FFD465', stroke: '#F2A63B', lw: 5, seed: 200 });
    // the old papers, folded into birds
    for (let i = 0; i < 9; i++) {
      const a = t - ev.sun - i * 0.28; if (a < 0) continue;
      const x = 200 + i * 60 + a * (90 + i * 9) * (i % 2 ? 1 : -0.8), y = 1380 - a * (105 + i * 13) + Math.sin(a * 2 + i) * 20, fl = Math.sin(a * 9 + i) * 26, d = i % 2 ? 1 : -1;
      ctx.save(); ctx.globalAlpha = clamp((y - 760) / 120); ctx.translate(x, y); ctx.scale(d * 0.95, 0.95);
      G.poly(ctx, [[-40, 6], [44, -8], [6, 20]], { fill: '#FFF8E6', lw: 3, seed: 210 + i }); G.poly(ctx, [[-16, 4], [22, 0], [-14, -34 - fl]], { fill: '#F3E6C8', lw: 3, seed: 220 + i }); ctx.restore();
    }
    G.poly(ctx, [[-100, 1500], [160, 1430], [420, 1470], [760, 1400], [W + 100, 1490], [W + 100, H + 100], [-100, H + 100]], { fill: '#7FB07A', lw: 4, seed: 230, hatch: { color: 'rgba(20,60,30,0.12)', gap: 11 } });
    G.poly(ctx, [[-100, 1680], [200, 1590], [540, 1545], [880, 1590], [W + 100, 1680], [W + 100, H + 100], [-100, H + 100]], { fill: '#4F8A5B', lw: 5, seed: 231, hatch: { color: 'rgba(10,40,20,0.18)', gap: 11 } });
    for (let i = 0; i < 26; i++) { const x = U.hash(i, 21) * W, y = 1690 + U.hash(i, 22) * 220, g = ease.outBack(clamp((t - ev.sun - 0.4 - U.hash(i, 23) * 3) / 0.6)); if (g > 0) { G.line(ctx, [[x, y], [x + 3, y - 34 * g]], { color: '#2F6A40', lw: 5, seed: 240 + i }); G.star(ctx, x + 3, y - 40 * g, 17 * g, { fill: ['#FFD465', '#F7A9C0', '#FFF6E4'][i % 3], seed: 270 + i }); } }
    const cheer = t < T(18, 0), sq = Math.exp(-Math.max(0, t - ev.sun) * 5);
    person(ctx, { x: 540, y: 1640, s: 1.25, pose: 'stand', style: hero0, seed: HERO, gesture: cheer ? 'cheer' : null, handL: cheer ? undefined : [-26, -236], handR: cheer ? undefined : [26, -230], eyes: 'happy', brows: 'up', mouth: cheer ? 'open' : 'smile', blush: 0.8, headRot: cheer ? 0 : 0.05, sy: 1 - 0.1 * sq });
    light(ctx, sx, syy, 1500, [[0, '#FFFFFF'], [0.7, '#FFEFD2'], [1, '#E0A27C']]);
    for (let i = 0; i < 30; i++) { const a = (t * 0.1 + U.hash(i, 31)) % 1; glow(ctx, U.hash(i, 32) * W + Math.sin(t + i) * 30, 1750 - a * 1500, 15, '255,240,190', 0.9 * Math.sin(a * Math.PI)); }
    // words
    caption(ctx, { t: T(17, 0.3), end: T(17, 3.9), lines: ['হেরে যাওয়া মানে', 'শেষ হয়ে যাওয়া নয়।'], day: true }, t);
    if (t >= ev.title) {
      const p = clamp((t - ev.title) / 0.35), z = lerp(1.5, 1, ease.outBack(p, 1.6));
      txt(ctx, 'শুভ নববর্ষ', 540, 385, { size: 158 * z, fam: TITLE, w: 400, color: '#B3261E', alpha: p, stroke: '#FFF8E6', sw: 18 });
      const q = clamp((t - T(18, 1)) / 0.35), z2 = lerp(1.5, 1, ease.outBack(q, 1.6));
      if (q > 0) txt(ctx, '২০২৭', 540, 600, { size: 215 * z2, fam: TITLE, w: 400, color: '#D9730D', alpha: q, stroke: '#FFF8E6', sw: 20 });
      txt(ctx, 'এবার জেতার পালা তোমার।', 540, 715, { size: 66, color: '#5A2D1C', alpha: clamp((t - ev.end + BEAT) / 0.8), shadow: 'rgba(255,248,225,0.95)' });
    }
  };

  const film = Shots.film([
    { at: 0, draw: shotRoom, cam: Shots.push(1.0, 1.1) },
    { at: S.S.board[0], draw: shotBoard, in: { type: 'fade', dur: 0.5 } },
    { at: S.S.rain[0], draw: shotRain, in: { type: 'fade', dur: 0.5 } },
    { at: S.S.tear[0], draw: shotTear, in: { type: 'fade', dur: 0.5 }, cam: Shots.push(1.0, 1.08) },
    { at: S.S.pray[0], draw: shotPray, in: { type: 'fade', dur: 0.8 }, cam: Shots.push(1.0, 1.05) },
    { at: S.S.sujud[0], draw: shotSujud, in: { type: 'fade', dur: 0.7 }, cam: Shots.push(1.0, 1.08) },
    { at: S.S.dua[0], draw: shotDua, in: { type: 'fade', dur: 0.7 }, cam: Shots.push(1.0, 1.06) },
    { at: S.S.study[0], draw: shotStudy, in: { type: 'fade', dur: 0.6 }, cam: Shots.push(1.0, 1.08) },
    { at: S.S.clock[0], draw: shotClock, in: { type: 'fade', dur: 0.4 }, cam: Shots.push(1.0, 1.12) },
    { at: S.S.stairs[0], draw: shotStairs },
    { at: S.S.success[0], draw: shotWon, in: { type: 'fade', dur: 0.6 } },
    { at: S.S.sunrise[0], draw: shotSun, in: { type: 'fade', dur: 0.7 } },
  ], { end: S.DURATION });

  Studio.film({
    async init() {
      const L = Studio.loadFont;
      for (const [k, f] of [['Bn', 'bengali'], ['Lt', 'latin']]) {
        for (const w of [500, 700]) await L(`Baloo Da ${k}`, `assets/baloo-da-2-${f}-${w}-normal.woff2`, w);
        await L(`Galada ${k}`, `assets/galada-${f}-400-normal.woff2`, 400);
      }
    },
    draw(ctx, t) {
      film(ctx, t);
      for (const c of S.captions) caption(ctx, c, t);
      const f = 1 - clamp(t / 0.6); if (f > 0) { ctx.fillStyle = `rgba(5,5,14,${f})`; ctx.fillRect(0, 0, W, H); }
    },
    post: { paper: 0.4, vignette: 0.28, grain: 0.05 },
  });
})();
