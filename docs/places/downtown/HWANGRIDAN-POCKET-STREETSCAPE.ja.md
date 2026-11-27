# 皇理団キル・鮑石路1050番キルのポケット公園：街路景観の開発記録

[原文](HWANGRIDAN-POCKET-STREETSCAPE.ko.md) · [English](HWANGRIDAN-POCKET-STREETSCAPE.en.md) · 日本語

皇理団キル全体を舗装し直さず、慶州市が2024年に撮影した小さな休憩所を先に作りました。灰色の敷石と低い道際、木の円形ベンチ、金網に詰めた石、独立ベンチ、瓦塀と黒い照明は、実際の厚みのある Blender メッシュです。車道と周辺店舗の立面、鮑石路1083の10ウォンパン、既存の店舗ファイル、大陵苑西側の石垣は変更していません。

## 場所を特定した根拠

| 根拠 | 採用した情報 | 採用しなかった情報 |
| --- | --- | --- |
| [慶州市2024-03-25整備報道](https://www.gyeongju.go.kr/news/page.do?mnu_uid=1335&parm_bod_uid=273854&step=258)と[市提供の原写真](https://www.gyeongju.go.kr/upload/board/board_1335/bod_273854/1CD78B616A1E48B889C73C3AFBB2CBDF.jpeg) | 鮑石路1050番キル、伝統塀と休憩所の形、葉のない時期の樹形、明るい石と対照的な木・金属 | 写真はテクスチャーにせず、整備後の状態や樹種は断定しません。 |
| [1050番キル OSM 42433932](https://www.openstreetmap.org/way/42433932)、[左進入路42433933](https://www.openstreetmap.org/way/42433933)、[右の路地1576330987](https://www.openstreetmap.org/way/1576330987)、[写真の背景のファンナムカルビ33番 OSM 14305745501](https://www.openstreetmap.org/node/14305745501) | 実道路と周囲建物の識別と向き。33番の写真は目印だけ。 | 店舗の住所ピンを公園中心としません。© OpenStreetMap contributors, ODbL。 |
| [Esri World Imagery レベル19タイル](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/19/206177/450323)と周辺3枚 | 空撮の公園の角と円形施設4か所、換算解像度約0.247m/ピクセル | 空撮画素や地図資料は GLB・開発記録に再配布せず、写真だけから高さや絶対実測値は求めません。 |

市の写真の看板と公開地図の33番店舗を手がかりに、道路と OSM 外形を空撮に重ねました。東側の路地の交差点角とは別です。休憩所はファンナムカルビ建物のすぐ南西、1050番キルの北側で、ワールド X 161.02〜173.94m、北方向270.19〜279.04m。縁を空撮と現行道路 GLB の外側に挟まれた範囲で保守的に切りました。寸法と樹形はモデル用の概算で、測量・構造・アクセシビリティの検査に代わりません。

## 制作方法

- **敷石と道路の接合：** 灰色の床は1枚板や繰り返し写真ではありません。敷石258枚を千鳥に並べ、目地8mm、石厚約23mm、別の下地を作りました。端の石は敷地境界で切っています。帯石は前と西にだけ分割メッシュで追加。不明な排水管や縁石延伸は足さず、道路メッシュが始まる前の元地形は残しました。
- **石垣：** 明るい基礎石、土・黄土色の帯、灰色の丸石、黒瓦の仕上げは別メッシュ・材質です。瓦溝を1枚の黒面にせず、長い大陵苑石垣ではなくポケット公園の境だけに追加しました。
- **円形座席と樹木：** 空撮の円4か所で実際の配置に合わせました。金網は黒い石模様ではなく縦横のメッシュ。千鳥の石目地、短い木製座板、淡色の鉱物床、独立ベンチを区別しました。市の写真で分かる3本は太さの違う幹、細枝、支柱・結び目を作り、4か所目に未確認の木や支柱を置いていません。
- **照明：** 写真に近い低い角型器具2個。反対歩道のゴボ投影機8台は正確な位置・光量・投影柄が分からず、その投影や現地の夜間照明を実装したとはしていません。
- **表面：** 床の粒は Amal Kumar の [Granite Tile 04](https://polyhaven.com/a/granite_tile_04)から目地なし部分を切り出し、灰色の写真に彩度を合わせました。石は [Rock Boulder Dry](https://polyhaven.com/a/rock_boulder_dry)、木は [Dark Wooden Planks](https://polyhaven.com/a/dark_wooden_planks)の CC0 材質を使用。暗い瓦・土・支柱向けにアルベドを調整し、法線マップを再利用しました。現地石材を実スキャンしたとは主張しません。写真とタイルは配置検証用です。

## 検算

- Blender 原本はワールドと同じ変換で材質画像を内包します。原本 .blend と最終ウェブ GLB は独立し、ウェブ版は Meshopt です。ビルドで原写真や外部テクスチャーサーバーへ接続しません。
- Three.js GLTFLoader と Meshopt で最終 GLB を直接読み、名前、境界、高さ、UV、テクスチャー、三角形数を検査。旧市街の道路・建物・施設7 GLB の投影候補537三角形を比べ、近い22件の精査で正面積の重なり0件でした。検査が空で通らないよう、実アスファルト同士なら衝突する対照も含めました。歩道基準は `terrainland` を読みます。ホストが変われば準備検査で交差を再確認します。
- 同一レンズの Cycles は実ホスト GLB の既存景観と元の材質色を使います。Chromium はパック済み GLB を基準モデルと読み込むオフライン WebGL 検査で、本番配信や後処理の検査とは別です。比較のためカメラ、光、背景を固定しました。

| Blender/Cycles 変更前 | Blender/Cycles 変更後 |
| --- | --- |
| ![同じ位置とカメラ、休憩所メッシュなしの旧市街](../../renders/hwangridan-pocket-before.jpg) | ![瓦塀、花崗岩、円形席4か所を追加した状態](../../renders/hwangridan-pocket-after.jpg) |

![遠くでは敷石、近くでは金網・石・木座面の接合が見える休憩所](../../renders/hwangridan-pocket-material-detail.jpg)

| Chromium 変更前 | Chromium 変更後 |
| --- | --- |
| ![厳密合成 WebGL の変更前](../../renders/hwangridan-pocket-chromium-before.jpg) | ![パック済みメッシュと材質を読み込んだ後](../../renders/hwangridan-pocket-chromium-after.jpg) |

## 再生成

```sh
node scripts/extract-hwangridan-pocket-host.ts assets /tmp/hwangridan-pocket-host.json
blender -b -t 6 --python-exit-code 1 --python scripts/build-hwangridan-pocket.py -- \
  --plan data/hwangridan-pocket-plan.json --host /tmp/hwangridan-pocket-host.json \
  --materials assets/materials/hwangridan-pocket --out /tmp/hwangridan-pocket
npx --no-install gltfpack -i /tmp/hwangridan-pocket/hwangridan-pocket-raw.glb \
  -o assets/hwangridan-pocket-streetscape.glb -cc -vp 13 -vt 12 -vn 9 -kn -km
node --test tests/hwangridan-pocket.test.mjs
blender -b -t 6 models/hwangridan-pocket-streetscape.blend --python-exit-code 1 \
  --python scripts/render-hwangridan-pocket.py -- /tmp/hwangridan-pocket-host.json docs/renders
```

原本を作り直すときは記録ハッシュを照合し、同じ地形で焼きます。ホスト版が変わった場合は、交差と新地表高を検算してから計画の入力ハッシュを更新します。
