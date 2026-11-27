# 甘浦港と松台末海岸の詳細化

[原文](GAMPO.ko.md) · [English](GAMPO.en.md) · 日本語

市全域モデルは変更していない。既存の甘浦港の選択地点周辺、約2.38 km × 2.25 kmを別のBlender原本とGLBにした。このブランチはアセット案のみで、ビューアーへの接続や本番配信は行わない。

## 収録範囲

| 項目 | 実装 | 限界 |
| --- | --- | --- |
| 陸と海 | 約4.29 kmの公開OSM海岸線と港湾の入江に沿い、地図の線形で地形を切り分けた | 潮汐、水深、海図データではない |
| 標高 | 市全域の250 mグリッドではなく、Copernicus DSMを25 m間隔で再標本化。グリッドで描画用三角形と道路が一致 | 元資料は約30 m。間隔を狭めても元資料の精度は上がらず、樹冠や建物を含む場合がある |
| 防波堤 | 甘浦と隣接する尺沙の地図ポリゴン7個 | 高さ・材質は近似。運用情報なし |
| 道路 | 幹線・地域道路・サービス道路などの切り出し247区間を地形に沿わせた | 幅・中心線は可視化用で、実際の車線標示や通行方向ではない |
| 建物 | 地図にある輪郭63件。階数があれば使用 | 高さ・屋根・材質は近似、内部なし。地図にない外形は推定しない |
| 松台末灯台 | 公開位置、切妻屋根、石塔風の輪郭 | 港の防波堤灯台とは別。高さ・方位・外装は近似で、灯質・運用・内部は再現しない |

地図写真、映像、商用地図タイル、施設の運用データは含めない。検証レンダーは編集可能なBlenderモデルで生成しており、現地写真ではない。

## 出典と権利

- [OpenStreetMap contributors / ODbL 1.0](https://www.openstreetmap.org/copyright)。2026-11-26 KSTに[地図APIの範囲](https://api.openstreetmap.org/api/0.6/map?bbox=129.487,35.794,129.516,35.817)を取得。対象フィーチャー、元URL、SHA-256は別のODbLスナップショット data/gampo-osm.odbl.json.gz に保存した。外部提供では地図クレジットにリンクし、ODbLに沿ってスナップショットにもアクセスできるようにする。
- [Copernicus DEM GLO-30配布](https://registry.opendata.aws/copernicus-dem/) · [利用許諾](https://documentation.dataspace.copernicus.eu/APIs/SentinelHub/Data/DEM/resources/license/License-COPDEM-30.pdf)。E129/N35タイルのサンプル、元URL、SHA-256は data/gampo-dsm.json.gz に保存。地図データとライセンスを混ぜないよう分離している。
- [慶州市の甘浦港・松台末案内](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4742) · [慶州市の松台末灯台](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4862) · [海洋教育ポータルの外観説明](https://www.ilovesea.or.kr/culture/culturemap/detail.do?ca01code=160417200049)。地図名、立地、灯台の輪郭を照合するために使用。元写真も案内図も再配布していない。

produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.

## 再生成

```sh
npm ci
python -m pip install shapely==2.1.2
# 원본 XML과 GeoTIFF를 다시 구한 경우만 numpy, Pillow와 함께 실행:
# python scripts/prepare-gampo.py ../gampo-osm.xml ../gampo-dem.tif data
mkdir -p out/gampo
python scripts/geometry-gampo.py data out/gampo/geometry.json.gz
blender -b --factory-startup --python-exit-code 1 --python scripts/build-gampo.py -- out/gampo/geometry.json.gz out/gampo --render
cp out/gampo/gampo.blend models/
npx --no-install gltfpack -i out/gampo/gampo.glb -o assets/gampo.glb -cc -vpf -vn 12 -kn -km
npm test
```

取得済みスナップショットを使えば、モデルの再生成自体に外部サーバーは不要。編集版はBlender 4.3.2で作成し、ウェブ版は既存のMeshopt読み込み経路を使う。Dracoは不要。

## ビューアー接続の条件

- 全域モデルと同じ原点：経度129.211°、緯度35.832°。MX=111320×cos(35.832°)、MY=111132。Blenderは東+X、北+Y、上+Z、1単位=1 km。Three.jsは東+X、北−Z、上+Y、標高を2倍に強調する。
- 詳細GLBの範囲はx 25..27.375、z 1.75..4.0。既存の甘浦港ボタンのx=26.3714、z=2.9117を含む。詳細シーンの端は地理的境界ではない。
- 広域地形の粗い標高で詳細地形が隠れないよう、二つのシーンを重ねない。この場所を選択した場合にだけ同一オリジン・同じ認証経路で詳細GLBを遅延読み込みし、ほかの場所や全域表示では元のシーンを出す。
- 認証切れやダウンロード失敗時は元のシーンを維持する。選択が変わった後に遅れて届いたモデルが別地点を覆わないようにする。ブラウザー切替とAccessは統合ブランチで別途確認する。

## 検証記録

初期レンダーでは道路を補間DSM上に個別に載せたため、斜面で一部の線が途切れた。25 mグリッドで実際に生成した陸地三角形と道路を交差させ、三角形の平面から高さを求めるように変更した。同じカメラで再描画し、幹線と海岸道路がつながるのを確認した。単純に高さのオフセットを増やす方法は採らなかった。

- [Blender検証レンダー](../../renders/previews/gampo-preview.jpg)：1400 × 1050、昼景。隣接する尺沙の防波堤の一部まで見える。
- GLB：gltfpack 0.25.0、263,024 B、18メッシュ、32,653三角形、外部テクスチャ0。SHA-256: 1237486e589131797c4772a4414dcada024904501498e5b1ae3bebf23d688933。
- Three.js GLTFLoaderとMeshoptDecoderで実ファイルをデコードし、軸と範囲を検算した。ビルドと本番ブラウザーの経路はコントローラー統合後に別途検証する。
