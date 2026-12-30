// renders transparent 1920x1080 title and subtitle cards.  usage: node titles.js outdir
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');const out=process.argv[2];fs.mkdirSync(out,{recursive:true});
const f=w=>'data:font/woff2;base64,'+fs.readFileSync(path.join(__dirname,`fonts/noto-serif-bengali-bengali-${w}-normal.woff2`)).toString('base64');
const ch=[['লোককথা','খেয়ামাঝি ভোলা গাজী'],['১২ নভেম্বর ১৯৭০','প্রলয়ংকরী ঘূর্ণিঝড়'],['রুপালি ইলিশ','মেঘনার জেলেদের জীবন'],['মহিষের চর','ভোলার কাঁচা দই'],['চর কুকরি-মুকরি','ম্যানগ্রোভ বন'],['আজ','চরফ্যাশন টাওয়ার']];
const subs=JSON.parse(fs.readFileSync(path.join(__dirname,'subtitles.json')));
const cards={title:`<div class=c style="top:150px"><h1>ভোলার গল্প</h1><i></i><h2>নদী, ঝড় আর মানুষের দ্বীপ</h2></div>`,end:`<div class=l style="top:250px"><b style="font-size:210px">ভোলা</b><i></i><span style="font-size:52px">ঝড় পেরিয়ে আলোর দ্বীপ</span></div>`};
ch.forEach((c,i)=>cards['ch'+(i+2)]=`<div class=l><b>${c[0]}</b><i></i><span>${c[1]}</span></div>`);subs.forEach((s,i)=>cards['sub'+i]=`<div class=s>${s[2]}</div>`);
(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1920,height:1080}});
await p.setContent(`<style>@font-face{font-family:B;font-weight:500;src:url(${f(500)})}@font-face{font-family:B;font-weight:700;src:url(${f(700)})}*{margin:0;font-family:B}body{color:#fff;text-shadow:0 2px 26px #000a,0 1px 4px #0009}
.c{position:absolute;width:100%;text-align:center}h1{font-size:136px;font-weight:700;line-height:1.35}h2{font-size:46px;font-weight:500}i{display:block;width:150px;height:4px;background:#f0b64c;margin:20px auto 24px}
.l{position:absolute;left:100px;top:76px}.l b{font-size:100px;line-height:1.3;display:block}.l i{margin:6px 0 14px}.l span{font-size:46px;font-weight:500}
.s{position:absolute;bottom:62px;width:100%;text-align:center;font-size:42px;font-weight:500;line-height:1.5;text-shadow:0 0 14px #000e,0 2px 5px #000d,0 0 3px #000}</style><div id=r></div>`);
for(const [k,h] of Object.entries(cards)){await p.evaluate(async h=>{r.innerHTML=h;await document.fonts.ready},h);await p.screenshot({path:`${out}/${k}.png`,omitBackground:true})}await b.close()})();
