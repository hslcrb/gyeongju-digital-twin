# Basis Universal GPU texture compression

[Source](README.md) · English · [日本語](README.ja.md)

Basis Universal is a “[supercompressed](http://gamma.cs.unc.edu/GST/gst.pdf)” GPU texture and texture-video compression system. It produces a highly compressed intermediate `.basis` file that can be transcoded quickly into many GPU texture-compression formats.

[GitHub](https://github.com/BinomialLLC/basis_universal)

## Transcoders

Basis Universal texture data can use two different file formats: `.basis` and `.ktx2`. KTX2 is a standardized container for Basis texture data.

For more about the Basis compressor and transcoder, see the [Basis GitHub repository](https://github.com/BinomialLLC/basis_universal).

This folder contains the two files required to transcode `.basis` or `.ktx2` textures:

* `basis_transcoder.js` — the JavaScript wrapper for the WebAssembly transcoder.
* `basis_transcoder.wasm` — the WebAssembly transcoder.

Both are dependencies of `KTX2Loader`:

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

## License

[Apache License 2.0](https://github.com/BinomialLLC/basis_universal/blob/master/LICENSE)
