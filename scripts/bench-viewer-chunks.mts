import type {Manifest} from 'vite';
import type {OutputOptions} from 'rollup';
/** Compare the cold entry bytes and the bytes that change for one metadata-only release. */
import {mkdir,mkdtemp,readFile} from 'node:fs/promises';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
import {createHash} from 'node:crypto';
import {gzipSync} from 'node:zlib';
const root=process.cwd(), target=resolve(process.argv[2]??'out/bundle-comparison');
await mkdir(target,{recursive:true});
const dest=await mkdtemp(resolve(target,'viewer-'));
const {build,loadConfigFromFile}=await import(pathToFileURL(resolve(root,'node_modules/vite/dist/node/index.js')).href) as typeof import('vite');
const loaded=await loadConfigFromFile({command:'build',mode:'production'},resolve(root,'vite.config.ts'));
if(!loaded)throw Error('Vite project config missing');
const cfg=loaded.config;
const rawPlaces:unknown=cfg.define?.__EXTRA_PLACES__;
if(typeof rawPlaces!=='string')throw Error('Expected a serialized place index');
const places=JSON.parse(rawPlaces) as {detail:string}[];
if(!places.length)throw Error('Expected built place index');
const names=[];
const opts=cfg.build??{};
const withoutChunks=(out:OutputOptions={})=>({...out,manualChunks:undefined});
const initialOutput=opts.rollupOptions?.output;
const configBuild=process.argv.includes('--unsplit')
 ? {...opts,rollupOptions:{...opts.rollupOptions,output:Array.isArray(initialOutput)?initialOutput.map(withoutChunks):withoutChunks(initialOutput)}}:opts;

for(const [id,modified] of [['baseline',false],['copy-only',true]] as const){
 const outDir=resolve(dest,id);
 const countAt=0;
 const staged=places.map((place,i)=>i===countAt&&modified?{...place,detail:place.detail+' · 빌드 비교 문구'}:place);
 await build({...cfg,root,configFile:false,publicDir:false,logLevel:'silent',
  define:{...cfg.define,__EXTRA_PLACES__:JSON.stringify(staged)},build:{...configBuild,outDir,emptyOutDir:true,manifest:true}});
 const manifest=JSON.parse(await readFile(resolve(outDir,'.vite/manifest.json'),'utf8')) as Manifest;
 const entries=Object.keys(manifest).filter(k=>manifest[k].isEntry&&manifest[k].file.endsWith('.js'));
 if(entries.length!==1)throw Error('Expected one HTML entry module');
 const initial=new Set<string>();
 function visit(key:string){if(initial.has(key))return;initial.add(key);for(const next of manifest[key].imports??[])visit(next);}
 visit(entries[0]);
 const files=await Promise.all([...initial].map(async k=>{
  const file=manifest[k].file,src=await readFile(resolve(outDir,file));
  return {file,bytes:src.length,gzip:gzipSync(src).length,sha:createHash('sha256').update(src).digest('hex')};
 }));
 names.push({id,files,coldGzip:files.reduce((n,f)=>n+f.gzip,0)});
}
const [a,b]=names;
const warm=b.files.filter(f=>!a.files.some(old=>old.file===f.file&&old.sha===f.sha));
const largeUnchanged=b.files.filter(f=>a.files.some(old=>old.file===f.file&&old.sha===f.sha));
console.log(JSON.stringify({runs:names,unchanged:largeUnchanged.map(f=>f.file),changedGzip:warm.reduce((n,f)=>n+f.gzip,0)},null,2));
