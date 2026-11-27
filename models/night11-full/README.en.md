# Night Batch 11: editable Blender source

[Source](README.md) · English · [日本語](README.ja.md)

This bundle preserves the original scenes for the southern Seocheon connection, the east city wall and Hyangilmun Gate, the existing Gyeongju City Library main building, and the two black pine groves at Jeonchon.

Run from the repository root to produce one Blender file.

```sh
python scripts/restore-night-blend.py models/night11-full/manifest.json out/gyeongju-night-facilities-11.blend
```

The tool compares both the size and SHA-256 of the joined parts before writing and does not overwrite existing files. The [master night Blender assembly procedure](../../docs/engineering/NIGHT-BLENDER-MASTER.ko.md) automatically includes this source. Seocheon retains both the earlier, pre-connection scene and the scene after this batch’s connection. Only the latest connected scene is used on the web, and it appears once.

[Progress chart and actual renders](../../docs/devlog/milestones/NIGHT-PROGRESS-20261127.ko.md).
