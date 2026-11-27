/** Decode the vendored CC0 browser stock into ordinary PNG + glTF for Blender. */
import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';
import {deflateSync} from 'node:zlib';
import {fileURLToPath} from 'node:url';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
interface Ktx2File {
 isValid():boolean;
 startTranscoding():boolean;
 getWidth():number;
 getHeight():number;
 getImageTranscodedSizeInBytes(level:number,layer:number,face:number,format:number):number;
 transcodeImage(out:Uint8Array,level:number,layer:number,face:number,format:number,flags:number,channel0:number,channel1:number):boolean;
 close():void;
 delete():void;
}
interface BasisModule {initializeBasis():void;KTX2File:new(bytes:Uint8Array)=>Ktx2File}
type BasisFactory=(options:{wasmBinary:Buffer})=>Promise<BasisModule>;
interface Compression {count:number;byteStride:number;byteOffset?:number;byteLength:number;mode:string;filter?:string}
interface BufferView {
 buffer:number;byteOffset?:number;byteLength:number;
 extensions?:{EXT_meshopt_compression?:Compression};
}
interface GltfStock {
 bufferViews:BufferView[];
 images?:{bufferView?:number;mimeType?:string;uri?:string}[];
 textures?:{source?:number;extensions?:{KHR_texture_basisu?:{source:number};EXT_texture_webp?:{source:number}}}[];
 extensionsUsed?:string[];
 extensionsRequired?:string[];
 buffers:{uri:string;byteLength:number}[];
}
const base=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..','assets');
const out=process.argv[2];
if(!out)throw Error('usage: node scripts/prepare-forest-blender-stock.mts OUTPUT_DIR');
fs.mkdirSync(out,{recursive:true});
const moduleVM:{exports:unknown}={exports:{}};
const basisVM={module:moduleVM,exports:moduleVM.exports,require:undefined,console,TextDecoder,TextEncoder};
vm.runInNewContext(fs.readFileSync(path.join(base,'forest-basis/basis_transcoder.js'),'utf8'),basisVM);
if(typeof moduleVM.exports!=='function')throw Error('Basis VM did not export its decoder factory');
const basis=await (moduleVM.exports as BasisFactory)({wasmBinary:fs.readFileSync(path.join(base,'forest-basis/basis_transcoder.wasm'))});
basis.initializeBasis();
await MeshoptDecoder.ready;
function pngChunk(name:string,data:Buffer){
  const type=Buffer.from(name), buf=Buffer.concat([type,data]);let crc=0xffffffff;
  for(const byt of buf){crc^=byt;for(let i=0;i<8;i++)crc=(crc>>>1)^((-(crc&1))&0xedb88320);}
  const size=Buffer.alloc(4),sum=Buffer.alloc(4);size.writeUInt32BE(data.length);sum.writeUInt32BE((~crc)>>>0);
  return Buffer.concat([size,buf,sum]);
}
function rgbaPng(pixels:Uint8Array,w:number,h:number){
  const meta=Buffer.alloc(13),rows=Buffer.alloc(h*(w*4+1));meta.writeUInt32BE(w);meta.writeUInt32BE(h,4);meta[8]=8;meta[9]=6;
  for(let y=0;y<h;y++)rows.set(pixels.subarray(y*w*4,(y+1)*w*4),y*(w*4+1)+1);
  return Buffer.concat([Buffer.from([137,80,78,71,13,10,26,10]),pngChunk('IHDR',meta),pngChunk('IDAT',deflateSync(rows)),pngChunk('IEND',Buffer.alloc(0))]);
}
for(const k of ['pine','oak','cherry','ginkgo']){
  const blob=fs.readFileSync(path.join(base,`forest-${k}.glb`));
  const end=20+blob.readUInt32LE(12),g=JSON.parse(blob.subarray(20,end).toString()) as GltfStock;const bin=blob.subarray(end+8);
  let off=0;const views=g.bufferViews.map((v)=>{
    const c=v.extensions?.EXT_meshopt_compression;
    const bytes=c?Buffer.alloc(c.count*c.byteStride):bin.subarray(v.byteOffset??0,(v.byteOffset??0)+v.byteLength);
    if(c)MeshoptDecoder.decodeGltfBuffer(bytes,c.count,c.byteStride,bin.subarray(c.byteOffset??0,(c.byteOffset??0)+c.byteLength),c.mode,c.filter);
    v.buffer=0;v.byteOffset=off;v.byteLength=bytes.length;delete v.extensions;
    const pad=(4-bytes.length%4)%4;off+=bytes.length+pad;return Buffer.concat([bytes,Buffer.alloc(pad)]);
  });
  const decoded=Buffer.concat(views);
  for(const [i,im] of (g.images??[]).entries()){ if(im.mimeType!=='image/ktx2')continue;
    if(im.bufferView===undefined)throw Error(`${k}: KTX2 image lacks a buffer view`);
    const v=g.bufferViews[im.bufferView], start=v.byteOffset??0, src=decoded.subarray(start,start+v.byteLength);
    const tex=new basis.KTX2File(new Uint8Array(src));
    if(!tex.isValid()||!tex.startTranscoding())throw Error(`${k}: invalid KTX2 ${i}`);
    const w=tex.getWidth(),h=tex.getHeight(), rgba=new Uint8Array(tex.getImageTranscodedSizeInBytes(0,0,0,13));
    if(!tex.transcodeImage(rgba,0,0,0,13,0,-1,-1))throw Error(`${k}: KTX2 transcode failed ${i}`);
    tex.close();tex.delete();
    im.uri=`${k}-${i}.png`;delete im.bufferView;delete im.mimeType;
    fs.writeFileSync(path.join(out,im.uri),rgbaPng(rgba,w,h));
  }
  for(const tex of g.textures??[]) {
    if(tex.extensions?.KHR_texture_basisu)tex.source=tex.extensions.KHR_texture_basisu.source;
    if(tex.extensions?.EXT_texture_webp)tex.source=tex.extensions.EXT_texture_webp.source;
    delete tex.extensions;
  }
  const removed=['EXT_meshopt_compression','KHR_texture_basisu','EXT_texture_webp'];
  g.extensionsUsed=g.extensionsUsed?.filter(x=>!removed.includes(x));
  g.extensionsRequired=g.extensionsRequired?.filter(x=>!removed.includes(x));
  if(g.extensionsRequired?.length===0)delete g.extensionsRequired;
  g.buffers=[{uri:`${k}.bin`,byteLength:decoded.length}];
  fs.writeFileSync(path.join(out,`${k}.bin`),decoded);fs.writeFileSync(path.join(out,`${k}.gltf`),JSON.stringify(g));
}
