"""Builds the installable, offline app in dist/ from index.html and assets/."""
import hashlib, json, pathlib, re, shutil
here = pathlib.Path(__file__).parent
out = here / 'dist'
shutil.rmtree(out, ignore_errors=True)
shutil.copytree(here / 'assets', out)
s = (here / 'index.html').read_text()

def r(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a)
    s = s.replace(a, b)

s = re.sub(r'<meta name="claude:search"[^>]*>\n', '', s)
s = re.sub(r'<link rel="stylesheet" href="https://fonts.googleapis[^>]*>', '''<link rel="manifest" href="manifest.webmanifest">
<link rel="icon" href="icon-192.png"><link rel="apple-touch-icon" href="icon-180.png">
<meta name="theme-color" content="#4d050c">
<meta name="apple-mobile-web-app-capable" content="yes"><meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="apple-mobile-web-app-title" content="Movie night">''', s)
r('initial-scale=1"', 'initial-scale=1,viewport-fit=cover"')
r('<style>\n', '''<style>
@font-face{font-family:Anton;src:url(fonts/anton.woff2) format("woff2");font-display:swap}
@font-face{font-family:Figtree;font-weight:300 900;src:url(fonts/figtree.woff2) format("woff2");font-display:swap}
''')
r('claude-header{display:block;', 'claude-header{display:block;padding-top:env(safe-area-inset-top,0px);')
r('#toast{position:fixed;left:50%;bottom:20px;', '#toast{position:fixed;left:50%;bottom:calc(20px + env(safe-area-inset-bottom,0px));')
r('.wrap{max-width:1080px;margin:auto;padding-inline:max(16px,4vw)}', '.wrap{max-width:1080px;margin:auto;padding-left:max(16px,4vw,env(safe-area-inset-left,0px));padding-right:max(16px,4vw,env(safe-area-inset-right,0px))}\n#keep{margin-top:44px}#keep p{max-width:62ch;margin-block:4px 14px;color:var(--soft)}#keep div{display:flex;flex-wrap:wrap;gap:10px}')
r('</main>', ''' <section id="keep"><h2>Backup</h2><p id="kMsg">Your movies and the posters you upload are saved on this device only. Save a backup now and then, and restore it here or on another device.</p><p id="kLast"></p>
  <div><button type="button" class="quiet" id="kSave">Save a backup</button><button type="button" class="quiet" id="kLoad">Restore a backup</button><input type="file" id="kFile" accept=".json,application/json" aria-label="Backup file" hidden></div></section>
</main>''')
r('<script>{\n', '''<script>
// On-device storage with the same small interface the page uses for its database
{const KEY='movie-night.movies';let cb=null;
const read=()=>{try{return JSON.parse(localStorage.getItem(KEY))||{}}catch{return {}}};
const tell=()=>cb?.({docs:Object.entries(read()).map(([id,d])=>({id,data:()=>d})),metadata:{fromCache:false}});
const change=async f=>{const a=read();f(a);try{localStorage.setItem(KEY,JSON.stringify(a))}catch{throw {code:'quota_exceeded'}}tell()};
const doc=(id=crypto.randomUUID())=>({id,set:d=>change(a=>{a[id]=d}),update:d=>change(a=>{if(!a[id])throw {code:'unavailable'};a[id]={...a[id],...d}}),delete:()=>change(a=>{delete a[id]})});
window.claude={use:async()=>({collection:()=>({doc,onSnapshot(f){cb=f;tell()}})})};
window.movieStore={read,merge:m=>change(a=>Object.assign(a,m)),swap:(m,drop)=>change(a=>{for(const i of drop)delete a[i];Object.assign(a,m)})};
addEventListener('storage',e=>{if(e.key===KEY)tell()});
navigator.storage?.persist?.().catch(()=>{});
if('serviceWorker' in navigator)navigator.serviceWorker.register('sw.js').catch(()=>{});}
</script><script>{
''')
r('draw();\n\n(async()=>{', '''draw();

$('kSave').onclick=async()=>{
  const movies=movieStore.read(),posters={};
  for(const m of Object.values(movies)){const id=String(m.poster||'').startsWith('own:')&&m.poster.slice(4);if(id&&pics.has(id))posters[id]=pics.get(id).data}
  const file=new File([JSON.stringify({app:'movie-night',version:2,movies,posters,services:ids('mysvc')},null,1)],'movie-night-'+today()+'.json',{type:'application/json'});
  if(matchMedia('(pointer:coarse)').matches&&navigator.canShare?.({files:[file]})){try{await navigator.share({files:[file]});backedUp();return}catch(e){if(e.name==='AbortError')return}}
  const a=document.createElement('a');a.href=URL.createObjectURL(file);a.download=file.name;a.click();backedUp();setTimeout(()=>URL.revokeObjectURL(a.href),60000);
};
$('kLoad').onclick=()=>$('kFile').click();
$('kFile').onchange=async()=>{
  const f=$('kFile').files[0];$('kFile').value='';if(!f)return;
  let src,art={};try{const j=JSON.parse(await f.text());src=j.movies;art=j.posters||{};if(Array.isArray(j.services)&&!ids('mysvc').length)keep('mysvc',j.services.map(String))}catch{}
  const good={};
  if(src&&typeof src==='object')for(const [id,m] of Object.entries(src))if(m&&typeof m==='object'&&typeof m.title==='string'&&m.title.trim())good[id]=m;
  const n=Object.keys(good).length;if(!n)return toast('That file isn’t a movie backup');
  try{for(const m of Object.values(good)){const id=String(m.poster||'').startsWith('own:')?m.poster.slice(4):'';if(id&&!pics.has(id)&&typeof art[id]==='string')await keepPic(art[id],id)}await movieStore.merge(good);toast(`Restored ${n} ${n===1?'movie':'movies'}`)}catch{toast('This device is out of space, so nothing was restored')}
};

(async()=>{''')
(out / 'index.html').write_text(s)
(out / 'manifest.webmanifest').write_text(json.dumps({
    'name': 'Movie night picker', 'short_name': 'Movie night', 'id': './', 'start_url': './', 'scope': './',
    'display': 'standalone', 'background_color': '#4d050c', 'theme_color': '#4d050c',
    'icons': [{'src': f'icon-{n}.png', 'sizes': f'{n}x{n}', 'type': 'image/png', 'purpose': p} for n in (192, 512) for p in ('any', 'maskable')]}, indent=1))
files = ['index.html', 'manifest.webmanifest', 'icon-180.png', 'icon-192.png', 'icon-512.png', 'fonts/anton.woff2', 'fonts/figtree.woff2']
v = hashlib.sha256(b''.join((out / f).read_bytes() for f in files)).hexdigest()[:10]
(out / 'sw.js').write_text(f'''const CACHE='movie-night-{v}',FILES={json.dumps(['./'] + files[1:])};
addEventListener('install',e=>e.waitUntil(caches.open(CACHE).then(c=>c.addAll(FILES.map(f=>new Request(f,{{cache:'reload'}})))).then(()=>skipWaiting())));
addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x.startsWith('movie-night-')&&x!==CACHE).map(x=>caches.delete(x)))).then(()=>clients.claim())));
// Opens from the saved copy at once; a new version is fetched in the background and used next time
addEventListener('fetch',e=>{{if(e.request.method!=='GET'||new URL(e.request.url).origin!==location.origin)return;
e.respondWith(caches.open(CACHE).then(c=>c.match(e.request.mode==='navigate'?'./':e.request)).then(r=>r||fetch(e.request)))}});
''')
