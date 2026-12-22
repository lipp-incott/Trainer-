/* 1.2.9: real 3D character for the muscle heat map (owner's model202.blend, neutral pose; body-v2.glb built by tools/hm3d_build.py).
   Lazy: nothing loads until the map is shown; the model is then kept on the device (Cache API). One WebGL canvas, drawn only when something changes; GPU memory freed when the map leaves the screen.
   Muscles are a mask image inside the .glb (one of the 13 app muscle keys per pixel), coloured by the same col(k) as the 2D map. If WebGL or the files fail, the 2D map stays. */
const HM3={st:0,glb:'media/heatmap/body-v2.glb',dec:'media/heatmap/meshopt_decoder.js',cache:'tl-heatmap',d:null,cv:null,gl:null,g:null,col:{},sel:null,raf:0,chk:0,err:''};
function hm3Can(){if(HM3.st<0||window.HM3OFF||hmArt())return false;if(HM3.st==0&&HM3.ok===undefined){try{const c=document.createElement('canvas');const x=window.WebGLRenderingContext&&(c.getContext('webgl')||c.getContext('experimental-webgl'));HM3.ok=!!x;const l=x&&x.getExtension('WEBGL_lose_context');if(l)l.loseContext()}catch(e){HM3.ok=false}if(!HM3.ok)HM3.st=-1}return HM3.st>=0}
function hm3On(){return HM3.st==2&&!!HM3.gl&&hm3Can()}
function hm3Fail(e){console.warn('3D heat map unavailable, using the flat map',e);HM3.err=String(e&&e.message||e);HM3.st=-1;hm3Free();document.querySelectorAll('.hmv.g3').forEach(v=>v.classList.remove('g3'))}
function hm3Script(src){return new Promise((ok,no)=>{if(window.TLMeshopt)return ok();const s=document.createElement('script');s.src=src;s.async=true;s.onload=()=>window.TLMeshopt?ok():no(new Error('decoder missing'));s.onerror=()=>no(new Error('decoder load failed'));document.head.appendChild(s)})}
/* the file name carries the version, so a stored copy is always the right one; older versions are removed */
async function hm3Get(){const u=new URL(HM3.glb,location.href).href;let c=null;try{if(window.isSecureContext&&window.caches){c=await caches.open(HM3.cache);const r=await c.match(u);if(r)return await r.arrayBuffer()}}catch(e){c=null}
 const r=await fetch(HM3.glb);if(!r.ok)throw new Error('model '+r.status);const ab=await r.arrayBuffer();
 if(c)try{for(const k of await c.keys())await c.delete(k);await c.put(u,new Response(ab.slice(0),{headers:{'content-type':'model/gltf-binary'}}))}catch(e){}return ab}
function hm3Drop(){try{if(window.isSecureContext&&window.caches)caches.delete(HM3.cache).catch(()=>{})}catch(e){}}
function hm3Img(u8,type){return new Promise((ok,no)=>{const u=URL.createObjectURL(new Blob([u8],{type})),im=new Image();im.decoding='async';im.onload=()=>{URL.revokeObjectURL(u);ok(im)};im.onerror=()=>{URL.revokeObjectURL(u);no(new Error('texture load failed'))};im.src=u})}
/* reads the one layout hm3d_build.py writes: one mesh, one interleaved meshopt vertex view (position u16, normal i8, uv u16), u16 indices */
async function hm3Parse(ab){const D=TLMeshopt.MeshoptDecoder;await D.ready;const dv=new DataView(ab);if(dv.getUint32(0,true)!=0x46546C67)throw new Error('bad model');
 const jl=dv.getUint32(12,true),G=JSON.parse(new TextDecoder().decode(new Uint8Array(ab,20,jl))),bin=28+jl,at=v=>new Uint8Array(ab,bin+(v.byteOffset||0),v.byteLength),view=i=>{const m=G.bufferViews[i].extensions.EXT_meshopt_compression,o=new Uint8Array(m.count*m.byteStride);D.decodeGltfBuffer(o,m.count,m.byteStride,at(m),m.mode);return o};
 const pr=G.meshes[0].primitives[0],A=k=>G.accessors[pr.attributes[k]],ac=A('POSITION'),nd=G.nodes[0],sc=nd.scale[0],tr=nd.translation,nv=ac.count,vb=view(ac.bufferView),q=new Uint16Array(vb.buffer),idx=new Uint16Array(view(G.accessors[pr.indices].bufferView).buffer);
 const mt=G.materials[0],img=t=>{const x=G.textures[t],e=x.extensions&&x.extensions.EXT_texture_webp,m=G.images[e?e.source:x.source];return hm3Img(at(G.bufferViews[m.bufferView]),m.mimeType)};
 const[im,mk]=await Promise.all([img(mt.pbrMetallicRoughness.baseColorTexture.index),img(mt.extras.muscleMask)]);
 const fp=new Float32Array(nv*3),uv=new Float32Array(nv*2),mid=new Uint8Array(nv),min=[1e9,1e9,1e9],max=[-1e9,-1e9,-1e9];
 for(let i=0;i<nv;i++){for(let k=0;k<3;k++){const x=fp[i*3+k]=tr[k]+q[i*8+k]/65535*sc;min[k]=Math.min(min[k],x);max[k]=Math.max(max[k],x)}uv[i*2]=q[i*8+6]/65535;uv[i*2+1]=q[i*8+7]/65535}
 const ms=mk.naturalWidth,c=document.createElement('canvas');c.width=c.height=ms;const X=c.getContext('2d',{willReadFrequently:true});X.drawImage(mk,0,0);const px=X.getImageData(0,0,ms,ms).data,ids=new Uint8Array(ms*ms),st=mt.extras.maskStep;for(let i=0;i<ids.length;i++)ids[i]=Math.min(MORD.length,Math.round(px[i*4]/st));
 const d={h:{nv,ni:idx.length,tri:idx.length/3,sc,tr,min,max,muscles:G.asset.extras.muscles},vb,idx,fp,uv,mid,im,ids,ms};for(let i=0;i<nv;i++)mid[i]=hm3Id(d,uv[i*2],uv[i*2+1]);return d}
function hm3Id(d,u,v){const m=d.ms-1;return d.ids[Math.min(m,Math.floor(v*d.ms))*d.ms+Math.min(m,Math.floor(u*d.ms))]}
function hm3Load(){if(HM3.st!=0)return;HM3.st=1;Promise.all([hm3Get(),hm3Script(HM3.dec)]).then(([ab])=>hm3Parse(ab)).then(d=>{HM3.d=d;HM3.st=2;hm3Mount()}).catch(e=>{hm3Drop();hm3Fail(e)})}
const HM3VS=`attribute vec3 aP;attribute vec3 aN;attribute vec2 aT;uniform vec3 uMin,uC;uniform mat3 uR;uniform float uE,uS,uD,uAsp,uF;varying vec2 vT;varying vec3 vN;
void main(){vec3 p=uR*(uMin+aP*uE-uC);vN=uR*aN;vT=aT;
 float z=uD-p.z*uS;gl_Position=vec4(p.x*uS*uF/uAsp,p.y*uS*uF,(z-uD)*.1,z);}`;
/* uTex: baked grey anatomy; uTint: the muscle mask painted with the current colours (premultiplied by its strength) */
const HM3FS=`precision mediump float;uniform sampler2D uTex,uTint;varying vec2 vT;varying vec3 vN;
void main(){float l=texture2D(uTex,vT).r;vec4 k=texture2D(uTint,vT);vec3 n=normalize(vN);if(!gl_FrontFacing)n=-n;vec3 c=vec3(l*.92)*(1.-k.a)+k.rgb*(.1+1.2*l);
 float d=.5+.48*max(dot(n,normalize(vec3(.35,.55,.75))),0.)+.22*max(dot(n,normalize(vec3(-.6,.2,.4))),0.);gl_FragColor=vec4(min(c*d,1.),1.);}`;
function hm3Init(cv){const gl=cv.getContext('webgl',{alpha:true,antialias:true,premultipliedAlpha:true,preserveDrawingBuffer:false,powerPreference:'low-power'})||cv.getContext('experimental-webgl');if(!gl)throw new Error('no WebGL');
 const sh=(t,s)=>{const o=gl.createShader(t);gl.shaderSource(o,s);gl.compileShader(o);if(!gl.getShaderParameter(o,gl.COMPILE_STATUS))throw new Error(gl.getShaderInfoLog(o));return o};
 const pr=gl.createProgram();gl.attachShader(pr,sh(gl.VERTEX_SHADER,HM3VS));gl.attachShader(pr,sh(gl.FRAGMENT_SHADER,HM3FS));gl.linkProgram(pr);if(!gl.getProgramParameter(pr,gl.LINK_STATUS))throw new Error(gl.getProgramInfoLog(pr));
 const d=HM3.d,vb=gl.createBuffer(),ib=gl.createBuffer(),tx=gl.createTexture(),tt=gl.createTexture();gl.bindBuffer(gl.ARRAY_BUFFER,vb);gl.bufferData(gl.ARRAY_BUFFER,d.vb,gl.STATIC_DRAW);gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,ib);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,d.idx,gl.STATIC_DRAW);
 gl.bindTexture(gl.TEXTURE_2D,tx);gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,false);gl.texImage2D(gl.TEXTURE_2D,0,gl.LUMINANCE,gl.LUMINANCE,gl.UNSIGNED_BYTE,d.im);gl.generateMipmap(gl.TEXTURE_2D);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);
 const an=gl.getExtension('EXT_texture_filter_anisotropic');if(an)gl.texParameteri(gl.TEXTURE_2D,an.TEXTURE_MAX_ANISOTROPY_EXT,4);
 const A=n=>gl.getAttribLocation(pr,n),U={};['uMin','uE','uC','uR','uS','uD','uAsp','uF','uTex','uTint'].forEach(n=>U[n]=gl.getUniformLocation(pr,n));gl.useProgram(pr);
 [[A('aP'),3,gl.UNSIGNED_SHORT,true,0],[A('aN'),3,gl.BYTE,true,8],[A('aT'),2,gl.UNSIGNED_SHORT,true,12]].forEach(([l,n,t,nm,o])=>{if(l<0)return;gl.enableVertexAttribArray(l);gl.vertexAttribPointer(l,n,t,nm,16,o)});
 const mn=d.h.min,mx=d.h.max;gl.uniform3fv(U.uMin,d.h.tr);gl.uniform1f(U.uE,d.h.sc);gl.uniform1i(U.uTex,0);gl.uniform1i(U.uTint,1);
 let r=0;for(let i=0;i<d.h.nv;i++){const x=d.fp[i*3],z=d.fp[i*3+2];r=Math.max(r,Math.hypot(x,z))}
 HM3.g={pr,vb,ib,tx,tt,tk:'',U,ht:mx[1]-mn[1],cy:(mx[1]+mn[1])/2,r};gl.enable(gl.DEPTH_TEST);gl.disable(gl.CULL_FACE);gl.clearColor(0,0,0,0);HM3.gl=gl}
function hm3Free(){clearInterval(HM3.chk);HM3.chk=0;cancelAnimationFrame(HM3.raf);HM3.raf=0;const gl=HM3.gl,g=HM3.g;if(gl&&g&&!gl.isContextLost()){gl.deleteBuffer(g.vb);gl.deleteBuffer(g.ib);gl.deleteTexture(g.tx);gl.deleteTexture(g.tt);gl.deleteProgram(g.pr);const x=gl.getExtension('WEBGL_lose_context');if(x)x.loseContext()}
 HM3.gl=HM3.g=null;if(HM3.cv){HM3.cv.remove();HM3.cv=null}}
function hm3Mount(){const s=document.querySelector('.hmv .hm3s');if(!s||HM3.st!=2){if(HM3.gl&&!(HM3.cv&&HM3.cv.isConnected))hm3Free();return}
 try{if(!HM3.cv||!HM3.gl){HM3.cv=document.createElement('canvas');HM3.cv.className='hm3c';HM3.cv.setAttribute('aria-hidden','true');HM3.cv.addEventListener('click',hm3Click);
   HM3.cv.addEventListener('webglcontextlost',e=>{e.preventDefault();HM3.gl=HM3.g=null});HM3.cv.addEventListener('webglcontextrestored',()=>{try{hm3Init(HM3.cv);hm3Mount()}catch(e){hm3Fail(e)}});hm3Init(HM3.cv)}
  if(HM3.cv.parentNode!==s)s.appendChild(HM3.cv);s.closest('.hmv').classList.add('g3');hm3Req();
  if(!HM3.chk)HM3.chk=setInterval(()=>{if(!HM3.cv||!HM3.cv.isConnected)hm3Free()},1500)}catch(e){hm3Fail(e)}}
function hm3Set(col,sel){const c=hm3Rgb();HM3.col={};MORD.forEach(k=>{HM3.col[k]=c(col(k))});HM3.sel=sel||null;if(HM3.st==0)hm3Load();Promise.resolve().then(hm3Mount)}
let HM3X=null;function hm3Rgb(){if(!HM3X)HM3X=document.createElement('canvas').getContext('2d');return s=>{HM3X.fillStyle='#000';HM3X.fillStyle=String(s||'#000');const v=HM3X.fillStyle;if(v[0]=='#')return[1,3,5].map(i=>parseInt(v.slice(i,i+2),16)/255);const m=v.match(/[\d.]+/g)||[0,0,0];return m.slice(0,3).map(x=>x/255)}}
function hm3Req(){if(!HM3.raf)HM3.raf=requestAnimationFrame(()=>{HM3.raf=0;hm3Draw()})}
function hm3View(){const cv=HM3.cv,g=HM3.g,a=HMV.a*Math.PI/180,w=cv.clientWidth||300,h=cv.clientHeight||400,F=1/Math.tan(9*Math.PI/180),D=g.ht*.5*F/.9+g.r;return{a,w,h,F,D,asp:w/h,s:1}}
function hm3Draw(){const gl=HM3.gl,g=HM3.g,cv=HM3.cv;if(!gl||!g||!cv||!cv.isConnected||gl.isContextLost())return;
 const w=cv.clientWidth,h=cv.clientHeight;if(!w||!h)return;const pr=Math.min(window.devicePixelRatio||1,2)*Math.min(HMV.z||1,2),W=Math.min(2048,Math.round(w*pr)),H=Math.min(2048,Math.round(h*pr));if(cv.width!=W||cv.height!=H){cv.width=W;cv.height=H}
 gl.viewport(0,0,W,H);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);const V=hm3View(),c=Math.cos(V.a),s=Math.sin(V.a),U=g.U;
 gl.uniformMatrix3fv(U.uR,false,[c,0,-s,0,1,0,s,0,c]);gl.uniform3f(U.uC,0,g.cy,0);gl.uniform1f(U.uS,1);gl.uniform1f(U.uD,V.D);gl.uniform1f(U.uAsp,V.asp);gl.uniform1f(U.uF,V.F);
 gl.activeTexture(gl.TEXTURE1);gl.bindTexture(gl.TEXTURE_2D,g.tt);hm3Tint();gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,g.tx);gl.drawElements(gl.TRIANGLES,HM3.d.h.ni,gl.UNSIGNED_SHORT,0)}
/* paints the mask with the current colours; runs only when a colour or the selection changed, not while rotating */
function hm3Tint(){const gl=HM3.gl,g=HM3.g,d=HM3.d,L=new Uint8Array(4*(MORD.length+1));MORD.forEach((k,i)=>{const v=HM3.col[k]||[.5,.5,.5],w=HM3.sel?(k==HM3.sel?.9:.22):.6;for(let c=0;c<3;c++)L[i*4+4+c]=Math.round(v[c]*w*255);L[i*4+7]=Math.round(w*255)});
 const key=L.join();if(g.tk==key)return;g.tk=key;const P=new Uint32Array(L.buffer),o=new Uint32Array(d.ids.length);for(let i=0;i<o.length;i++)o[i]=P[d.ids[i]];
 gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,d.ms,d.ms,0,gl.RGBA,gl.UNSIGNED_BYTE,new Uint8Array(o.buffer));gl.generateMipmap(gl.TEXTURE_2D);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR)}
/* tap: cast a ray through the model (CPU, same projection as the shader) and open the muscle under the finger */
function hm3Pick(cx,cy){const cv=HM3.cv,g=HM3.g,d=HM3.d;if(!cv||!g||!d)return 0;const r=cv.getBoundingClientRect();if(!r.width)return 0;
 const V=hm3View(),u=((cx-r.left)/r.width*2-1)*V.asp/V.F,v=(1-(cy-r.top)/r.height*2)/V.F,c=Math.cos(V.a),s=Math.sin(V.a);
 const rot=p=>[c*p[0]-s*p[2],p[1],s*p[0]+c*p[2]];/* inverse of uR (rotate by -a about y) */
 const o=rot([0,0,V.D]),dir=rot([u,v,-1]);o[1]+=g.cy;
 const P=d.fp,I=d.idx;let best=1e9,bi=-1,bu=0,bv=0;
 for(let t=0;t<I.length;t+=3){const a=I[t]*3,b=I[t+1]*3,e=I[t+2]*3;const e1x=P[b]-P[a],e1y=P[b+1]-P[a+1],e1z=P[b+2]-P[a+2],e2x=P[e]-P[a],e2y=P[e+1]-P[a+1],e2z=P[e+2]-P[a+2];
  const px=dir[1]*e2z-dir[2]*e2y,py=dir[2]*e2x-dir[0]*e2z,pz=dir[0]*e2y-dir[1]*e2x,det=e1x*px+e1y*py+e1z*pz;if(Math.abs(det)<1e-12)continue;const iv=1/det;
  const tx=o[0]-P[a],ty=o[1]-P[a+1],tz=o[2]-P[a+2],uu=(tx*px+ty*py+tz*pz)*iv;if(uu<0||uu>1)continue;const qx=ty*e1z-tz*e1y,qy=tz*e1x-tx*e1z,qz=tx*e1y-ty*e1x,vv=(dir[0]*qx+dir[1]*qy+dir[2]*qz)*iv;if(vv<0||uu+vv>1)continue;
  const tt=(e2x*qx+e2y*qy+e2z*qz)*iv;if(tt>0&&tt<best){best=tt;bi=t;bu=uu;bv=vv}}
 if(bi<0)return null;const T=d.uv,a=I[bi]*2,b=I[bi+1]*2,e=I[bi+2]*2,w=1-bu-bv,id=hm3Id(d,w*T[a]+bu*T[b]+bv*T[e],w*T[a+1]+bu*T[b+1]+bv*T[e+1]);return id?MORD[id-1]:0}
function hm3Click(e){const k=hm3Pick(e.clientX,e.clientY);if(k)hmTap(k)}
addEventListener('resize',()=>{if(HM3.gl)hm3Req()});
