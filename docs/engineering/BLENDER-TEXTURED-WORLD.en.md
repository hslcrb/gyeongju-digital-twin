# Adding textured GLBs to the editable Blender city

[Source](BLENDER-TEXTURED-WORLD.ko.md) · English · [日本語](BLENDER-TEXTURED-WORLD.ja.md)

When a model embeds images in its leaf materials, as the Gyerim GLB does, the old tool stopped before decoding the file. The new tool decompresses just the buffer views following the [Khronos Meshopt buffer rules](https://github.com/KhronosGroup/glTF/blob/main/extensions/2.0/Vendor/EXT_meshopt_compression/README.md), rather than importing and re-exporting the web GLB in a Three.js scene. Original PNG bytes, materials, nodes, transforms and instancing data stay intact. It neither modifies the deployed GLB nor downloads external textures.

```sh
node scripts/unpack-world-glbs.mts out/world-editable
blender -b --python-exit-code 1 -P scripts/assemble-world.blender.py -- \
  out/world-editable out/gyeongju-editable.blend
```

To inspect selected models, specify file names after the directory, for example `gyerim-woodland.glb east-historic-garden.glb`. The first command produces only the selected files; to assemble the city with the second command, the regional model (`gyeongju.glb`) and the city-center base layer must also be present. The citywide web-only forest stock is not on the assembly list. This is not a general converter for external URIs, DRACO or all GPU-compressed textures; Blender’s glTF importer must support the required formats.

Near-field flowers and distant silhouettes in the eastern historic park share the same roots. The web swaps them by distance. In the editable Blender city, the viewport and render visibility of the far flowers are disabled to avoid showing both layers at first. The farther data remains available for editing.

`node --test tests/world-unpack.test.mjs` checks that every buffer, the document’s material and instancing data, and the embedded image from the real Gyerim GLB remain identical. Assembling the editable city is distinct from the [single-file procedure](NIGHT-BLENDER-MASTER.ko.md) that combines the original night authoring scenes without alteration.

In Blender 4.3.2 we assembled, saved and reopened four selected layers: regional, urban, Gyerim and the eastern historic park. Gyerim’s embedded 512 × 384 leaf image remained intact. The 10,554 far flower placements and their eight source meshes did not render an extra copy. This was not a performance measurement of the entire production asset set.
