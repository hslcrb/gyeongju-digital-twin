# 第11回のBlender編集原本

[原文](README.md) · [English](README.en.md) · 日本語

西川の南側接続、東城壁と向日門、慶州市立図書館の現存本館、全村のクロマツ林二か所の、四つのシーンを原本のまま収めています。

リポジトリのルートから実行すると、Blenderファイルが一つ生成されます。

```sh
python scripts/restore-night-blend.py models/night11-full/manifest.json out/gyeongju-night-facilities-11.blend
```

二分割ファイルを結合した結果の容量とSHA-256を照合してから書き込み、既存ファイルは上書きしません。[夜間Blender全原本の組み立て手順](../../docs/engineering/NIGHT-BLENDER-MASTER.ko.md)を使って一つのファイルにまとめる場合も、この原本は自動で入ります。西川については以前の接続前のシーンと今回の接続後のシーンを別々に保存しています。ウェブに載るのは最新の接続後のシーンだけで、重複はありません。

[進捗表と実際のレンダー](../../docs/devlog/milestones/NIGHT-PROGRESS-20261127.ko.md)。
