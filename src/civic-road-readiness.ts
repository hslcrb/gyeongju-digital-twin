type Loaded={userData:Record<string,unknown>};
export function exactCivicRoadsReady(expected:Readonly<Record<string,string>>,loaded:ReadonlyMap<string,Loaded>){
  const entries=Object.entries(expected);
  return entries.length===7&&entries.every(([asset,sha])=>
    /^[0-9a-f]{64}$/.test(sha)&&loaded.get(asset)?.userData.verifiedCivicRoadSha256===sha);
}
