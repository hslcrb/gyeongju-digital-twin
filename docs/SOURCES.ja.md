# 元データとビルドの再現

| 資料 | 用途と制約 |
| --- | --- |
| [国家空間情報ポータルの元データに基づく市・郡・区のGeoJSON](https://github.com/KnellBalm/kr-admin-geojson) | `SIG_CD=47130`。2023-07-29公開の元データをWGS84に加工し、0.0005°で一般化したもの。海上管轄の境界は新たに推定していない。 |
| [Copernicus DEM GLO-30](https://doi.org/10.5270/ESA-c5d3d65) · [公開配布](https://registry.opendata.aws/copernicus-dem/) | 北緯35°/36°、東経128°/129°の1°タイル4枚。約30mの元データを表示用に250m間隔で再サンプリング。DSMなので樹冠や建物が含まれる場合がある。標高を2倍に強調するのは可視化上のみ。 |
| [Geofabrik 韓国OSM](https://download.geofabrik.de/asia/south-korea.html) · [OpenStreetMapの著作権](https://www.openstreetmap.org/copyright) | 2026-11-23 21:21:17 UTC、レプリケーション番号4502。慶州広域の道路・鉄道、皇理団通りの建物外形と路地、普門湖の水域、各地点の位置。© OpenStreetMap contributors。基盤データはODbL。元のPBFは含まない。 |
| [慶州市の皇理団通り案内図](https://www.gyeongju.go.kr/hwangridan/images/gj_map_kor.pdf) · [慶州市の歴史遺跡解説](https://gyeongju.go.kr/tour/page.do?mnu_uid=4729) | 移動経路、遺跡同士の位置関係、外観の特徴を照合した。写真とPDFをモデルのテクスチャとして再配布していない。 |
| [韓国道路公社の料金所](https://ex.co.kr/portal/biz/bbs/layout8/selectBoardList.do?bbsId=BBSMSTR_000000000691) · [料金所画像データ](https://www.data.go.kr/data/15108338/fileData.do) · [外観の報道写真](https://www.kukinews.com/article/view/kuk202510280041) | 慶州料金所と慶州ICを区別した。OSMの料金所ノードと連絡路を使い、瓦屋根の門の輪郭を確認した。現況写真から読み取れない寸法や車線標識は再現していない。 |

produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.

## 同じ入力から元モデルとウェブ用アセットを再構築する

`data/gyeongju-scene.json.gz`は地形の標本、道路線形、建物の外形、市境、地点の一覧を一つの座標系にまとめた作業時点のスナップショット。アプリはこのデータを直接読み込まず、パッキング済みGLBだけを読む。地点資料のリンクと選定は`scripts/places-source.json`に収録されている。作業スナップショットを使う場合は、全国分のDEM/PBFを再ダウンロードしない。

```sh
npm ci
# Blender 4.3.2が使うPython ABIと互換性のあるShapely 2.1.2で実行する。
# システム以外の場所にインストールした場合はBLENDER_VENDORにそのパスを指定する。
blender -b --factory-startup --python-exit-code 1 --python scripts/model.py -- data/gyeongju-scene.json.gz out --render
mkdir -p models
cp out/gyeongju.blend models/
npx --no-install gltfpack -i out/gyeongju.glb -o assets/gyeongju.glb -cc -vpf -vn 12 -kn -km
npm test
npm run build
```

元データを再取得するには、`scripts/extract-osm.py`にPBFと入力フォルダーを渡す。`scripts/prepare.py <入力フォルダー> <作業シーン.json>`には`boundary.json`（選択した市・郡・区のFeature）、`128.tif`、`129.tif`、`n128.tif`、`n129.tif`、`places.json`、抽出した`transport.json`を用意する。詳細なOSM地図APIの結果から建物・道路の座標を追加した`details.json`があれば、それも使用する。取得に失敗したサーバーの応答を正常な入力として扱わない。元データの検証用フィンガープリントは別の一覧に保管する。
