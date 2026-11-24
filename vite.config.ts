import {createHash} from 'node:crypto';
import {readFileSync} from 'node:fs';
import {defineConfig} from 'vite';
const rev=createHash('sha256').update(readFileSync(new URL('./assets/gyeongju.glb',import.meta.url))).digest('hex').slice(0,12);
export default defineConfig({base:'./',publicDir:'assets',server:{fs:{strict:true}},define:{__MODEL_REVISION__:JSON.stringify(rev)}});
