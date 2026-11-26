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

/** Smooth variation across mapped stands; no per-cell checkerboard. */
function woodlandNoise(x:number,y:number,salt:number){
  const i=Math.floor(x),j=Math.floor(y);
  const a=x-i,b=y-j,u=a*a*(3-2*a),v=b*b*(3-2*b);
  const north=seed(i,j,salt)*(1-u)+seed(i+1,j,salt)*u;
  const south=seed(i,j+1,salt)*(1-u)+seed(i+1,j+1,salt)*u;
  return north*(1-v)+south*v;
}
export function woodlandDensity(field:Canopy,i:number,j:number){
  if(!field.covered(i,j))return 0;
  const x=field.x0+(i+.5)*field.cell,y=field.y0+(j+.5)*field.cell;
  const z=field.height(x,y),east=field.height(x+96,y),west=field.height(x-96,y);
  const north=field.height(x,y+96),south=field.height(x,y-96);
  const slope=Math.hypot(east-west,north-south)/384; // legacy 2× vertical scale
  const relief=(z-.25*(east+west+north+south))/2;
  let neighbours=0;
  for(const d of [[-2,-2],[0,-2],[2,-2],[-2,0],[2,0],[-2,2],[0,2],[2,2]])
    neighbours+=+field.covered(i+d[0],j+d[1]);
  const grain=woodlandNoise(x/112,y/112,121)*.67+woodlandNoise(x/283,y/283,91)*.33;
  const inward=.44+neighbours/8*.63;
  const terrain=Math.max(.57,Math.min(1.12,1-.43*slope-Math.max(0,relief)*.012-Math.min(0,relief)*.003));
  return Math.max(.08,Math.min(1.28,inward*terrain*(.49+grain*1.05)));
}

/** Irregular seedlings within one observed cover cell; their positions are illustrative. */
export function understoryCell(field:Canopy,i:number,j:number):TreeSample[]{
  if(!treeBlock(field,i,j,1))return [];
  const expected=woodlandDensity(field,i,j)*9;
  const count=Math.max(1,Math.floor(expected+seed(i,j,113)));
  const x0=field.x0+i*field.cell,y0=field.y0+j*field.cell;
  const candidates:TreeSample[]=[];
  for(let q=0;q<count;q++){
    const k=i*13+q,l=j*11+(q+1)%11;
    const first=q===0;
    // Dominant crown generally sits at least 6.6 m inside its own cell;
    // along shared grid edges, two adult stems won't stack on top of each other.
    const x=x0+(first?.275+seed(k,l,15)*.45:.025+seed(k,l,15)*.95)*field.cell;
    const y=y0+(first?.275+seed(k,l,26)*.45:.025+seed(k,l,26)*.95)*field.cell;
    if(candidates.some(p=>(p.x-x)**2+(p.y-y)**2<10.5))continue;
    const h=field.height(x,y);
    candidates.push({x,y,h,i:k,j:l,species:speciesAt(k,l,h/2)});
  }
  return candidates;
}

export const crownKey=(t:TreeSample)=>t.i+':'+t.j;

/** A coarse representative is an actual canonical crown, never a new tree. */
export function standAnchor(field:Canopy,i:number,j:number,step:number):TreeSample|null{
  const cell=treeBlock(field,i,j,step);
  return cell?understoryCell(field,cell.i,cell.j)[0]??null:null;
}

export type WoodlandLayer='canopy'|'sapling'|'shrub';
export const treeDimensions:Record<Species,Record<WoodlandLayer,readonly [number,number]>>={
  pine:{canopy:[17,29],sapling:[6.5,12.5],shrub:[1.2,3.4]},
  oak:{canopy:[16,27],sapling:[6,12],shrub:[.9,3.7]},
  cherry:{canopy:[12,19],sapling:[4.8,10],shrub:[1.1,3.2]},
  ginkgo:{canopy:[15,24],sapling:[6,11],shrub:[1.2,3.4]},
};

/** Same crown, height and profile at every LOD; not an inventory or local measured age. */
export function crownProfile(t:TreeSample):{layer:WoodlandLayer;height:number;width:number}{
  const ordinal=((t.i%13)+13)%13;
  const maturePatch=woodlandNoise(Math.floor(t.i/13)/11,Math.floor(t.j/11)/11,191);
  const roll=seed(t.i,t.j,74);
  // Every mapped stand has at least one upper crown, with juvenile growth and
  // shrubs filling lower gaps; dense patches can have a secondary adult.
  const layer=ordinal===0||(ordinal===1&&roll<.20+.22*maturePatch)
    ?'canopy':roll<.48?'sapling':'shrub';
  const [low,high]=treeDimensions[t.species][layer];
  const growth=.69*seed(t.i,t.j,62)+.31*maturePatch;
  const height=low+(high-low)*growth;
  // Saplings are slimmer, low brush spreads laterally without becoming a giant tree.
  const width=(layer==='canopy'?.77:layer==='sapling'?.69:1.34)+.24*seed(t.i,t.j,110);
  return {layer,height,width};
}
