/* 1.2.9: real 3D character for the muscle heat map (owner's Trainer-Log-Running-Rig.glb, rest pose; tools/hm3d_build.mjs).
   Lazy: nothing loads until the map is shown. One WebGL canvas, drawn only when something changes; GPU memory freed when the map leaves the screen.
   Muscles are a per-vertex id (13 app muscle keys), coloured by the same col(k) as the 2D map. If WebGL or the files fail, the 2D map stays. */
const HM3={st:0,bin:'media/heatmap/body-v1.bin',dec:'media/heatmap/meshopt_decoder.js',d:null,cv:null,gl:null,g:null,col:{},sel:null,raf:0,chk:0,err:''};
function hm3Can(){if(HM3.st<0||window.HM3OFF||hmArt())return false;if(HM3.st==0&&HM3.ok===undefined){try{const c=document.createElement('canvas');const x=window.WebGLRenderingContext&&(c.getContext('webgl')||c.getContext('experimental-webgl'));HM3.ok=!!x;const l=x&&x.getExtension('WEBGL_lose_context');if(l)l.loseContext()}catch(e){HM3.ok=false}if(!HM3.ok)HM3.st=-1}return HM3.st>=0}
function hm3On(){return HM3.st==2&&!!HM3.gl&&hm3Can()}
function hm3Fail(e){console.warn('3D heat map unavailable, using the flat map',e);HM3.err=String(e&&e.message||e);HM3.st=-1;hm3Free();document.querySelectorAll('.hmv.g3').forEach(v=>v.classList.remove('g3'))}
function hm3Script(src){return new Promise((ok,no)=>{if(window.TLMeshopt)return ok();const s=document.createElement('script');s.src=src;s.async=true;s.onload=()=>window.TLMeshopt?ok():no(new Error('decoder missing'));s.onerror=()=>no(new Error('decoder load failed'));document.head.appendChild(s)})}
function hm3Load(){if(HM3.st!=0)return;HM3.st=1;const base=HM3.bin.slice(0,HM3.bin.lastIndexOf('/')+1);
 Promise.all([fetch(HM3.bin).then(r=>{if(!r.ok)throw new Error('model '+r.status);return r.arrayBuffer()}),hm3Script(HM3.dec)]).then(([ab])=>{const D=TLMeshopt.MeshoptDecoder;return D.ready.then(()=>{
  const u8=new Uint8Array(ab),dv=new DataView(ab);if(String.fromCharCode(...u8.subarray(0,4))!='TLB1')throw new Error('bad model');const hl=dv.getUint32(4,true),h=JSON.parse(new TextDecoder().decode(u8.subarray(8,8+hl)));
  const vb=new Uint8Array(h.nv*h.stride);D.decodeVertexBuffer(vb,h.nv,h.stride,u8.subarray(h.vb[0],h.vb[0]+h.vb[1]));
  const ib=new Uint8Array(h.ni*h.is);D.decodeIndexBuffer(ib,h.ni,h.is,u8.subarray(h.ib[0],h.ib[0]+h.ib[1]));
  const idx=h.is==2?new Uint16Array(ib.buffer):new Uint32Array(ib.buffer),q=new DataView(vb.buffer),fp=new Float32Array(h.nv*3),mid=new Uint8Array(h.nv);
  for(let i=0;i<h.nv;i++){for(let k=0;k<3;k++)fp[i*3+k]=h.min[k]+q.getUint16(i*16+k*2,true)/65535*(h.max[k]-h.min[k]);mid[i]=vb[i*16+6]}
  return new Promise((ok,no)=>{const im=new Image();im.decoding='async';im.onload=()=>ok({h,vb,idx,fp,mid,im});im.onerror=()=>no(new Error('texture load failed'));im.src=base+h.tex})})})
 .then(d=>{HM3.d=d;HM3.st=2;hm3Mount()}).catch(hm3Fail)}
const HM3VS=`attribute vec3 aP;attribute vec3 aN;attribute vec2 aT;attribute float aM;uniform vec3 uMin,uExt,uC;uniform mat3 uR;uniform float uS,uD,uAsp,uF;uniform vec3 uK[14];uniform float uW[14];varying vec2 vT;varying vec3 vN;varying vec4 vK;
void main(){vec3 p=uR*(uMin+aP*uExt-uC);vN=uR*aN;vT=aT;int m=int(aM+.5);vec3 k=vec3(0.);float w=0.;for(int i=0;i<14;i++){if(i==m){k=uK[i];w=uW[i];}}vK=vec4(k,w);
 float z=uD-p.z*uS;gl_Position=vec4(p.x*uS*uF/uAsp,p.y*uS*uF,(z-uD)*.1,z);}`;
const HM3FS=`precision mediump float;uniform sampler2D uTex;varying vec2 vT;varying vec3 vN;varying vec4 vK;
void main(){vec3 b=texture2D(uTex,vT).rgb;vec3 n=normalize(vN);if(!gl_FrontFacing)n=-n;float l=dot(b,vec3(.299,.587,.114));vec3 t=vK.rgb*(.32+1.15*l);vec3 c=mix(b,t,vK.a);
 float d=.5+.48*max(dot(n,normalize(vec3(.35,.55,.75))),0.)+.22*max(dot(n,normalize(vec3(-.6,.2,.4))),0.)+.18*pow(1.-max(n.z,0.),2.);gl_FragColor=vec4(min(c*d,1.),1.);}`;
function hm3Init(cv){const gl=cv.getContext('webgl',{alpha:true,antialias:true,premultipliedAlpha:true,preserveDrawingBuffer:false,powerPreference:'low-power'})||cv.getContext('experimental-webgl');if(!gl)throw new Error('no WebGL');
 const sh=(t,s)=>{const o=gl.createShader(t);gl.shaderSource(o,s);gl.compileShader(o);if(!gl.getShaderParameter(o,gl.COMPILE_STATUS))throw new Error(gl.getShaderInfoLog(o));return o};
 const pr=gl.createProgram();gl.attachShader(pr,sh(gl.VERTEX_SHADER,HM3VS));gl.attachShader(pr,sh(gl.FRAGMENT_SHADER,HM3FS));gl.linkProgram(pr);if(!gl.getProgramParameter(pr,gl.LINK_STATUS))throw new Error(gl.getProgramInfoLog(pr));
 const d=HM3.d,vb=gl.createBuffer(),ib=gl.createBuffer(),tx=gl.createTexture();gl.bindBuffer(gl.ARRAY_BUFFER,vb);gl.bufferData(gl.ARRAY_BUFFER,d.vb,gl.STATIC_DRAW);gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,ib);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,d.idx,gl.STATIC_DRAW);
 if(d.h.is==4&&!gl.getExtension('OES_element_index_uint'))throw new Error('32-bit indices unsupported');
 gl.bindTexture(gl.TEXTURE_2D,tx);gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,false);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,d.im);gl.generateMipmap(gl.TEXTURE_2D);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);
 const A=n=>gl.getAttribLocation(pr,n),U={};['uMin','uExt','uC','uR','uS','uD','uAsp','uF','uK','uW','uTex'].forEach(n=>U[n]=gl.getUniformLocation(pr,n));gl.useProgram(pr);
 [[A('aP'),3,gl.UNSIGNED_SHORT,true,0],[A('aM'),1,gl.UNSIGNED_BYTE,false,6],[A('aN'),3,gl.BYTE,true,8],[A('aT'),2,gl.UNSIGNED_SHORT,true,12]].forEach(([l,n,t,nm,o])=>{if(l<0)return;gl.enableVertexAttribArray(l);gl.vertexAttribPointer(l,n,t,nm,16,o)});
 const mn=d.h.min,mx=d.h.max;gl.uniform3f(U.uMin,mn[0],mn[1],mn[2]);gl.uniform3f(U.uExt,mx[0]-mn[0],mx[1]-mn[1],mx[2]-mn[2]);gl.uniform1i(U.uTex,0);
 let r=0;for(let i=0;i<d.h.nv;i++){const x=d.fp[i*3],z=d.fp[i*3+2];r=Math.max(r,Math.hypot(x,z))}
 HM3.g={pr,vb,ib,tx,U,ht:mx[1]-mn[1],cy:(mx[1]+mn[1])/2,r};gl.enable(gl.DEPTH_TEST);gl.disable(gl.CULL_FACE);gl.clearColor(0,0,0,0);HM3.gl=gl}
function hm3Free(){clearInterval(HM3.chk);HM3.chk=0;cancelAnimationFrame(HM3.raf);HM3.raf=0;const gl=HM3.gl,g=HM3.g;if(gl&&g&&!gl.isContextLost()){gl.deleteBuffer(g.vb);gl.deleteBuffer(g.ib);gl.deleteTexture(g.tx);gl.deleteProgram(g.pr);const x=gl.getExtension('WEBGL_lose_context');if(x)x.loseContext()}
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
 const K=[0,0,0],Wt=[0];MORD.forEach(k=>{const v=HM3.col[k]||[.5,.5,.5];K.push(...v);Wt.push(HM3.sel?(k==HM3.sel?.9:.22):.6)});gl.uniform3fv(U.uK,K);gl.uniform1fv(U.uW,Wt);
 gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,g.tx);gl.drawElements(gl.TRIANGLES,HM3.d.h.ni,HM3.d.h.is==2?gl.UNSIGNED_SHORT:gl.UNSIGNED_INT,0)}
/* tap: cast a ray through the model (CPU, same projection as the shader) and open the muscle under the finger */
function hm3Pick(cx,cy){const cv=HM3.cv,g=HM3.g,d=HM3.d;if(!cv||!g||!d)return 0;const r=cv.getBoundingClientRect();if(!r.width)return 0;
 const V=hm3View(),u=((cx-r.left)/r.width*2-1)*V.asp/V.F,v=(1-(cy-r.top)/r.height*2)/V.F,c=Math.cos(V.a),s=Math.sin(V.a);
 const rot=p=>[c*p[0]-s*p[2],p[1],s*p[0]+c*p[2]];/* inverse of uR (rotate by -a about y) */
 const o=rot([0,0,V.D]),dir=rot([u,v,-1]);o[1]+=g.cy;
 const P=d.fp,I=d.idx;let best=1e9,bi=-1;
 for(let t=0;t<I.length;t+=3){const a=I[t]*3,b=I[t+1]*3,e=I[t+2]*3;const e1x=P[b]-P[a],e1y=P[b+1]-P[a+1],e1z=P[b+2]-P[a+2],e2x=P[e]-P[a],e2y=P[e+1]-P[a+1],e2z=P[e+2]-P[a+2];
  const px=dir[1]*e2z-dir[2]*e2y,py=dir[2]*e2x-dir[0]*e2z,pz=dir[0]*e2y-dir[1]*e2x,det=e1x*px+e1y*py+e1z*pz;if(Math.abs(det)<1e-12)continue;const iv=1/det;
  const tx=o[0]-P[a],ty=o[1]-P[a+1],tz=o[2]-P[a+2],uu=(tx*px+ty*py+tz*pz)*iv;if(uu<0||uu>1)continue;const qx=ty*e1z-tz*e1y,qy=tz*e1x-tx*e1z,qz=tx*e1y-ty*e1x,vv=(dir[0]*qx+dir[1]*qy+dir[2]*qz)*iv;if(vv<0||uu+vv>1)continue;
  const tt=(e2x*qx+e2y*qy+e2z*qz)*iv;if(tt>0&&tt<best){best=tt;bi=t}}
 if(bi<0)return null;const m=[d.mid[I[bi]],d.mid[I[bi+1]],d.mid[I[bi+2]]].filter(x=>x);if(!m.length)return 0;m.sort((x,y)=>m.filter(z=>z==y).length-m.filter(z=>z==x).length);return MORD[m[0]-1]}
function hm3Click(e){const k=hm3Pick(e.clientX,e.clientY);if(k)hmTap(k)}
addEventListener('resize',()=>{if(HM3.gl)hm3Req()});
