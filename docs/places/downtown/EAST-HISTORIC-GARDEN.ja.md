# 開発記録：東部史跡地の花畑と公開散策路

[原文](EAST-HISTORIC-GARDEN.ko.md) · [English](EAST-HISTORIC-GARDEN.en.md) · 日本語

花地区内で、瞻星台東の曲線状の野草花園と月城の堀へ向かう道沿いの春花を別々に見られます。**5月～初夏の公開写真を参照した季節例で、今の開花状況や正確な植栽記録ではありません。** 月城の水路・発掘区、瞻星台、鶏林、大陵苑は変更していません。

![北の花園のCyclesレンダー](../../renders/east-historic-garden-north.jpg)

[堀側のCycles](../../renders/east-historic-garden-south.jpg) · [制作した花びらの拡大](../../renders/east-historic-garden-petals.jpg) · [第7回のBlender編集原本](../../../models/gyeongju-night-facilities-07.blend)

## 地理と季節の資料

- [市の東部史跡地地図](https://gyeongju.go.kr/design/tour2019/file/tourMap/01/tourMap3_front.pdf)と[市の旅行記事](https://www.gyeongju.go.kr/hwangridan/article/view.nm?article_id=601&bbsId=6)は瞻星台東の野花区画と月城の堀の散策路を区別します。公開写真の花壇横には土道と低い石縁があり、市が公開案内する花と風景だけを作りました。
- [市の春花案内](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4711)で2023～24年5月のヒナゲシとハナビシソウを確認。実際の植え替え、品種、密度は異なり、月城方向の赤と橙の帯は春の例です。北の小さな桃色と白の花は見える質感の代表で、写真だけで種を断定しません。西のサフィニアのトンネル、アジサイ、バラ、別行事、東宮と月池のハスは対象外です。
- [OSM花園42437451](https://www.openstreetmap.org/way/42437451)、南区画 [382133887](https://www.openstreetmap.org/way/382133887)・[382133888](https://www.openstreetmap.org/way/382133888)、[歩行線372158939](https://www.openstreetmap.org/way/372158939)、[月城方向372398306](https://www.openstreetmap.org/way/372398306)など31区間、中心線約1.44 kmを使用。古い作物タグを現植栽とはしません。[Esri画像](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9)レベル18で確認した花壇を近似し、歩行面と余裕幅を除いて不定形30ポリゴン、約7,118 m²。© OpenStreetMap contributors、ODbL 1.0。写真や正射画像の元画素は配布しません。

## Blenderとウェブ

同じ都心GLB三角形にレイを飛ばし、花面と散策路を地形に合わせました。瞻星台外周から約54.7 m、鶏林境界から約75.0 m、大陵苑の公園モデルから約309.6 m。既存構造、都市メッシュ、水面、DSMは削除・切断しません。低い自然石縁は公開写真様式の近似です。

8原型は茎、折れ葉、根元草、曲がった花弁、花の中心を三角形で作ります。10,557株は種類や形状、非周期的な大きさ・向きが異なり、常にカメラへ向く写真板や球形樹冠ではありません。遠景用の簡略8モデルもBlenderで別々に制作しました。Blenderでは配置と共有原型を編集でき、ウェブGLBは45 mの81グループで10,554株をGPUインスタンス化し、3株は独立オブジェクトです。全表示なら約143.6万三角形ですが、毎フレームの描画数ではありません。Three.jsの視錐台カリング、グループ別56～89 m境界と約5 mの切替余裕を適用します。遠景は同じ株の行列のまま6～14三角形の形に変わり、650 m以遠では同色・同境界の地表と道が残ります。近づいても株を動かしたり全グループを同時交換したりしません。Meshoptでグループを保持し、バッファの元と再展開のバイトを照合。テクスチャなしで1,052,204 Bです。

全インスタンスが植栽内か、81群の幅、材質と全頂点、遺産との離隔、季節注意書きを自動検査し3件合格。ローカルChromiumソフトウェアWebGLで通常・390 pxと堀へのリンクを確認しました。北近景は詳細10・輪郭71、南は7・74、北の遠景は0・81、慶州全域復帰では両方0。実地形、都心GLB、瞻星台、花畑を同時に要求し、無関係な遠方詳細は省きました。本番配備、実機FPS、開花観測ではありません。

[実WebGL、北近景](../../renders/east-historic-garden-browser-desktop.jpg) · [同じ庭の遠景](../../renders/east-historic-garden-browser-far.jpg) · [390 px](../../renders/east-historic-garden-browser-mobile.jpg) · [堀方向](../../renders/east-historic-garden-browser-moat.jpg)

## 再現

```sh
node scripts/extract-east-historic-terrain.ts /path/to/city-detail.glb raw/city-terrain-part.json
PYTHONPATH=/path/to/shapely python scripts/extract-east-historic-garden.py /path/to/site.osm data/gyerim-woodland.odbl.json data/daereungwon-exterior.json data/east-historic-garden.odbl.json
BLENDER_VENDOR=/path/to/blender-compatible-shapely blender -b -t 14 --python-exit-code 1 --python scripts/build-east-historic-garden.py -- data/east-historic-garden.odbl.json raw/city-terrain-part.json models --render
node scripts/pack-east-historic-keep-instances.mts models/east-historic-garden.raw.glb assets/east-historic-garden.glb
node --test tests/east-historic-garden.test.mjs
```

scripts/reference-ortho.pyのタイルは照合用の一時ファイルです。
