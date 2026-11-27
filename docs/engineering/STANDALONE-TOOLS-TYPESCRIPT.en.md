# Migrating offline packaging and verification tools to TypeScript

[Source](STANDALONE-TOOLS-TYPESCRIPT.ko.md) · English · [日本語](STANDALONE-TOOLS-TYPESCRIPT.ja.md)

We moved 28 offline tools to .mts files that run directly in Node without changing site GLBs or source data. Color and normal quantization, packing origins, composition rules, verification thresholds, and report formats are unchanged. The Blender Python scripts are untouched.

- **20 GLB packers:** three Bomun tools; Bonggil, Bukcheon, Cheoksa, Jeonchon, Haseo and Yongoreum; Gampo Market, the East Garden at Donggung, Gwanseong, Gyerim, Danseoksan, Hwangseong Park, Oreung and Samneung, Seocheon, crosswalk paint, and Tohamsan.
- **5 verifiers:** the Bulguksa terrain seam, Daereungwon stone wall, Hwangseong Hyundai Phase 1, Najeong campsite ground, and road overlap at the Najeong information facility.
- **2 Bulguksa support tools:** an original mesh sampler and a patcher that only changes normals and colors of existing vertices. Existing mesh-byte comparisons remain.
- **1 facility gallery runner:** runs the existing TypeScript renderer on localhost. It preserves the HTTP serving scope and blocks outside requests. The default dependency is the already declared playwright-core, with an optional PLAYWRIGHT_REQUIRE override.

The tools run with Node type stripping alone. There is no transpilation or rewrite of the packing algorithms. glb-pack-types.ts declares the glTF fields used by the tools without changing how unread fields are parsed and serialized. Verification used meshoptimizer 0.22.0 as the Meshopt development dependency.

## Verification

- Passed strict TypeScript with erasableSyntaxOnly. Ran all 20 packers and the Najeong information facility verifier on **Node 22.18.0**, verified against the official checksum. The same packing tests also passed on Node 24.
- Compared tool-specific inputs with the previous JS tools, including near/far meshes, instances, Gyerim material groups, and ordinary triangles. **All 20 packers returned byte-identical GLBs**, and the Meshopt buffers were decoded again.
- Repacked real Blender working sources for the Donggung East Garden and Gampo Public Market. Their 1,052,204 B and 220,520 B outputs matched respectively.
- The 3,506,596 B patched GLB and metadata produced from real Bulguksa input matched. So did the seam report and actual verifier outputs for Daereungwon, Hwangseong Hyundai, and both Najeong tools, byte for byte.
- Regenerated day and night Cheomseongdae gallery shots in real Chromium, confirming both JPGs and the JSON report were byte-identical. This did not rerender every facility.

```sh
npm ci
npm run typecheck
node --test tests/standalone-glb-packs.test.mts
# The old checkout used for comparison must include the previous scripts and dependencies.
LEGACY_PACK_ROOT=/path/to/old/checkout node --test tests/standalone-glb-packs.test.mts
CHROMIUM=/path/to/chromium SHOT_FILTER='^cheomseongdae$' \
  node scripts/render-facility-gallery.mts . /tmp/gallery-preview
```
