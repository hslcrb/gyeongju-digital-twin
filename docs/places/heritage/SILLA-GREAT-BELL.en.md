# Silla Great Bell Pavilion

[Source](SILLA-GREAT-BELL.ko.md) · English · [日本語](SILLA-GREAT-BELL.ja.md)

A hand-modeled public-facing exterior and bell, at 767 Taejong-ro (Nodong-dong), Gyeongju. The bell is the modern reconstruction in the park, not the National Museum original. Public reference photos and map topology were inspected but **not** bundled or used as textures. No visualization of access control, closed facilities, back-of-house spaces or technical systems is included.

## Evidence and approximation

- [경주시 문화관광: 신라대종](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4851): site address, modern recasting, official height of 3.66 m, mean thickness 20.3 cm and 20.17 t. Model height is verified across the hollow bell body, relief and hanger crown; diameter, mass and acoustics are not certified engineering reconstruction.
- [경주시 관광자원 영상이미지](https://www.gyeongju.go.kr/gyeongjuimage/page.do?cmd=2&con_uid=699&mnu_uid=2835): the older timber-finish front establishes the three-bay opening, upturned roof, front stair, granite railing, name panel and hanging bell geometry.
- [경주시 문화관광: 신라대종 공원](https://search.gyeongju.go.kr/tour/page.do?mnu_uid=4629) supplies public close-up and opposite-facade views. The official tourism photos show the earlier unpainted finish; [the city SNS reporter's 2025 public coverage](https://www.welfarehello.com/community/hometownNews/b47bebd0-186b-49b3-bf28-4d6fedfd235b) shows the later vermilion and green dancheong, which is the version interpreted here.
- [OSM bell pin 6832146586](https://www.openstreetmap.org/node/6832146586) and [OSM building way 712570851](https://www.openstreetmap.org/way/712570851), © OpenStreetMap contributors, ODbL, [attribution](https://www.openstreetmap.org/copyright). Pin and projected footprint center are distinct; local asset center follows the small rectangular footprint and approximate orientation, not a surveyed center.
- Four curled pyramidal roof slopes, double eaves and finial; individual round roof tiles; twelve perimeter columns with painted-carpentry details; granite terrace, rails, opposed stairs, and circular floor details; hollow scalloped bell with hand-modeled decorative relief; suspended timber striker and public railing. Relief motifs, dancheong, roof rises, floor and lettering strokes are stylized, not faithful sculptural scans. No people, surrounding buildings, audio or animation are included.

## Repeat the build and validation

```sh
blender -b -t 12 --python scripts/build-silla-bell.py -- ./out --render
blender -b ./out/silla-great-bell.blend --python scripts/place-silla-bell-in-city.py -- /path/to/city-detail.blend ./out
gltfpack -i ./out/silla-great-bell-city-raw.glb -o ./out/silla-great-bell-city.glb -cc -kn -ke -noq
blender -b --python scripts/verify-silla-bell.py -- ./out
```

Use Blender 4.3+ and gltfpack 0.25. The build reads NotoSansCJK-Bold (if locally installed) to convert facade signs to mesh, leaving no runtime font dependency. The local native file uses meters and has a separate studio collection excluded from exports. The city native/GLB files use the existing city's kilometer coordinate convention and contain only the pavilion plus a small site apron. The asset keeps floating-point positions through meshopt packaging; default global gltfpack quantization was rejected because it moved the apron corners by several decimeters. The height patch is interpretive: it seats the foundation and eases to the unmodified city terrain 12 m east/west and 13 m north/south from the center. The perimeter vertices meet the source grid at matching height. Use the JSON clipping bounds for the original terrain and proxy-building layer only when the georeferenced asset has loaded, and check appearance inside the integrated viewer. Avoid clipping regional roads or mapped surroundings.

## Blender verification images and sources

[Editable meter-scale source](../../../models/silla-great-bell.blend) · [Source aligned to the Gyeongju coordinate system](../../../models/silla-great-bell-city.blend).

![Silla Great Bell Pavilion exterior checked against city references](../../renders/silla-great-bell-exterior.jpg)

![Blender close-up of the bell and dancheong](../../renders/silla-great-bell-detail.jpg)

![Mobile rendering of the pavilion and existing city road in one canvas](../../renders/silla-great-bell-browser-mobile.jpg)
