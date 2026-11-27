import{readFile,writeFile}from'node:fs/promises';
import{createHash}from'node:crypto';
const [input,glb,out]=process.argv.slice(2);
if(!out)throw Error('Usage: source metrics.json packed overlay.glb output.json');
const m=JSON.parse(await readFile(input,'utf8')) as Record<string,unknown>;const data=await readFile(glb);
m.overlayBytes=data.length;m.overlaySHA256=createHash('sha256').update(data).digest('hex');
await writeFile(out,JSON.stringify(m,null,2)+'\n');
