/** ESA WorldCover tree-cover mask and the project's matching DSM surface. */
export const treeSpecies=['pine','oak','cherry','ginkgo'] as const;
export type Species=(typeof treeSpecies)[number];
export type Canopy={cols:number;rows:number;x0:number;y0:number;cell:number;coverage:number;
  covered:(i:number,j:number)=>boolean;height:(x:number,y:number)=>number};
export function readForest(buffer:ArrayBuffer):Canopy{
  const h=new DataView(buffer);
  if(h.byteLength<52||h.getUint32(0,false)!==0x47464f52||h.getInt32(4,true)!==1)
    throw Error('Unsupported Gyeongju forest pack');
  const [cols,rows,x0,y0,cell,gx,gy,gcols,grows,step,coverage]=
    Array.from({length:11},(_,i)=>h.getInt32(8+i*4,true));
  const bytes=Math.ceil(cols*rows/8),gridOffset=52+bytes;
  if(cols<1||rows<1||cols>5000||rows>5000||cell!==24||gcols<2||grows<2||step!==250||
      coverage<0||coverage>cols*rows||h.byteLength!==gridOffset+gcols*grows*2)
    throw Error('Invalid Gyeongju forest grid');
  const mask=new Uint8Array(buffer,52,bytes);
  const z=(i:number,j:number)=>h.getInt16(gridOffset+2*(j*gcols+i),true)*.1;
  return {cols,rows,x0,y0,cell,coverage,
    covered(i,j){
      if(i<0||j<0||i>=cols||j>=rows)return false;
      const p=j*cols+i;return (mask[p>>3]&(1<<(p&7)))!==0;
    },
    height(x,y){
      const u=Math.max(0,Math.min(gcols-1.001,(x-gx)/step));
      const v=Math.max(0,Math.min(grows-1.001,(y-gy)/step));
      const i=Math.floor(u),j=Math.floor(v),s=u-i,t=v-j;
      const a=z(i,j),b=z(i+1,j),c=z(i,j+1),d=z(i+1,j+1);
      // Same triangle diagonal and legacy vertical exaggeration as scripts/model.py.
      return 2*(s>=t ? a+(b-a)*s+(d-b)*t : a+(d-c)*s+(c-a)*t);
    },
  };
}

export function seed(x:number,y:number,salt=0){
  let a=Math.imul(x+17,374761393)^Math.imul(y+71,668265263)^Math.imul(salt+11,1274126177);
  a=Math.imul(a^(a>>>13),1274126177);
  return ((a^(a>>>16))>>>0)/4294967296;
}

/** Species are representative design, never inferred as a species survey. */
export function speciesAt(i:number,j:number,realHeight:number):Species{
  const p=seed(i,j,6);
  if(realHeight<190&&p>.983)return 'ginkgo';
  if(realHeight<260&&p>.959)return 'cherry';
  // Correlated stand patches, not a random alternating checkerboard.
  const patch=seed(Math.floor(i/17),Math.floor(j/17),9);
  return p<.30+.36*patch+(realHeight<380?.065:-.025)?'pine':'oak';
}

export type TreeSample={x:number;y:number;h:number;i:number;j:number;species:Species};
export function treeBlock(field:Canopy,i:number,j:number,step:number):TreeSample|null{
  // Probe several cells within each legal block; never place outside actual mapped cover.
  for(let n=0;n<(step>1?5:1);n++){
    const u=i+Math.floor(seed(i,j,110+n)*step),v=j+Math.floor(seed(i,j,38+n)*step);
    if(!field.covered(u,v))continue;
    const x=field.x0+(u+.5+(seed(u,v,17)-.5)*.46)*field.cell;
    const y=field.y0+(v+.5+(seed(u,v,31)-.5)*.46)*field.cell;
    // Authored Gyeongju World vegetation and coastal building detail own these small areas.
    // Only object scattering is suppressed here; the data mask itself stays complete.
    if((x>6220&&x<6700&&y>260&&y<920)||(x>=25000&&x<=27375&&y>=-4000&&y<=-1750))continue;
    const h=field.height(x,y);
    return {x,y,h,i:u,j:v,species:speciesAt(u,v,h/2)};
  }
  return null;
}
