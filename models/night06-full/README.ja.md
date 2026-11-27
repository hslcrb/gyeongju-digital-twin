# 普門・エキスポの編集用 Blender 完全版

[原文](README.md) · [English](README.en.md) · 日本語

場所別にムルノウル橋、東宮園、水上公演場、慶州タワー、普門亭の5シーンを収録しています。普門亭の秋の葉のバリエーションと、制作時の確認に使う全体の構成も含みます。GitHub から直接開ける春ベースの軽量版は、[単一の Blender ファイル](../gyeongju-night-facilities-06.blend)として別に用意しています。軽量版の作成に伴うブラウザー用 GLB やレンダーの変更はありません。

完全版はアップロード容量の上限に合わせて2分割しています。リポジトリをダウンロードし、ルートで次のコマンドを実行してください。サイズと SHA-256 を確認して単一ファイルを生成します。既存の出力は上書きしません。

```sh
python scripts/restore-night-blend.py models/night06-full/manifest.json
```

出力先は `out/gyeongju-night-facilities-06-full.blend` です。復元ファイルを Blender 4.3.2 で開き直し、5シーンと秋のオブジェクトの存在を確認しました。圧縮率だけを変更する前後で、内部 Blender ファイルのバイト列も同一です。
