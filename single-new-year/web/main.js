// ---------- compositor: shots, whip transitions, captions, grade ----------
const SPEED = 1.2; // shots are authored in raw voice seconds, played 1.2x; gags run in real seconds
const canvas = document.getElementById('c'); canvas.width = W; canvas.height = H;
const out = canvas.getContext('2d');
const buf = document.createElement('canvas'); buf.width = W; buf.height = H; const bctx = buf.getContext('2d');
let acc = 0; const SPANS = window.SHOT_SPANS = SHOTS.map(s => { const a = acc; acc += s.sec || (s.end - s.start) / SPEED; return [a, acc]; }); const DUR = acc;
const TOTAL_FRAMES = Math.round(DUR * FPS);
function drawCaption(ctx, t) {
  const c = CAPS.find(c => t >= c[0] && t < c[1]); if (!c) return;
  const sc = .8 + .2 * backOut(clamp((t - c[0]) / .13));
  ctx.save(); ctx.translate(540, 1455); ctx.scale(sc, sc); ctx.rotate(Math.sin(c[0] * 7) * .018);
  ctx.shadowColor = 'rgba(0,0,0,.5)'; ctx.shadowBlur = 16; ctx.shadowOffsetY = 6;
  T(ctx, c[2], 0, 0, 104, '#fff', 22, '#16121a'); ctx.shadowColor = 'transparent';
  T(ctx, c[2], 0, 0, 104, '#fff'); ctx.restore();
}
function blit(dx, blur) {
  const n = blur > 2 ? 9 : 1; out.save();
  for (let k = 0; k < n; k++) { const x = dx + (n > 1 ? (k / (n - 1) - .5) * blur : 0); out.globalAlpha = 1 / (k + 1); out.drawImage(buf, x, 0); if (x > 0) out.drawImage(buf, x - W, 0); if (x < 0) out.drawImage(buf, x + W, 0); }
  out.restore();
}
function renderFrame(f) {
  const o = Math.min(f / FPS, DUR - 1e-3), i = Math.max(0, SPANS.findIndex(q => o >= q[0] && o < q[1])), s = SHOTS[i], prev = SHOTS[i - 1], WT = .15;
  const l = o - SPANS[i][0], left = SPANS[i][1] - o, t = s.sec ? l : s.start + l * SPEED;
  let dx = 0, blur = 0;
  if (s.tr === 'whip' && i < SHOTS.length - 1 && left < WT) { const p = easeIn(1 - left / WT); dx = -p * 420; blur = p * 260; }
  if (prev && prev.tr === 'whip' && l < WT) { const p = 1 - easeOut(l / WT); dx = p * 420; blur = p * 260; }
  bctx.setTransform(1, 0, 0, 1, 0, 0); bctx.globalAlpha = 1; bctx.fillStyle = '#000'; bctx.fillRect(0, 0, W, H);
  bctx.save(); s.draw(bctx, s.sec ? l : t - s.start, t); bctx.restore();
  out.setTransform(1, 0, 0, 1, 0, 0); blit(dx, blur);
  const g = out.createRadialGradient(540, 900, 600, 540, 960, 1300); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(10,5,20,.3)'); out.fillStyle = g; out.fillRect(0, 0, W, H);
  if (!s.sec) drawCaption(out, t);
}
window.renderFrame = renderFrame; window.TOTAL_FRAMES = TOTAL_FRAMES;
window.grab = (q = .93) => canvas.toDataURL('image/jpeg', q);
