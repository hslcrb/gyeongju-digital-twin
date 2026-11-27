# 慶州・芬皇寺：現存する模塼石塔の外観

[原文](BUNHWANGSA.ko.md) · [English](BUNHWANGSA.en.md) · 日本語

場所リンクを寺院全体の代表点から、現存する模塼石塔の基壇中心へ移し、写真と公開地図に基づく3D外観をつなぎました。制作したのは**現存する3層のみ**です。緑がかった灰黒色の安山岩の石材、自然石の基壇、上へ向かって狭まる階段状の軒、4面の龕の石枠と仁王像、基壇の角の獅子像、相輪部の蓮を別々の Blender メッシュにしました。写真で見える外形と比率の概算であり、内部構造、石材全数の測量、彫像のスキャンではありません。文献にのみ残る上層や古代伽藍は復元せず、事実としても示していません。

## 資料と座標

| 資料 | 反映内容 |
| --- | --- |
| [国家遺産庁の指定記録](https://www.heritage.go.kr/heri/cul/culSelectDetail.do?ccbaCpno=1113700300000)と[慶州観光の詳細・各方向の写真](https://gyeongju.go.kr/tour/page.do?chaNo=330&cmd=2&mnu_uid=2515) | 現存3層、自然石基壇、灰黒色の安山岩、4面の龕の石枠と仁王像、角の獅子、上部の蓮と軒 |
| [韓国民族文化大百科事典](https://encykorea.aks.ac.kr/Article/E0024896)、[国立全州博物館](https://jeonju.museum.go.kr/download.es?bid=0001&f_path=board&filename=79869582908463699998.pdf&list_no=1547780&seq=7436&type=board) | 高さ9.3 m、基壇約13 mを参照。各層の幅、個別の石材、彫像は概算。 |
| [BAEK SEOK BUN が公開した外観写真](https://commons.wikimedia.org/wiki/File:%EA%B2%BD%EC%A3%BC%EB%B6%84%ED%99%A9%EC%82%AC_%EB%AA%A8%EC%A0%84%EC%84%9D%ED%83%91.jpg) | 正面の追加参照。元写真、観覧者、催しや照明などの一時的な要素は組み込んでいません。 |
| [OSM の基壇外周](https://www.openstreetmap.org/way/1421237327)、[公開敷地](https://www.openstreetmap.org/way/479216009)、[周辺の寺院建物](https://www.openstreetmap.org/way/1421237326) | 緯度経度を慶州プロジェクトの座標と Copernicus DSM に投影。© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)、ODbL 1.0。敷地面は従来の傾斜に沿わせ、広域地形を切っていません。付属建物の屋根は外周に合わせた一般形状で、実測ではありません。 |

## 成果物と検証

- [編集用 Blender バンドルの芬皇寺シーン](../../../models/gyeongju-night-facilities-02.blend)・[Cycles 全景](../../renders/bunhwangsa.jpg)・[Cycles の龕と基壇の詳細](../../renders/bunhwangsa-detail.jpg)・[実ブラウザーのキャプチャー](../../renders/bunhwangsa-browser.jpg)。
- ウェブ用 `assets/bunhwangsa.glb` は Meshopt 圧縮後2,170,056 B、元は6,172,484 Bです。座標の量子化やポリゴン簡略化はしていません。ウェブでも色と形状を維持し、Cycles の微細な手続き的凹凸は Blender 原稿だけにあります。
- 実際の Chromium で `?place=bunhwangsa` から専用 GLB が読み込まれ、以前の位置ではなく現存塔を中心に初期表示されることを確認しました。Geo/GLB 単体テストで外装部材、位置、高さ、ディープリンクを検証しました。

```sh
# OSM API의 해당 경주 구간 공개 XML을 준비한 뒤:
python scripts/extract-bunhwangsa-georef.py --osm /path/to/local.osm
blender -b --python-exit-code 1 --python scripts/bunhwangsa.blender.py -- /tmp/bunhwangsa --render
node_modules/.bin/gltfpack -i /tmp/bunhwangsa/bunhwangsa.glb -o assets/bunhwangsa.glb -cc -noq -kn -km
node --test tests/bunhwangsa.test.mts
npm run build
CHROMIUM=/path/to/chromium SHOT_DIR=/tmp/bunhwangsa node tests/browser-bunhwangsa.ts
```
