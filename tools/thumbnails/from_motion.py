"""Make the missing thumbnails from the 3D demonstrations, in the Light Charcoal style: grey figure, working muscles red, charcoal backdrop, 512 px WebP.
  python tools/thumbnails/from_motion.py [--only motion,motion] [--sheet FOLDER]     (needs Playwright, Pillow and numpy)
Asks the app which exercises of tools/demo3d/candidates.json have no thumbnail. An existing picture is never replaced. An exercise that shares its motion with one that has an approved picture
of its own gets that picture; all others get m3d-<motion>.webp, the pose furthest from the start of the movement, seen from the player's own camera. Adds the rows to mapping.json.
Then run embed.py and testkit/tests/build_client_app.py."""
import base64,functools,http.server,io,json,sys,threading
from pathlib import Path
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];DIR=ROOT/'media/thumbs';sys.path.insert(0,str(ROOT/'tools/demo3d'));import embed as E
opt=lambda k:sys.argv[sys.argv.index(k)+1] if k in sys.argv else ''
FREE=.06;S=512
POSE={'deficit-deadlift':0,'ez-bar-curl':.25,'wall-ball':0,'kettlebell-halo':0,'toes-to-bar':.3,'plyometric-push-up-test':.67} # motion -> place in the movement, 0 to 1, where the furthest pose says little
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
TURN={'cable-high-row-tl1':70,'machine-underhand-pulldown-tl1':60,'reverse-pec-deck':120,'wide-grip-seated-cable-row':60,'machine-seated-calf-raise':60,'cable-seated-single-arm-row':180,'machine-pulldown':60,'smith-machine-bent-over-row':120,'wall-ball':60,'scapular-pull-up':180,'weighted-pull-ups':180,'single-arm-lat-pulldown':180,'neutral-grip-pull-up':180,'single-arm-incline-lateral-raise':300,'machine-underhand-row':60,'inverted-row':60,'smith-machine-calf-raise':120,'cable-rope-pullover':60,'single-leg-standing-calf-raise':60,'barbell-shrug':180,'barbell-rear-delt-row':60,'spider-curl':180,'reverse-crunch':60,'neutral-grip-lat-pulldown':60} # motion -> degrees to walk around the figure, where the working muscles are on the other side
JS="""async([m,at,turn])=>{const c=document.createElement('canvas');c.style.cssText='position:fixed;left:0;top:0;width:900px;height:900px';document.body.appendChild(c);
 const d=new TLDemo3D(c,{data:D3P.slice(0,-1),accent:D3AC}),i=d.inner;try{if(!await d.load(m.motion,D3B,m.muscles.map(x=>x[1])))throw Error('not loaded');d.pause();
 const s=i.loaded.skin,N=d.state.frames,P=f=>{s.pose(f,{good:1});return s.points.slice()},A=P(0);let k=0,far=-1;
 for(let j=0;j<N;j+=2){const p=P(j);let q=0;for(let n=0;n<p.length;n+=60)q+=Math.hypot(p[n]-A[n],p[n+1]-A[n+1],p[n+2]-A[n+2]);if(q>far+1e-6){far=q;k=j}}
 if(at!=null)k=Math.round(at*(N-1));i.renderer.setPixelRatio(1);i.renderer.setSize(1400,1400,false);i.camera.aspect=1;i.camera.updateProjectionMatrix();const h=s.clip.header.camera;
 i.look(i.view({...h,height:Math.max(h.height,h.width)*1.12,width:0}));if(turn){const t=i.controls.target,o=i.camera.position,a=turn*Math.PI/180,x=o.x-t.x,z=o.z-t.z;o.x=t.x+x*Math.cos(a)+z*Math.sin(a);o.z=t.z-x*Math.sin(a)+z*Math.cos(a);i.camera.lookAt(t);i.camera.updateMatrixWorld()}i.clock=k;i.repaint();i.draw();i.renderer.render(i.scene,i.camera);return i.canvas.toDataURL('image/png')}finally{d.dispose();c.remove()}}"""
def backdrop():
    y,x=np.mgrid[0:S,0:S]/(S-1);r=np.hypot(x-.5,(y-.42)*.9);g=74-17*np.clip(r/.62,0,1)**1.7;floor=np.clip((y-.8)/.2,0,1);return g+floor*(12-14*np.abs(x-.5))
BACK=backdrop()
def style(png):
    im=Image.open(io.BytesIO(png)).convert('RGBA');a=np.asarray(im)[:,:,3]
    ys,xs=np.where(a>150);x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1;side=max(x1-x0,y1-y0)*(1+2*FREE);cx,cy=(x0+x1)/2,(y0+y1)/2
    box=(cx-side/2,cy-side/2,cx+side/2,cy+side/2);c=im.convert('RGBa').transform((S*2,S*2),Image.EXTENT,box,Image.BICUBIC).resize((S,S),Image.LANCZOS)
    f=np.asarray(c).astype(float);al=f[:,:,3]/255;p=f[:,:,:3]/np.maximum(al,1e-3)[:,:,None];L=p@[.3,.59,.11];red=np.clip((p[:,:,0]-np.maximum(p[:,:,1],p[:,:,2])-14)/70,0,1)*(1-np.clip((p[:,:,1]-p[:,:,2]-12)/18,0,1)) # wood is not a muscle
    # the backdrop of the player is dark, this one is mid grey: deeper shades, a little less light
    t=np.clip(L/255,0,1);grey=255*np.clip(.86*t**1.45+.02,0,1);k=np.clip(grey/150,.35,1.12)
    rgb=np.stack([grey*(1-red)+red*np.clip(232*k,0,255),grey*(1-red)+red*74*k,grey*(1-red)+red*58*k],-1)
    b=BACK[:,:,None].repeat(3,2)
    out=b*(1-al[:,:,None])+rgb*al[:,:,None];return Image.fromarray(np.clip(out,0,255).astype('uint8'))
def main():
    f=HERE/'mapping.json';M=json.loads(f.read_text(encoding='utf-8'));have={(n,v):a for n,v,a in M['map']};C=E.C['motions'];only=set(filter(None,opt('--only').split(',')))
    srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=str(ROOT)));threading.Thread(target=srv.serve_forever,daemon=True).start()
    with sync_playwright() as p:
        b=p.chromium.launch(args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--ignore-gpu-blocklist']);pg=b.new_page(viewport={'width':1000,'height':1000})
        pg.route('https://**',lambda r:r.abort());pg.goto('http://127.0.0.1:%d/index.html'%srv.server_address[1]);pg.wait_for_timeout(1500);pg.evaluate("()=>d3Script(D3P+'player.js')")
        pic=lambda n,v:pg.evaluate("([n,v])=>xtFile(n,v)||''",[n,v]);donor={}
        for m in C:
            for n in [m['name'],*m.get('also',[])]:
                a=pic(n,'');
                if a and not a.startswith('m3d-') and not m['variation']:donor.setdefault(m['motion'],a)
        rows=[];need={}
        for m in C:
            for n in [m['name'],*m.get('also',[])]:
                v=m['variation'];a=pic(n,v);mine=have.get((n,v))
                if mine:
                    if mine=='m3d-'+m['motion']:need[m['motion']]=m
                    continue
                if a and not (mine=='' and v):continue
                if v and (n,'') not in have and mine is None and any(x['name']==n and not x['variation'] and x['motion']==m['motion'] for x in C):continue
                g=donor.get(m['motion']) if not (mine=='' and v) else None
                if not g:g='m3d-'+m['motion'];need[m['motion']]=m
                rows.append([n,v,g])
        for k,m in need.items():
            if only and k not in only:continue
            if not only and (DIR/f'm3d-{k}.webp').is_file():continue
            style(base64.b64decode(pg.evaluate(JS,[{'motion':k,'muscles':m['muscles']},POSE.get(k),TURN.get(k,0)]).split(',')[1])).save(DIR/f'm3d-{k}.webp',quality=88,method=6)
        b.close()
    new={(n,v):a for n,v,a in rows};M['map']=[[n,v,new.pop((n,v),a)] for n,v,a in M['map']]+[[n,v,a] for (n,v),a in new.items()]
    M['motions']='m3d-*: made from the 3D demonstrations by from_motion.py'
    print(len(rows),'rows added,',len({r[2] for r in rows if r[2].startswith('m3d-')}),'pictures from motions,',len({r[2] for r in rows if not r[2].startswith('m3d-')}),'approved pictures reused:',[r for r in rows if not r[2].startswith('m3d-')])
    return M,f
if __name__=='__main__':
    M,f=main();d=lambda x:json.dumps(x,ensure_ascii=False)
    f.write_text('{'+','.join(d(k)+':'+d(v) for k,v in M.items() if k!='map')+',\n"map":[\n'+',\n'.join(map(d,M['map']))+'\n]}\n',encoding='utf-8')
