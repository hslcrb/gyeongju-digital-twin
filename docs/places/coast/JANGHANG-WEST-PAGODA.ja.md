# 慶州獐項里寺跡の西五層石塔の公開外観

[原文](JANGHANG-WEST-PAGODA.ko.md) · [English](JANGHANG-WEST-PAGODA.en.md) · 日本語

慶州市文武大王面**獐項里1083**の国宝、現存する西五層石塔一基をモデル化した。羅原里五層石塔、感恩寺跡三層石塔、仏国寺、石窟庵とは別の場所。残存する東塔、金堂、仏像台座、寺全体の原形・地下、所蔵品、階段と歩道、現地設備、森は描写も推測復元もしていない。

## 根拠と限界

- [国家遺産庁ポータル](https://www.heritage.go.kr/heri/cul/culSelectDetail.do?VdkVgwKey=11%2C02360000%2C37&pageNo=1_1_1_1)と[国家遺産デジタルサービス](https://digital.khs.go.kr/heri/heriDetail.do?ctptNo=1113702360000&ctptUid=13898859666601200077)の公式指定、[国家遺産庁の公開記録写真](https://digital.khs.go.kr/buis/buisDetail.do?bizUid=13898748261807900015&ctptNo=1113702360000&ctptUid=13898859666601200077&nation=&stakeholdersSes=)の南・南東・西・北を確認した。原写真、元の3Dスキャン、無断の画像テクスチャは含まない。
- [韓国学中央研究院の構造解説](https://encykorea.aks.ac.kr/Article/E0041017)を基に、二重基壇、高い初層と低くなる上部四層、屋蓋石下の五段の受けと反り上がる角、現存する露盤を区別した。初層四面の扉形と両脇の外部浮彫八体は、位置と低い起伏だけを写真から近似した。個々の細部を断定せず、失われた相輪を復元していない。地中や内部の構造はない。
- 地上高は[学術資料の現高9.1 m](https://journal.kci.go.kr/munmul/archive/articlePdf?artiId=ART001864051)を基準とした。デジタルサービスには縦 `5500`、高さ `10000` とあるが、表示項目だけでは測定範囲・単位を確定できない。基壇の約5.50 m幅や各部材の幅・高さ、天候で異なる色は資料と写真の比率から読んだモデル値で、現地実測とは異なる。
- [OSM N10689844429](https://www.openstreetmap.org/node/10689844429)は遺跡の識別用。公開[Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) z18で確認した西塔基壇より**約27.65 m南東**にある。北を上にした画像で芝の空地の南西にある明るい基壇を読み、北東の別遺構を除外した。地図上の点をそのまま使用していない。公開空撮で読んだ基壇中心はおよそ北緯35.7749093°、東経129.3730039°。明るい石縁と影が重なる解像度のため数mの誤差や方向の近似があり、確定した地籍・発掘位置ではない。
- 配信されている地域モデルと同一の `gyeongju.glb`、Git blob `936fec0a7e2bb40502693912f4f647e30812f7dd` のCopernicus DSM描画三角形を使用。中心のシーン標高は約397.24317 m。5.5 mの基壇の下でも250 m単位の広域地表に約1.95 mの差があるため、低い側の隙間だけを基壇直下の接地面で覆った。この露出高は仮想地面に合わせたもので、実際の考古学的石垣ではない。ほかの地形・水・道・森・衝突判定は変更していない。比較対象のローカルGLBとOSMプロキシ候補への骨格投影交差は0。

## 作成と検証

各層の屋蓋石・塔身、二重基壇、初層四面の外部低浮彫、露盤を個別に編集できるメートル単位のBlender原本を作った。MeshoptウェブGLBは画像を配信せず材質ごとにまとめ、元のシルエットを保つ。ウェブにも花崗岩の基本色を明記し、Cycles専用の手続き型材質、プレビュー地形と照明は除外した。選択と接近時の読み込みは既存ワールドストリーマーを使う。

```sh
python scripts/derive-janghang-west-pagoda.py janghang.osm data/janghang-west-pagoda.json
node scripts/inspect-janghang-west-context.ts assets data/janghang-west-context.json
python scripts/prepare-janghang-west-place.py src/janghang-west-pagoda-place.json
blender -b -t 8 --python-exit-code 1 --python scripts/build-janghang-west-pagoda.py -- build-janghang --render
gltfpack -i build-janghang/janghang-west-pagoda.glb -o assets/janghang-west-pagoda.glb -cc -vp 16 -vn 10 -km
node --test tests/janghang-west-pagoda.test.mjs
npm run build
CHROMIUM=chromium SHOT_DIR=build-janghang node tests/browser-janghang-west-pagoda.ts
```

位置の地理参照、基壇の接点、高さ、五層のシルエット、四面の外部浮彫を確認し、Blenderの最終再実行とCyclesの全景・初層外観の2枚、実Chromiumの `?place=janghang-west-pagoda` で検証した。別途デプロイを実行した記録ではない。

最終ウェブアセットは401,392バイト、35,896三角形、材質別ドロー79→9。Blender原本を実際に開き直し、局所プレビュー地形1個を含む編集可能メッシュ25個と、階層別コレクション5個を確認した。

[第16回のBlender編集原本](../../../models/gyeongju-night-facilities-16.blend) · [西塔を選択したChromium画面](../../renders/janghang-west-pagoda-browser.jpg)。
