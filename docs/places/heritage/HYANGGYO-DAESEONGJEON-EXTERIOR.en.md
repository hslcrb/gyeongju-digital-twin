# Gyeongju Hyanggyo Daeseongjeon: one building viewed from the south

[Source](HYANGGYO-DAESEONGJEON-EXTERIOR.ko.md) · English · [日本語](HYANGGYO-DAESEONGJEON-EXTERIOR.ja.md)

The subject is the **designated Treasure, Gyeongju Hyanggyo Daeseongjeon**, at 27-20 Gyochon-an-gil, Gyo-dong, not Naju Hyanggyo in South Jeolla or another Gyochon building. Using the photographed frontage and gable side, the model depicts red columns, three closed bays, white walls, low stone platform and steps on either side of center, a short stone path and two exterior piers. Doors do not open and there is no interior access. Spirit tablets, interior, outer and inner gates, east and west wings, Myeongnyundang, other paths and walls remain separate.

## Evidence: Distinguish roof and coordinates

- [Digital Heritage Service](https://digital.khs.go.kr/heri/heriDetail.do?ctptNo=1123717270000&ctptUid=13898859672646200579), [city guide](https://www.gyeongju.go.kr/tour/page.do?chaNo=2513&cmd=2&mnu_uid=4797), [Academy of Korean Studies frontal photograph](https://encykorea.aks.ac.kr/Article/E0070939) and [public frontal view](https://www.ohmynews.com/NWS_Web/View/img_pg.aspx?CNTN_CD=IE002951203) confirm the south front, three bays, reddish brown and white, two-slope gable, tiles and footing stones. Paint, seasonal grass, wooden fixtures and ironwork, tile counts and dimensions are not survey facts.
- [OSM precinct way 1157435574](https://www.openstreetmap.org/way/1157435574), [building way 1157435580](https://www.openstreetmap.org/way/1157435580) and [Esri imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) corroborate the central roof. OSM’s typo ‘대상전’ is recorded only to reproduce the data; the UI uses the official name. Orientation follows the general south in official records and the OSM long edge. The model’s approximate 17.4° is not a surveyed or historical angle. © OpenStreetMap contributors.
- No photographs or aerial images are embedded in textures, bundles or documentation. The plaque reads 殿成大 from the left, traditionally read right-to-left as Daeseongjeon. A small subset of Noto Serif CJK generated new meshes, without reproducing the photo’s calligraphy or including the source font.

## Technical notes

- Center WGS84 lat 35.8312562, lon 129.216942375. From Gyeongju’s origin 535.7042 m east, −82.7068 m north, 88.3904 m display elevation (44.1952 m place value in the 2× model). The neighboring DSM stays in place along with forests and roads. Central stone paving does not overlap road geometry. A 25-point vegetation check confirmed the façade is not a tree area, so no crowns are hidden.
- Conservative boxes of actual GLB meshes give about 38 m minimum to the Gyochon Choe household yard, 341 m to the eastern public garden and 868 m to the museum. The existing Woljeonggyo terrain and gate mask does not cover the site. East/west wings and Sinsammun have separate OSM identifiers and are untouched.
- The source building’s city proxy has five boundary vertices, ten wall triangles and six roof-slope triangles. No surrounding building is cut by a box. Wall, footprint and ridge coordinates are recalculated to find uniquely owned triangles **in the actual build**. Generate with `scripts/derive-hyanggyo-proxy-source.py`, resolve at runtime with `scripts/derive-hyanggyo-current-proxy.ts`. Mismatched coordinates, materials, face counts or asset ownership skip the overlay and leave the original ground/proxy. Tests proved derivation against the local city-detail and a separately recompressed variant.
- Node `hyanggyo-daeseongjeon-focus`, place `hyanggyo-daeseongjeon`, web `assets/hyanggyo-daeseongjeon-exterior.glb`, Blender [batch 15 editable source](../../../models/gyeongju-night-facilities-15.blend). For alternate terrain paths set `HYANGGYO_PROJECT_CITY` then run `node --test tests/hyanggyo-daeseongjeon-exterior.test.mjs`. On the deployed regional formation we checked four stone probes, model placement/bounds/roof, ownership of 16 faces and auto-disable on differing SHA, overlap or missing inputs. Cycles shows the model over the city DSM, without nearby facilities.

| South front | Gable side |
|---|---|
| ![Daeseongjeon frontal render](../../renders/hyanggyo-daeseongjeon-front.jpg) | ![Daeseongjeon gable render](../../renders/hyanggyo-daeseongjeon-gable.jpg) |

[Daeseongjeon in batch 15 Blender](../../../models/gyeongju-night-facilities-15.blend). The model uses the official Korean designation, not the source OSM misspelling. [Real WebGL front view](../../renders/hyanggyo-daeseongjeon-browser.jpg).
