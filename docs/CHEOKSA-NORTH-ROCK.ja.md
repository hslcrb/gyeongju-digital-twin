# 甘浦チョクサ村北側：陸側の露出岩盤（B20）

[原文](CHEOKSA-NORTH-ROCK.ko.md) · [English](CHEOKSA-NORTH-ROCK.en.md) · 日本語

## 根拠と位置

チョクサ港防波堤の北、五柳コアラビーチの南にある**陸上の露出岩盤の一区間**です（焦点は129.513273°、35.815977°付近、正確な値は地点JSON）。正式な海水浴場登録、別名、接近ルートは推定しません。接地には実際に表示される `gampo.glb` の `감포_일대_·_해안선_따라_절단한_DSM` を使用。広域 `gyeongju.glb` のCopernicus DSMは詳細レイヤーに置き換わるため使用していません。

- [市の漁村案内](https://gyeongju.go.kr/tour/page.do?mnu_uid=4661)の[公開写真](https://gyeongju.go.kr/design/tour2019/img/sub/tMonth_2022/220303_3.jpg)では明るい岩と遠くの防波堤が同じ画面に入り、[市の灯台ルート](https://gyeongju.go.kr/tour/page.do?mnu_uid=4701)の[同方向の公開写真](https://gyeongju.go.kr/design/tour2019/img/sub/tMonth_2025/202507-03.jpg)で位置を照合しました。成分分析や別々の現地調査二件ではありません。
- © OpenStreetMap contributors [ODbL](https://www.openstreetmap.org/copyright)、[海岸線576409437](https://www.openstreetmap.org/way/576409437)、[防波堤1499209907](https://www.openstreetmap.org/way/1499209907)、[防波堤1499209916](https://www.openstreetmap.org/way/1499209916)、[チョクサギル1080695327](https://www.openstreetmap.org/way/1080695327)。航空画像で淡灰色の岩盤と人工デッキ・施設を区別し、地図にある防波堤・道路・施設を地形選択から除外しました。
- [Esri World Imageryの検証タイル例](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/18/103105/225380)、z18 x225379～225381／y103105～103107。明暗と水陸境界だけを参照。岩脈厚、岩種、高さ・角度は写真から実測できず、起伏・割れ・外周は代表的な近似です。元写真は焼き込んでいません。

## 制作

- 鉱物質の遷移域237.91 m²内に三つの岩盤（56.99、37.26、24.09 m²）を底まで閉じた別メッシュとして作りました。異なる層理方向、狭い割れ目、突起、側面を色と形に反映。断面高は表示用で、自然全域の精密調査ではありません。
- 薄い面を元の甘浦地形の三角形境界で分割してから約8～27 mm持ち上げます。縁で元の色と法線を補間し、露出側で少しずつ変えます。底は既存地形内に折り込み、浮きません。
- 既存の甘浦の高さ・切断地形、海、海岸線、波・泡、道路、入口、防波堤、管理運用は変更しません。甘浦詳細のロード成功時だけ岩を表示し、失敗時に広域地形上に誤った高さで浮かせません。岩だけが失敗した場合は既存の甘浦が残ります。
- Blenderの甘浦DSM・水・防波堤・道路は**検証専用**コレクションで、二枚のCycles画像に使い、ウェブのMeshopt GLBには入れません。

## 検証

- 元甘浦GLBと562組のレイを比較：地表は表示海面より最小3.647 m、最大突出0.673 m、OSM海岸線から最小6.490 m、道路・防波堤との交差0。人工物除外マスクから約7.013 m以上、五柳端の自然海岸切り抜きから122.241 m。構造物のない範囲だけを使用。
- 下地339レイで最大浮き0.02672 m。外周70点の元甘浦との差は線形RGBで最大0.002783、法線角で最大0.004071 rad。閉じた三岩盤と、全村・ソンデマル・五柳付近の既存GLBとの分離を実ファイルで検査しました。
- 実Cycles二枚、ローカルChromium WebGL、全Vite本番ビルドで、デスクトップ、390 px、詳細と全域復帰、五柳・ソンデマル・全村の旧シーン、甘浦地形欠落時の岩非表示、岩欠落時の既存地形保持を検証。無関係な大規模リクエストは省略しました。環境整合の試験で、本番配備ではありません。

## 再生成

```sh
python scripts/extract-cheoksa.py path/to/cheoksa.osm data/cheoksa-north-rock.odbl.json
node scripts/extract-cheoksa-terrain.ts assets/gampo.glb data/gampo-terrain.json
blender -b -t 4 --python scripts/build-cheoksa-rock.py -- data/cheoksa-north-rock.odbl.json data/gampo-terrain.json raw-build --render
node scripts/pack-cheoksa-rock.mts raw-build/cheoksa-north-rock.glb assets/cheoksa-north-rock.glb
CHEOKSA_REGIONAL_ASSETS="$PWD/assets" node --test tests/cheoksa-north-rock.test.mjs
npm run build
```

Blender Python用Shapely 2.1以上の場所を `BLENDER_VENDOR` に指定。Esriと写真の原本は編集・配布ファイルに加えません。
