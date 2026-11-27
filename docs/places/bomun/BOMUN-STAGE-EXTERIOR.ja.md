# 開発記録：普門湖水上公演場と隣接する円形舗装広場

[原文](BOMUN-STAGE-EXTERIOR.ko.md) · [English](BOMUN-STAGE-EXTERIOR.en.md) · 日本語

慶州市新坪洞485-1の湖畔会場の外観です。内部、公演、観客は作っていません。水際から見る会場と、そのすぐ後ろの円形舗装広場の二地点は同じGLBを使います。

## 資料と実装範囲

- [慶州市の湖畔道案内](https://www.gyeongju.go.kr/tour/page.do?cmd=2&con_uid=205&mnu_uid=4715)、[慶尚北道文化観光公社案内](https://www.gtc.co.kr/page/10105/10024.tc)、[慶州市の公式湖畔地図](https://www.gyeongju.go.kr/design/tour2019/file/dullegil/dullegil_leaflet.pdf)で地名、住所、位置関係を照合しました。似た名の**「普門湖畔広場」は別の場所**で、このアセットに含めません。
- [OSM会場ノード4166641691](https://www.openstreetmap.org/node/4166641691)は航空画像の会場中心から約66 m東にあります。案内ピンを建物中心とせず、[Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9)レベル18で海岸線と[湖水域28419792](https://www.openstreetmap.org/way/28419792)、[湖畔路441854114](https://www.openstreetmap.org/way/441854114)、[接近歩道1556789223](https://www.openstreetmap.org/way/1556789223)を合わせ、実際の平台を読みました。画像から選んだ外周は平台約3,838 m²、円形広場約2,096 m²。© OpenStreetMap contributors、ODbL 1.0。元写真・タイルはモデルや配布物に保存しません。
- [現地の斜め写真](https://www.imaeil.com/photos/2020/10/27/2020102713315822819_l.jpg)と[市の色付き客席案内](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4864)から、白い分割屋根膜、張力線とリブ、水辺に張り出す明るい舞台、横の円形展望部、低い段状の観覧席と色付き座席、西側の白い尖塔を個別メッシュにしました。外から見える固定外観のみです。平面は航空画像、高さ・欄干・席数・色分けは視覚近似。出入管理、構造・照明設計、安全動線の実測ではありません。
- [慶州市の2026年常設メディアウォール報道](https://gyeongju.go.kr/mayor/page.do?mnu_uid=1393&parm_bod_uid=339309&parm_mnu_uid=1334&step=258)で近隣の設置を確認しましたが、写真から正射画像上の正確な位置を確定できず、上映も対象外なので省きました。APECの仮設ステージ、音響、投影も除外しました。

## 湖と地形の接合

ワールド中心はX 5,698.786 m、北向き2,062.262 m。既存湖面Y 195.4956 mは表示座標で実測水位ではなく、階段下の平台上面は約197.18 mです。**既存DSMと普門湖は切断・変更なし。** Blenderの検証では非配布の背景として読み込み、構造と舗装だけを書き出しました。

GLBは12メッシュ（材質プリミティブ31）、76,637三角形、外部テクスチャなし、最終633,740 B。視点レイと水面保持の検査3件、TypeScriptとVite、実Chromium WebGLの900 pxデスクトップ・390 px携帯を確認しました。地域モデルは同じで、検証と無関係な詳細レイヤーだけ省きました。実機速度や配備ではなくローカル検証です。

## 再現

```sh
node scripts/extract-bomun-stage-terrain.ts /path/to/gyeongju.glb raw/base.json
PYTHONPATH=/path/to/shapely python scripts/extract-bomun-stage.py /path/to/site.osm raw/base.json data/bomun-stage-exterior.odbl.json
BLENDER_VENDOR=/path/to/blender-compatible-shapely blender -b -t 14 --python-exit-code 1 --python scripts/build-bomun-stage-exterior.py -- data/bomun-stage-exterior.odbl.json raw/base.json models --render
node_modules/.bin/gltfpack -i models/bomun-stage-exterior.raw.glb -o assets/bomun-stage-exterior.glb -kn -ke -cc
node --test tests/bomun-stage-exterior.test.mjs
```

scripts/reference-bomun-stage-ortho.pyの元航空画像は外周を照合するローカル資料です。

[編集原本の普門水上公演場シーン](../../../models/gyeongju-night-facilities-06.blend)

![湖面を維持した会場のCycles眺望](../../renders/bomun-stage-lake.jpg)
![客席・屋根外部の実Cyclesレンダー](../../renders/bomun-stage-seats.jpg)
