// Decode the same quantized mesh and textures used by the WebGL heat map.
import fs from 'node:fs';
import vm from 'node:vm';
import path from 'node:path';
const [src,out]=process.argv.slice(2);
const D=vm.runInThisContext(fs.readFileSync(path.join(path.dirname(src),'meshopt_decoder.js'),'utf8')+';TLMeshopt.MeshoptDecoder');
await D.ready;
const ab=fs.readFileSync(src),len=ab.readUInt32LE(12),G=JSON.parse(ab.subarray(20,20+len)),bin=28+len;
const bytes=v=>ab.subarray(bin+(v.byteOffset||0),bin+(v.byteOffset||0)+v.byteLength);
const decode=i=>{const v=G.bufferViews[i].extensions.EXT_meshopt_compression,o=new Uint8Array(v.count*v.byteStride);D.decodeGltfBuffer(o,v.count,v.byteStride,bytes(v),v.mode);return o};
const p=G.meshes[0].primitives[0],mt=G.materials[0],node=G.nodes[0];
fs.writeFileSync(path.join(out,'v.bin'),decode(G.accessors[p.attributes.POSITION].bufferView));
fs.writeFileSync(path.join(out,'i.bin'),decode(G.accessors[p.indices].bufferView));
for(const [name,t] of [['grey',mt.pbrMetallicRoughness.baseColorTexture.index],['mask',mt.extras.muscleMask]]){
 const x=G.textures[t],m=G.images[x.extensions?.EXT_texture_webp?.source??x.source];
 fs.writeFileSync(path.join(out,name+'.img'),bytes(G.bufferViews[m.bufferView]));
}
fs.writeFileSync(path.join(out,'model.json'),JSON.stringify({scale:node.scale[0],translation:node.translation,step:mt.extras.maskStep,muscles:G.asset.extras.muscles}));
