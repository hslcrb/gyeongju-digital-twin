# Bulguk Kindergarten exterior: from a pin to photo-based meshes

[Source](BULGUK-KINDERGARTEN-EXTERIOR.ko.md) · English · [日本語](BULGUK-KINDERGARTEN-EXTERIOR.ja.md)

The existing pin at 379-25 Dabul-ro now has a three-dimensional exterior. The [Education Ministry disclosure](https://e-childschoolinfo.moe.go.kr/presch/preschSumry.do?pPresch=R100005897) and [kindergarten website](https://school.gyo6.net/bulgukkids) publish the same address, distinct from Bulguksa on Tohamsan or the kindergarten attached to Bulguksa Elementary. We did not interpret the operating label and dated statistics on the disclosure as necessarily agreeing. **Current operation is not shown in the model.**

![Exterior meshes checked in Blender](../../renders/bulguk-kindergarten-exterior.jpg)

## Confirmed appearance and unknowns

- The 2018 condition photo on [PDF page 136 / printed page 126 of Gyeongju’s seventh-term pledge plan](https://www.gyeongju.go.kr/design/mayor/img/sub/7th_plan_down.pdf#page=136) shows a red-brick road-facing wall, a long green glass band, dark windows, and a light upper strip. Visible components are separate 3D meshes.
- The apparent green roof in [Esri World Imagery](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer) was traced manually, matching the address and road. No surrounding OSM footprint could be confirmed as this building; this is not an OSM building polygon. Imagery date was unknown when the outline was made. It covers only the main building without small projections. Original photos and aerial images were neither used as textures nor republished.
- Heights, junction to ground, window sizes and spacing, hidden walls, and rail trim are **visual approximations**. This is one façade observed in 2018, not a recent survey. No interiors, individuals, or operating routes.

## Integration and reproduction

The asset reference node `bulguk-kindergarten-exterior-focus` retains existing world coordinates. Builds register the detail only when the GLB is present; otherwise they use the original marker. The fitted exterior can join the full editable Gyeongju Blender scene. Blender rendering and Three.js verified GLB decoding, position, explicit mesh separation, and absence of image dependencies.

```sh
node scripts/unpack-world-glbs.mts out/world-editable gyeongju.glb
blender -b --python-exit-code 1 -P scripts/build-bulguk-kindergarten-exterior.py -- \
  --repo . --source data/bulguk-kindergarten-exterior.json \
  --terrain out/world-editable/gyeongju.glb --out out
npx --no-install gltfpack -i out/bulguk-kindergarten-exterior.glb \
  -o assets/bulguk-kindergarten-exterior.glb -cc -vpf -vp 16 -vc 16 -vn 12 -kn -km -ke
cp out/bulguk-kindergarten-metrics.json data/
node --test tests/bulguk-kindergarten-exterior.test.mjs
blender -b out/bulguk-kindergarten-exterior.blend --python-exit-code 1 \
  -P scripts/render-bulguk-kindergarten-exterior.py -- \
  --metrics data/bulguk-kindergarten-metrics.json --terrain out/world-editable/gyeongju.glb \
  --out docs/renders/bulguk-kindergarten-exterior.jpg
```

[Editable Blender source](../../../models/bulguk-kindergarten-exterior.blend) · [Open in the same scene](https://twin.gyeongju.rhee.life/?place=bulguk-kindergarten&light=day)

On the first integrated browser check, regional slopes cut through the lower road façade. Without survey grades from public photos, we did not invent actual paving. A gentle 59 × 64 m inset matches the existing DSM at its outer rim and eases the slope near the building only. Only ground inside this area changes when the new model loads; roads and surroundings remain.

![Integrated web render checking the land join and placement](../../renders/bulguk-kindergarten-web-grade.jpg)

## November 2026 exterior recheck

The [official website](https://school.gyo6.net/bulgukkids/main.do) [cover image](https://school.gyo6.net/upload/ad/schl/bulgukkids/widg/img_5991vb10e=38veb=4fvca=b2v51=a80dv9e35v26c2_v3028.png) shows a **different side** from the 2018 city photo. The official [directions](https://school.gyo6.net/bulgukkids/lm/location/locationMapView.do?mi=500834) and [Education Ministry address disclosure](https://e-childschoolinfo.moe.go.kr/kinderMt/kinderSummary.do?ittId=1ecec08c-eed9-b044-e053-0a32095ab044) both give 379-25 Dabul-ro. [Esri World Imagery, z19/206149/450362](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/19/206149/450362) shows a rounded corner of the previous roof outline that aligns with the teal curve in the photo. Provider metadata gives capture date 2024-02-10 and 0.46 m resolution; this view cannot confirm shell color or signs.

The exterior photo's server modification date is 2023-11-07; its capture date is unpublished. The latest disclosed address does not establish appearance or usage. No independent frontal photo with a confirmed recent capture date and positively matched building was found. No evidence shows that road-facing brick was replaced by a white wall. We retained the 2018 road side and building coordinates, adding only **one southwestern curved teal upper section** as seen in the public image. It follows roof corners 13→9 of the existing 20-point outline, overlaying the old wall with opaque reflective-colored glazing and shallow frames. The obscured ground floor, other white elevations, signage, outside grounds, routes, and facilities were untouched. Official banner and aerial photo are not copied into the asset.

### Verification

- Only five lightweight shell meshes (76 triangles) changed. Engine reflection color is approximate, not evidence of material or 2026 condition. Total 19 meshes / 4,192 triangles, Meshopt GLB 41,376 bytes (previous uncompressed asset 125,180 bytes). We compared material names, coordinates, and triangle topology with the uncompressed original 14 meshes. After compression, the largest original position delta is 0.6677 mm in model coordinates; the old inset terrain’s maximum RGB error is 0.0000076.
- Rays cast separately against the app DSM and unchanged 59×64 m inset verified that at four points the teal frame bottom is at least 4.315 display m above both grounds, and a horizontal ray from outside hits the new glazing ahead of the old wall. Roads, existing ground, and viewpoints were not remodeled.
- [Southwest wide](../../renders/bulguk-kindergarten-southwest-facade.jpg) and [glazing close-up](../../renders/bulguk-kindergarten-southwest-detail.jpg) are actual Blender Cycles renders. The [rotated web view](../../renders/bulguk-kindergarten-southwest-web.jpg) was captured in Chromium after opening the old place link and turning.
- To compare, set BULGUK_BASELINE to the absolute path of the older GLB based on the 2018 photo (SHA-256 770804c12b9b6674cb20dfb1da15a2f067a72335503c4823127384e64eede690).

    blender -b models/bulguk-kindergarten-exterior.blend --python-exit-code 1 \
      -P scripts/render-bulguk-kindergarten-southwest.py -- \
      --metrics data/bulguk-kindergarten-metrics.json --out out/southwest
