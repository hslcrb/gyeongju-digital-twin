# 感恩寺跡の東・西三層石塔と公開歩道

[原文](GAMEUNSA-PAGODAS.ko.md) · [English](GAMEUNSA-PAGODAS.en.md) · 日本語

[国家遺産庁の国宝案内](https://www.heritage.go.kr/heri/cul/culSelectDetail.do?VdkVgwKey=11%2C01120000%2C37&pageNo=1_1_1_0)、[国史編纂委員会の全景](https://contents.history.go.kr/mobile/kc/view.do?code=kc_age_10&levelId=kc_r100040)、[韓国観光公社の外観資料](https://english.visitkorea.or.kr/svc/whereToGo/locIntrdn/rgnContentsView.do?vcontsId=109484)で、二基の石塔、石の基壇、外側の保護柵を確認した。西塔は[同塔の表面亀裂に関する研究](https://data.kigam.re.kr/ieg/cmmn/downloadFile.do?fileName=G170405.PDF)にある13.4 mを採用した。東塔は見た目を比較するため同じ高さに近似したもので、各塔の実測再現ではない。写真は再配布しない。

![感恩寺跡の二基の塔と地形に合わせた歩道のBlender Cyclesレンダー](../../renders/gameunsa-pagodas.jpg)

- [東塔 6218931187](https://www.openstreetmap.org/node/6218931187)、[西塔 7396521298](https://www.openstreetmap.org/node/7396521298)、[感恩寺跡の境界 137066472](https://www.openstreetmap.org/way/137066472)を配置の基準にした。地図上の二点間は約37.9 m。低い二重基壇、塔身石の目地、各層の軒と五段の受け、相輪部の金属製の擦柱のシルエットは実体のあるメッシュである。目地・幅・柵は写真に基づく近似であり、部材の悉皆調査によるものではない。
- 広域DSMのままでは基壇が埋まるため、二基の周囲135 × 135 mのみを30 m DEMから作り直した。3 mセルはメッシュ間隔であって原データの解像度ではない。外周側30 mで既存の高さになじませ、基壇から約7 mの範囲に小さな段を設けて角が浮かないようにした。この段は描画上の補正であり、現地の段差の実測値ではない。方形の地面の色差も縁でなじませた。
- 周囲の四本のOSM歩道は、補正範囲内の区間だけを地表に載せた。既存の一般道路は残した。写真や地図で確認できない金堂・講堂・埋葬施設・地下空間は再現していない。運営や立ち入りの案内ではない。

© OpenStreetMap contributors、[ODbL](https://www.openstreetmap.org/copyright)。[Copernicus DEM GLO-30](https://registry.opendata.aws/copernicus-dem/)の公開N35E129タイルをサンプリングし、入力二ファイルのSHAをデータに記録した。

```sh
python scripts/prepare-gameunsa-pagodas.py out/gameunsa.osm out/dem-N35E129.tif data/gyeongju-scene.json.gz data/gameunsa-pagodas.odbl.json
blender -b --python-exit-code 1 -P scripts/build-gameunsa-pagodas.py -- data/gameunsa-pagodas.odbl.json out/gameunsa
npx --no-install gltfpack -i out/gameunsa/gameunsa-pagodas.raw.glb -o assets/gameunsa-pagodas.glb -cc -kn -km -ke -noq
node --test tests/gameunsa-pagodas.test.mts
```
