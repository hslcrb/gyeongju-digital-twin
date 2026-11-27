# Geunhwa Girls’ Middle School main building exterior · 2026-11-26

[Source](GEUNHWA-MIDDLE-EXTERIOR.ko.md) · English · [日本語](GEUNHWA-MIDDLE-EXTERIOR.ja.md)

## Why we selected the photograph

At first we only knew the middle and high schools shared a site, so the viewer's detail button pointed to their shared marker. The exterior work first distinguished the schools. A [2023 Catholic Times on-site report](https://www1.catholictimes.org/article/article_view.php?aid=378439&params=page%3D4%26acid%3D935) has different captions for the middle- and high-school views. Its image server was inaccessible here, so we opened the middle-school photo in the [Catholic Good News archive of the same report](https://home.catholic.or.kr/pdsm/bbs_view.asp?Page=4&id=191462&menu=4826&num=71). These are one reporting source and not two independent angles. The [official religious institution directory](https://m.catholic.or.kr/web/addr/catholicInfo.asp?code=201004063&gubun=10) and existing education data were location references only.

The [provincial council's supplementary education budget](https://council.gb.go.kr/kr/bill/download?acode_sch=&bill_sch=&edate=&flag=&keyword=&page=10&pcode_proposal=&pcode_sch=&proc_sch=&prop_sch=&sdate=&search_code=&uid=1B93DF2A5DCCC5DF5CD27EC708DE42AA) lists the school for exterior-wall work. This does not prove all 2026 main-building finishes remain as in 2023 or that the photographed building is the one slated for work. Photo resolution is 284×189; true dimensions, rear, bearing and glass reflectivity are unknown.

## Photo evidence and modeling

| Cue | Blender treatment | Limits |
| --- | --- | --- |
| Long light surface and blue ribbon windows | Ivory horizontal panels and pale blue windows fit at separate heights and depths; modeled sills and vertical mullions. | Bay spacing, length and glass transmission are approximate. |
| Rising red ribs and thick brick volume to the left | Brick elements project in front of the ribbon window; left brick mass and small windows are separate. | Brick colors and mortar dimensions are not measured. |
| Tall square central brick clock section and large gridded window | Separate clock face, window grid and parapet. | The displayed time is decorative and not related to the real clock. |
| Right teal vertical window and lower gabled roof | Segmented glazing by floor and a sloped exterior glazed roof. | Unseen interiors were omitted; the façade below the roof is closed. |

Instead of texturing a box with a photo, we grouped actual Blender walls, openings, frames and projections. Initial renders showed too little mass on the left and a clock normal that could face away on the web. We enlarged the left as a separate volume, rendered two angles and corrected the clock-facing direction. The photo is not embedded or redistributed. The background and rear are documented approximations. Access routes, on-site circulation, interiors, student information, operations and security facilities were not included.

![Blender front render of the middle school’s ribbon windows and red posts](../../renders/geunhwa-middle-exterior.jpg)

![Close-up of the clock and teal window](../../renders/geunhwa-middle-exterior-detail.jpg)

## Web integration and verification

The existing Geunhwa Girls’ Middle School button is unchanged. Startup still requests only the regional GLB. Selecting the school fetches a same-origin detail GLB and frames it from close to the photo angle. Returning from another place uses the cached download. A build without the file falls back to the existing school marker and changes the label accordingly. The original site anchor is retained; floor-plan orientation and exact site placement are estimated. This exterior is for viewing, not navigating the campus.

- Output: 289,448-byte GLB, 55 meshes, 24,419 triangles, zero external images. The current regional and shared education GLBs and Cloudflare Access settings are unchanged.
- Incremental verification: the new test first failed without the model. Once built, the actual file was read through Three.js Meshopt and checked for the original anchor, elevation and all five facade groups. Original tests still check the shared education asset’s metadata and coordinates.
- Actual builds in Chromium at 1280×850 and 390×844 verify no initial download, first request on school selection, status, caching after another school, and return to overview. Protected production sessions are separate.

## Regeneration

```sh
blender -b --python scripts/geunhwa-middle-exterior.py -- /tmp/geunhwa --render
npx --no-install gltfpack -i /tmp/geunhwa/geunhwa-middle-exterior-raw.glb \
  -o assets/geunhwa-middle-exterior.glb -cc -vpf -vn 12 -kn -km
npm test
npm run build
```

Editable source: `models/geunhwa-middle-exterior.blend`. Editing uses local meters; world coordinates and scale are applied at export only.

## Second exterior pass

We compared the original rendering to the same middle-school photo. The silhouette and world anchor stay fixed so the building reads the same from afar; four additions improve close views.

- **Ribbon windows:** upper frames, mullions and projecting sills in front of existing glazing, with shallow horizontal ledges on the red posts. Real sections receive light rather than a flat texture.
- **Central clock and teal window:** raised clock rim, brick surrounds and lintels above and below, and vertical/horizontal teal glazing splits. The clock display and detail dimensions are decorative estimates.
- **Exterior edge:** simple meshes express contrast between the dark low stone edge and planting in front. Length, position and species are approximations, not actual access infrastructure.
- **Scope:** improves the public exterior visible in the 2023 photograph only. No rear or interior detail, actual campus routes, or security information. The source photograph is not in the model.

Both baseline and candidate were read through the same Three.js Meshopt loader. GLB 289,448 → 371,896 bytes, meshes 55 → 69, triangles 24,419 → 30,423. The checks find all four new groups while retaining local placement and original architecture. The new check failed as intended on the old file and passed on the candidate. This does not test browser load timings or production deployment.

## Official lead photo comparison: V-shaped exterior trim in one right window bay

On the [official school homepage](https://school.gyo6.net/geunhwams/main.do), the [lead image (420×625)](https://school.gyo6.net/upload/ad/schl/geunhwams/widg/img_0c0avc725=dbve6=42v0e=a5v0e=77bave2advd9bb_v2906.png) shows the same square clock tower, blue vertical window and bright ribbon window. We verified the photo is posted but it has no stated capture date. Compared with the 2023 Catholic Times angle, a white **V** can be seen in one bay between right-side brick columns, running from both upper sides down to the center. The bay below is partly obscured by plants and was not added. Material, structural function and exact specifications are unknown, so this is not identified as seismic reinforcement.

The [school's official address](https://school.gyo6.net/geunhwams/lm/location/locationMapView.do?mi=124792), 55 Seungsam 2-gil, and [public Esri World Imagery tile](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/18/103055/225172) corroborate the large rectangular roof mass and repeating window-strip region. Overhead imagery cannot measure the V position or angle. We therefore kept the world anchor, roof, windows, walls and ground fixed, adding only two solid sections about 0.14 m wide to the far-right front bay. No pieces behind glass or on other floors, campus interior, field or access features. No school logos, slogans, photographs or imagery pixels were packaged.

- Separate editable Blender collection: 13_EastRibbonPublicChevron. The existing window silhouette and normals are unchanged; the matte ivory V can be edited independently.
- Meshopt uses the same flags as above. One mesh / 24 triangles was added to 69 meshes / 30,423 triangles. Node rays hit both light pieces and the bottom vertex and verify no protrusions above, below, or to the left. The earlier asset fails the new check; this asset passes. Setting GEUNHWA_BASELINE_GLB to the old GLB's absolute path also compares names, triangle counts and world vertex sets of the 69 original meshes, plus the outer bounds.
- [Full front](../../renders/geunhwa-public-chevron-facade.jpg) and [white trim close-up](../../renders/geunhwa-public-chevron-detail.jpg) are actual Blender Cycles, while [actual Chromium](../../renders/geunhwa-public-chevron-browser.jpg) checks the existing detail URL and selection cache.

We decoded all 69 existing meshes in world coordinates and compared names, index counts and geometry fingerprints. They are identical in the new file once the single V mesh is excluded. For an assembly that already includes the school, use only the [separate editable V mesh](../../../models/geunhwa-public-chevron.blend) to avoid a duplicate main building. The full web GLB is a narrow addition to its existing shell, not a new independent building.
