# Basis Universal の GPU テクスチャ圧縮

[原文](README.md) · [English](README.en.md) · 日本語

Basis Universal は、GPU 向けのテクスチャと動画テクスチャに「[超圧縮（supercompression）](http://gamma.cs.unc.edu/GST/gst.pdf)」を行う仕組みです。高圧縮の中間ファイル `.basis` を出力し、そのファイルをさまざまな GPU テクスチャ圧縮形式にすばやく変換できます。

[GitHub](https://github.com/BinomialLLC/basis_universal)

## トランスコーダー

Basis Universal のテクスチャデータは、`.basis` と `.ktx2` の2形式で使用できます。KTX2 は Basis のテクスチャデータを格納する標準化されたコンテナーです。

Basis の圧縮器とトランスコーダーについては、[Basis の GitHub リポジトリ](https://github.com/BinomialLLC/basis_universal)を参照してください。

このフォルダーには、`.basis` または `.ktx2` の変換に必要な2つのファイルがあります。

* `basis_transcoder.js`：WebAssembly トランスコーダーを呼び出す JavaScript ラッパー。
* `basis_transcoder.wasm`：WebAssembly トランスコーダー本体。

どちらも `KTX2Loader` が使用します。

```js
const ktx2Loader = new KTX2Loader();
ktx2Loader.setTranscoderPath( 'examples/jsm/libs/basis/' );
ktx2Loader.detectSupport( renderer );
ktx2Loader.load( 'diffuse.ktx2', function ( texture ) {

	const material = new THREE.MeshStandardMaterial( { map: texture } );

}, function () {

	console.log( 'onProgress' );

}, function ( e ) {

	console.error( e );

} );
```

## ライセンス

[Apache License 2.0](https://github.com/BinomialLLC/basis_universal/blob/master/LICENSE)
