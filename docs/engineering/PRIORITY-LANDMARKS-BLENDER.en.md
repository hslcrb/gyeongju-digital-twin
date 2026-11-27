# One editable Blender file for six priority sites

[Source](PRIORITY-LANDMARKS-BLENDER.ko.md) · English · [日本語](PRIORITY-LANDMARKS-BLENDER.ja.md)

[Gyeongju priority landmarks Blender source](../../models/gyeongju-priority-landmarks.blend). One file contains six separate editable scenes. It does not include the whole regional city or all 127 gallery models.

| Editable scene | Mesh objects | Individual development log |
|---|---:|---|
| Gyeongju City Hall | 88 | [Preserving the main building and modeling the new building, annexes and extension](../places/civic/GYEONGJU-CITYHALL-CAMPUS.ko.md) |
| Southwestern Daereungwon stonewall path | 4 | [Joining stone and roof tiles to the existing road](../places/downtown/DAEREUNGWON-STONEWALL.ko.md) |
| Gyeongju Tower · negative space | 49 | [The through-cut and glazing](../places/bomun/BOMUN-TWO-TOWER-EXTERIORS.ko.md) |
| Hwangnyongwon Jungdo Tower · positive form | 50 | [Eaves and railings by level](../places/bomun/BOMUN-TWO-TOWER-EXTERIORS.ko.md) |
| Hwarang Exhibition Hall · terrain fit | 26 | [Correcting the rectangular depression](../transport/HWARANG-ROAD-GRADE.ko.md) |
| Premium Dance Academy · eastern exterior | 78 | [Sign and third floor from 2024 road imagery](../places/civic/PREMIUM-DANCE-BUILDING.ko.md) |

Saved in Blender 4.3.2 and reopened in a new process: **6 scenes, 295 mesh objects**, and zero externally linked scenes, collections, objects, meshes, materials, or images. We copied original data blocks and preserved the cameras and lighting in each scene. See individual logs for the distinction between field dimensions and estimates.

```sh
blender -b --python scripts/combine-priority-landmarks.blender.py -- /path/to/new-landmarks.blend
```

The [editable regional original](../../models/gyeongju-world.blend) is unchanged. Do not assume that the latest site landscaping, school grounding, or lighting changes have been inserted into the regional world automatically.
