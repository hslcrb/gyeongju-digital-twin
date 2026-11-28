import {access,mkdir,copyFile,readFile,writeFile,rm} from 'node:fs/promises';

const viewer=process.argv.includes('--viewer');
const out=new URL(viewer?'../dist/':'./dist/',import.meta.url);
const source=new URL('./notice/',import.meta.url);
const languages=['ko','en','ja'];
const split=text=>text.trim().split(/\r?\n\s*\r?\n/);
const escape=text=>text.replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const template=await readFile(new URL('../root.html',import.meta.url),'utf8');
const statements=await Promise.all(languages.map(lang=>readFile(new URL(lang+'.txt',source),'utf8')));
const counts=statements.map(text=>split(text).length);
if(counts.some(count=>count<2||count!==counts[0]))throw Error('Translation paragraph count mismatch: '+counts.join(','));
if(!template.includes('<!--NOTICE_TITLE-->')||!template.includes('<!--NOTICE_BODY-->'))throw Error('Missing template markers');
const [title,...paragraphs]=split(statements[0]);
const html=template.replace('<!--NOTICE_TITLE-->',()=>escape(title)).replace('<!--NOTICE_BODY-->',()=>paragraphs.map(p=>'<p>'+escape(p)+'</p>').join('\n'));
if(viewer){
  // Never replace or remove the Vite viewer.
  await access(new URL('index.html',out));
}else{
  await rm(out,{recursive:true,force:true});
}
await mkdir(new URL('notice/',out),{recursive:true});
for(const lang of languages)await copyFile(new URL(lang+'.txt',source),new URL('notice/'+lang+'.txt',out));
if(viewer){
  await writeFile(new URL('root.html',out),html);
}else{
  for(const name of ['index.html','404.html','root.html'])await writeFile(new URL(name,out),html);
  await writeFile(new URL('_headers',out),'/*\n  Cache-Control: no-store\n  X-Robots-Tag: noindex\n/notice/*\n  Content-Type: text/plain; charset=utf-8\n');
}
console.log('Warm reopening notice built: '+languages.join(', ')+'; '+(counts[0]-1)+' paragraphs each; viewer preserved: '+viewer);
