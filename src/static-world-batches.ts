import {
  BufferGeometry, Group, InstancedMesh, Material, Matrix4, Mesh,
  MeshStandardMaterial, Vector3, type Object3D,
} from 'three';

type BatchProfile = { cell: number; minCopies: number; eligible: (node: Mesh) => boolean };
type BatchStats = { sources: number; batches: number; submissionsSaved: number };
const none: BatchStats = Object.freeze({ sources: 0, batches: 0, submissionsSaved: 0 });

// Only these visually and semantically static families from the shipped GLBs
// can be changed. Do not batch by texture, color, or name similarity alone.
// Bounds and names for places, collisions, ownership swaps and LOD stay in
// the source graph. World units are kilometres; signs only batch locally.
const profiles: Record<string, BatchProfile> = {
  'cheomseongdae.glb': {
    cell: .12, minCopies: 2,
    eligible: node => /^(?:Crown_layer_[12]_beam_[1-4]|Tie_tip_C\d+)$/.test(node.name),
  },
  'hwangnam-sand-storefront.glb': {
    cell: .04, minCopies: 2,
    eligible: node => /^HwangnamSand_Window_Lettering_\d+$/.test(node.name),
  },
  'road-streetscape.glb': {
    cell: .20, minCopies: 2,
    eligible: node => /^Glyph_mesh_·_/.test(node.name)
      || /^Kit_·_Korean_road-name_plate\d*$/.test(node.parent?.name ?? ''),
  },
};

type Proposed = { mesh: Mesh<BufferGeometry, MeshStandardMaterial>; pose: Matrix4 };
type BatchManifest = { stats: BatchStats; sources: Proposed[]; drawn: InstancedMesh[] };
const installed = new WeakMap<Group, BatchManifest>();
const axisX = new Vector3(), axisY = new Vector3(), axisZ = new Vector3();

function orthogonalPositive(pose: Matrix4) {
  if (!pose.elements.every(Number.isFinite) || pose.determinant() <= 0) return false;
  axisX.setFromMatrixColumn(pose, 0).normalize();
  axisY.setFromMatrixColumn(pose, 1).normalize();
  axisZ.setFromMatrixColumn(pose, 2).normalize();
  // Three's per-instance normal correction supports signed-free non-uniform
  // scales but not sheared matrices (often from nested rotation and scale).
  return Math.max(Math.abs(axisX.dot(axisY)), Math.abs(axisX.dot(axisZ)), Math.abs(axisY.dot(axisZ))) <= 1e-6;
}

function canUseMesh(node: Object3D): node is Mesh<BufferGeometry, MeshStandardMaterial> {
  if (!(node instanceof Mesh) || Object.getPrototypeOf(node) !== Mesh.prototype || node.children.length
      || node.raycast !== Mesh.prototype.raycast || node.onBeforeRender !== Mesh.prototype.onBeforeRender
      || node.onAfterRender !== Mesh.prototype.onAfterRender
      || node.onBeforeShadow !== Mesh.prototype.onBeforeShadow
      || node.onAfterShadow !== Mesh.prototype.onAfterShadow || node.customDepthMaterial || node.customDistanceMaterial
      || node.morphTargetInfluences?.length || node.geometry.groups.length
      || !node.geometry.hasAttribute('position') || !node.frustumCulled) return false;
  const m = node.material;
  return m instanceof MeshStandardMaterial
    && m.opacity === 1 && !m.transparent && !m.alphaTest && !m.alphaHash
    && !m.alphaToCoverage && m.depthWrite && m.depthTest && !m.clippingPlanes?.length
    && !m.stencilWrite && !m.polygonOffset
    && m.onBeforeCompile === Material.prototype.onBeforeCompile
    && m.customProgramCacheKey === Material.prototype.customProgramCacheKey;
}

/**
 * Submit audited, identical opaque geometry once per nearby spatial cluster.
 * Keep original nodes (including names, parents, geometry and raycast hooks);
 * only their render visibility is changed. Batch mirrors do not add hit-test
 * targets. No per-frame matrix updates, material clones or resource fetches.
 * Call after semantic mount, when the model's material/shadow flags are set.
 */
export function batchStaticWorldMeshRepeats(
  asset: string, root: Group, { experimentalRoad = false } = {},
): BatchStats {
  // The reproducible SwiftShader comparison did not show a road-layer time win.
  if (asset === 'road-streetscape.glb' && !experimentalRoad) return none;
  const profile = Object.hasOwn(profiles, asset) ? profiles[asset] : undefined;
  if (!profile) return none;
  const previous = installed.get(root);
  if (previous) return previous.stats;
  root.updateWorldMatrix(true, true);
  if (root.matrixWorld.determinant() === 0) return none;
  const inverse = root.matrixWorld.clone().invert();
  const groups = new Map<string, Proposed[]>();
  root.traverse(node => {
    if (!canUseMesh(node) || !profile.eligible(node) || !node.visible) return;
    for (let parent = node.parent; parent && parent !== root; parent = parent.parent) {
      // A render-order group affects the sort independently of its leaves.
      if (!parent.visible || parent.renderOrder !== 0) return;
    }
    const pose = new Matrix4().multiplyMatrices(inverse, node.matrixWorld);
    if (!orthogonalPositive(pose)) return;
    const [x, , z] = new Vector3().setFromMatrixPosition(pose).toArray();
    const key = [
      node.geometry.uuid, node.material.uuid, node.layers.mask,
      node.renderOrder, Number(node.castShadow), Number(node.receiveShadow),
      Math.floor(x / profile.cell), Math.floor(z / profile.cell),
    ].join(':');
    const list = groups.get(key) ?? [];
    list.push({ mesh: node, pose });
    groups.set(key, list);
  });
  const sources: Proposed[] = [], drawn: InstancedMesh[] = [];
  for (const group of groups.values()) {
    if (group.length < profile.minCopies) continue;
    const { mesh } = group[0];
    const batch = new InstancedMesh(mesh.geometry, mesh.material, group.length);
    batch.name = 'WorldDrawBatch:' + mesh.name + ':' + drawn.length;
    batch.layers.mask = mesh.layers.mask;
    batch.renderOrder = mesh.renderOrder;
    batch.castShadow = mesh.castShadow;
    batch.receiveShadow = mesh.receiveShadow;
    const origin = batch.position.setFromMatrixPosition(group[0].pose);
    batch.updateMatrix();
    batch.matrixAutoUpdate = false;
    batch.raycast = () => {};
    const offset = new Vector3(), relative = new Matrix4();
    // Keep per-instance floats close to zero. The batch's absolute position
    // then uses Three's normal double-precision camera-space transform.
    group.forEach(({ pose }, i) => {
      offset.setFromMatrixPosition(pose).sub(origin);
      batch.setMatrixAt(i, relative.copy(pose).setPosition(offset));
    });
    batch.instanceMatrix.needsUpdate = true;
    batch.computeBoundingBox();
    batch.computeBoundingSphere();
    // The renderer's ordinary updateMatrixWorld can early-return for a
    // previously mounted rigid GLB; initialize the newly added child now.
    root.add(batch);
    batch.updateWorldMatrix(true, false);
    for (const source of group) source.mesh.visible = false;
    drawn.push(batch);
    sources.push(...group);
  }
  const stats = Object.freeze({ sources: sources.length, batches: drawn.length, submissionsSaved: sources.length - drawn.length });
  installed.set(root, { stats, sources, drawn });
  return stats;
}

/** Restore source drawing before applying a future semantic or material edit. */
export function restoreStaticWorldMeshRepeats(root: Group) {
  const manifest = installed.get(root);
  if (!manifest) return;
  for (const source of manifest.sources) source.mesh.visible = true;
  for (const batch of manifest.drawn) {
    root.remove(batch);
    batch.dispose(); // shared geometry/material still belong to source nodes
  }
  installed.delete(root);
}
