/** Give the dynamically transpiled in-repo module its exact source type. */
import {readFileSync,existsSync} from 'node:fs';
import ts from 'typescript';

export async function loadSource<T extends object>(relative: string): Promise<T> {
  const url=new URL(relative,import.meta.url);
  const code=readFileSync(url,'utf8');
  const output=ts.transpileModule(code,{
    fileName:url.pathname,
    compilerOptions:{target:ts.ScriptTarget.ES2022,module:ts.ModuleKind.ESNext},
  }).outputText;
  const resolvable=output
    .replace(/(['"])three\1/g,()=>JSON.stringify(import.meta.resolve('three')))
    .replace(/from\s+(['"])(\.\.?\/[^'"\n]+)\1/g,(full:string,_q:string,local:string)=>{
      const path=new URL(local.endsWith('.ts')?local:local+'.ts',url);
      return existsSync(path)?'from '+JSON.stringify(path.href):full;
    })
    .replace(/from\s+(['"])(\.\.?\/[^'"\n]+\.json)\1/g,(_full:string,_q:string,relative:string)=>
      'from '+JSON.stringify(new URL(relative,url).href)+" with {type:'json'}");
  const compiled:unknown=await import('data:text/javascript;base64,'+Buffer.from(resolvable).toString('base64'));
  if(typeof compiled!=='object'||compiled===null)throw Error('Expected an ES module namespace for '+url.pathname);
  return compiled as T;
}
