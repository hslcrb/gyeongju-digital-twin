# 慶州市街地から甘浦港まで：中間の接続軸

[原文](GAMPO-CORRIDOR.ko.md) · [English](GAMPO-CORRIDOR.en.md) · 日本語

[Blender全体鳥瞰](../../renders/previews/gampo-corridor-preview.jpg)は、皇理団キル付近から市街地の道路、山地と集落、東海岸と甘浦港付近までをつなぐ一つの**地図可視化**である。既存の広域地形に重ねるもので、甘浦港の近景モデルは置き換えない。このブランチ自体はビューアーやドメインを変更しない。

## 確認したこと

- 115のOSM道路区間が所定の出発点と到着点の間で直接つながる。地図座標上の総延長は38,245 m。そのうち34,280 mは[OSM国道4号線リレーション10727386](https://www.openstreetmap.org/relation/10727386)バージョン225のwayメンバーと確認した。国道らしいタグや幹線という理由で推定したものではない。
- 親の市域データだけでは東側の端が港の基準点から741 m離れた。[東側に限定した道路抽出](https://api.openstreetmap.org/api/0.6/map?bbox=129.475,35.777,129.516,35.807)を補い、同じ出典からwayのタグとノードを検算した。接続部の色は国道リレーションのメンバーと別。同じ国道番号でもリレーション外の区間は証拠にしなかった。
- 親スナップショットの線形と新しい座標から候補を探し、現行OSM APIで採用wayのノード配列を取得した。接合は座標と実際のOSMノードIDの双方が一致するか確認する。交差して見える線は勝手につながず、末端間に直線を補わない。既存名所ピンは実際の両端からそれぞれ32.8 m、38.2 m離れる。次表で端点と名所を区別する。
- *市街地・港との接続（青緑）、リレーションで確認した国道表面（橙）、bridgeタグの区間（黄）*を分けた。橋梁20は*地図上のway区間数*で、実橋20基ではない。幅・高さは読みやすさのためで実測ではない。
- 吐含山トンネルはOSM way 794806129の地図上の片方向区間。地表道路として描かず、両端に紫の輪だけを置いた。鳥瞰で輪の間が空くのは意図的で、地図のノード列は内部もつながる。断面、内部、地下標高、入口の運用は作っていない。
- 新渓里、範谷里、獐項里、於日里、文武大王面、八助里、田村里、甘浦邑の8地名点に別の輪を置いた。行政境界や建物・施設位置ではない。

| 地図上の端点 | OSM way・node | 経度・緯度（OSMノード） | 慶州シーンX / 北方向 m |
| --- | --- | --- | --- |
| 市街地・皇理団キル付近 | [1481128761](https://www.openstreetmap.org/way/1481128761) / [13584911878](https://www.openstreetmap.org/node/13584911878) | 129.210011°E, 35.8361113°N | −89.3 / 456.9 |
| 甘浦港付近 | [1160838188](https://www.openstreetmap.org/way/1160838188) / [10796841922](https://www.openstreetmap.org/node/10796841922) | 129.5027833°E, 35.8058594°N | 26333.8 / −2905.1 |

**経路、通行方向、所要時間、現在のアクセス、工事・災害時の迂回、道路寸法・標識、制限速度、安全を案内するものではない。** グラフは地図上のつながりを選んで表示するだけで、一方通行や右左折制限は解かない。現地では最新の公式案内を使用する。途中の全建物・集落・土地の復元でもない。

## 出典とライセンス

- [OpenStreetMap / ODbL 1.0](https://www.openstreetmap.org/copyright)：親のGeofabrik 2026-11-23スナップショット、2026-11-26 KSTに取得した国道4号線リレーションと東側の地図・way応答、[Overpass照会](https://overpass.kumi.systems/api/interpreter)の地名点。Overpassのデータ時刻 **2026-06-01 08:52:28 UTC** は地名点だけに適用し、11月の現況とは解釈しない。加工地図・ODbL 1.0・元データのチェックサムは data/gampo-corridor-osm.odbl.json.gz に収録。提供時はOSMクレジットと加工ODbLデータへのアクセスを併記する。
- [Copernicus DEM GLO-30](https://registry.opendata.aws/copernicus-dem/)は広域モデルの250 m標本を再利用し、地形表示高に合わせた。別の標高・水深や橋面の実測はない。DEMとODbLスナップショットは混ぜて配布しない。
- [慶州市の国道4号線慶州–甘浦区間供用公告](https://www.gyeongju.go.kr/open_content/ko/page.do?mnu_uid=423&pageNo=832&pageOrder=0&pagePrvNxt=1&pageRef=0&parm_bod_uid=74167&parm_mnu_uid=0&srchBgpUid=-1&srchColumn=&srchEDate=9999-12-31&srchEnable=1&srchSDate=1960-01-01&srchKeyword=&srchOrder=&srchVoteType=1&step=258)と[慶州市文武大王面](https://gyeongju.go.kr/village/yangbuk/page.do?mnu_uid=447)で地域関係を照合。市の地図・写真原本、第三者資料は転載しない。

produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.

## 再現と検証

```sh
# 이미 저장된 두 입력 스냅샷을 사용. Blender 4.3.2와 저장소 lockfile 기준.
npm ci
mkdir -p out/corridor
blender -b --factory-startup --python-exit-code 1 --python scripts/build-gampo-corridor.py -- data out/corridor --render
cp out/corridor/gampo-corridor.blend models/
npx --no-install gltfpack -i out/corridor/gampo-corridor.glb -o assets/gampo-corridor.glb -cc -vpf -vn 12 -kn -km
npm test
```

原資料を再取得するときはOSM relation/10727386.json、上記範囲の東側map XML、scripts/gampo-corridor-places.overpassの結果、基準data/gyeongju-scene.json.gzが必要。prepare-gampo-corridor.pyに基準シーン・リレーションJSON・東側XMLだけを渡すと、メタデータが必要なway IDのCSVが返る。[OSM ways.json](https://wiki.openstreetmap.org/wiki/API_v0.6#Multi_fetch:_GET_/api/0.6/[nodes%7Cways%7Crelations]?#multi_fetch)で取得し、同じ3パスの後に出力フォルダー、Overpass JSON、ways JSONを足すとスナップショットを作れる。リレーション・ノード照合が失敗すれば架空の接続を補わず停止する。

- Blender鳥瞰1600×900を目視：東へ続く表面道路、既存DSMの山地、空白のトンネルと両端の紫色を確認。
- 実ファイル：gltfpack 0.25.0 / 48,848 B / 15メッシュ・4,138三角形 / SHA-256 e573c07aacd256617551eb223649ddbbb1c2bb4a8d8e00aee23f5d9dccef29ee。
- Three.js 0.180.0のGLTFLoader + MeshoptDecoderで直接デコードし、入力チェーンの全ノードと座標の接続を検算した。初回ロードと選択はビューアー統合時に確認する。

## ビューアー組み立て条件

Blender/GLBの座標、水平縮尺、標高2倍は広域モデルと同じ。Three.jsは東+X、北−Z、上+Yで1単位=1 km。既存の広域地形と同じ高さ補間式を使う。GLBは**広域モデルに追加**し、既存地面を交換しない。描画用地形は含まない。有効時のみ同じオリジン・Access付きアドレスから読み込み、別地点では隠す。画像の切り出し地形はBlender鳥瞰専用である。
