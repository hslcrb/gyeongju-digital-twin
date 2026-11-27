# Yangdong Village · Gwangajeong exterior

[Source](YANGDONG-GWANGAJEONG.ko.md) · English · [日本語](YANGDONG-GWANGAJEONG.ja.md)

As the [UNESCO World Heritage inscription](https://whc.unesco.org/en/list/1324/) explains, people live in Yangdong Village. Rather than duplicating the entire village or guaranteeing real visitor access, we modeled only **Gwangajeong's publicly documented exterior, forecourt and approach**. The [Korea Heritage Service’s public floor plan](https://digital.khs.go.kr/recommend/partRecordDetail.do?ctptNo=1123704420000&ichaccessoriesUid=13905501610568200827) was consulted only for the yard outline enclosed by roofs. Roof tiles, railings and raised veranda, rough-stone footings and plinth, and the colors and forms of low walls came from the [Gyeongju tourism exterior description](https://www.gyeongju.go.kr/tour/page.do?chaNo=2216&cmd=2&mnu_uid=4797), [Gyeongsangbuk-do heritage guide](https://www.gb.go.kr/Main/open_contents/section/chis/page.do?cmd=2&id=000153&mnu_uid=15676), [Regional Culture public material](https://ncms.nculture.org/pavilion/story/2272) and a [public exterior press photo](https://www.ohmynews.com/NWS_Web/View/at_pg.aspx?CNTN_CD=A0003030209). No photos or drawings are embedded in the GLB.

## Scope and terrain

- © OpenStreetMap contributors / [ODbL 1.0](https://www.openstreetmap.org/copyright). Used outer ring 374496164 and courtyard hole 788202754 from Gwangajeong [relation 10961795](https://www.openstreetmap.org/relation/10961795). The roof-ring area is about 274.4m² in the present source, not an officially surveyed area. Only the public exterior is present, not bedrooms or room layouts. In the middle court there is only open sky and an earthen floor. Shrines, other historic houses and present living spaces were not included.
- OSM footpath 374018352 is followed only inside the scene. Rough-stone courses of outlines 789729294 and 789729295 are solid authored meshes; the outer gateway between them approximates the tiled profile visible in photographs. A path appearing on a map does not imply that it is open to visitors or that access is authorized.
- [Copernicus DEM GLO-30](https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N35_00_E129_00_DEM/Copernicus_DSM_COG_10_N35_00_E129_00_DEM.tif) aligned Gwangajeong with the actual hillside. Since 30m elevation data cannot resolve subtle changes in forecourt height, the visible forecourt was flattened locally without changing the footpath centerline. The edges meet the existing regional DSM. The original project origin and ×2 elevation scale were maintained.
- In Blender, terrain, approach, perimeter stone wall, gateway, columns and raised veranda rails, timber under the eaves, roof tiles and ridge are individually editable. The aerial render includes only public DSM for the surrounding hills and does not invent the neighboring inhabited houses.

## Size and verification

The web clip extent [3.657,-18.655,3.740,-18.575] replaces only the local ground mesh; it does not hide other villages or roads. GLB position quantization was disabled to prevent shifting, and Meshopt compression was used. There are no external images or asset URLs. In the actual GLB, a ray from above in the courtyard hit the earthen floor and not the roof; samples of the outer roof and approach hit the correct meshes. Blender Cycles rendered three views: forecourt, close view of veranda and footings, and hillside view of roofs and footpath.

```bash
curl -fL 'https://api.openstreetmap.org/api/0.6/map?bbox=129.246,35.996,129.257,36.007' -o raw/yangdong.osm
curl -fL 'https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N35_00_E129_00_DEM/Copernicus_DSM_COG_10_N35_00_E129_00_DEM.tif' -o raw/dem-35.tif
python scripts/prepare-yangdong-gwangajeong.py raw/yangdong.osm raw/dem-35.tif data/gyeongju-scene.json.gz data/yangdong-gwangajeong.odbl.json
blender -b --python-exit-code 1 -P scripts/build-yangdong-gwangajeong.py -- data/yangdong-gwangajeong.odbl.json data/gyeongju-scene.json.gz out/yangdong --render
npx --no-install gltfpack -i out/yangdong/yangdong-gwangajeong-raw.glb -o assets/yangdong-gwangajeong.glb -cc -noq -kn -km -ke
node --test tests/yangdong-gwangajeong.test.mts
```

Shapely 2.1 is used in Python and Blender's bundled Python. Set the package directory with the BLENDER_VENDOR environment variable. The saved site data can reproduce the initial geometry.

We integrated it into a separate local copy of the existing continuous world and confirmed the model and limited terrain replacement at the actual place URL in Chromium desktop (1050×736) and mobile emulation (390×844). Neither run produced page or WebGL shader errors.
