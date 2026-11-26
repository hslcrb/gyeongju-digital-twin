import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';

const EXT='EXT_meshopt_compression',align4=n=>Math.ceil(n/4)*4;

/** Expand only local Meshopt buffer views; leave materials, nodes, instances and embedded image bytes unchanged. */
export async function decodeEditableGlb(glb){
  if(glb.length<28||glb.readUInt32LE(0)!==0x46546c67||glb.readUInt32LE(4)!==2||
     glb.readUInt32LE(8)!==glb.length||glb.readUInt32LE(16)!==0x4e4f534a)throw Error('Invalid GLB header');
  const jend=20+glb.readUInt32LE(12);
  if(jend+8>glb.length||glb.readUInt32LE(jend+4)!==0x004e4942||
     jend+8+glb.readUInt32LE(jend)!==glb.length)throw Error('Invalid GLB binary chunk');
  const g=JSON.parse(glb.toString('utf8',20,jend)),bin=glb.subarray(jend+8);
  if(!(g.bufferViews??[]).some(v=>v.extensions?.[EXT]))return glb;
  if(!g.buffers?.[0]||g.buffers.some(b=>b.uri!=null)||g.buffers[0].byteLength>bin.length)throw Error('Expected a single embedded GLB payload');
  const slice=(i,start=0,n)=>{
    if(i!==0||!Number.isSafeInteger(start)||!Number.isSafeInteger(n)||start<0||n<0||start+n>g.buffers[0].byteLength)
      throw Error('GLB view outside the embedded payload');
    return bin.subarray(start,start+n);
  };
  await MeshoptDecoder.ready;
  const chunks=[];
  let cursor=0;
  for(const v of g.bufferViews){
    const c=v.extensions?.[EXT];
    let bytes;
    if(c){
      if(!Number.isSafeInteger(c.count)||!Number.isSafeInteger(c.byteStride)||c.count<0||c.byteStride<1||
        c.count*c.byteStride!==v.byteLength)throw Error('GLB Meshopt view length mismatch');
      bytes=Buffer.alloc(v.byteLength);
      MeshoptDecoder.decodeGltfBuffer(bytes,c.count,c.byteStride,slice(c.buffer,c.byteOffset,c.byteLength),c.mode,c.filter??'NONE');
      delete v.extensions[EXT];
      if(!Object.keys(v.extensions).length)delete v.extensions;
    }else bytes=slice(v.buffer,v.byteOffset,v.byteLength);
    v.buffer=0;v.byteOffset=cursor;
    chunks.push(bytes);
    const pad=align4(bytes.length)-bytes.length;
    if(pad)chunks.push(Buffer.alloc(pad));
    cursor+=bytes.length+pad;
  }
  g.buffers=[{byteLength:cursor}];
  for(const name of ['extensionsUsed','extensionsRequired'])if(g[name]){
    g[name]=g[name].filter(v=>v!==EXT);
    if(!g[name].length)delete g[name];
  }
  const json=Buffer.from(JSON.stringify(g)),jlen=align4(json.length),header=Buffer.alloc(20);
  header.writeUInt32LE(0x46546c67);header.writeUInt32LE(2,4);header.writeUInt32LE(28+jlen+cursor,8);
  header.writeUInt32LE(jlen,12);header.writeUInt32LE(0x4e4f534a,16);
  const binHeader=Buffer.alloc(8);binHeader.writeUInt32LE(cursor);binHeader.writeUInt32LE(0x004e4942,4);
  return Buffer.concat([header,json,Buffer.alloc(jlen-json.length,0x20),binHeader,...chunks],28+jlen+cursor);
}
