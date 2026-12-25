// живе доки: рецепт A140 кукбуку пропонує взяти готовий код завіси з QR-Lens.
// Збірка рецепту A140: каркас — з тексту рецепту, блоки — з QR-Lens, застосунок — порожній. Запускає tools/claude-code/cookbook_build.py run A140 (не руками).
// --recipe=<файл з текстом рецепту> --src=<корінь QR-Lens> · --teeth — перелік вад · --drop=<вада> — мусить почервоніти · --code — хеш узятого коду
// pause-ok: міряємо справжній час завіси.
import {createRequire} from 'module';import http from 'http';import fs from 'fs';import path from 'path';import crypto from 'crypto';
const arg=k=>(process.argv.find(a=>a.startsWith('--'+k+'='))||'').slice(k.length+3),DROP=arg('drop'),SRC=arg('src'),TEETH={sharp:2,keep:2,ready:4,sat:3,mark:6,data:9,edit0:11,edit400:8,place:5,aph:10};   // вада → перевірка, що мусить почервоніти
if(process.argv.includes('--teeth')){console.log(Object.entries(TEETH).map(x=>x.join(':')).join(' '));process.exit(0)}
const t=fs.readFileSync(path.join(SRC,'tools/QR_Lens_template_v2.html'),'utf8'),md=fs.readFileSync(arg('recipe'),'utf8');
const need=(s,a)=>{const i=s.indexOf(a);if(i<0)throw Error('нема в джерелі: '+a);return i},blk=(a,b)=>{const s=t.slice(need(t,a));return s.slice(0,need(s,b)+b.length)};
const css=blk('<style id="qr-zav-css">','</style>'),geo=blk('<script id="qr-zav-geo">','</script>'),zav=blk('<div id="zav"','<!--qr-zav-end-->');
const DIR=(md.match(/лежать у `QR-Lens:([\w/]+)\/`/)||[])[1];if(!DIR)throw Error('рецепт не каже, де готові картинки');const PICS=['lis','syaivo','lo-syaivo','kucha','ikon'].map(x=>x+'.webp');   // самі картинки міняє сезон — у хеші їх наявність і формат, не байти
if(process.argv.includes('--code')){console.log(crypto.createHash('sha256').update((css+geo+zav).replace(/base64,([A-Za-z0-9+/]{8})[A-Za-z0-9+/=]{91,}/g,'$1')+PICS.map(f=>f+fs.existsSync(path.join(SRC,DIR,f))).join()).digest('hex').slice(0,12));process.exit(0)}
const sk=(md.slice(need(md,'### A140-а')).match(/```html\n([\s\S]*?)```/)||[])[1];if(!sk)throw Error('у рецепті нема каркаса ```html```');
const CLEAR='data:image/svg+xml;utf8,'+encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" width="300" height="200"/>');
const sk0=()=>{const s=md.slice(need(md,'правка в узятому коді'));return s.slice(0,s.search(/\n\n/))};
function page(){let s=sk;const rep=(a,b)=>{need(s,a);s=s.replace(a,()=>b)};
 if(DROP==='sharp')rep('<script>QRZ.sharp("v1")</script>','');if(DROP==='keep')rep(' QRZ.keep()}','}');if(DROP==='ready')rep('  QRZ.ready();','');if(DROP==='data')rep("document.getElementById('dani').textContent=d.text;","QRZ.show(function(){document.getElementById('dani').textContent=d.text});");if(DROP==='sat')rep('var(--sat,calc(env(safe-area-inset-top,0px)/var(--z,1)))','env(safe-area-inset-top,0px)');
 let g=geo+'\0'+zav;const E=[...sk0().matchAll(/^\| ([^|]+) \| `((?:[^`])+)` \| `((?:[^`])+)` \|$/gm)].map(m=>[m[1],...m.slice(2).map(x=>x.replaceAll('\\|','|'))]);if(E.length!==1)throw Error('у рецепті правок коду '+E.length+' із 1');
 E.forEach(([n,a,b])=>{if(DROP==='mark')return;if(g.split(a).length!==2)throw Error('правка не лягає: '+a);g=g.replace(a,()=>b)});for(const [d,a,b] of [['edit0','if(Z.app&&s>0&&h>=Z.SH-1)','if(Z.app&&h>=Z.SH-1)'],['edit400','s>0||performance.now()-t1>400:true','s>0||performance.now()-t1>250:true']]){if(g.split(a).length!==2)throw Error('у коді QR нема запобіжника відступу (B69.3): '+a);if(DROP===d)g=g.replace(a,()=>b)}let zv;[g,zv]=g.split('\0');   // правки — дослівно з таблиці рецепту
 if(DROP==='aph')rep('var(--aph,calc(100dvh/var(--z,1)))','calc(100dvh/var(--z,1))');page.sk=s;rep('<!-- блоки qr-zav-css, qr-zav-geo -->',css+g);rep('<!-- від <div id="zav"> до qr-zav-end -->',zv.replace(/(<img class="zm"[^>]*src=")[^"]*/,(_,a)=>a+CLEAR));
 return ('<!DOCTYPE html><html>'+s+'</html>').replaceAll('env(safe-area-inset-top,0px)','var(--ios,0px)')}
const pages={},srv=http.createServer((q,r)=>{const u=q.url.split('?')[0];if(u.endsWith('dani.json'))return setTimeout(()=>{r.setHeader('content-type','application/json');r.end('{"text":"дані"}')},/fast|late/.test(u)?0:300);if(pages[u]){r.setHeader('content-type','text/html; charset=utf-8');return r.end(pages[u])}const f=path.join(SRC,DIR,u.replace(/^\/\w+\/start\//,''));if(!fs.existsSync(f)||fs.statSync(f).isDirectory()){r.statusCode=404;return r.end()}r.setHeader('content-type','image/webp');r.end(fs.readFileSync(f))}).listen(0);
const {chromium}=createRequire('/opt/node-tools/')('playwright'),b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']}),B=`http://localhost:${srv.address().port}`;
let no=0;const ok=(n,c,x='')=>{if(!c)no++;console.log((c?'✓ ':'✗ ')+n+(c?'':' — '+x))};
function spy(){sessionStorage.removeItem('qr-bye');   // завісу після перезавантаження мусить спинити саме qr-place-go, не «щойно пішли» (Sol №11)
 Object.defineProperty(navigator,'standalone',{get:()=>true});window.S=[];window.Y=[];window.G=[];const T0=performance.now();
 new MutationObserver((m,ob)=>{if(document.body){ob.disconnect();setTimeout(()=>document.documentElement.style.setProperty('--ios','44px'),location.pathname.includes('late')?900:350)}}).observe(document,{childList:true,subtree:true});   // відступ iOS приходить пізно
 (function f(){const z=document.getElementById('zav'),h=document.querySelector('.shapka');if(h){const y=parseFloat(getComputedStyle(h).paddingTop);if(!Y.includes(y))Y.push(y)}
  if(z&&window.QRZ){if(document.documentElement.classList.contains('zav-on')){window.W=1;if(z.classList.contains('go')){if(window.D===undefined)window.D=(document.getElementById('dani')||{}).textContent||'';if(h&&!G.includes(parseFloat(getComputedStyle(h).paddingTop)))G.push(parseFloat(getComputedStyle(h).paddingTop))}const v=[...z.querySelectorAll('.zs')].filter(e=>{const c=getComputedStyle(e);return e.complete&&e.naturalWidth&&c.visibility!=='hidden'&&c.display!=='none'}).pop(),lo=(localStorage.getItem('qr-start-lo')||'').split('|');
   const m=(z.classList.contains('go')?'ефект:':'')+(z.classList.contains('flat')?'без сцени':!v?'темно':(v.src.match(/start\/(\w+)/)||[])[1]||(v.src===lo[2]?'легка '+lo[0]:'типова'));if(S[S.length-1]!==m)S.push(m)}else if(window.W&&!window.E)window.E=Math.round(performance.now()-T0)}if(/"t":0,/.test(localStorage.getItem('qr-geo')||''))window.ZERO=1;requestAnimationFrame(f)})()}   // нуль у пам'яті хоч на кадр: через 2,5 с код виправляє себе сам
async function twice(name,q=''){const u='/'+name+'/';pages[u]=page();const c=await b.newContext({viewport:{width:375,height:812},screen:{width:375,height:812},hasTouch:true,userAgent:'Mozilla/5.0 (iPhone; CPU iPhone OS 18_7 like Mac OS X)'}),R=[];await c.addInitScript(spy);
 for(let i=0;i<2;i++){const p=await c.newPage(),er=[];p.on('pageerror',e=>er.push(String(e)));await p.goto(B+u+q);await p.waitForFunction(()=>window.E,null,{timeout:12000}).catch(()=>{});
  if(!i)await p.waitForFunction(()=>localStorage.getItem('qr-start-lo'),null,{timeout:2500}).catch(()=>{});R.push({...await p.evaluate(()=>({S,Y,G,D:window.D,E:window.E||0,zero:window.ZERO||0})),er,p});if(!i)await p.close()}
 R.c=c;return R}
try{
 await Promise.all([
 (async()=>{const [a,z]=await twice('new','?z=tma1'),s=z.S.join(' → ');
  ok('1 завіса стоїть і йде, помилок нема',a.S.length&&a.E&&z.E&&!a.er.length&&!z.er.length,a.er.concat(z.er).join()||s);
  ok('2 з другого відкриття обрана сцена — з першої картинки й до ефекту',z.S.filter(x=>x!=='темно')[0]==='легка syaivo'&&z.S.at(-1)==='ефект:syaivo'&&z.S.every(x=>/темно|syaivo/.test(x)),s);
  ok('9 дані вже намальовано, коли завіса йде',a.D==='дані'&&z.D==='дані',JSON.stringify([a.D,z.D]));ok('3 шапка з першого кадру на місці',z.Y.join()==='56',z.Y.join('/'));ok('4 завіса йде сама ≤ 4 с',a.E>0&&a.E<4000&&z.E>0&&z.E<4000,a.E+' / '+z.E);
  if(DROP!=='place')await z.p.evaluate(()=>sessionStorage.setItem('qr-place-go',Date.now()));await z.p.reload();await z.p.waitForTimeout(500);ok('5 власне перезавантаження з qr-place-go — без завіси',!(await z.p.evaluate(()=>S)).length)})(),
 (async()=>{const [,z]=await twice('old');ok('6 стара іконка без мітки: починає з типової, тоді обрана',z.S.filter(x=>x!=='темно')[0]==='типова'&&z.S.at(-1)==='ефект:syaivo',z.S.join(' → '))})(),
 (async()=>{const [a,z]=await twice('fast','?z=tma1');ok('8 швидкий застосунок: шапка в мить ефекту й на другому відкритті на місці',a.G.join()==='56'&&z.Y.join()==='56','перше '+a.Y.join('/')+', друге '+z.Y.join('/'))})(),
 (async()=>{const [a]=await twice('late','?z=tma1');ok('11 відступ прийшов зовсім пізно — нуль не запам\'ятовано',!a.zero,'у пам\'яті був 0')})(),
 (async()=>{pages['/pc/']=page();const p=await (await b.newContext()).newPage();await p.goto(B+'/pc/');const d=()=>p.evaluate(()=>getComputedStyle(document.getElementById('zav')).display),x=await d();await p.evaluate(()=>QRZ.play(5));ok('7 на ПК завіси нема, QRZ.play(5) її показує',x==='none'&&await d()==='block');
  const T=md.slice(md.indexOf('| з\'єднання |'));const W=[...T.slice(0,T.search(/\n\n/)).matchAll(/^\| ([^|]+) \|/gm)].flatMap(m=>[...m[1].matchAll(/`(QRZ\.(?:sharp|keep|ready)|--\w+|\/var\(--z,1\))/g)].map(x=>x[1])),L=W.filter(w=>!page.sk.includes(w));ok('10 каркас має кожне обов\'язкове з\'єднання з таблиці',W.length>=6&&!L.length,L.join()||'у таблиці лише '+W.length)})()]);
}catch(e){ok('збірка не склалась',0,String(e))}
await b.close();srv.close();process.exit(no?1:0);
