import {readFileSync, writeFileSync, mkdirSync, mkdtempSync, rmSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join, resolve} from 'node:path';
import {fileURLToPath} from 'node:url';
import {execFileSync} from 'node:child_process';
import {createRequire} from 'node:module';
import {createHash} from 'node:crypto';
const languages=['ko','en','ja'];
const names={ko:'한국어',en:'English',ja:'日本語'};
const titles={ko:'경주 디지털 트윈 · 통합 개발기',en:'Gyeongju Digital Twin · Integrated history',ja:'慶州デジタルツイン · 統合開発記'};
const files={ko:'index.html',en:'en.html',ja:'ja.html'};
const evidence={ko:'근거',en:'Evidence',ja:'根拠'};
const safeLink=/^https:\/\/github\.com\/hslcrb\/gyeongju-digital-twin\/(?:blob\/[a-f0-9]{40}\/[A-Za-z0-9._/-]+|commit\/[a-f0-9]{40}|pull\/[1-9][0-9]*)$/;
const digits=s=>(s.match(/\d+(?:[.,]\d+)*/g)||[]).join('|');
export function parse(md){
  const lines=md.replace(/\r\n/g,'\n').split('\n').filter(x=>x.trim());
  let i=0; const sections=[], ids=new Set();
  const take=()=>lines[i++]??'';
  const prose=line=>{if(!line.trim()||/^[#-]|[<>]|\p{Cc}/u.test(line))throw Error('Invalid plain Markdown text: '+line.slice(0,60));return line;};
  if(take()!=='# Gyeongju Digital Twin · integrated history')throw Error('Unexpected source heading');
  while(i<lines.length){
    const id=take().match(/^## (E\d{2})$/)?.[1];
    if(!id||ids.has(id))throw Error('Missing or duplicate evidence ID');ids.add(id);
    const links=[];while(lines[i]?.startsWith('- ')){const url=take().slice(2);if(!safeLink.test(url)||url.split('/').includes('..'))throw Error('Unsafe evidence URL');links.push(url);}
    if(!links.length)throw Error('Missing evidence URL');
    const translations={};
    for(const lang of languages){if(take()!=='### '+lang)throw Error('Missing or out-of-order locale '+lang);const heading=take();if(!heading.startsWith('#### '))throw Error('Missing translation heading');const title=prose(heading.slice(5)),body=prose(take());translations[lang]={title,body};}
    const tokens=digits(translations.ko.title+' '+translations.ko.body);if(languages.some(lang=>digits(translations[lang].title+' '+translations[lang].body)!==tokens))throw Error('Numeric parity mismatch '+id);
    sections.push({id,links,translations});
  }
  if(!sections.length)throw Error('No sections');return sections;
}
export function makeTSX(sections,digest){
  const q=JSON.stringify;
  const pages=languages.map(lang=>{
    const nav=languages.map(l=>`<a href={${q(files[l])}} lang={${q(l)}} hreflang={${q(l)}}${l===lang?' aria-current="page"':''}>{${q(names[l])}}</a>`).join('');
    const body=sections.map(s=>`<section id={${q(s.id)}}><h2>{${q(s.id+' · '+s.translations[lang].title)}}</h2><p>{${q(s.translations[lang].body)}}</p><h3>{${q(evidence[lang])}}</h3><ul>${s.links.map((url,i)=>`<li><a href={${q(url)}}>{${q(s.id+'.'+(i+1)+' · '+url.split('/').at(-1))}}</a></li>`).join('')}</ul></section>`).join('');
    return `${q(lang)}: (<html lang={${q(lang)}}><head><meta charset="utf-8"/><meta name="viewport" content="width=device-width,initial-scale=1"/><meta name="source-sha256" content={${q(digest)}}/><title>{${q(titles[lang])}}</title><link rel="stylesheet" href="history.css"/></head><body><header><a href="../index.html">GYEONGJU · 01</a><nav aria-label="Language">${nav}</nav><h1>{${q(titles[lang])}}</h1></header><main>${body}</main></body></html>).html`;
  }).join(',\n');
  return `// Generated from Markdown; do not edit.\ntype Markup={html:string};\ndeclare global { namespace JSX { type Element=Markup; interface IntrinsicElements {[tag:string]:Record<string,string>} } }\nconst esc=(s:string)=>s.replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]??c));\nfunction h(tag:string,attrs:Record<string,string>|null,...children:(string|Markup)[]):Markup {const open='<'+tag+Object.entries(attrs??{}).map(([k,v])=>' '+k+'="'+esc(v)+'"').join('')+'>';return {html:open+(['meta','link'].includes(tag)?'':children.map(c=>typeof c==='string'?esc(c):c.html).join('')+'</'+tag+'>')};}\nexport const pages={${pages}};\n`;
}
export function build(source,out,compiler=process.env.P21_TSC){
  const md=readFileSync(source,'utf8'),digest=createHash('sha256').update(md).digest('hex');
  const tsx=makeTSX(parse(md),digest),tmp=mkdtempSync(join(tmpdir(),'gyeongju-history-'));
  try{
    writeFileSync(join(tmp,'generated.tsx'),tsx);
    const args=['--strict','--skipLibCheck','--jsx','react','--jsxFactory','h','--module','commonjs','--target','es2022','--outDir',tmp,join(tmp,'generated.tsx')];
    if(compiler)execFileSync(compiler,args,{stdio:'inherit'});else execFileSync(process.execPath,[fileURLToPath(new URL('../../node_modules/typescript/bin/tsc',import.meta.url)),...args],{stdio:'inherit'});
    const {pages}=createRequire(import.meta.url)(join(tmp,'generated.js'));
    const css=readFileSync(new URL('./history.css',import.meta.url),'utf8');
    mkdirSync(out,{recursive:true});
    for(const lang of languages)writeFileSync(join(out,files[lang]),'<!doctype html>\n'+pages[lang]+'\n');
    writeFileSync(join(out,'history.css'),css);
    writeFileSync(join(out,'source.sha256'),digest+'\n');
    console.log('History generated: '+languages.join(', ')+' · '+digest);
  }finally{rmSync(tmp,{recursive:true,force:true});}
}
if(process.argv[1]&&resolve(process.argv[1])===fileURLToPath(import.meta.url))build(fileURLToPath(new URL('./INTEGRATED-HISTORY.md',import.meta.url)),fileURLToPath(new URL('../../dist/history/',import.meta.url)));
