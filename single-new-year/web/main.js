// ---------- compositor: shots, whip transitions, captions, grade ----------
const SPEED = 1.1; // everything is authored in raw voice seconds, played 1.1x
const canvas = document.getElementById('c'); canvas.width = W; canvas.height = H;
const out = canvas.getContext('2d');
const buf = document.createElement('canvas'); buf.width = W; buf.height = H; const bctx = buf.getContext('2d');
const DUR = SHOTS[SHOTS.length - 1].end / SPEED;
window.SHOT_SPANS = SHOTS.map(s => [s.start / SPEED, s.end / SPEED]);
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
  const t = Math.min(f / FPS * SPEED, SHOTS[SHOTS.length - 1].end - 1e-3);
  const i = Math.max(0, SHOTS.findIndex(s => t >= s.start && t < s.end)), s = SHOTS[i], prev = SHOTS[i - 1], WT = .17;
  let dx = 0, blur = 0;
  if (s.tr === 'whip' && i < SHOTS.length - 1 && t > s.end - WT) { const p = easeIn((t - s.end + WT) / WT); dx = -p * 420; blur = p * 260; }
  if (prev && prev.tr === 'whip' && t < s.start + WT) { const p = 1 - easeOut((t - s.start) / WT); dx = p * 420; blur = p * 260; }
  bctx.setTransform(1, 0, 0, 1, 0, 0); bctx.globalAlpha = 1; bctx.fillStyle = '#000'; bctx.fillRect(0, 0, W, H);
  bctx.save(); s.draw(bctx, t - s.start, t); bctx.restore();
  out.setTransform(1, 0, 0, 1, 0, 0); blit(dx, blur);
  const g = out.createRadialGradient(540, 900, 600, 540, 960, 1300); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(10,5,20,.3)'); out.fillStyle = g; out.fillRect(0, 0, W, H);
  drawCaption(out, t);
}
window.renderFrame = renderFrame; window.TOTAL_FRAMES = TOTAL_FRAMES;
window.grab = (q = .93) => canvas.toDataURL('image/jpeg', q);
