# Round 8 Blender source

[Source](README.md) · English · [日本語](README.ja.md)

The old and new Songdaemal lighthouses and surrounding rock pools, the two black-pine groves behind Oryu Goara Beach, the Choe family house in Gyochon Village, and the Five Royal Tombs of Gyeongju are saved in **one editable .blend with four scenes**. Each part contains a slice of the original bytes, not a separate scene or a recompressed copy.

Download the repository and run from its root:

```sh
python scripts/restore-night-blend.py models/night08-full/manifest.json out/gyeongju-night-facilities-08.blend
```

The script saves the result only after checking the size and SHA-256 of every part and the assembled file. It does not overwrite an existing file. Use the scene selector to choose among the four sites. To combine this with earlier rounds, follow the [procedure for the combined .blend of all overnight work](../../docs/engineering/NIGHT-BLENDER-MASTER.ko.md). It restores this Round 8 source automatically.

[Progress tracker and actual renders](../../docs/devlog/milestones/NIGHT-PROGRESS-20261127.ko.md).
