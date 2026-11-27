# 慶州市庁：公営駐車場側の広場と本館の筆文字

[原文](GYEONGJU-CITYHALL-PUBLIC-SURROUNDINGS.ko.md) · [English](GYEONGJU-CITYHALL-PUBLIC-SURROUNDINGS.en.md) · 日本語

本館・新館・増築棟・別館は描き直していません。本館正面上部の**歴史を抱く都市、未来を宿す慶州**の立体文字と金色の飾り、前庭の低いボラード、公営駐車場側の路面・歩行帯・駐車線・青色塗装・南側縁石を同じ庁舎 GLB に追加しました。空車・運営・車両動線や実際の駐車区画基準は案内しません。

## 出典と判断

- 提供された正面写真で、淡い石材の帯に付いた不均一な黒い筆文字と両端の装飾、前庭の低い金属ボラードを確認。[慶州市のスローガン発表](https://gyeongju.go.kr/mayor/page.do?mnu_uid=1393&parm_bod_uid=135759&parm_mnu_uid=1334&step=258)と[市公式マガジン](https://www.gyeongju.go.kr/webzine/GJstory/vol162/html/post/3893.html)で文言と空白を照合しました。撮影時と現状の取り付けが同じとは断定しません。
- [市庁舎の空撮](https://www.gyeongju.go.kr/design/ko2019/img/sub03/sf.jpg)、[公営駐車場案内](https://search.gyeongju.go.kr/open_content/ko/page.do?mnu_uid=3863)、[公開航空地図](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9)で、本館前の公営駐車場、二列間の歩行幅、明るい縁石を確認しました。空撮の配置を現在の容量、番号や用途データには使いません。楊亭路など外の車道と周辺建物は既存地図どおりです。
- 文字は [Nanum Brush Script（SIL OFL 1.1）](https://github.com/google/fonts/blob/main/ofl/nanumbrushscript/OFL.txt)で独自に構成し、薄い立体メッシュにしました。一画ずつなぞったり市の公式デザインを複製したりしていません。両端の金色の葉も独立した形状解釈です。提供写真、公式写真・航空地図、フォントバイナリは Blender や GLB に含めません。
- 写真の仮設横断幕、人、車両、ナンバープレート、カメラその他の運用機器は移していません。追加範囲は外から見える空間のみです。

## メッシュ、接合、性能

- 前側既存舗装の端から離れた地域座標の約70m×34mが駐車ブロック範囲です。広場面・駐車線・歩行帯・縁石は別々の Blender メッシュとし、排水勾配のない空中平面でなく既存 Copernicus DSM の各点標高に合わせました。
- 最初は空撮だけから全面の舗装板を作りましたが、実ワールドの駐車場の一部に DSM より約0.39m上の既存道路三角形がありました。新舗装を無理に上げたり原道路を消したりせず、中央・北東道路アセットから抜いた28三角形で駐車線・横断帯・縁石の境を切り、原道路を覆わないようにしました。道路タイル読込前に緑地が駐車面を分断しないよう、下地アスファルトは原道路の下に連続させました。
- 既存87メッシュすべてのワールド座標の三角形指紋が一致。舗装の垂直84点は DSM の約32mm上、うち既存道路がある28点では下地が原道路の少なくとも345mm下、新表示と重なる道路点は0です。現地縦断測量や道路中心線からの離隔ではなく、プロジェクトメッシュ間の比較です。
- 最初の GLB は開いたフォント曲線に大きな面取りをかけ3.04MBでした。目線でほぼ見えない面取りをなくし、曲線分割を減らし、黒い字画と厚みを保って最終 Meshopt GLB を**1,588,352 B**に削減しました。既存比205,712 B増で、元キャンパス面は簡略化していません。

## レンダー比較

Blender のカメラ・レンズ・照明を固定し、追加コレクションだけを切り替えました。写真ではなく実際の Blender レンダーで、比較用地形と既存アスファルトのサンプルを含みます。

| カメラ | 変更前 | 追加後 |
| --- | --- | --- |
| 楊亭路側の公開広場 | [以前](../../renders/cityhall-public-parking-before.jpg) | [広場・駐車場](../../renders/cityhall-public-parking-after.jpg) |
| 本館上部の石材帯 | [以前](../../renders/cityhall-public-brush-before.jpg) | [立体筆文字](../../renders/cityhall-public-brush-after.jpg) |

実際の Vite ビューアーで当該 GLB だけを候補バイトに変え、地域レイヤーと一緒に開きました。[390px ウェブ](../../renders/cityhall-public-390-browser.jpg) · [1280px ウェブ](../../renders/cityhall-public-1280-browser.jpg)。駐車場視点を本館・キャンパス視点に加えました。ローカル再生検証であり、本番配信完了ではありません。

## 再生成

    node scripts/extract-cityhall-public-ground.ts assets/gyeongju.glb data/gyeongju-cityhall-public-ground.json
    node scripts/extract-cityhall-public-roads.mjs data/gyeongju-cityhall-public-roads.json assets/road-network-central.glb assets/road-network-northeast.glb
    blender -b --python-exit-code 1 --python scripts/build-cityhall-public-surroundings.py -- models/gyeongju-cityhall-campus.blend build-cityhall --brush-font /path/to/NanumBrushScript-Regular.ttf --render
    gltfpack -i build-cityhall/gyeongju-cityhall-public-surroundings-raw.glb -o assets/gyeongju-cityhall-exterior.glb -cc -noq -kn -km
    node --test tests/gyeongju-cityhall-exterior.test.mts tests/gyeongju-cityhall-public-surroundings.test.mjs

互換比較では CITYHALL_BASELINE に以前の正式 GLB を指定できます。保存場所に関係なく編集原本はメートル座標で、ウェブ出力だけがプロジェクトの1km単位です。
