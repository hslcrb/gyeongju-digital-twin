/** Isolated browser test build. NEVER ship its camera harness in the production bundle. */
import config from '../vite.config';
import {defineConfig,mergeConfig} from 'vite';
export default defineConfig(env=>mergeConfig(typeof config==='function'?config(env):config,{
  plugins:[{name:'test-only-bomun-camera',transform(code,id){
    if(!id.endsWith('/src/main.ts'))return;
    return code+`
Object.assign(window,{__realLakePose:(cam,target)=>{
  flight.exit();camera.near=.00065;camera.updateProjectionMatrix();
  camera.position.set(cam[0],cam[1],cam[2]);controls.target.set(target[0],target[1],target[2]);
  controls.update();draw();
  return {floor:flightTerrain.height(camera.position.x,camera.position.z),position:camera.position.toArray()};
}});`;
  }}],
}));
