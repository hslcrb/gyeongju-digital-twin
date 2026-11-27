const {createServer}:typeof import('node:http')=require('node:http');
const {readFile}=require('node:fs/promises');
const {resolve}=require('node:path');
const {chromium}:typeof import('playwright-core')=require(process.env.PLAYWRIGHT_REQUIRE||'playwright-core');
const root=resolve(__dirname,'..');
const names=['gyeongju.glb','road-network-southeast.glb','gyeongju-expressways.glb','dong-toll-approach.glb','gyeongju-dong-toll.glb'];
const server=createServer(async(req,res)=>{
 const path=new URL(req.url??'/','http://127.0.0.1').pathname;
 if(path==='/'){res.setHeader('Content-Type','text/html');return res.end('<script type="importmap">{"imports":{"three":"/three/build/three.module.js"}}</script>')}
 let file;
 if(path.startsWith('/three/')&&!path.includes('..'))file=resolve(root,'node_modules/three',path.slice('/three/'.length));
 if(names.includes(path.slice(1)))file=resolve(root,'assets',path.slice(1));
 if(!file){res.writeHead(404);return res.end()}
 try{const b=await readFile(file);res.setHeader('Content-Type',file.endsWith('.js')?'application/javascript':'application/octet-stream');res.end(b)}catch{res.writeHead(404);res.end()}
});
(async()=>{await new Promise<void>(r=>server.listen(0,'127.0.0.1',r));
const b=await chromium.launch({executablePath:process.env.CHROMIUM||'chromium',args:['--no-sandbox','--disable-dev-shm-usage']});
try{
 for(const workers of [0,2,2,0,0,2]){
    const p=await b.newPage();
    const address=server.address();
    if(!address||typeof address==='string')throw Error('Missing benchmark TCP port');
    await p.goto('http://127.0.0.1:'+address.port+'/');
    const r=await p.evaluate(async({workers,names})=>{
      const [meshopt,glTF,input]=await Promise.all([
        import(String('/three/examples/jsm/libs/meshopt_decoder.module.js')) as Promise<typeof import('three/addons/libs/meshopt_decoder.module.js')>,
        import(String('/three/examples/jsm/loaders/GLTFLoader.js')) as Promise<typeof import('three/addons/loaders/GLTFLoader.js')>,
        Promise.all(names.map((n: string)=>fetch('/'+n).then(r=>r.arrayBuffer()))),
      ]);
      const d=meshopt.MeshoptDecoder;
      await d.ready;
      const loader=new glTF.GLTFLoader().setMeshoptDecoder(d);
      const rounds=[];const counts=[];
      const begin=performance.now();
      if(workers)d.useWorkers(workers);
      for(let i=0;i<4;i++){
        const start=i?performance.now():begin;
        let k=0;for(const item of input){const {scene}=await loader.parseAsync(item,'/');scene.traverse(o=>{if('isMesh' in o&&o.isMesh===true)k++});}
        rounds.push(+((performance.now()-start).toFixed(2)));counts.push(k);
        await new Promise(r=>setTimeout(r,0));
      }
      return {workers,rounds,counts};
    },{workers,names});
    console.log(JSON.stringify(r));
    await p.close();
 }
}finally{await b.close();server.close()}})().catch(e=>{console.error(e);server.close();process.exitCode=1});
