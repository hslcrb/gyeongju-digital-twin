import {defineConfig} from 'vite';
export default defineConfig({
  publicDir:'assets',
  cacheDir:'.proof-vite',
  server:{hmr:false,watch:null,fs:{strict:true}},
});
