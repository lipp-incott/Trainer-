// Library 1.2.9: builds the 3D heat-map body from the owner's Trainer-Log-Running-Rig.glb.
// Rest/bind pose only (the running animation and skin are dropped), decimated for phones,
// one muscle id per vertex (the app's 13 muscle keys), meshopt-compressed geometry + one WebP texture.
// Usage (needs node with @gltf-transform/core, meshoptimizer, sharp):
//   node tools/hm3d_build.mjs <rig.glb> <outdir> [targetTriangles] [textureSize]
import {NodeIO} from '@gltf-transform/core';
import {MeshoptSimplifier as S, MeshoptEncoder as E} from 'meshoptimizer';
import sharp from 'sharp';
import fs from 'node:fs';
const [,, SRC, OUT, TT='60000', TS='2048'] = process.argv;
const MORD=['chest','delts','tri','bi','fore','lats','traps','lback','abs','quads','hams','glutes','calves'];
const ID=Object.fromEntries(MORD.map((k,i)=>[k,i+1]));
const doc=await new NodeIO().read(SRC);const root=doc.getRoot();
const prim=root.listMeshes()[0].listPrimitives()[0];
const P=prim.getAttribute('POSITION').getArray(),N=prim.getAttribute('NORMAL').getArray(),UV=prim.getAttribute('TEXCOORD_0').getArray();
const J=prim.getAttribute('JOINTS_0').getArray(),W=prim.getAttribute('WEIGHTS_0').getArray();
const IDX=Uint32Array.from(prim.getIndices().getArray());
const nv=P.length/3;
// joint positions (bind pose) from inverse bind matrices
const skin=root.listSkins()[0],ibm=skin.getInverseBindMatrices(),JN=skin.listJoints().map(j=>j.getName());
function inv4(m){const a=m,o=new Float64Array(16);const [a00,a01,a02,a03,a10,a11,a12,a13,a20,a21,a22,a23,a30,a31,a32,a33]=a;
 const b00=a00*a11-a01*a10,b01=a00*a12-a02*a10,b02=a00*a13-a03*a10,b03=a01*a12-a02*a11,b04=a01*a13-a03*a11,b05=a02*a13-a03*a12,b06=a20*a31-a21*a30,b07=a20*a32-a22*a30,b08=a20*a33-a23*a30,b09=a21*a32-a22*a31,b10=a21*a33-a23*a31,b11=a22*a33-a23*a32;
 const d=1/(b00*b11-b01*b10+b02*b09+b03*b08-b04*b07+b05*b06);
 o[12]=(-a10*b09+a11*b07-a12*b06)*d;o[13]=(a00*b09-a01*b07+a02*b06)*d;o[14]=(-a30*b03+a31*b01-a32*b00)*d;return o}
const JP={};JN.forEach((n,i)=>{const o=inv4(ibm.getElement(i,[]));JP[n]=[o[12],o[13],o[14]]});
// segment of each joint
const seg=n=>/^(head)$/.test(n)?'head':n=='neck'?'neck':/^(chest|spine)$/.test(n)?'torso':/^(pelvis|root)$/.test(n)?'pelvis':/^clavicle/.test(n)?'clav':/^upper_arm/.test(n)?'uarm':/^forearm/.test(n)?'farm':/^(hand|thumb|index|middle|ring|pinky)/.test(n)?'hand':/^thigh/.test(n)?'thigh':/^shin/.test(n)?'shin':'foot';
const SEG=JN.map(seg);
function domSeg(v){const acc={};for(let k=0;k<4;k++){const w=W[v*4+k];if(w>0){const s=SEG[J[v*4+k]];acc[s]=(acc[s]||0)+w}}let b=null,bw=-1;for(const s in acc)if(acc[s]>bw){bw=acc[s];b=s}return b}
const L=(a,b,t)=>a+(b-a)*t;
// closest point parameter on segment a-b
function onSeg(p,a,b){const ab=[b[0]-a[0],b[1]-a[1],b[2]-a[2]],l2=ab[0]**2+ab[1]**2+ab[2]**2;let t=((p[0]-a[0])*ab[0]+(p[1]-a[1])*ab[1]+(p[2]-a[2])*ab[2])/l2;const tc=Math.max(0,Math.min(1,t));const c=[a[0]+ab[0]*tc,a[1]+ab[1]*tc,a[2]+ab[2]*tc];return{t,c,d:[p[0]-c[0],p[1]-c[1],p[2]-c[2]],len:Math.sqrt(l2)}}
const R=JSON.parse(fs.readFileSync(new URL('./hm3d_rules.json',import.meta.url)));
function classify(v){
 const x=P[v*3],y=P[v*3+1],z=P[v*3+2],nx=N[v*3],ny=N[v*3+1],nz=N[v*3+2];const s=x>=0?'L':'R',ax=Math.abs(x),p=[x,y,z],sd=domSeg(v);
 const J_=n=>JP[n+'.'+s];
 if(sd=='hand'||sd=='foot'||sd=='head')return 0;
 if(sd=='uarm'||sd=='farm'||sd=='clav'&&ax>R.delt.ax){
  const sh=J_('upper_arm'),el=J_('forearm'),wr=J_('hand');
  if(sd=='farm'){const q=onSeg(p,el,wr);return q.t>R.fore.tmax?0:ID.fore}
  const q=onSeg(p,sh,el);const dist=Math.hypot(p[0]-sh[0],p[1]-sh[1],p[2]-sh[2]);
  if(q.t<R.delt.t||dist<R.delt.r||y>sh[1]-R.delt.dy)return ID.delts;
  if(q.t>R.arm.elbow)return q.d[2]<0&&q.t<R.arm.elbowMax?ID.tri:ID.fore;
  return q.d[2]/(Math.hypot(...q.d)||1)>R.arm.bz?ID.bi:ID.tri}
 if(sd=='thigh'||sd=='shin'){
  const hp=J_('thigh'),kn=J_('shin'),an=J_('foot');
  if(sd=='shin'){const q=onSeg(p,kn,an);if(q.t>R.calf.tmax)return 0;const r=Math.hypot(q.d[0],q.d[2])||1;return q.d[2]/r<R.calf.front?ID.calves:0}
  const q=onSeg(p,hp,kn),r=Math.hypot(q.d[0],q.d[2])||1,fz=q.d[2]/r;
  if(fz<R.glute.fz&&y>R.glute.y)return ID.glutes;
  if(q.t>R.knee.t&&fz>R.knee.fz)return 0;
  return fz<R.ham.fz?ID.hams:ID.quads}
 // torso, pelvis, clavicle, neck
 const front=nz>R.t.front,back=nz<R.t.back;
 if(sd=='neck'||y>R.t.neckY){if(y<R.traps.neckTop&&nz<R.traps.neckNz&&(ax>R.traps.neckAx||nz<0))return ID.traps;return 0}
 const sh=J_('upper_arm');if(Math.hypot(x-sh[0],y-sh[1],z-sh[2])<R.delt.torsoR&&ax>R.delt.torsoAx)return ID.delts;
 if(y<R.glute.y)return (z<R.glute.z)?ID.glutes:0;
 if(front){
  if(y>R.chest.y0&&y<R.chest.y1&&ax<R.chest.ax)return ID.chest;
  if(y<=R.chest.y0&&y>R.abs.y0)return ID.abs;
  if(y>=R.chest.y1)return ax>R.traps.frontAx?ID.traps:0;
  if(y<=R.abs.y0)return 0;
  return 0}
 if(back){
  if(y>R.traps.top||y>R.traps.y0&&ax<R.traps.ax+(y-R.traps.y0)*R.traps.slope)return ID.traps;
  if(y<R.back_glute_y)return ID.glutes;
  if(y<R.lback.y1&&ax<R.lback.ax)return ID.lback;
  if(y<R.lback.y1)return ID.glutes*(y<R.lback.gy)||ID.lats;
  return ID.lats}
 // side-facing
 if(y>R.chest.y1)return ID.delts;
 if(y>R.side.latY0&&z<R.side.z)return ID.lats;
 if(y>R.abs.y0)return ID.abs;
 return z<0?ID.glutes:0}
// shorts: dark base colour. Torso muscles never sit on the shorts (the waistband is not level), the back of the shorts is glutes.
const BT=await sharp(Buffer.from(root.listMaterials()[0].getBaseColorTexture().getImage())).resize(1024,1024).removeAlpha().raw().toBuffer();
const lum=v=>{const u=Math.min(1023,Math.max(0,Math.floor(UV[v*2]*1024))),w=Math.min(1023,Math.max(0,Math.floor(UV[v*2+1]*1024))),o=(w*1024+u)*3;return(.299*BT[o]+.587*BT[o+1]+.114*BT[o+2])/255};
const mus=new Uint8Array(nv);for(let v=0;v<nv;v++){let m=classify(v);const y=P[v*3+1];if(y<R.shorts.top&&y>R.shorts.bottom&&lum(v)<R.shorts.lum&&[ID.abs,ID.lats,ID.lback].includes(m))m=N[v*3+2]<0?ID.glutes:0;mus[v]=m}
// simplify (positions only; meshopt keeps attribute seams)
await S.ready;await E.ready;
const P32=Float32Array.from(P);
const [si,err]=S.simplify(IDX,P32,3,Math.min(IDX.length,(+TT)*3),0.01,['LockBorder']);
let [remap,un]=S.compactMesh(si);
// compactMesh rewrites indices in place, remap: old->new (or 0xffffffff)
const nn=un;const pos=new Float32Array(nn*3),nor=new Float32Array(nn*3),uv=new Float32Array(nn*2),mid=new Uint8Array(nn);
for(let o=0;o<nv;o++){const n=remap[o];if(n===0xffffffff||n>=nn)continue;pos.set(P.subarray(o*3,o*3+3),n*3);nor.set(N.subarray(o*3,o*3+3),n*3);uv.set(UV.subarray(o*2,o*2+2),n*2);mid[n]=mus[o]}
const ind=si;
// quantize: positions uint16 over bbox, muscle u8, normal int8x3, uv uint16x2  -> stride 16
const mn=[1e9,1e9,1e9],mx=[-1e9,-1e9,-1e9];for(let i=0;i<nn;i++)for(let k=0;k<3;k++){mn[k]=Math.min(mn[k],pos[i*3+k]);mx[k]=Math.max(mx[k],pos[i*3+k])}
const vb=new ArrayBuffer(nn*16),dv=new DataView(vb);
for(let i=0;i<nn;i++){const b=i*16;for(let k=0;k<3;k++)dv.setUint16(b+k*2,Math.round((pos[i*3+k]-mn[k])/(mx[k]-mn[k])*65535),true);dv.setUint8(b+6,mid[i]);dv.setUint8(b+7,0);
 const l=Math.hypot(nor[i*3],nor[i*3+1],nor[i*3+2])||1;for(let k=0;k<3;k++)dv.setInt8(b+8+k,Math.round(nor[i*3+k]/l*127));dv.setInt8(b+11,0);
 for(let k=0;k<2;k++)dv.setUint16(b+12+k*2,Math.round(Math.max(0,Math.min(1,uv[i*2+k]))*65535),true)}
const idx=nn<65536?Uint16Array.from(ind):ind;
const ev=E.encodeVertexBuffer(new Uint8Array(vb),nn,16),ei=E.encodeIndexBuffer(new Uint8Array(idx.buffer,idx.byteOffset,idx.byteLength),idx.length,idx.BYTES_PER_ELEMENT);
const counts={};for(let i=0;i<nn;i++)counts[mid[i]?MORD[mid[i]-1]:'none']=(counts[mid[i]?MORD[mid[i]-1]:'none']||0)+1;
const name='body-v1';
const hdr={v:1,nv:nn,ni:idx.length,is:idx.BYTES_PER_ELEMENT,stride:16,min:mn,max:mx,muscles:MORD,tex:name+'.webp',src:'Trainer-Log-Running-Rig.glb rest pose',tri:idx.length/3};
let hj=Buffer.from(JSON.stringify(hdr));const pad=(4-(hj.length+8)%4)%4;hj=Buffer.concat([hj,Buffer.alloc(pad,32)]);
const off0=8+hj.length;hdr.vb=[off0,ev.length];hdr.ib=[off0+ev.length+((4-ev.length%4)%4),ei.length];
hj=Buffer.from(JSON.stringify(hdr));const pad2=(4-(hj.length+8)%4)%4;hj=Buffer.concat([hj,Buffer.alloc(pad2,32)]);
// recompute offsets with final header length
const o0=8+hj.length;hdr.vb=[o0,ev.length];hdr.ib=[o0+ev.length+((4-ev.length%4)%4),ei.length];
hj=Buffer.from(JSON.stringify(hdr));hj=Buffer.concat([hj,Buffer.alloc((4-(hj.length+8)%4)%4,32)]);
if(8+hj.length!==hdr.vb[0])throw new Error('header length moved; rerun');
const head=Buffer.alloc(8);head.write('TLB1',0);head.writeUInt32LE(hj.length,4);
const gap=Buffer.alloc((4-ev.length%4)%4);
fs.mkdirSync(OUT,{recursive:true});
fs.writeFileSync(OUT+'/'+name+'.bin',Buffer.concat([head,hj,Buffer.from(ev),gap,Buffer.from(ei)]));
// texture: base colour only (normal map is near-flat, ORM occlusion ~1, metallic 0), downscaled
const base=root.listMaterials()[0].getBaseColorTexture().getImage();
await sharp(Buffer.from(base)).resize(+TS,+TS,{kernel:'lanczos3'}).webp({quality:82}).toFile(OUT+'/'+name+'.webp');
console.log(JSON.stringify({tris:idx.length/3,verts:nn,err,bin:fs.statSync(OUT+'/'+name+'.bin').size,webp:fs.statSync(OUT+'/'+name+'.webp').size,counts}));
