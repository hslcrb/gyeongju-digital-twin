# 慶州・普門亭：公開されている東屋とすぐ隣の池

[原文](BOMUN-PAVILION-EXTERIOR.ko.md) · [English](BOMUN-PAVILION-EXTERIOR.en.md) · 日本語

普門湖全体ではなく、新坪洞の八角木造の普門亭と、それに接する主池の外装です。基壇、柱、欄干、組物の装飾、曲面の軒8面、個々の瓦列を編集できるBlenderメッシュに分けました。春の桜の花弁は5枚、モミジは切れ込みのある輪郭を実際の面で作っています。12本の木の幹、枝、小枝は別メッシュです。Blenderでは春と秋の葉のコレクションを切り替えられますが、ウェブGLBは春です。桜と緑のモミジを表示し、閲覧日の実際の開花や紅葉は示しません。

## 根拠と限界

- [慶州文化観光の普門亭紹介と四季の写真](https://www.gyeongju.go.kr/tour/page.do?area_uid=27&cmd=2&code_uid=1011&listType=thumb&mnu_uid=4715&pageNo=1&sortKwd=&srchKwd=%EB%B3%B4%EB%AC%B8%EC%A0%95)で、八角の東屋、二つの池、シダレザクラ、モミジと雪・春・秋・夏の写真を確認しました。同ページの観光ピンはWGS84北緯35.84096222°、東経129.28959634°です。
- 市の[普門亭航空写真](https://www.gyeongju.go.kr/gyeongjuimage/page.do?mnu_uid=2440&con_uid=5367&cmd=2&pageNo=1)、[別の航空写真](https://www.gyeongju.go.kr/gyeongjuimage/page.do?mnu_uid=2440&con_uid=5368&cmd=2&pageNo=1)、[Esri World Imageryの18/103083/225217](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/18/103083/225217)を比較しました。屋根中心は北緯35.84105567°、東経129.28941786°と見積もり、観光ピンとは約19 mずれています。地図と写真から確認できる、普門亭の主池1か所だけを解釈しました。植物や樹冠で見えない水際には誤差があります。小数は再現用の保存値で、測量精度ではありません。元の地図、航空写真、観光写真は配布せず、表面にも使いませんでした。
- [周辺のOSM表示](https://www.openstreetmap.org/#map=19/35.84106/129.28942)には、東屋と主池の閉じた輪郭を確認できませんでした。同名の[バス停ノード](https://www.openstreetmap.org/node/4166653389)は東屋の位置資料ではありません。現地測量、木の実際の位置・寸法・樹齢、最新の航空撮影日、植栽・庭園の平面は未取得です。主池以外の池、立入情報、見えない歩道は省きました。
- 現在の広域表示面は250 m間隔のDSMで、高さを2倍表示するため、主池に不要な傾斜が出ます。選択したモデルの読み込みに成功したときだけ、88×54 mの連続地表の正確な格子境界につなぐ視覚パッチを表示します。造園地形や水深を測ったものではありません。水と表示マスクには衝突形状を付けず、既存の飛行高度の規則、レール、道路は変えていません。
- 背景の小山と景観樹はBlender単独のレンダリング用で、ウェブGLBには含めません。外部の樹木・テクスチャは同梱せず、幹、枝、葉、花弁は生成スクリプトで独自に作成しました。

## 成果物と検証

- [春のBlender編集用原本](../../../models/gyeongju-night-facilities-06.blend) · [秋を含む編集アーカイブ全体](../../../models/night06-full/README.md)、[春のCycles](../../renders/bomun-pavilion-exterior-spring.jpg)、[秋のCycles](../../renders/bomun-pavilion-exterior-autumn.jpg)、[実際のWebGL](../../renders/bomun-pavilion-exterior-browser.jpg)。
- 原本はメートル単位のローカル原点を使います。既存プロジェクトでのオフセットは `coordinate_origin_world_metres` に数値で残しました。ワールド座標のGLBに原点と縮尺を再適用しません。
- ウェブアセットはMeshopt圧縮と16ビット位置・10ビット法線を使い、三角形の簡略化は行っていません。ビューア既存のMeshopt経路です。
- Viteの場所キーは `bomun-pavilion` です。Chromiumで `?place=bomun-pavilion` を開き、要求とモデルの読み込みを確認しました。公開配信ではなくローカルの本番ビルドでの検証です。

```sh
blender -b --python-exit-code 1 --python scripts/build-bomun-pavilion.py -- /tmp/bomun --render
npx --no-install gltfpack -i /tmp/bomun/bomun-pavilion-exterior.glb \
  -o assets/bomun-pavilion-exterior.glb -cc -vp 16 -vn 10 -kn -km
node --test tests/bomun-pavilion-exterior.test.mjs
npm run build
CHROMIUM=chromium SHOT_DIR=/tmp/bomun-web node tests/browser-bomun-pavilion-exterior.ts
```
