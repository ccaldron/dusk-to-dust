# Makes the copy of the page that lives on claude.ai: same game, but its binary data travels as base64 text, because that host only serves known file types.
import os, shutil, base64, json, glob
ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); S=ROOT+'/site'; shutil.rmtree(S,ignore_errors=True); os.makedirs(S)
for f in ('index.html','game.js','terrain-worker.js'): shutil.copy(ROOT+'/public/'+f,S)
for d in ('data','fonts'): shutil.copytree(ROOT+'/public/'+d,S+'/'+d)
shim="""// binary files arrive as base64 text here; hand them to the game as if they were plain bytes
(() => { const get = self.fetch.bind(self); self.fetch = async (u, o) => { const s = String(u && u.url || u); if (!/\\.bin$/.test(s)) return get(u, o); const r = await get(s.replace(/\\.bin$/, '.bin.json'), o); if (!r.ok) return r; const t = (await r.json()).base64; let b; if (Uint8Array.fromBase64) b = Uint8Array.fromBase64(t); else { const a = atob(t), n = a.length; b = new Uint8Array(n); for (let i = 0; i < n; i++) b[i] = a.charCodeAt(i); } return new Response(b); }; })();
"""
for p in glob.glob(S+'/data/*.bin'):
    json.dump({'base64':base64.b64encode(open(p,'rb').read()).decode()},open(p+'.json','w')); os.remove(p)
w=S+'/terrain-worker.js'; t=open(w).read(); open(w,'w').write(shim+t); open(S+'/bytes.js','w').write(shim)
p=S+'/index.html'; s=open(p).read()
s=s.replace('<title>Dusk to Dust</title>','<title>Dusk to Dust</title>\n<meta name="claude:search" content="A first-person 3D driving game set on the Moon in 1989. You drive an open lunar rover two miles across craters, a canyon ledge and a dark lava tube, staying ahead of the line of nightfall, then lift off in a two-seat escape rocket. Realistic black sky, long shadows, gold visors, radio voices. A racing and survival game in the style of an Apollo moon buggy simulator. Made for a VR headset, also playable with keyboard, mouse or touch.">',1)
s=s.replace('<script src="game.js"></script>','<script src="bytes.js"></script>\n<script src="game.js"></script>'); open(p,'w').write(s)
print(sum(os.path.getsize(os.path.join(a,f)) for a,_,c in os.walk(S) for f in c)//1024,'KB'); print('\n'.join(sorted(os.path.relpath(os.path.join(a,f),S) for a,_,c in os.walk(S) for f in c)))
