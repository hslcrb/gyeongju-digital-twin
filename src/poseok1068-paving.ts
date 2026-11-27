export const POSEOK1068_PAVING='poseok1068-paving.glb';
export const POSEOK_MAIN_SIDEWALK='poseok-main-sidewalk.glb';
export const POSEOK1068_HOST='road-network-central.glb';
export type Poseok1068Proof={modelSHA256:string;ownerSHA256:string};
type Layer={visible:boolean;userData:Record<string,unknown>};

/** An additive inlay is never shown over the regional fallback or a stale paved mesh. */
export function syncPoseok1068Paving(
  proof:Poseok1068Proof,
  layers:ReadonlyMap<string,Layer>,
  completeRoadNetwork:boolean,
  asset=POSEOK1068_PAVING,
):'verified'|'fallback' {
  const paving=layers.get(asset),owner=layers.get(POSEOK1068_HOST);
  const shown=!!paving&&completeRoadNetwork&&!!owner?.visible
    &&owner.userData.terminalPaintHostSha256===proof.ownerSHA256
    &&paving.userData.poseok1068SHA===proof.modelSHA256;
  if(paving)paving.visible=shown;
  return shown?'verified':'fallback';
}
