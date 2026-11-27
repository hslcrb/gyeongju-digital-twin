# Open the overnight editing sources in one Blender file

[Source](NIGHT-BLENDER-MASTER.ko.md) · English · [日本語](NIGHT-BLENDER-MASTER.ja.md)

The editable originals added in each batch can be combined as separate scenes in one file. This changes neither the web GLBs used in the city's shared world coordinates nor the existing citywide base. The master is a scene catalog for facilities, parks and coastline modeled overnight.

Clone the repository and run from its root:

```sh
blender -b --python-exit-code 1 -P scripts/assemble-night-packages.blender.py -- out/gyeongju-night-master.blend
```

Open only `out/gyeongju-night-master.blend` and choose the batch and place in Blender's top scene menu. Large archives, such as the Bomun and Gampo packages, are automatically assembled after verifying file size and SHA-256. Small directly openable packages remain intact, and existing outputs are not overwritten.

## Open the continuous city world and the editable scenes together

To include the city in the app's world coordinates, first assemble that city, then supply its Blender file when adding the authored scenes. Run from the repository root:

```sh
npm ci
node scripts/unpack-world-glbs.mts out/world-editable
blender -b --python-exit-code 1 -P scripts/assemble-world.blender.py -- out/world-editable out/gyeongju-editable.blend
blender -b --python-exit-code 1 -P scripts/assemble-night-packages.blender.py -- out/gyeongju-everything.blend --world out/gyeongju-editable.blend
```

Open `out/gyeongju-everything.blend`; the first scene is the **continuous editable Gyeongju city world** and the scene menu holds the authored originals. The city uses meters and keeps each GLB terrain or facility layer separate. Original editing scenes are not superimposed on the city or merged into one edit structure. The first step uses the GLBs you already have; it does not recreate missing assets. Web rendering behaviors and forecast API calls do not run unchanged inside Blender. Meshes and images are embedded in the output, and inputs are not overwritten.

One reopening test assembled 15 GLBs, including regional, downtown, Gampo, school and several new cultural facilities, as one city scene plus 66 authored scenes. It had 67 scenes, 477 city meshes, 18,562 mesh objects across all scenes and nine packed images. It opened on the city and needed no linked originals. This was not a performance test of the app's full asset set. After adding the final Batch 16 source, the same city inputs reopened as 71 scenes, 18,679 mesh objects and nine packed images, still with 477 meshes in the first scene.

## Preserve original content in a partial world

The regional DSM opens even if a downtown or Gampo base layer is missing. Base-dependent exteriors such as Ryomi, Misil, Hwangnam Sand, Cheoksa and Gampo Port's Yongoreum Plaza remain editable but disabled for rendering. The prior conceptual models for three schools and Premium Dance Academy are disabled only if new meshes for those locations are included.

Two actual reopened files were tested. With 13 GLBs and no host there were 480 city meshes; with 19 and the host there were 651. A verifier reopened both and checked the host, new meshes and visibility of older school and academy substitutes. The assembler does not overwrite existing paths.

## Actual checks

A master for Batches 1–20 reopened in Blender 4.3.2 with **86 scenes, 18,580 mesh objects counted by scene and nine packed images**. It included Bomunjeong's autumn vegetation and separately editable flowers at the Eastern Historic Site. Opening it needs no source-package links or online textures. Subsequent packages named by the same rules are included automatically when assembled.

The [standalone Batch 21 package, four new scenes and 51 meshes](../../models/gyeongju-night-facilities-21.blend), was reopened in Blender.

[Actual renders, geographical sources, limitations and release verification for each batch](../devlog/milestones/NIGHT-PROGRESS-20261127.ko.md).

## Append only the next batch to an existing master

When a master already exists and the next batch is a normal .blend, there is no need to reassemble from scratch. The script will not overwrite inputs or existing outputs, append a skipped batch, or add a batch twice.

```sh
blender -b --python-exit-code 1 -P scripts/append-night-phase.blender.py -- \
  out/gyeongju-everything-21.blend models/gyeongju-night-facilities-22.blend out/gyeongju-everything-22.blend
```

The Batch 21 master had a first city scene (19 GLBs, 651 meshes), 90 authored scenes, **91 total scenes, 19,282 meshes and nine images**. Appending four Batch 22 scenes and reopening in Blender 4.3.2 confirmed **95 scenes, 19,416 meshes and nine packed images**. The first city still has 651 meshes and remains active. This does not include all current web assets or weather behaviors; generate the large combined file from repository sources as described here.

The same incremental process for Batch 23 reopened **99 scenes (98 authored + one city), 24,378 meshes and nine packed images**. The city layer count and active first scene retained the same test inputs. Harbors, flowers and facilities are individually editable from the batch menu.

Batch 24 added the verified Geunhwa Girls' Middle School V-shaped original, Bulguksa ground, Hwangnam Jjondeugi sign and intercity terminal markings. The verified file reopened with **103 scenes (102 authored + one city), 25,027 meshes and 14 packed images**. The first city retains the prior 19 selected layers and 651 meshes. Current web GLBs can be supplied afresh at the continuous-city assembly stage. The explicitly held Najeong exterior is visible only in its authored scene; roads take priority in the base city.

The first scene was also rebuilt using `--world` with newly selected Batch 24 inputs. That larger file reopened with **103 scenes, 39,556 meshes, 36 geographic GLBs and 15,180 meshes in the first city, and 14 packed images**. In the active city, checks confirmed Geunhwa's V, hiding only three former Jjondeugi parts, a hidden Najeong candidate and the verified Gangbyeon-ro markings variant. Old city surfaces are not overlaid again in the same active scene.

```sh
blender -b --python-exit-code 1 -P scripts/append-night-phase.blender.py -- \
  out/gyeongju-everything-23.blend models/gyeongju-night-facilities-24.blend \
  out/gyeongju-everything-24.blend --world out/gyeongju-editable.blend
blender -b out/gyeongju-everything-24.blend --python-exit-code 1 -P scripts/verify-field-world.blender.py
```

Apply the second command to expanded inputs including those four checks. Fewer selected GLBs change the first scene's size and model count.

Batch 25 appended four scenes to expanded Batch 24: Bulguk Kindergarten's curved windows (no overlap with the original site), Cheonbuk Community Center's public exterior, Wooyang Museum of Contemporary Art, and Johangsan tree landscape forest. Reopening in Blender 4.3.2 yielded **107 scenes, 41,970 mesh objects and 14 packed images**. The four scenes have 5/28/10/2,371 editable meshes. The first city retains the 36 geographic GLBs and 15,180 meshes. Generate the large file from the originals with these steps. Review-only scenes such as Cheonbuk are marked explicitly.

## Open only the selected schools, academy and Gampo first

The [quick schools, academy and Gampo Blender file](../../models/gyeongju-schools-gampo.blend) contains five scenes: **Hwangseong Elementary's main building, the full Bulguk Kindergarten exterior with updated southwest windows, the Premium Dance Academy address and second floor, Gampo coastal terrain and water, and Yongoreum Plaza at Gampo Port**. Reopening in Blender 4.3.2 confirmed 89 mesh objects and no external library links. Use the top scene picker. This does not establish the academy's actual signage or window detail; moving breakers and foam run on the web water surface. This file is smaller than the selected city plus authored-scene master below.

## First editable city with 39 geographic layers

The expanded Batch 24 city was reused, with the kindergarten GLB reloaded for the latest curved windows. Wooyang and Johangsan originals were added, and Cheonbuk was retained in a separately editable collection. Cheonbuk is hidden in default renders for partial inputs, where all-road comparisons are unavailable. The repository holds the [verified inputs](../../data/night-verified-city-layers.txt) and an [active-scene verifier](../../scripts/verify-new-city-layers.blender.py). The issue that drew two Blender meshes from the same Tohamsan roots simultaneously was fixed. Only 49 near groups show by default; 49 far groups and their children are retained but hidden. The web still switches by distance.

### Rebuild the selected city and authored scenes with one repository command

Blender 4.3.2 and the project's Node.js dependencies are required. Run from the repository root:

```sh
npm ci
node scripts/rebuild-verified-blender.mts out/gyeongju-everything.blend
```

If Blender is absent from PATH, set executable path in `BLENDER`. This loads selected city layers in meters, validates even the large split Blender originals from Batches 1–25, and combines them. The named output is saved only after reopening and checking the structure. Existing paths are not overwritten. The full road-detail bundle is used only with all originals; without the appropriate road SHA, Gangbyeon-ro markings remain a hidden editable collection. The Cheonbuk edit scene is not automatically enabled as if all web roads were validated.

The full command ran in Blender 4.3.2. It reopened with **107 scenes, 46,749 total mesh objects and 14 packed images**. The first city contained **19,959 editable meshes** from 39 geographic layers. Checks covered the kindergarten's curved windows, Wooyang, the distinct distance roles of 49 Johangsan pairs, original pavement and the held Najeong and Cheonbuk areas. The output, with no external Blender links, was 199,898,577 bytes. These counts reflect particular test inputs, not all of Gyeongju's web tiles, live waves, forecasts or rides running in Blender.

The output exceeded [GitHub's ordinary Git file size limit](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github#file-size-limits), so it is not uploaded as another binary. The repository contains the editable originals, GLBs and assembly tools. The five priority scenes are available as [the smaller .blend](../../models/gyeongju-schools-gampo.blend).
