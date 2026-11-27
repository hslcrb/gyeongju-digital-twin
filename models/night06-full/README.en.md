# Full editable Blender source for Bomun and Expo

[Source](README.md) · English · [日本語](README.ja.md)

Five scenes are organized by location: Mulneoul Bridge, Donggungwon, the water stage, Gyeongju Tower, and Bomunjeong Pavilion. The file includes an autumn foliage variant for Bomunjeong and the full authoring context for review. A lightweight spring-based edition that can be opened directly from GitHub is available as [one Blender file](../gyeongju-night-facilities-06.blend). The browser GLBs and renders were not changed to make that edition.

The full source is split into two parts to fit upload limits. Download the repository and run the following command from the root. It verifies size and SHA-256 before producing a single file and does not overwrite an existing output.

```sh
python scripts/restore-night-blend.py models/night06-full/manifest.json
```

Output: `out/gyeongju-night-facilities-06-full.blend`. We reopened the restored file in Blender 4.3.2 and verified all five scenes and the autumn objects. The bytes of the underlying Blender file are identical before and after changing only the compression level.
