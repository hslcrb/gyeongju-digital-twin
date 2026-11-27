/** Run TypeScript unit tests on Node versions that do not strip types by default. */
import {readFileSync,existsSync} from 'node:fs';
import ts from 'typescript';

export function loadSource(relative) {
  const url=new URL(relative,import.meta.url);
  const code=readFileSync(url,'utf8');
  const output=ts.transpileModule(code,{
    fileName:url.pathname,
    compilerOptions:{target:ts.ScriptTarget.ES2022,module:ts.ModuleKind.ESNext},
  }).outputText;
  // data: modules have no base URL; retain the true package and JSON paths.
  const resolvable=output
    .replace(/(['"])three\1/g,()=>JSON.stringify(import.meta.resolve('three')))
    .replace(/from\s+(['"])(\.\.?\/[^'"\n]+)\1/g,(full,q,local)=>{
      const path=new URL(local.endsWith('.ts')?local:local+'.ts',url);
      return existsSync(path)?'from '+JSON.stringify(path.href):full;
    })
    .replace(/from\s+(['"])(\.\.?\/[^'"\n]+\.json)\1/g,(_,q,relative)=>
      'from '+JSON.stringify(new URL(relative,url).href)+" with {type:'json'}");
  return import('data:text/javascript;base64,'+Buffer.from(resolvable).toString('base64'));
}
