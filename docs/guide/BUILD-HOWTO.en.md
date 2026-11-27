# How Gyeongju was built, and how to build a one-block twin

[Korean](BUILD-HOWTO.ko.md) · [English](BUILD-HOWTO.en.md) · [日本語](BUILD-HOWTO.ja.md)

## A. How this project was built

**Data → coordinate-aligned Blender meshes → GLB → one Three.js scene.** The regional starting point combines administrative boundaries, Copernicus elevations and a dated OpenStreetMap extract. OSM provides road and rail alignments and some building footprints; it does not establish every building’s exact height, roof, windows or lane widths. Public photos and official site plans are used to check street-facing landmark geometry. Unconfirmed interiors, façades and unsupported details should not be presented as verified. Many Copernicus heights come from a surface model (DSM): roofs and tree crowns can contribute to an apparent ridge. The regional background’s 250 m resampling and visually doubled relief are not a surveyed ground model. More precise layers have their own input and checks.

- **Prepare:** `scripts/prepare.py` uses longitude 129.211°, latitude 35.832° as the project origin and converts differences to approximate local easting and northing in metres. The assembly snapshot is `data/gyeongju-scene.json.gz`; see the source versions, attributions and extraction inputs in [Sources](../data/SOURCES.ko.md).
- **Author:** `scripts/model.py` turns that snapshot into the regional Blender and GLB; more detailed facilities have dedicated generators and Blender source files. Align replacements to their terrain and verify them against roads and surrounding structures before removing lower-detail geometry. Use [Continuous world](../engineering/CONTINUOUS-WORLD.ko.md) for the named Blender collection assembly, which is different from regenerating the regional base.
- **Publish:** `vite.config.ts` evaluates asset availability and geometry checks for selected layers, including checks that keep protected roads intact. `src/main.ts` loads GLBs using `GLTFLoader` and `MeshoptDecoder`; details occupy the same scene and coordinate system as the background. Changing a place primarily moves the camera, rather than replacing the whole scene. Build output is static; the browser does not download a national OSM extract on each visit.
- **Verify:** Compare the same camera angle against references and baseline renders. Look for offsets, double surfaces, road overlap and bad ground seams. Inspect successful network responses and visible geometry, not just HTTP status.

From an authorized checkout with the referenced assets present, use Node **22.18.0 or newer**. These commands match the inspected package scripts; `build` runs the type checks before Vite.

```sh
npm ci
npm test
npm run build
npm run dev
```

To regenerate the **regional base** in a scratch output directory, use Blender 4.3.2 and Shapely 2.1.2 matching that Blender’s embedded Python ABI. Set `BLENDER_VENDOR` to the directory containing the matching package if Blender cannot import it by default. This example does not replace tracked assets. See [Sources](../data/SOURCES.ko.md) for adding `--render` and for re-fetching data.

```sh
mkdir -p out/howto
blender -b --factory-startup --python-exit-code 1 \
  --python scripts/model.py -- data/gyeongju-scene.json.gz out/howto
npx --no-install gltfpack -i out/howto/gyeongju.glb \
  -o out/howto/gyeongju-packed.glb -cc -vpf -vn 12 -kn -km
```

This regeneration command is documented against the repository, not an end-to-end regional rebuild claim. For the one-block example below, a Blender 4.3.2 export, Vite build and local HTTP delivery were checked separately. Three.js loaded the GLB in Node and reported the expected bounds; this was not a device-render benchmark.

## B. Make a first digital twin

### 1. Define a small, checkable scope

Choose a public 100–300 m street segment with one landmark and one crossing. Mark three checks on your map: two fixed corners and the landmark entrance. Start with the road edge and anonymous building massing, not a texture library. Keep a table of source URL, snapshot/observation date, licence, attribution, allowed redistribution, known accuracy and what each source proves.

- Use an [OpenStreetMap extract](https://download.geofabrik.de/) for mapped footprints and road lines. Keep [OpenStreetMap attribution](https://www.openstreetmap.org/copyright) visible to viewers if you use the data. Check ODbL obligations for any derivative database you distribute, independently of the licence for your original meshes or code.
- Use an elevation product whose terms cover your output; record whether it is a DTM (ground) or DSM (surface) and the sample spacing. Coarse elevation cannot place a curb. For an initial exercise on a visibly level patch, choose a flat placeholder and label it as such.
- Publicly visible photos are not automatically free textures. Use your own or appropriately licensed images for materials; otherwise use pictures as references and create original surfaces. Check separate conditions for official maps, fonts, imagery and sign assets before redistributing them.

### 2. Set up Blender before modeling

1. Choose a documented origin near the site, record its longitude/latitude, horizontal CRS and vertical reference. Reproject geographic degrees into an appropriate local projected CRS and subtract the origin’s projected coordinates. Keep metres; do not paste raw latitude/longitude into Blender.
2. Set **Scene Properties → Units → Metric**, scale **1.0**. Use Blender **X east, Y north, Z up**. A test control 5 m east and 7 m north belongs at **(5, 7, 0)** relative to the local reference plane. Record terrain heights relative to the same datum, not separately for each building.
3. Make collections named `Terrain`, `Roads`, `Buildings`, `Details` and a non-exported `Checks` collection. For the viewer example, make a 40 m plane centred at the origin and a 6 × 4 × 4 m cube centred at **(5, 7, 2)**; its base meets the plane. Replace that plane and cube with your real terrain and landmark later. Use reference outlines for buildings and place road and terrain surfaces at their actual contact heights. Keep separate road, curb and sidewalk meshes where independently visible; don't stack two coplanar surfaces.
4. Save the editable `.blend`. Export visible model meshes using **File → Export → glTF 2.0**, format **glTF Binary (.glb)** and **+Y Up**; turn on **Selected Objects** if you selected only the export set. Keep cameras, lamps and control geometry out of the GLB. With the usual Blender conversion, **(east, north, up)** becomes **(east, up, −north)** in Three.js. Do not rotate again on load. Check exported axes against your control points. Use PNG/JPEG images with Principled BSDF on the starter model rather than assuming arbitrary procedural nodes will export.

### 3. Open the model in a small viewer

Run these commands from an empty parent folder, then export/copy your model as `public/site.glb`. The sample is an **uncompressed** GLB; do not run the regional gltfpack command on it unless you also add the matching decoder to the viewer.

```sh
mkdir one-block-twin
cd one-block-twin
npm init -y
npm install three@0.180.0
npm install --save-dev vite@7.2.2
npm pkg set type=module scripts.dev=vite "scripts.build=vite build" "scripts.preview=vite preview"
mkdir -p public
```

Create `index.html`:

```html
<!doctype html>
<html>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>One-block twin</title>
<style>body{margin:0}canvas{display:block}#status{position:fixed;top:1rem;left:1rem;background:white;padding:.5rem}</style>
<div id="scene"></div><output id="status" aria-live="polite">Loading…</output>
<script type="module" src="/main.js"></script>
</html>
```

Create `main.js`:

```js
import * as T from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

const scene = new T.Scene();
scene.background = new T.Color(0xcbdceb);
const camera = new T.PerspectiveCamera(55, innerWidth / innerHeight, 0.1, 500);
camera.position.set(24, 18, 32);
const renderer = new T.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.setSize(innerWidth, innerHeight);
document.querySelector('#scene').append(renderer.domElement);
const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 1, 0);
controls.update();
scene.add(new T.HemisphereLight(0xffffff, 0x655846, 2));
const sun = new T.DirectionalLight(0xffedd8, 2);
sun.position.set(-15, 30, 10);
scene.add(sun);

const status = document.querySelector('#status');
new GLTFLoader().load(
  new URL('site.glb', new URL(import.meta.env.BASE_URL, location.origin)).href,
  ({ scene: site }) => {
    scene.add(site);
    const size = new T.Box3().setFromObject(site).getSize(new T.Vector3());
    status.textContent = size.toArray().map(n => n.toFixed(2)).join(' × ') + ' m';
  },
  undefined,
  error => {
    status.textContent = 'GLB load failed.';
    console.error(error);
  },
);
addEventListener('resize', () => {
  camera.aspect = innerWidth / innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
});
renderer.setAnimationLoop(() => renderer.render(scene, camera));
```

```sh
npm run dev -- --host 127.0.0.1
# In a second terminal after stopping or leaving dev running:
npm run build
npm run preview -- --host 127.0.0.1
```

Open the address shown in the terminal. The sample plane and cube should display a bounding box of **40.00 × 4.00 × 40.00 m**, confirming that height is on Three.js Y. Check north and east independently, then inspect the road contact from a low camera angle, the network response for `site.glb`, and a phone-sized viewport. Resize the browser and orbit around the landmark to reveal gaps, flipped faces or z-fighting. Build and preview locally before considering a static host; upload the generated `dist/` and make sure that the GLB is accessible under the deployment path. Never publish restricted source images, API keys, or exact measurements you did not take.

### 4. Grow only after the first block passes

Use a few shared materials, reuse identical objects by instancing and keep one metric origin when you add a second block. Record GLB size, triangle count and desktop/mobile frame time before claiming an optimization. For detailed landmarks, compare screenshots at matching camera position, field of view and light. Keep the before/after images and source-confidence notes next to the model, and label the result as a visual reconstruction rather than a survey or operating map.

## Chromium verification of the example

We exported from Blender 4.3.2 and built with Vite 7.2.2. Actual Chromium WebGL received the GLB at HTTP 200, displayed 40.00 × 4.00 × 40.00 m, and resized from 1080×720 to 390×700 with no page errors. FPS on physical phones was not measured.

![Chromium verification of the example](../renders/build-guide-one-block.webp)
