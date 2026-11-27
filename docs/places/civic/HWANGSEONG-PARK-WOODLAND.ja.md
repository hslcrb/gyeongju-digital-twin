# 開発記録：皇城公園の既存松林と公開散策路

[原文](HWANGSEONG-PARK-WOODLAND.ko.md) · [English](HWANGSEONG-PARK-WOODLAND.en.md) · 日本語

![既存の松林と公開散策路の Cycles レンダー](../../renders/hwangseong-park-overview.jpg)

[分岐](../../renders/hwangseong-park-walk.jpg)・[松葉の接写](../../renders/hwangseong-park-needles.jpg)・[実ブラウザー](../../renders/hwangseong-park-browser-desktop.jpg)・[390px](../../renders/hwangseong-park-browser-mobile.jpg)・[遠景](../../renders/hwangseong-park-browser-far.jpg)・[林道の目線](../../renders/hwangseong-park-browser-trail.jpg)

慶州市街の皇城公園で、**既存松林と混合樹冠がつながる公開区間の一部、散策路、実際の分岐点**を追加しました。運動場、芸術の殿堂、図書館、銅像、運営・付帯施設、新設の都市風道林の全域は対象外です。

## 公開資料を Blender 地形に合わせる

- [市の夏の写真・解説](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4690)、[皇城公園観光案内](https://search.gyeongju.go.kr/tour/page.do?area_uid=105&cmd=2&code_uid=1010&listType=&mnu_uid=2296&sortKwd=&srchKwd=)、[市の公園整備計画図の配置・航空資料](https://www.g2b.go.kr/pn/pnp/pnpe/UntyAtchFile/downloadFile.do?bidPbancNo=R26BK01352612&bidPbancOrd=000&fileSeq=3&fileType=&prcmBsneSeCd=05)、[韓国観光公社の公開案内](https://access.visitkorea.or.kr/ms/detail.do?cotId=cc2b4c6a-389f-4247-afba-e6f41268cf4b)を照合しました。茂った古いマツ、混じる落葉樹、道端の低いジャノヒゲを写真から読み取りました。施設全体や[2026年の都市風道林事業](https://www.gyeongju.go.kr/mayor/page.do?mnu_uid=1413&parm_bod_uid=318683&parm_mnu_uid=1334&step=258)の造成区間は再現していません。
- [OSM 皇城公園545261145](https://www.openstreetmap.org/way/545261145)と[Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9)レベル18から樹冠6区画・約3.02 haを読み取りました。園外、道路、建物底面、運動場、銅像周辺は除外しました。公開散策路5本は合計約422.5 m。[535902975](https://www.openstreetmap.org/way/535902975)の地図に記録されたアスファルトは維持し、他の未表記の路面は土・締め固めた道として視覚的に近似しました。[535888361](https://www.openstreetmap.org/way/535888361)との実際の公開分岐だけを表現しました。幅と表面色は実測ではありません。© OpenStreetMap contributors、ODbL 1.0。元写真や航空タイルは収録していません。
- 既存の地域 DSM GLB を直接解凍したゲーム内標高に合わせました。近い作業面から市民運動場の外周まで約119.9 m、芸術の殿堂の本体まで約683.4 mです。既存の地形、道路、運動場、芸術の殿堂は編集・切り取りしていません。

## 樹木と下層草本

混合林にマツ型335本、広葉樹24本を代表配置し、既知の道は空けました。実際の幹の位置、樹種、樹齢は示しません。74バッチの近遠は根元と姿勢を保ち、遠景の開いた枝と葉群から、近景のつながる幹、樹皮の陰影、実形状の針葉・広葉へ切り替えます。球の塊やカメラに向く画像ではありません。道端の草本507株は市の夏写真の色を用いた**8月の季節例**と明記し、現時点の開花や実際の植栽範囲は示しません。

正常に取り付けた後だけ6区画内の重複する広域 ESA 植生を除き、失敗時は広域層をそのまま表示します。低ポリ樹冠は約780 m、小さな花・葉群は約170 mまで。その先も同じ林床の色と境界を保ちます。バッチごとに距離を変え、6 mの移行域で一斉切替を防ぎます。近景・遠景の行列は同じです。

GLB は1,360,544 B、画像テクスチャなし。色と法線だけを正規化8ビットにし、位置と近遠行列は維持して Meshopt 圧縮しました。3テストで公園範囲、道路表記、他施設との非重複、866の根元と近遠行列、マスク境界を確認しました。同じ地域 GLB と新アセットでローカル Chromium のデスクトップと幅390pxを開き、無関係な詳細は検証から外しました。820pxの分岐画面は OSM 交点の22 m手前、実経路の1.92 m上です。詳細／簡易バッチは分岐9/65、デスクトップ・390px松林0/74、遠方0/60、市全域0/0。実 ESA を有効にして本モデルだけを遮断すると38,293本相当、成功時だけ38,292本でした。現地の本数、実配布、現地アクセス、FPS の確認ではありません。

## 再現

```sh
node scripts/extract-hwangseong-park-terrain.ts /path/to/gyeongju.glb raw/regional.json
PYTHONPATH=/path/to/shapely python scripts/extract-hwangseong-park.py /path/to/site.osm data/gyeongju-civic-stadium-exterior.json data/gyeongju-arts-center-exterior.json data/hwangseong-park-woodland.odbl.json
BLENDER_VENDOR=/path/to/blender-compatible-shapely blender -b -t 14 --python-exit-code 1 --python scripts/build-hwangseong-park.py -- data/hwangseong-park-woodland.odbl.json raw/regional.json models --render
node scripts/pack-hwangseong-park.mts models/hwangseong-park-woodland.raw.glb assets/hwangseong-park-woodland.glb
node --test tests/hwangseong-park-woodland.test.mjs
```
