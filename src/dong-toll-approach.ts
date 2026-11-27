export const DONG_TOLL_ASSET='dong-toll-approach.glb';
export type DongTollProof={
  assets:Readonly<Record<string,string>>;
  rect:readonly [number,number,number,number];
  planting:readonly {outer:readonly (readonly number[])[];holes:readonly (readonly (readonly number[])[])[]}[];
};
export function dongTollReady(layers:ReadonlyMap<string,{userData:Record<string,unknown>}>,proof:DongTollProof|null){
  return !!proof&&Object.entries(proof.assets).every(([name,sha])=>layers.get(name)?.userData.dongTollSha===sha);
}
// Three.js sanitizes glTF spaces to underscores. Multi-material ramps are
// Groups; their real render children have generated mesh_5 names.
export const dongObsoleteTollFace=(name:string)=>/광장_외곽선|지형_밀착_요금광장|차로_구획선|도로_안전펜스/.test(name);
export const dongRoadFeature=(name:string,parent?:string)=>parent?.startsWith('Expressway_')?parent:name;
export const dongExpressRamp=(name:string)=>/^Expressway_(?:Ramp|Marking)_65$/.test(name);

export const dongRebasedFixture=(name:string)=>/캐노피_받침|섬과_방호턱|수납_부스|섬_보호장치|차로_시선유도_표식/.test(name);
