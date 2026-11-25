/** Run TypeScript unit tests on Node versions that do not strip types by default. */
import {readFileSync} from 'node:fs';
import ts from 'typescript';

export function loadSource(relative) {
  const url=new URL(relative,import.meta.url);
  const code=readFileSync(url,'utf8');
  const output=ts.transpileModule(code,{
    fileName:url.pathname,
    compilerOptions:{target:ts.ScriptTarget.ES2022,module:ts.ModuleKind.ESNext},
  }).outputText;
  // data: modules do not resolve a package relative to the importer; this is
  // the only runtime import in the tested modules, use the project resolution.
  return import('data:text/javascript;base64,'+Buffer.from(output.replace(/(['"])three\1/g,
    () => JSON.stringify(import.meta.resolve('three')))).toString('base64'));
}
