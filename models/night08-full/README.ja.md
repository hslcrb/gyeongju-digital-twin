# 第8回の Blender 原本

[原文](README.md) · [English](README.en.md) · 日本語

松台末の旧灯台・新灯台と周辺の岩礁、梧柳コアラ海水浴場の砂浜裏にある二つのクロマツ林、校村村の崔氏古宅、慶州五陵を、**4シーンを収めた編集用 .blend 1本**に保存しました。各パーツは同じ原本のバイト列を分割したもので、個別のシーンや再圧縮したコピーではありません。

リポジトリを取得し、ルートディレクトリで実行します。

```sh
python scripts/restore-night-blend.py models/night08-full/manifest.json out/gyeongju-night-facilities-08.blend
```

各パーツと復元ファイルのサイズおよび SHA-256 をすべて照合した後に保存します。同名のファイルは上書きしません。シーンメニューから4か所を選択できます。以前の回とまとめるには、[夜間作業全体を .blend に統合する手順](../../docs/engineering/NIGHT-BLENDER-MASTER.ko.md)に従います。統合時にはこの第8回の原本も自動で復元されます。

[進捗表と実際のレンダー](../../docs/devlog/milestones/NIGHT-PROGRESS-20261127.ko.md)。
