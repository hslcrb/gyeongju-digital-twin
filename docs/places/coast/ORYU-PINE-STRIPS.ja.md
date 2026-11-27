# 甘浦・梧柳コアラ海水浴場：砂浜の裏にある二つの松林

[原文](ORYU-PINE-STRIPS.ko.md) · [English](ORYU-PINE-STRIPS.en.md) · 日本語

既存の gampo-nature-coast が砂浜・濡れた砂・水際を担当します。今回は**中央部の陸側にあり、間が開けている細長い松林2区画**だけを独立アセットにしました。従来の松サンプルは編集原本のレンダー用で、ウェブには書き出していませんでした。全域森林の24m被覆セルを調べ、既存林との重複も避けました。他の海浜・施設、土地へのアクセス情報、既存地形、海岸線、波、泡は変更していません。

![砂浜から見た松林の Cycles レンダー](../../renders/oryu-pine-edge.jpg)

## 根拠と範囲

- [慶州市文化観光](https://www.gyeongju.go.kr/tour/page.do?cmd=2&con_uid=260&mnu_uid=4715)と[韓国観光公社のバリアフリー観光情報](https://access.visitkorea.or.kr/ms/detail.do?cotId=8421f6a9-0d35-452b-8287-b7b28c0c7ec1)で、砂浜の背後に松林があることを確認しました。[慶州市の公開現地写真](https://www.gyeongju.go.kr/gyeongjuimage/page.do?cmd=2&con_uid=655&mnu_uid=2435&pageNo=4)と[Esri World Imagery](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer)のレベル18で、海浜に接する不規則な細い樹冠2区画とその隙間を比較しました。原写真・タイルは配布物や材質に含めません。
- [OSM 569372453 砂浜](https://www.openstreetmap.org/way/569372453)、[1499100794 公営駐車場](https://www.openstreetmap.org/way/1499100794)、[1499100796 管理用道路](https://www.openstreetmap.org/way/1499100796)を公開資料に重ね、樹木の**中心**をそれらから外しました。© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL。ESA WorldCover 由来の全域森林の既存セルから5m以内の候補中心も除外しました。
- 航空画像での輪郭は約**1,462m²と1,229m²**。視覚的な樹冠のおおよその範囲で、公式な境界や面積、現地測量ではありません。二つの林の隙間をまたぐ植栽列は設けていません。個体数、樹齢・高さ、正確な樹種、現在の風は未確認です。海風で非対称に育つ松の印象を再現しました。
- 個別の根元43か所（北23、南20）の幹に曲がった枝を付けました。根と葉は同じ固定座標を使用。アルファカード、ビルボード、距離で別の木への切り替えは使わず、色違いの**実メッシュの針葉リボン**を使用します。視認性のため針葉1枚の幅を誇張しています。比較レンダーの海は固定の周辺面で、アプリの波・泡を再現するものでも波高・潮位・水深を示すものでもありません。風で形成された砂丘の正確な地形は追加していません。

## 接合と再現

- ワールド1単位＝1km、x は東、y は高さ、−z は北。基準 [26.918, 0, 1.215]。実際の配信用アプリの Terrain_GampoNature_북부 に下向きのレイを当て、各樹木を接地させました。現地の実測標高ではありません。
- 既存の地形・水・シェーダーへのマスク追加0、変更0。ウェブ統合用 GLB には樹皮と葉それぞれ43グループがあり、編集用 Blender には比較地形・カメラ・照明も含みます。配布 GLB に既存の海浜や水は重複収録していません。
- [二つの松林の代表地点](../../../data/oryu-pine-stand.json)と既存海岸 GLB を `node scripts/sample-oryu-pine-ground.ts out/oryu-pine-ground.json` でサンプリングし、`blender -b --python-exit-code 1 -P scripts/build-oryu-pines.py -- out/oryu-pine-ground.json out/oryu` で作ります。`scripts/export-oryu-pines-web.py` は同じ木・根・枝と葉束の中心を維持して近景の針葉束の一部を減らします。gltfpack のオプションは `-cc -kn -km -ke -vpf -vn 8`。`node --test tests/oryu-pine-strips.test.mts` で実際の Three.js/Meshopt の読み込み、座標、接地、透明板を使わないことを検査します。
- ウェブ全域森林の置換は不要です。フォーカスは位置 JSON の lookWorld と cameraWorld を使います。

![二つの松林とその隙間の Cycles レンダー](../../renders/oryu-pine-canopy.jpg)
