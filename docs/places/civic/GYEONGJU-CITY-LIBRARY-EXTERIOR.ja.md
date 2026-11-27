# 慶州市立図書館・現存本館の外観

[原文](GYEONGJU-CITY-LIBRARY-EXTERIOR.ko.md) · [English](GYEONGJU-CITY-LIBRARY-EXTERIOR.en.md) · 日本語

皇城洞の**源花路431-12**にある現存本館です。松花・中央などの分館、整備計画にある別の複合文化図書館、地図で分かれている西側の建物は含めていません。公開の近接写真で見える外装と、南側直前の舗装だけを補いました。室内、利用者・業務、ロッカーや警備、移動経路、周辺駐車場とアクセス道路は制作していません。窓は外装の背後が見えない閉じた面です。

## 根拠と区別

- [慶州市立図書館の公式サイト](https://library.gyeongju.go.kr/)、[慶州市の公共図書館案内](https://gyeongju.go.kr/area/page.do?mnu_uid=4403)：源花路431-12の所在地と分館の区別。
- [2026年1月7日の写真を含む市の公式公開外観](https://search.gyeongju.go.kr/news/page.do?mnu_uid=1335&parm_bod_uid=311730&step=258)：伝統的な曲線の二重軒、濃灰色の瓦、クリーム色の柱と組物、2階の明るい欄干、窓枠、花崗岩と正面舗装の主な材質を読み取りました。元写真、ロゴ、テクスチャは含めません。韓国語の建物名は既製のハングル書体で別途作成した編集可能なメッシュです。
- [OSM 本館 W535902973](https://www.openstreetmap.org/way/535902973)、[省略した別棟 W535902974](https://www.openstreetmap.org/way/535902974)：地図に載る本館の平面上4点と方位を維持しました。北を上とした[Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9)で3つの屋根のまとまりと正面舗装を照合しました。航空タイルは配布しません。軒の曲率、瓦間隔、組物の段数、玄関の石段数、高さ、色は写真の解釈と造形で、実測ではありません。背面に未確認の詳細は加えていません。
- 配布原稿と同一の `assets/gyeongju.glb`（main の Git blob `936fec0a7e2bb40502693912f4f647e30812f7dd`、1,551,732バイト）の**実描画三角形4面**を読み取りました。中央の表示高は79.91984 m、舗装は各三角形から +6 cm です。上面を貫通させないために水平にした石造基壇は現地標高とは別で、DSM の解像度により一部は写真より高く見えます。地形の切り取りや衝突規則は変えません。
- ローカル GLB の境界ボックスによる保守的な最短距離は、皇城公園の別林地102 m、市民運動場505 m、皇城小学校264 m、都市プロキシ653 mです。都市住所地図の資料は北緯35.854°で終わり、本館は35.8597°にあるためプロキシのマスクや他アセットの変更は不要でした。周囲の森林・道路は既存ワールドのままで、現地の新たな詳細を示すものではありません。

## 造形と実行

Blender 原稿は基壇、外壁、独立した3つの屋根と局部メッシュ、木製垂木・組物、手すり、窓枠、レンダースタジオを分けて編集できます。ウェブ GLB は同じ形状を材質別にまとめ、Meshopt で圧縮します。写真、ラスター画像、スタジオ、専用のリアルタイム照明はウェブに載せません。新しい構造の形は全距離で同じで、別の屋根用箱形 LOD はありません。選択時だけ近景を読み込む既存の登録方法を使い、遠景の初期データ量を維持します。

```sh
# 승인된 공개 OSM bbox XML을 먼저 준비한다.
python scripts/derive-gyeongju-city-library.py library.osm data/gyeongju-city-library-exterior.json
node scripts/inspect-city-library-context.ts assets data/gyeongju-city-library-ground.json
python scripts/derive-gyeongju-city-library.py library.osm data/gyeongju-city-library-exterior.json --ground data/gyeongju-city-library-ground.json
blender -b -t 8 --python-exit-code 1 --python scripts/build-gyeongju-city-library.py -- build-library --render
gltfpack -i build-library/gyeongju-city-library-exterior.glb -o assets/gyeongju-city-library-exterior.glb -cc -vp 16 -vn 10 -kn -km
node --test tests/gyeongju-city-library-exterior.test.mts
npm run build
CHROMIUM=chromium SHOT_DIR=build-library node tests/browser-gyeongju-city-library-exterior.ts
```

再現時は Blender 環境に Noto Sans CJK を用意するか、`--font` で書体のパスを指定します。配布ローダーでは `?place=gyeongju-city-library` です。Chromium で専用 GLB の1回の読み込みと実際の既存アプリでの描画を確認します。Cycles は外観全体と斜め正面の2視点です。
