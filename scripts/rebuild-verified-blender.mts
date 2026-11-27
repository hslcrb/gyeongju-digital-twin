/** Reassemble the verified city and all on-repo geographic authoring packs into one file. */
import {spawn} from 'node:child_process';
import {constants} from 'node:fs';
import {access,copyFile,link,mkdir,mkdtemp,readFile,rm} from 'node:fs/promises';
import {dirname,join,resolve} from 'node:path';
import {fileURLToPath} from 'node:url';

const repo=fileURLToPath(new URL('../',import.meta.url));
const output=resolve(process.argv[2]??'out/gyeongju-everything.blend');
if(process.argv.length>3||!output.toLowerCase().endsWith('.blend'))throw Error('Provide one new output .blend path');
const exists=(path:string)=>access(path).then(()=>true,(e:unknown)=>{if(e instanceof Error&&'code' in e&&e.code==='ENOENT')return false;throw e;});
if(await exists(output))throw Error('Output already exists; choose another .blend file');
const line=(await readFile(new URL('../data/night-verified-city-layers.txt',import.meta.url),'utf8')).trim().split(/\r?\n/);
if(line.length!==new Set(line).size||!line.every(s=>/^[a-z0-9-]+$/.test(s)))throw Error('Invalid or duplicate verified city layer');
const files=line.map(s=>s+'.glb');
const roads=['central','northwest','northeast','southwest','southeast'].map(x=>'road-network-'+x+'.glb').concat('road-detail.glb');
if((await Promise.all(roads.map(n=>exists(join(repo,'assets',n))))).every(Boolean))
  files.push(...roads.filter(n=>!files.includes(n)));
if(roads.every(n=>files.includes(n))&&!files.includes('gampo-corridor.glb')&&await exists(join(repo,'assets','gampo-corridor.glb')))
  files.push('gampo-corridor.glb');
const blend=process.env.BLENDER??'blender';
const cache=dirname(output);
await mkdir(cache,{recursive:true});
const scratch=await mkdtemp(join(cache,'.gyeongju-blender-'));
const cmd=(file:string,args:string[])=>new Promise<void>((yes,no)=>{
  const p=spawn(file,args,{cwd:repo,stdio:'inherit',windowsHide:true});
  p.once('error',no);p.once('exit',(code,signal)=>{
    if(code===0)yes();else no(Error(file+' exited with '+(signal??code)));
  });
});
const blender=(args:string[])=>cmd(blend,['-b','--python-exit-code','1',...args]);
const unpacked=join(scratch,'world-layers'), city=join(scratch,'city.blend'), master=join(scratch,'world.blend');
try {
  console.log('Rebuilding '+files.length+' city layers and all geographic authoring packs.');
  await cmd(process.execPath,['scripts/unpack-world-glbs.mts',unpacked,...files]);
  await blender(['-P','scripts/assemble-world.blender.py','--',unpacked,city]);
  await blender(['-P','scripts/assemble-night-packages.blender.py','--',master,'--world',city]);
  await blender([master,'-P','scripts/verify-field-world.blender.py','-P','scripts/verify-new-city-layers.blender.py','--','--allow-withheld-paint']);
  try{await link(master,output);}catch(e){
    if(!(e instanceof Error)||!('code' in e)||typeof e.code!=='string'||!['EPERM','ENOSYS','ENOTSUP','EXDEV'].includes(e.code))throw e;
    await copyFile(master,output,constants.COPYFILE_EXCL);
  }
  console.log('Reopened and published: '+output);
} finally {
  await rm(scratch,{recursive:true,force:true});
}
