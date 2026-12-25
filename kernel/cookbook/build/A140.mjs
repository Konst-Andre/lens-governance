// живе доки: рецепт A140 кукбуку пропонує взяти готовий код завіси з QR-Lens.
// Збірка рецепту A140: каркас — з тексту рецепту, блоки — з QR-Lens, застосунок — порожній. Запускає tools/claude-code/cookbook_build.py run A140 (не руками).
// --recipe=<файл з текстом рецепту> --src=<корінь QR-Lens> · --teeth — перелік вад · --drop=<вада> — мусить почервоніти · --code — хеш узятого коду
// pause-ok: міряємо справжній час завіси.
import {createRequire} from 'module';import http from 'http';import fs from 'fs';import path from 'path';import crypto from 'crypto';
const arg=k=>(process.argv.find(a=>a.startsWith('--'+k+'='))||'').slice(k.length+3),DROP=arg('drop'),SRC=arg('src'),TEETH=['sharp','keep','ready','sat','mark','data','edit'];
if(process.argv.includes('--teeth')){console.log(TEETH.join(' '));process.exit(0)}
const t=fs.readFileSync(path.join(SRC,'tools/QR_Lens_template_v2.html'),'utf8'),md=fs.readFileSync(arg('recipe'),'utf8');
const need=(s,a)=>{const i=s.indexOf(a);if(i<0)throw Error('нема в джерелі: '+a);return i},blk=(a,b)=>{const s=t.slice(need(t,a));return s.slice(0,need(s,b)+b.length)};
const css=blk('<style id="qr-zav-css">','</style>'),geo=blk('<script id="qr-zav-geo">','</script>'),zav=blk('<div id="zav"','<!--qr-zav-end-->');
if(process.argv.includes('--code')){console.log(crypto.createHash('sha256').update((css+geo+zav).replace(/base64,[A-Za-z0-9+/=]{99,}/g,'')).digest('hex').slice(0,12));process.exit(0)}
const sk=(md.slice(need(md,'### A140-а')).match(/```html\n([\s\S]*?)```/)||[])[1];if(!sk)throw Error('у рецепті нема каркаса ```html```');
const CLEAR='data:image/svg+xml;utf8,'+encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" width="300" height="200"/>');
const sk0=()=>{const s=md.slice(need(md,'правки в узятому коді'));return s.slice(0,s.search(/\n\n/))};
function page(){let s=sk;const rep=(a,b)=>{need(s,a);s=s.replace(a,()=>b)};
 if(DROP==='sharp')rep('<script>QRZ.sharp("v1")</script>','');if(DROP==='keep')rep(' QRZ.keep()}','}');if(DROP==='ready')rep('  QRZ.ready();','');if(DROP==='data')rep("document.getElementById('dani').textContent=d.text;","QRZ.show(function(){document.getElementById('dani').textContent=d.text});");if(DROP==='sat')rep('var(--sat,calc(env(safe-area-inset-top,0px)/var(--z,1)))','env(safe-area-inset-top,0px)');
 let g=geo+'\0'+zav;const E=[...sk0().matchAll(/^\| ([^|]+) \| `((?:[^`])+)` \| `((?:[^`])+)` \|$/gm)].map(m=>[m[1],...m.slice(2).map(x=>x.replaceAll('\\|','|'))]);if(E.length!==3)throw Error('у рецепті правок коду '+E.length+' із 3');
 E.forEach(([n,a,b])=>{const mark=a.startsWith('Z.mark');if(DROP===(mark?'mark':'edit'))return;if(g.split(a).length!==2)throw Error('правка не лягає: '+a);g=g.replace(a,()=>b)});let zv;[g,zv]=g.split('\0');   // правки — дослівно з таблиці рецепту
 rep('<!-- блоки qr-zav-css, qr-zav-geo -->',()=>'');s=s.replace('</head>',()=>css+g+'</head>');rep('<!-- від <div id="zav"> до qr-zav-end -->',zv.replace(/(<img class="zm"[^>]*src=")[^"]*/,(_,a)=>a+CLEAR));
 return ('<!DOCTYPE html><html>'+s+'</html>').replaceAll('env(safe-area-inset-top,0px)','var(--ios,0px)')}
const pages={},srv=http.createServer((q,r)=>{const u=q.url.split('?')[0];if(u.endsWith('dani.json'))return setTimeout(()=>{r.setHeader('content-type','application/json');r.end('{"text":"дані"}')},u.includes('fast')?0:300);if(pages[u]){r.setHeader('content-type','text/html; charset=utf-8');return r.end(pages[u])}const f=path.join(SRC,'docs',u.replace(/^\/\w+\//,'/'));if(!fs.existsSync(f)||fs.statSync(f).isDirectory()){r.statusCode=404;return r.end()}r.setHeader('content-type','image/webp');r.end(fs.readFileSync(f))}).listen(0);
const {chromium}=createRequire('/opt/node-tools/')('playwright'),b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']}),B=`http://localhost:${srv.address().port}`;
let no=0;const ok=(n,c,x='')=>{if(!c)no++;console.log((c?'✓ ':'✗ ')+n+(c?'':' — '+x))};
function spy(){Object.defineProperty(navigator,'standalone',{get:()=>true});window.S=[];window.Y=[];window.G=[];const T0=performance.now();
 new MutationObserver((m,ob)=>{if(document.body){ob.disconnect();setTimeout(()=>document.documentElement.style.setProperty('--ios','44px'),350)}}).observe(document,{childList:true,subtree:true});   // відступ iOS приходить пізно
 (function f(){const z=document.getElementById('zav'),h=document.querySelector('.shapka');if(h){const y=parseFloat(getComputedStyle(h).paddingTop);if(!Y.includes(y))Y.push(y)}
  if(z&&window.QRZ){if(document.documentElement.classList.contains('zav-on')){window.W=1;if(z.classList.contains('go')){if(window.D===undefined)window.D=(document.getElementById('dani')||{}).textContent||'';if(h&&!G.includes(parseFloat(getComputedStyle(h).paddingTop)))G.push(parseFloat(getComputedStyle(h).paddingTop))}const v=[...z.querySelectorAll('.zs')].filter(e=>{const c=getComputedStyle(e);return e.complete&&e.naturalWidth&&c.visibility!=='hidden'&&c.display!=='none'}).pop(),lo=(localStorage.getItem('qr-start-lo')||'').split('|');
   const m=(z.classList.contains('go')?'ефект:':'')+(z.classList.contains('flat')?'без сцени':!v?'темно':(v.src.match(/start\/(\w+)/)||[])[1]||(v.src===lo[2]?'легка '+lo[0]:'типова'));if(S[S.length-1]!==m)S.push(m)}else if(window.W&&!window.E)window.E=Math.round(performance.now()-T0)}requestAnimationFrame(f)})()}
async function twice(name,q=''){const u='/'+name+'/';pages[u]=page();const c=await b.newContext({viewport:{width:375,height:812},screen:{width:375,height:812},hasTouch:true,userAgent:'Mozilla/5.0 (iPhone; CPU iPhone OS 18_7 like Mac OS X)'}),R=[];await c.addInitScript(spy);
 for(let i=0;i<2;i++){const p=await c.newPage(),er=[];p.on('pageerror',e=>er.push(String(e)));await p.goto(B+u+q);await p.waitForFunction(()=>window.E,null,{timeout:12000}).catch(()=>{});
  if(!i)await p.waitForFunction(()=>localStorage.getItem('qr-start-lo'),null,{timeout:2500}).catch(()=>{});R.push({...await p.evaluate(()=>({S,Y,G,D:window.D,E:window.E||0})),er,p});if(!i)await p.close()}
 R.c=c;return R}
try{
 await Promise.all([
 (async()=>{const [a,z]=await twice('new','?z=tma1'),s=z.S.join(' → ');
  ok('1 завіса стоїть і йде, помилок нема',a.S.length&&a.E&&z.E&&!a.er.length&&!z.er.length,a.er.concat(z.er).join()||s);
  ok('2 з другого відкриття обрана сцена — з першої картинки й до ефекту',z.S.filter(x=>x!=='темно')[0]==='легка syaivo'&&z.S.at(-1)==='ефект:syaivo',s);
  ok('9 дані вже намальовано, коли завіса йде',a.D==='дані'&&z.D==='дані',JSON.stringify([a.D,z.D]));ok('3 шапка з першого кадру на місці',z.Y.length===1,z.Y.join('/'));ok('4 завіса йде сама ≤ 4 с',a.E<4000&&z.E<4000,a.E+' / '+z.E);
  await z.p.evaluate(()=>sessionStorage.setItem('qr-place-go',Date.now()));await z.p.reload();await z.p.waitForTimeout(500);ok('5 власне перезавантаження з qr-place-go — без завіси',!(await z.p.evaluate(()=>S)).length)})(),
 (async()=>{const [,z]=await twice('old');ok('6 стара іконка без мітки: починає з типової, тоді обрана',z.S.filter(x=>x!=='темно')[0]==='типова'&&(DROP||z.S.at(-1)==='ефект:syaivo'),z.S.join(' → '))})(),
 (async()=>{const [a,z]=await twice('fast','?z=tma1');ok('8 швидкий застосунок: шапка в мить ефекту й на другому відкритті на місці',a.G.length===1&&z.Y.length===1&&z.Y[0]===a.Y.at(-1),'перше '+a.Y.join('/')+', друге '+z.Y.join('/'))})(),
 (async()=>{pages['/pc/']=page();const p=await (await b.newContext()).newPage();await p.goto(B+'/pc/');const d=()=>p.evaluate(()=>getComputedStyle(document.getElementById('zav')).display),x=await d();await p.evaluate(()=>QRZ.play(5));ok('7 на ПК завіси нема, QRZ.play(5) її показує',x==='none'&&await d()==='block')})()]);
}catch(e){ok('збірка не склалась',0,String(e))}
await b.close();srv.close();process.exit(no?1:0);
