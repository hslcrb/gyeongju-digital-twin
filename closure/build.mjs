import {mkdir,copyFile,writeFile} from 'node:fs/promises';
await mkdir(new URL('./dist/',import.meta.url),{recursive:true});
for(const name of ['index.html','404.html']) await copyFile(new URL('../root.html',import.meta.url),new URL('./dist/'+name,import.meta.url));
await writeFile(new URL('./dist/_headers',import.meta.url),'/*\n  Cache-Control: no-store\n  X-Robots-Tag: noindex\n');
