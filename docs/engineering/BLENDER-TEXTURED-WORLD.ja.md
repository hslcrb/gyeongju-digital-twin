# テクスチャ付きGLBをBlenderの市街地原本に組み込む

[原文](BLENDER-TEXTURED-WORLD.ko.md) · [English](BLENDER-TEXTURED-WORLD.en.md) · 日本語

鶏林GLBのように葉の材質へ画像を内蔵したモデルがあると、旧ツールは実ファイルをデコードする前に止まりました。現在はウェブGLBをThree.jsへ取り込んで再出力するのではなく、[KhronosのMeshoptバッファ仕様](https://github.com/KhronosGroup/glTF/blob/main/extensions/2.0/Vendor/EXT_meshopt_compression/README.md)に従って圧縮されたバッファビューだけを展開します。元のPNGバイト列、材質・ノード・変換・インスタンス情報はそのままです。配布GLBを変更したり外部から新たなテクスチャを取得したりしません。

```sh
node scripts/unpack-world-glbs.mts out/world-editable
blender -b --python-exit-code 1 -P scripts/assemble-world.blender.py -- \
  out/world-editable out/gyeongju-editable.blend
```

モデルを個別に調べたい場合は、ディレクトリの後ろに `gyerim-woodland.glb east-historic-garden.glb` のようにファイル名を指定できます。最初のコマンドは指定ファイルだけを生成し、二番目で市街地を組み立てるには広域モデル（`gyeongju.glb`）と都心の基本レイヤーも必要です。広域森林のウェブ専用素材は組み立て対象外です。一般的な外部URI、DRACO、あらゆるGPU圧縮テクスチャの変換ツールではなく、必要な形式に対応したBlenderのglTFインポーターが前提です。

東部史跡地の近景の花と遠景のシルエットは同じ根元を使います。ウェブでは距離に応じて切り替え、Blenderの市街地編集版では最初から二層が重ならないよう遠景の花をビューポートとレンダーで非表示にします。遠景データは編集用に残ります。

`node --test tests/world-unpack.test.mts` は実際の鶏林GLBの全バッファ、材質・インスタンス情報、内蔵画像が同一か検査します。市街地の組み立ては、夜間制作シーンを原本のまま一つに集める[別の単一ファイル手順](NIGHT-BLENDER-MASTER.ko.md)とは用途が異なります。

Blender 4.3.2で広域、都心、鶏林、東部史跡地の4レイヤーを組み立てて保存し、開き直しました。鶏林の512 × 384の葉画像が残り、遠景の花10,554配置と原型8個が重複して描画されないことを確認しました。本番の全アセットの性能測定ではありません。
