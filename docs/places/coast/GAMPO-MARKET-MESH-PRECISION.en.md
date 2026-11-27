# Repairing broken Gampo Public Market signage and canopy geometry

[Source](GAMPO-MARKET-MESH-PRECISION.ko.md) · English · [日本語](GAMPO-MARKET-MESH-PRECISION.ja.md)

The white lettering on the blue Gampo Public Market sign broke into pieces, and the canopies and window frames appeared torn. The repair was checked in the actual web viewer at the same coordinates and camera angle.

| Chromium SwiftShader | Before | After |
| --- | --- | --- |
| 1,280px | [Front](../../renders/gampo-market-base-1280.jpg) | [Front](../../renders/gampo-market-candidate-1280.jpg) |
| 390px | [Front](../../renders/gampo-market-base-390.jpg) | [Front](../../renders/gampo-market-candidate-390.jpg) |

## Cause and fix

- The sign sits about 26.28 km east of the world origin. The old GLB applied floating-point Meshopt quantization to world coordinates in kilometers. The first character, approximately 26 mm thick in Blender, deformed into a 1.719 m front-to-back span after decoding, piercing the panel. The same issue was reproduced in thin canopy bands and window framing. The Gampo base GLB contained no overlapping wall or roof meshes within the roughly 43 × 68 m study area.
- Only the market GLB's vertex positions were converted to anchor-relative **meters** before 16-bit floating-point position compression. The original anchor and a scale of 0.001 are recorded at the root. The deployed file is 220,516 bytes, up from 132,608 bytes. Meshopt, all node names, world coordinates, terrain and roads remain unchanged. The first letter is again roughly 26 mm deep; all six are properly separated in front of the panel.
- The white central roof wing now sits above and behind the sign as shown in the [Gyeongju traditional market photo](https://www.gyeongju.go.kr/design/tour2019/img/sub/tradiMarket5.jpg), correcting actual occlusion at the lettering. No market interior or shops were invented. The entry is modeled as an exterior canopy and a recessed opaque screen. The building dimensions were not surveyed.
- An independent regression failed the character-depth check for the old GLB and passed for the new one. Existing terrain seam, occlusion and asphalt checks also passed, and reopening the Blender source confirmed 31 exterior meshes. Browser captures compare only the swapped market GLB in the existing app while serving Gampo terrain, market, Yongoreum Plaza, Barada and township office responses. They do not validate the entire deployment. The ten existing Gampo Township Office replacement faces and terrain joins at Yongoreum and Barada remained intact in the captures.
- Nearby published GLB structures were also checked. Gampo Township Office, the sea cave and lighthouse do not use the market's world-unit quantization method. Regional Gampo terrain and shoreline have their own road and ownership checks and were not recompressed.

## Regenerating

```sh
node scripts/sample-gampo-public-market.ts out/gampo-market-terrain.json
blender -b --python-exit-code 1 --python scripts/build-gampo-public-market.py -- out/gampo-market-terrain.json out/gampo-market --mesh-only
node scripts/pack-gampo-market-local.mts out/gampo-market/gampo-public-market-exterior-raw.glb out/gampo-market/gampo-public-market-placement.json assets/gampo-public-market-exterior-city.glb
node --test tests/gampo-public-market.test.mjs tests/gampo-market-world-precision.test.mts
```
