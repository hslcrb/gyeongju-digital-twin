# 北川北岸：閼川北路の6月の花斜面

[原文](BUKCHEON-FLOWER-VERGE.ko.md) · [English](BUKCHEON-FLOWER-VERGE.en.md) · 日本語

## 場所と資料

閼川第2サッカー場の北向かい、閼川北路405の下にある公開河川敷で、**乾いた斜面1,056.28 m²だけ**を表現しました。中心は WGS84 で北緯約35.841430°、東経129.241329°です。既存の東部史跡地の花畑、 西川河川敷には重なりません。**慶州市の2025年6月の写真**を参照した季節景観で、訪問時の生育状態、開花量、木の位置は保証しません。

- [慶州文化観光の2025年6月のオオキンケイギク紹介](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4700)に、閼川北路405の下、閼川第2サッカー場の向かいとあります。[斜面の遠景](https://www.gyeongju.go.kr/design/tour2019/img/sub/tMonth_2025/202506-16.jpg)と[花冠の接写](https://www.gyeongju.go.kr/design/tour2019/img/sub/tMonth_2025/202506-22.jpg)を景観の基準にしました。元写真、人物、標識、カフェ、運動場のモデルは含めません。
- [OSM 北川水域361265541](https://www.openstreetmap.org/way/361265541)、[北岸自転車道556933606](https://www.openstreetmap.org/way/556933606)、[閼川北路1353619522](https://www.openstreetmap.org/way/1353619522)は位置と保護境界のみに使用しました。[Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) z18、x225181–225183、y103081–103083を重ね、現存する乾燥草地と地面の痕跡を区別しました。航空画像は含めません。ODbL 境界抜粋と提供者：`data/bukcheon-flower-verge.odbl.json` © OpenStreetMap contributors。
- 北川水域は**植生の除外判定だけ**に使います。既存の地域 GLB に水面メッシュがなく、日別水位、水深、河床断面もないため水を足していません。陸地、川、道路、湖、自転車条件は変えていません。実 Blender の検証では既存 DSM と近隣の道路・舗装メッシュの一部を参照にだけ使いました。

## 制作と確認

- 約104 mの区間に立体の茎、個別の葉、根元の細い葉、丸い花の中心、8枚の鋸歯状花弁を配置しました。自生本数の実測ではなく代表配置です。開花3種4,132株、葉中心753株、計**4,885の根元**。写真や平たい黄色い板は使いません。
- 近景・遠景107ペアは同じ変換を使用します。バッチごとに切替距離を少し変え、狭い移行帯にヒステリシスを設けました。遠くでも元の根元に低い枝と同じ花弁が残ります。描画頂点とインスタンス位置は Meshopt で損失なく保存しました。4,885のうち4,880を102の GPU インスタンス群にまとめ、外縁の5つだけ個別オブジェクトです。独立 GLB は370,656バイトで、代替水面・道路・地形パッチはありません。
- 水域から21.39 m以上の植栽位置に限定しました。実際の根元と水域は最短21.965 m、保護線の余裕にさらに0.872 m追加しています。乾燥域の境界は既存アスファルトから14.33 m、舗装から1.65 m離れます。376サンプルで元 DSM の接地の設計誤差は最大0.861 mm、元道路メッシュとの衝突もありません。仮想座標の検査で、現地測量の精度ではありません。

## 編集、レンダー、適用

- `models/bukcheon-flower-verge.blend`：個別編集できる根元、4種の原型、107の空間バッチ、近・遠景で原型を共有する構造を含みます。検証用の元地形・道路は GLB に含めません。
- `models/bukcheon-verge-slope.jpg` と `models/bukcheon-verge-petals.jpg`：それぞれ斜面を低く見下ろす視点と実際の花の中心に置いたカメラで、座標に基づく Blender Cycles 1120×720 です。
- `assets/bukcheon-flower-verge.glb`、`src/bukcheon-flower-{places.json,lod.ts}`：既存の2地点とは別に初夏の花斜面と花弁の近景を追加。失敗時は既存都市と北川を表示し、無条件の先読みや6月への日付強制はありません。
- 実ローカル本番ビルドの Chromium WebGL（SwiftShader）、`models/bukcheon-verge-web-{desktop,mobile,detail}.jpg`：770px・390pxの草地では近景17／遠景90、花の拡大25／82、PC ホイール遠景0／107と広域への復帰。別の西川への移動とモデル読込失敗時の既存地域維持も検証しました。Node の地理・接地・近遠3テストと `npm run build`（TypeScript・Vite）に合格しました。
- `scripts/extract-buk.py` は航空画像の乾燥範囲を OSM の手掛かりと重ね、形状を記録します。`scripts/extract-buk-terrain.ts` で元 GLB の地面・道路を抽出し、`scripts/build-buk.py` で Blender を生成、`scripts/pack-buk.mts` で Meshopt 圧縮、`scripts/meta-buk.py` でアプリカメラを作ります。Blender Python の Shapely は `BLENDER_VENDOR` で指定します。`scripts/prepare-buk.py` は現在のチェックアウトにまとめて統合できる標準パッチを生成します。
