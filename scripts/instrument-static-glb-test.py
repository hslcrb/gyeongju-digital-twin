"""Inject test-only stats in an isolated checkout; never deploy this build."""
import argparse
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument('--baseline',action='store_true')
p.add_argument('--file',default='src/main.ts',type=Path)
a=p.parse_args()
s=a.file.read_text()
if a.baseline:
    s=s.replace('rigid&&animations.length===0?retainStaticGLBTransforms(scene):scene','scene')
q='function fit(){'
assert q in s
s=s.replace(q,'''/** Test-only replay hook: count all actual Three world multiply operations. */
Object.assign(window,{renderMeasure:async (count:number)=>{
  const multiply=PerfMatrix.prototype.multiplyMatrices;
  let mult=0;
  PerfMatrix.prototype.multiplyMatrices=function(a,b){mult++;return multiply.call(this,a,b);};
  const total={matrixCalls:0,drawCalls:0,triangles:0,cpuMs:0};
  try{
    const start=performance.now();
    for(let i=0;i<count;i++)scene.updateMatrixWorld(true);
    total.cpuMs=performance.now()-start;
    total.matrixCalls=mult;
    return total;
  }finally{PerfMatrix.prototype.multiplyMatrices=multiply;}
},renderStill:()=>{
  renderer.render(scene,camera);
  return {drawCalls:renderer.info.render.calls,triangles:renderer.info.render.triangles,
    png:renderer.domElement.toDataURL('image/png').split(',')[1]};
}});
''' +q)
s="import {Matrix4 as PerfMatrix} from 'three';\n"+s
a.file.write_text(s)
