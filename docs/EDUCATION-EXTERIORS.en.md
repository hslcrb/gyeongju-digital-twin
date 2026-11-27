# Exterior location markers for Gyeongju educational facilities

[Source](EDUCATION-EXTERIORS.ko.md) · English · [日本語](EDUCATION-EXTERIORS.ja.md)

This pass ties public addresses and mapped positions to the existing Gyeongju terrain. It does not reproduce actual walls, entrances, layouts or operations. All three sites are exterior-only. Input data excluded interiors, front and rear gates, boundaries and security fixtures, campus routes, and student information. Unrelated search images, photographs containing individuals, and sources with merely similar school names were not used.

| Site | Location evidence | What appears on screen |
| --- | --- | --- |
| Bulguk Kindergarten | Address disclosed by [Kindergarten Information](https://e-childschoolinfo.moe.go.kr/presch/preschSumry.do?pPresch=R100005897) and [mapped address point](https://map.kakao.com/link/map/%EB%B6%88%EA%B5%AD%EC%9C%A0%EC%B9%98%EC%9B%90,35.8504380936575,129.239182939805) | An orange circular marker only. The disclosure page's status field and supporting information disagree, so the model does not adjudicate current operation or relocation. Do not interpret it as the actual building shape. |
| Hwangseong Elementary School | Point B000006977 in the [National Standard Dataset of Elementary and Secondary School Locations](https://www.data.go.kr/data/15021148/standard.do) and the road address in School Information | Floor bands only for the three-story main building and two-story rear building identified by the [Gyeongsangbuk-do Provincial Council’s public materials](https://council.gb.go.kr/standing/bill/download?acode_sch=&bill_sch=&edate=&flag=&keyword=&page=1&pcode_proposal=&sch=&sdate=&search_code=C190&uid=656C0937BA06D56747A1AE27706858B0). Screen orientation, spacing, height, and materials of the two masses are schematic, not actual layout or completion status. |
| Geunhwa Girls’ Middle School | [Gyeongju Office of Education school map](https://www.gbe.kr/gj/cm/cntnts/cntntsView.do?cntntsId=860&mi=4920) and [public map of the shared girls’ middle and high school site](https://mapcarta.com/W480573276) | A purple circular marker only. The coordinates are a representative point for the shared site; the point was not treated as a middle-school building or entrance. © OpenStreetMap contributors (ODbL). |

## Regeneration and integration

```sh
blender -b --factory-startup --python-exit-code 1 --python scripts/education-exteriors.py
node --test tests/education-exteriors.test.mjs
```

The source is generated with Blender 4.3.2 and exported as a standalone GLB. It does not overwrite the original city scene or GLB. It uses the same DEM triangle interpolation, projected origin, and 2× elevation scale as the source snapshot. Generated place metadata in `src/education-exteriors.json` uses the units of the existing place data and matches the glTF placement. The GLB requires no network access or external images; no satellite imagery, sketch maps, or logos were copied and distributed.

Tests check file scope, loading through Three.js GLTFLoader, alignment of anchors with the ground, and preservation of schematic floor counts. They do not assess the actual exterior accuracy of schools, hosting authentication, or browser interaction. Site integration and deployment require separate verification.
