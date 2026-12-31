// THE FILM: every frame is a pure function of t.
(function () {
  const { U, G, Ch, Studio, Shots } = globalThis, S = globalThis.SCORE;
  const { T, BEAT, ev } = S, { clamp, lerp, ease } = U, W = G.W, H = G.H;
  const BN = '"Baloo Da Bn","Baloo Da Lt"', TITLE = '"Galada Bn","Galada Lt"';
  const hero0 = { skin: '#C98F62', hair: '#1D1715', hairStyle: 'short', outfit: 'hoodie', shirt: '#4F6D8C', trim: '#E8DCC2', bottoms: 'pants', shorts: '#2F3347', shoes: '#E9E2D2', sleeves: 'long', build: 'regular' };
  const mom0 = { skin: '#BF875C', hair: '#4A4240', hairStyle: 'bun', outfit: 'sari', robe: '#B23A48', shirt: '#7E2433', trim: '#F2B84B', bangles: '#F2B84B', shoes: '#8A5A3A' };
  const HERO = 300, MOM = 900;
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
  const NAMES = ['সাদিয়া', 'রাকিব', 'নাবিলা', 'তানভীর', 'মিম'];
  function board(ctx, t, won) {
    ctx.fillStyle = won ? '#F0D7A6' : '#8D94AC'; ctx.fillRect(-300, -300, W + 600, H + 600);
    G.poly(ctx, [[-100, 1400], [W + 100, 1400], [W + 100, H + 100], [-100, H + 100]], { fill: won ? '#C99A62' : '#757A8E', lw: 5, seed: 70, hatch: { color: 'rgba(50,30,20,0.16)', gap: 13 } });
    G.rrect(ctx, 190, 540, 700, 640, 12, { fill: '#7A5234', lw: 7, seed: 71, hatch: { color: 'rgba(0,0,0,0.15)', gap: 9 } });
    G.rrect(ctx, 230, 580, 620, 560, 4, { fill: '#FBF6EA', lw: 4, seed: 72 });
    txt(ctx, 'ফলাফল', 540, 664, { size: 66, color: '#27305C' });
    G.line(ctx, [[280, 690], [800, 690]], { color: '#27305C', lw: 4, seed: 73 });
    const rows = won ? ['আমি', ...NAMES.slice(0, 4)] : NAMES;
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
    // tears run down the cheeks and fall
    for (const [side, t0] of [[-1, ev.tear - 0.55], [1, ev.tear + 0.35]]) {
      const a = t - t0; if (a < 0) continue;
      const x = hx + side * 34 * S0, y0 = hy - 236 * S0, u = clamp(a / 0.55), y = y0 + ease.inQuad(u) * 205 + Math.max(0, a - 0.55) ** 2 * 1500;
      ctx.strokeStyle = 'rgba(200,225,255,0.6)'; ctx.lineWidth = 12; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(x, y0); ctx.lineTo(x + side * 6, Math.min(y, y0 + 190)); ctx.stroke();
      ctx.fillStyle = '#CFE4FF'; ctx.beginPath(); ctx.moveTo(x + side * 6, y - 50); ctx.quadraticCurveTo(x + side * 6 + 42, y + 14, x + side * 6, y + 26); ctx.quadraticCurveTo(x + side * 6 - 42, y + 14, x + side * 6, y - 50); ctx.fill();
      glow(ctx, x + side * 6, y, 70, '190,220,255', 0.6);
    }
  };

  // ---------- mother ----------
  const shotMother = (ctx, t, s) => {
    const warm = ease.inOutQuad(clamp((t - ev.door) / 1.6)), sit = ease.inOutCubic(clamp((t - ev.door - 0.1) / (ev.touch - ev.door - 0.2)));
    const up = ease.inOutCubic(clamp((t - T(6, 0.6)) / 0.9)); // the hero lifts the head
    room(ctx); roomWindow(ctx, t);
    S.papers.forEach((p, i) => sheet(ctx, p.x, p.y + 60, 250, 190, p.rot, p.word, 60 + i * 7, { sy: 0.72 }));
    const hx = 700;
    const touch = ease.outBack(clamp((t - ev.touch + 0.25) / 0.45), 1.2);
    person(ctx, { x: hx, y: 1490, s: 1.55, pose: 'floor', style: hero0, seed: HERO, eyes: up > 0.5 ? (blinkAt(t) ? 'closed' : 'normal') : 'closed', look: -0.8, lookY: -0.1, brows: 'worried', mouth: up > 0.7 ? 'smile' : 'flat', headRot: lerp(0.05, -0.1, up), headY: lerp(26, 0, up), headX: lerp(0, -8, up), handL: [-34, -6], handR: [34, -4], blush: up * 0.4 });
    const mx = lerp(-260, 345, sit);
    person(ctx, { x: mx, y: 1490, s: 1.55, pose: 'floor', style: mom0, seed: MOM, eyes: blinkAt(t + 1) ? 'closed' : up > 0.8 ? 'happy' : 'normal', look: 0.9, lookY: 0.1, brows: up > 0.8 ? 'neutral' : 'worried', mouth: 'smile', headRot: 0.08, handR: touch > 0.02 ? [lerp(80, 186, touch), lerp(-10, -150, touch)] : undefined });
    light(ctx, 330, 1150, 1500, [[0, mix('#8690CC', '#FFF6E2', warm)], [0.45, mix('#5E68A6', '#E9B98C', warm)], [1, mix('#1D2148', '#5B3A58', warm)]]);
    glow(ctx, 60, 1080, 1100, '255,190,105', 0.5 * warm);
    for (let i = 0; i < 26; i++) { const a = (t * 0.12 + U.hash(i, 1)) % 1; glow(ctx, 60 + U.hash(i, 2) * 900 + Math.sin(t + i) * 20, 1500 - a * 1100, 14, '255,220,150', 0.8 * warm * Math.sin(a * Math.PI)); }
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
    const dawn = ease.inOutQuad(clamp((t - T(9, 2)) / (T(12) - T(9, 2))));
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
      const st = S.steps[((i % 16) + 16) % 16], at = T(8, i), fly = ease.outBack(clamp((t - (at - BEAT * 3.2)) / (BEAT * 1.4)), 1.1), a = t - at, lit = i < 0 ? 1 : clamp(a / 0.12);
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
    const a = t - ev.drop, al = clamp((T(8, 3.8) - t) / 0.4);
    if (al > 0) { const p = 1 + 0.6 * Math.exp(-a * 9); txt(ctx, '২০২৭', 540, 560, { size: 330 * p, fam: TITLE, w: 400, color: '#FFE09A', alpha: al, shadow: 'rgba(255,150,40,0.95)' }); }
    const fl = 0.95 * Math.exp(-a * 4.5); if (fl > 0.01) { ctx.fillStyle = `rgba(255,247,225,${fl})`; ctx.fillRect(-300, -300, W + 600, H + 600); }
  };

  // ---------- the board again ----------
  const shotWon = (ctx, t, s) => {
    board(ctx, t, true);
    const p = ease.inOutQuad(clamp((t - ev.found) / 0.4));
    if (p > 0) { ctx.save(); ctx.strokeStyle = '#D9382B'; ctx.lineWidth = 11; ctx.lineCap = 'round'; ctx.beginPath(); ctx.ellipse(455, 746, 190, 46, -0.03, -2.4, -2.4 + p * 6.6); ctx.stroke(); ctx.restore(); }
    const after = t > ev.found, mIn = ease.outCubic(clamp((t - T(13) + 0.2) / 0.8)), close = ease.inOutCubic(clamp((t - T(13, 0.3)) / 0.8));
    const hop = after ? Math.abs(Math.sin((t - ev.found) * Math.PI / BEAT)) * 40 * (1 - mIn) : 0;
    const hx = lerp(560, 690, mIn);
    if (mIn > 0) person(ctx, { x: lerp(-250, 392, close * 0.5 + mIn * 0.5), y: 1840, s: 1.5, pose: 'stand', style: mom0, seed: MOM, eyes: 'closed', brows: 'up', mouth: 'smile', headRot: 0.14 * close, headX: 14 * close, blush: 0.6, handR: close > 0.05 ? [lerp(90, 178, close), lerp(-170, -262, close)] : undefined });
    person(ctx, { x: hx, y: 1840 - hop, s: 1.5, pose: 'stand', style: hero0, seed: HERO, eyes: after ? (mIn > 0.6 ? 'closed' : 'wide') : 'normal', look: -0.3, lookY: after ? 0 : -0.8, brows: 'up', mouth: after ? (mIn > 0.6 ? 'smile' : 'open') : 'o', gesture: after && mIn < 0.1 ? 'cheer' : null, headRot: -0.16 * close, headX: -16 * close, blush: after ? 0.7 : 0.2 });
    light(ctx, 540, 1000, 1500, [[0, '#FFFFFF'], [0.6, '#FFE6C0'], [1, '#D08E6A']]);
    glow(ctx, 980, 260, 1100, '255,215,140', 0.4);
    if (after) G.confetti(ctx, t, ev.found, { n: 70, seed: 5, spawn: 1.2 });
    if (close > 0) for (let i = 0; i < 5; i++) { const a = (t * 0.45 + i / 5) % 1; ctx.save(); ctx.globalAlpha = close * Math.sin(a * Math.PI); G.heart(ctx, 540 + Math.sin(i * 2.4 + t) * 90, 1130 - a * 330, 1.9 + (i % 3) * 0.6); ctx.restore(); }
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
      ctx.save(); ctx.translate(x, y); ctx.scale(d * 0.95, 0.95);
      G.poly(ctx, [[-40, 6], [44, -8], [6, 20]], { fill: '#FFF8E6', lw: 3, seed: 210 + i }); G.poly(ctx, [[-16, 4], [22, 0], [-14, -34 - fl]], { fill: '#F3E6C8', lw: 3, seed: 220 + i }); ctx.restore();
    }
    G.poly(ctx, [[-100, 1500], [160, 1430], [420, 1470], [760, 1400], [W + 100, 1490], [W + 100, H + 100], [-100, H + 100]], { fill: '#7FB07A', lw: 4, seed: 230, hatch: { color: 'rgba(20,60,30,0.12)', gap: 11 } });
    G.poly(ctx, [[-100, 1680], [200, 1590], [540, 1545], [880, 1590], [W + 100, 1680], [W + 100, H + 100], [-100, H + 100]], { fill: '#4F8A5B', lw: 5, seed: 231, hatch: { color: 'rgba(10,40,20,0.18)', gap: 11 } });
    for (let i = 0; i < 26; i++) { const x = U.hash(i, 21) * W, y = 1690 + U.hash(i, 22) * 220, g = ease.outBack(clamp((t - ev.sun - 0.4 - U.hash(i, 23) * 3) / 0.6)); if (g > 0) { G.line(ctx, [[x, y], [x + 3, y - 34 * g]], { color: '#2F6A40', lw: 5, seed: 240 + i }); G.star(ctx, x + 3, y - 40 * g, 17 * g, { fill: ['#FFD465', '#F7A9C0', '#FFF6E4'][i % 3], seed: 270 + i }); } }
    const cheer = t < T(15, 0), sq = Math.exp(-Math.max(0, t - ev.sun) * 5);
    person(ctx, { x: 640, y: 1640, s: 1.12, pose: 'stand', style: hero0, seed: HERO, gesture: cheer ? 'cheer' : null, handL: cheer ? undefined : [-150, -262], eyes: 'happy', brows: 'up', mouth: cheer ? 'open' : 'smile', blush: 0.8, headRot: cheer ? 0 : -0.1, sy: 1 - 0.1 * sq });
    person(ctx, { x: 425, y: 1640, s: 1.12, pose: 'stand', style: mom0, seed: MOM, gesture: cheer ? 'clap' : null, eyes: 'happy', brows: 'up', mouth: 'smile', blush: 0.7, headRot: cheer ? 0.03 : 0.09 });
    light(ctx, sx, syy, 1500, [[0, '#FFFFFF'], [0.7, '#FFEFD2'], [1, '#E0A27C']]);
    for (let i = 0; i < 30; i++) { const a = (t * 0.1 + U.hash(i, 31)) % 1; glow(ctx, U.hash(i, 32) * W + Math.sin(t + i) * 30, 1750 - a * 1500, 15, '255,240,190', 0.9 * Math.sin(a * Math.PI)); }
    // words
    caption(ctx, { t: T(14, 0.3), end: T(14, 3.9), lines: ['হেরে যাওয়া মানে', 'শেষ হয়ে যাওয়া নয়।'], day: true }, t);
    if (t >= ev.title) {
      const p = clamp((t - ev.title) / 0.35), z = lerp(1.5, 1, ease.outBack(p, 1.6));
      txt(ctx, 'শুভ নববর্ষ', 540, 385, { size: 158 * z, fam: TITLE, w: 400, color: '#B3261E', alpha: p, stroke: '#FFF8E6', sw: 18 });
      const q = clamp((t - T(15, 1)) / 0.35), z2 = lerp(1.5, 1, ease.outBack(q, 1.6));
      if (q > 0) txt(ctx, '২০২৭', 540, 600, { size: 215 * z2, fam: TITLE, w: 400, color: '#D9730D', alpha: q, stroke: '#FFF8E6', sw: 20 });
      txt(ctx, 'এবার জেতার পালা তোমার।', 540, 715, { size: 66, color: '#5A2D1C', alpha: clamp((t - ev.end + BEAT) / 0.8), shadow: 'rgba(255,248,225,0.95)' });
    }
  };

  const film = Shots.film([
    { at: 0, draw: shotRoom, cam: Shots.push(1.0, 1.1) },
    { at: S.S.board[0], draw: shotBoard, in: { type: 'fade', dur: 0.5 } },
    { at: S.S.rain[0], draw: shotRain, in: { type: 'fade', dur: 0.5 } },
    { at: S.S.tear[0], draw: shotTear, in: { type: 'fade', dur: 0.5 }, cam: Shots.push(1.0, 1.08) },
    { at: S.S.mother[0], draw: shotMother, in: { type: 'fade', dur: 0.8 }, cam: Shots.push(1.0, 1.07) },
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
