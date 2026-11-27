# Gyeongju World Draken: Mugunghwa-ho trainset

[Source](DRAKEN-KORAIL.ko.md) · English · [日本語](DRAKEN-KORAIL.ja.md)

The Mugunghwa-ho on Draken is a **virtual ride in a fan project**, not a real partnership or operation by Gyeongju World or Korail. The source stock includes a locomotive inspired by the Class 8200 electric locomotive and a Mugunghwa-ho passenger coach. It is not an engineering model measured from real stock. The web viewer preserves the shapes and uniformly scales them to fit. The following length and height figures come from the fan model, not real railway or ride design data or compatibility criteria.

## Actual input assets

- We read `models/train.blend` as binary from [Korail-digital-twin_Mugunghwaho pinned commit 5d17fcc](https://github.com/hslcrb/Korail-digital-twin_Mugunghwaho/tree/5d17fcc750de13e9c26a41fc16bc542ae1992541) and verified Git blob `bacee08d79ab3e2dc038bdb2920ea685a7222a8e`. We opened the locomotive and coach in **that original file**, not the regenerated Blender container from the Everland work or remodeled rolling stock. Openable door hierarchies, bogies, roof pantograph, passenger seats and aisle, and the cab were retained. Studio lights, floor, camera and the Korail twin's station were excluded.
- We checked the [original korail.svg](https://github.com/hslcrb/Korail-digital-twin_Mugunghwaho/blob/5d17fcc750de13e9c26a41fc16bc542ae1992541/korail.svg), Git blob `60ed896f749f9470c108ce0da8714544da3955c0`. The SVG displays three paths. The clipping outlines of two gradient paths match those display paths, so dropping gradient and duplicate definitions does not change the shape. Original paths and transforms were retained, tessellated into faces in Blender, and converted into a closed mesh 5 mm thick. Silhouettes were rotated so the logo reads correctly on each side. Both vehicles carry logo meshes within the light stripe, maintaining a uniform protrusion against the body curvature. The single near-matte navy color is `#102849`; there are no PNG or SVG textures.
- The [Everland T Express development notes](https://github.com/hslcrb/everland-resort-digital-twin/blob/main/docs/MUGUNGHWA-T-EXPRESS.ko.md) were a precedent for source vehicles, capture views, and consists. T Express alignment and station structures are not mixed with the Draken route.

| Item | Editing and runtime reference |
| --- | --- |
| Locomotive / coach roots | `DrakenLocomotive` / `DrakenCoach` |
| GLB coordinates | meters, +Y up, +Z forward, body center XZ 0 |
| Blender coordinates | meters, +Z up, −Y forward; only the coach root is parked at X +5 m for comparison |
| Lowest point | GLB Y 0.2 m for both source vehicles; the web ride transform adjusts their asset height |
| Overall length | About 19.81 m locomotive and 23.57 m coach, couplings included |
| Logos | Two (left/right) per vehicle. All four have zero non-manifold edges in Blender. |
| Compression | Single 668,880-byte Meshopt GLB; no external image requests |

## Reproduction

Get the two source files at the pinned commit and run the following from the Gyeongju project root. The generator rejects Git object hash mismatches before opening the files.

```sh
blender -b -t 4 --python-exit-code 1 --python scripts/draken-train.blender.py -- \
  --stock /path/to/upstream/models/train.blend --svg /path/to/upstream/korail.svg --out out/draken
npx --no-install gltfpack -i out/draken/draken-mugunghwaho-raw.glb \
  -o assets/draken-mugunghwaho.glb -cc -vpf -vn 12 -kn -km
blender -b -t 4 --python-exit-code 1 --python scripts/render-draken-train.py -- \
  --stock out/draken/draken-mugunghwaho.blend --out docs/renders/draken-korail-train.jpg
node --test tests/draken-train-asset.test.mjs
```

We reopened the actual distribution GLB using the same Three.js Meshopt decoder as the browser. We checked both vehicle roots were at the origin, original meter dimensions, one logo mesh per side of each vehicle, and the exact opaque navy material. The Blender render below uses the same stock and logo meshes. Rails and studio lights are for placement review only and are not in the GLB.

![Verification render of navy Korail logo meshes on the light paint of the locomotive and coach](../../renders/draken-korail-train.jpg)
