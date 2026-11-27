# Cheonmachong, Daereungwon · The modern public entrance

The existing Daereungwon GLB showed only the Cheonmachong mound and the nearby walking paths. This addition depicts **the outer stone façade of the modern exhibition building** visible to visitors, not the site as it looked during the 1973 investigation. The original Cheonmachong mound, paths, other tombs and park assets remain unchanged.

- The [first photograph in the Korea Tourism Organization’s accessible tourism guide](https://access.visitkorea.or.kr/ms/detail.do?cotId=4d4046c2-28ea-4b82-b110-0ca59fd327a9) shows the flat stone top, outer columns, central pier, two dark openings, three panels bearing 天・馬・塚, and dark gray outdoor paving. [Gyeongju’s reopening record](https://gyeongju.go.kr/mayor/page.do?mnu_uid=1393&pageNo=295&pageOrder=0&pagePrvNxt=1&pageRef=0&parm_bod_uid=136831&parm_mnu_uid=1334&srchBgpUid=-1&srchColumn=&srchEDate=9999-12-31&srchEnable=1&srchKeyword=&srchSDate=1960-01-01&srchVoteType=-1&step=258) also confirms work on the modern entrance roof. The tourism guide’s accessibility notes support the existence of an entrance ramp.
- The two outer corners of the façade were identified visually in an [Esri public aerial tile at zoom 19](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/19/206171/450320); the width of about 5.31 m and its orientation were then mapped to world coordinates. The height, 2.67 m, approximates the proportions in the first frontal photograph. Image resolution, capture date, and uncertain site measurements make this unsuitable for construction or current visitor information.
- We made the stone columns, beam, subtle shadow breaks, short exterior threshold and stone paving as Blender meshes. The three characters were converted from font outlines into meshes. No original photograph is included as a texture or asset. The two dark openings end at **opaque exterior backing planes** about 1.15 m behind the façade. The interior, tunnels, exhibits, visitor flow, floor arrows, and temporary signage or equipment were not inferred.
- The paired Cycles renders show the same DSM and existing mound with the façade turned off and on. The height of the existing path on the right is unchanged. The existing city elevation tiles and the independent asset were combined, and spatial verification is specific to the current renderer. We directly decoded the compressed GLB, identified the two recessed backing planes and central pier, and found zero overlaps at vertical samples along the existing trail within the façade area. No broad projecting terrace or reconstruction of the neighboring paths was added.

![Existing mound and paths](../../renders/cheonmachong-portal-before.jpg)

![Blender Cycles verification from the same view with the façade added](../../renders/cheonmachong-portal-after.jpg)

## Geunhwa Girls’ Middle School field research

[Gyeongju’s public disaster and safety list](https://www.gyeongju.go.kr/rainfall/page.do?mnu_uid=2232) confirms a school field at 55 Seungsam 2-gil. A [public aerial tile](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/18/103055/225172) shows a broad earth-colored surface beside the main building. The capture date, surface finish, full field’s precise position, and alignment with the existing model anchor require separate verification. This portal release did not publish a new school field model. It does not cover interiors, access routes, security, or student information.

## Reproduction

    python scripts/derive-cheonmachong-portal.py data/cheonmachong-portal.json
    node scripts/unpack-world-glbs.mts out/portal city-detail.glb daereungwon-exterior.glb
    blender -b --python-exit-code 1 -P scripts/build-cheonmachong-portal.py -- \
      data/cheonmachong-portal.json out/portal/city-detail.glb out/portal/daereungwon-exterior.glb out/portal \
      /usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc
    npx --no-install gltfpack -i out/portal/cheonmachong-portal-raw.glb \
      -o assets/cheonmachong-portal.glb -cc -vpf -vn 12 -kn -km -ke
    node --test tests/cheonmachong-portal.test.mts

### An older mound obscured the front only in the web viewer

Unlike the standalone Blender render, the first browser integration placed the old city mound proxy about 0.8 m in front of the stone columns, concealing the façade. We found this by ray-testing three real GLBs along the centerline of the local camera view. We initially tried cutting away the mesh just in front of the entrance, only when **both** the new façade and the verified Daereungwon mound were loaded. That exposed a rectangular cross-section in the browser. We welded vertices in the hash-pinned city mesh by position and compared 52 connected components, confirming that adjacent components did not overlap this particular approximate mound (about 53.6 × 53.5 m). Only the geometry within that component’s boundary is masked. The detailed mound, city terrain, other paths and tombs are untouched. If the new layer fails to load, the old city proxy remains visible.
