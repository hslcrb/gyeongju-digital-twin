# Gyeongju Central Market: north frontage on Hwarang-ro and the night-market entrance

[Source](GYEONGJU-CENTRAL-MARKET.ko.md) · English · [日本語](GYEONGJU-CENTRAL-MARKET.ja.md)

The mint-green fan-shaped arches and slender ribs, blue metal louvers, raised red Korean lettering, columns and shallow awning are separate Blender meshes. The “중앙야시장” sign and the public walking surface are separate meshes as well. The outdoor stalls and mural suggest the appearance of the approach; they do not represent an exact shop layout, interiors or private circulation.

![Blender Cycles rendering of the market's north elevation](../../renders/gyeongju-central-market-exterior.jpg)
![Blender Cycles rendering of the night-market entrance](../../renders/gyeongju-central-market-gate.jpg)

## What is verified and what is approximate

- [Gyeongju Cultural Tourism: Central Market](https://gyeongju.go.kr/tour/page.do?mnu_uid=4826) gives the address as 295 Geumseong-ro. The [city's public photograph](https://www.gyeongju.go.kr/upload/content/thumb/20200629/FE34D730E5024104B59B30C670B7032E.jpg) establishes the colors and the arch type. Its upload path dates to June 2020; it does not verify recent paintwork.
- The [2022 Gyeongju municipal news](https://www.gyeongju.go.kr/news/page.do?mnu_uid=1336&pageNo=1&pageOrder=0&pagePrvNxt=1&pageRef=0&parm_bod_uid=246931&parm_mnu_uid=0&srchBgpUid=-1&srchColumn=&srchEDate=9999-12-31&srchEnable=1&srchKeyword=&srchSDate=1960-12-31&step=258) separates the 75 m existing arcade on the north side of Hwarang-ro from the 90 m improvement project on the east side of Geumseong-ro. The model covers 62.4 m of the north frontage, not the full 75 m or the eastern 90 m.
- The [Gyeongju city magazine's night-market article](https://www.gyeongju.go.kr/webzine/GJstory/vol149/html/sub3-2.html) and [Korea Tourism Organization's accessible tourism page](https://access.visitkorea.or.kr/ms/detail.do?cotId=cc6715a7-13dc-4ea2-9ec7-f8be5600993b) establish the public entrance and direction of approach. Detailed sign materials and exact offsets are estimates from proportions.
- The site uses [OSM 477075259](https://www.openstreetmap.org/way/477075259) for the market parcel, [1414187048](https://www.openstreetmap.org/way/1414187048) for the north outline and [1167540438](https://www.openstreetmap.org/way/1167540438) for the public walkway. © [OpenStreetMap contributors / ODbL](https://www.openstreetmap.org/copyright). Model reference point: approximately 35.8445657°N, 129.2062394°E. Shop names, on-site photographs and downloaded textures are not embedded.

## Reproduction and verification

Only after the market GLB loads successfully do we omit duplicate wall and roof geometry from the city composite within the correction window `[-0.46113, -1.40388, -0.39811, -1.39560]`. The rule does not affect the neighboring ground or general roads. New walking pavement stands about 3.4 cm above the city surface. We checked 414 pavement vertices against the reference original. The Blender scene has 60 meshes and 34,139 triangles; the web GLB is about 569 KB. It is not a survey or operating guide.

```sh
blender -b --python-exit-code 1 -P scripts/build-central-market.py -- out/city-detail.blend out/central-market
npx --no-install gltfpack -i out/central-market/gyeongju-central-market-city-raw.glb -o assets/gyeongju-central-market-city.glb -cc -kn -ke -noq
node --test tests/gyeongju-central-market.test.mts
```

The editable Blender source imports `terrain/land` from the city working file. Backdrop across the street and studio props used for perspective renders are excluded from the GLB.
