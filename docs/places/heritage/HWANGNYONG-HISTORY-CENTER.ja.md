# 皇龍寺歴史文化館：現存する展示館の公開外観

[原文](HWANGNYONG-HISTORY-CENTER.ko.md) · [English](HWANGNYONG-HISTORY-CENTER.en.md) · 日本語

慶州市**臨海路64-19**にある現代の皇龍寺歴史文化館です。同名に近い史跡「皇龍寺跡」と区別するため、ウェブには現存の歴史文化館と記載しています。皇龍寺全体、失われた九層木塔、屋内の展示模型は実物の建築として再現していません。

## 外観の根拠と範囲

- [慶州市条例・第2条の2](https://www.law.go.kr/LSW/ordinInfoP.do?ordinSeq=1925499)は所在地を臨海路64-19と定めています。[慶州文化観光案内](https://search.gyeongju.go.kr/tour/page.do?area_uid=55&cmd=2&code_uid=1012&listType=&mnu_uid=4716&pageNo=5&sortKwd=&srchKwd=)では、この現代の展示館が地上2階で2016年11月に開館した別施設だと確認できます。
- [韓国観光公社の公開写真](https://access.visitkorea.or.kr/ms/detail.do?cotId=dac403db-de69-48b2-a74a-39fff84cf543)の正面・外観から、低い木造入口の軒、扁額、石造基壇、上階の木部、脇の青緑ガラス壁、瓦屋根同士の高さ関係を読み取りました。室内写真はモデルに使用していません。ガラスは中が見えない外装シェルです。
- [OpenStreetMap Way 1421035189 v1](https://www.openstreetmap.org/way/1421035189/history)の6座標を変換し、L字の輪郭を保持しました。x/y 投影方向の範囲は43.29 × 65.93 m、地図上のポリゴン面積は約2,281.23 m²です。公認の建築面積や延床面積ではありません。[公開 Esri 画像](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/19/206170/450350)で南西の大屋根、低い接続屋根、北側上部、正面舗装の位置を照合しました。細かな高さ、軒角度、樹木の枝などは写真の比率から推定しています。
- 元の建築と焼失については[国家遺産庁の皇龍寺跡](https://www.heritage.go.kr/heri/cul/culSelectDetail.do?ccbaCpno=1333700060000)、[国立文化遺産研究院の解説](https://portal.nrich.go.kr/kor/page.do?menuIdx=1217)を参照しました。千年前の寺院や木塔の仮想モデルをこの建物に合成していません。
- 庭は公開写真で確認できる扁額前の約17×19 mの舗装と短い誘導色帯のみです。実際の経路、開館状況、眺望施設の運用、屋内・管理用動線、裏庭は扱いません。建物と正面は既存 Copernicus DSM に合わせた視覚用配置です。地形グリッド、既存の高さ処理、飛行衝突体、ほかの場所は変更していません。
- 地図・写真は外観の読み取りだけに使い、元写真や地図タイルはテクスチャにもリポジトリにも含めていません。OSM contributors、ODbL 1.0：[クレジット](https://www.openstreetmap.org/copyright)。

## モデルと検証

- [編集可能な Blender ファイル](../../../models/gyeongju-night-facilities-07.blend)はメートル単位のローカル原点と編集コレクションで提供します。ワールドオフセットは `coordinate_origin_world_metres` に記録し、ワールド GLB はそのオフセットとキロメートル単位を適用済みです。扁額は Noto Serif CJK で組んだ文字を実メッシュ化して保存したため、実行時のフォント取得はありません。Blender 単体レンダー用の背景 DSM や光源はウェブに含めません。
- [実 Cycles 全景](../../renders/hwangnyong-history-center-overview.jpg)、[実 Cycles 正面](../../renders/hwangnyong-history-center-front.jpg)、[実 Chromium WebGL キャプチャー](../../renders/hwangnyong-history-center-browser.jpg)。
- Vite は場所 JSON と GLB の両方がある場合に `hwangnyong-history-center` を登録します。都市の初期画面後にバックグラウンドで読み込み、この外観用の影設定以外に他地点の設定は変えません。単体テストで OSM の6座標と GLB 座標を比較し、圧縮後に扁額、軒、正面舗装、外観が残ることを確認しました。HTTP と実 Chromium でのマウントも検証済みですが、リモート配布の確認ではありません。

```sh
blender -b --python-exit-code 1 --python scripts/build-hwangnyong-history-center.py -- /tmp/hwangnyong --render
npx --no-install gltfpack -i /tmp/hwangnyong/hwangnyong-history-center.glb \
  -o assets/hwangnyong-history-center.glb -cc -vp 16 -vn 10 -kn -km
node --test tests/hwangnyong-history-center.test.mts
npm run build
CHROMIUM=chromium SHOT_DIR=/tmp/hwangnyong-web node tests/browser-hwangnyong-history-center.ts
```
