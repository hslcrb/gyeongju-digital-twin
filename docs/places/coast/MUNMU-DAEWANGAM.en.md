# Daewangam, the Tomb of King Munmu · visible reefs and breaking waves

[Source](MUNMU-DAEWANGAM.ko.md) · English · [日本語](MUNMU-DAEWANGAM.ja.md)

[Gyeongju tourism’s Tomb of King Munmu page](https://www.gyeongju.go.kr/tour/page.do?chaNo=3274&cmd=2&mnu_uid=4798) describes the area of Daewangam exposed above the sea off Bonggil-ri as about 35m east to west, 36m north to south, and 5.3m high. As several rocks overlap in photos depending on the angle, we compared the [city magazine’s public photo](https://www.gyeongju.go.kr/webzine/GJstory/vol166/html/post/5081.html), [public Esri World Imagery](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer), and [OSM location point 1503595843](https://www.openstreetmap.org/node/1503595843). The OSM marker identifies the visitor site, not the surveyed outline or vertices of all reefs. Photos and aerial imagery were authoring references and are not included as textures. © OpenStreetMap contributors / [ODbL](https://www.openstreetmap.org/copyright).

![Daewangam and broken foam recreated in Blender](../../renders/munmu-daewangam.jpg)

- Using the relative arrangement of reefs identified at the OSM location and the main rock dimensions, we made seven Blender meshes with fractures, protrusions and concave cross-sections, rather than simple spheres or flat markers. Open water runs between the rocks in four directions in the actual geometry. Individual bedding, positions, heights and submerged structures are not surveyed. Submerged slabs, the location of remains and water depth were not recreated.
- Foam in the Blender still is a set of small, broken breaker surfaces authored close to the reef edge. The web version exports only the distance from the same boundary and edge shading in GLB colors; the existing East Sea wave program displays wave groups and foam. These colors are not measured depth, tide or wave height. At the edge, distance color fades to zero, preserving the existing East Sea surface.
- Existing East Sea and Bonggil-ri terrain and the full road network were not removed. GLB size is 614,188B. Reef summits, open channels and the distance mask were checked separately in Three GLTFLoader.

```sh
blender -b --python-exit-code 1 -P scripts/build-munmu-daewangam.py -- data/munmu-daewangam-layout.json out/munmu
npx --no-install gltfpack -i out/munmu/munmu-daewangam.raw.glb -o assets/munmu-daewangam.glb -cc -kn -km -ke -vp 20 -vpf
node --test tests/munmu-daewangam.test.mts
```

Generation requires Shapely 2.1 in Blender Python. Shading geometry and spacing are approximate; do not use them for access, boat navigation or cultural heritage surveys.
