// Renders one transparent 1920x1080 caption card per shot. usage: node captions.js OUTDIR
const fs = require('fs'), path = require('path'), { chromium } = require('playwright'), TL = require('./timeline.json'), out = process.argv[2];
const f = (n) => 'data:font/woff2;base64,' + fs.readFileSync(path.join(__dirname, 'assets', n)).toString('base64');
const css = `${['noto-serif-bengali', 'hind-siliguri'].map((n) => ['bengali', 'latin'].map((s) => { const w = n[0] === 'n' ? 700 : 500; return `@font-face{font-family:${n[0]}${s[0]};src:url(${f(`${n}-${s}-${w}-normal.woff2`)})}`; }).join('')).join('')}
*{margin:0}body{width:1920px;height:1080px;background:transparent;color:#fff6e6;position:relative;overflow:hidden}
.scrim{position:absolute;inset:0;background:linear-gradient(to top,rgba(8,24,32,.82) 0,rgba(8,24,32,.66) 20%,rgba(8,24,32,0) 42%)}
.c{position:absolute;left:96px;bottom:52px;width:1320px}.bn{font:700 68px/1.3 nl,nb}.en{font:500 40px/1.3 hl,hb;color:#ffd58a;margin:0 0 8px}.t{font:500 38px/1.35 hl,hb;text-wrap:balance}
.side{background:linear-gradient(to right,rgba(8,32,40,.8) 0,rgba(8,32,40,.5) 38%,rgba(8,32,40,0) 62%)}
.h{position:absolute;left:96px;top:50%;transform:translateY(-50%)}.h .bn{font-size:104px;line-height:1.28}.h .en{font-size:46px;margin-top:4px}.h .t{font-size:34px;margin-top:18px}`;
(async () => {
  fs.mkdirSync(out, { recursive: true }); const br = await chromium.launch(), p = await br.newPage({ viewport: { width: 1920, height: 1080 } });
  for (const s of TL.shots) {
    const body = s.id === 'title' ? `<div class="scrim side"></div><div class=h><div class=bn>বাংলাদেশের<br>ইতিহাস</div><div class=en>নদীর তীরে হাজার বছরের গল্প</div></div>`
      : s.id === 'end' ? `<div class="scrim side"></div><div class=h style="top:40%"><div class=bn>বাংলাদেশ</div><div class=en>নদীর মতোই বয়ে চলে এই দেশ</div></div>`
      : `<div class=scrim></div><div class=c><div class=bn style="color:#ffd58a;font-size:62px">${s.bn}</div><div class=t style="font-size:42px;margin-top:6px">${s.text}</div></div>`;
    await p.setContent(`<style>${css}</style>${body}`); await p.evaluate(() => document.fonts.ready); await p.screenshot({ path: `${out}/${s.id}.png`, omitBackground: true });
  } await br.close(); })();
