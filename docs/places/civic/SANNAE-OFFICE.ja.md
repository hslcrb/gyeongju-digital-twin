# 山内面行政福祉センター：文福路1822の現庁舎の公開正面

[原文](SANNAE-OFFICE.ko.md) · [English](SANNAE-OFFICE.en.md) · 日本語

慶州市山内面義谷里182-5（文福路1822）の現センターのうち、公開正面を確認できる**2階建ての行政棟**のみを制作しました。旧義谷2ギルの施設、同じ敷地の3階建て福祉棟、向かいのアハセンターとは別です。窓口、屋内、背面施設、私有地、運営、出入りの経路、駐車場、警備機器、屋外設備はモデル化していません。市の写真内の人物、一時表示の竣工式文言、市の公式ロゴも配布しません。

## 根拠と位置合わせ

- 市の[山内面概要](https://www.gyeongju.go.kr/village/sannae/page.do?mnu_uid=525)と[公式所在地](https://www.gyeongju.go.kr/village/sannae/page.do?mnu_uid=527)に文福路1822と義谷里182-5が示されています。公開地図の点 (35.7557870, 129.044070) は敷地を示し、この建物の中心ではありません。
- [市の公式竣工記録](https://gyeongju.go.kr/mayor/page.do?mnu_uid=1393&pageNo=262&pageOrder=0&pagePrvNxt=1&pageRef=0&parm_bod_uid=174344&parm_mnu_uid=1334&srchBgpUid=-1&srchColumn=&srchEDate=&srchEnable=1&srchKeyword=&srchSDate=&srchVoteType=-1&step=258)、[市の公開竣工正面写真](https://www.gyeongju.go.kr/upload/board/board_1334/bod_174344/7F7E2334956341C08D5CAC6FF7359127.jpg)、[式典の公開参考写真](https://www.newsis.com/view/NISX20191024_0000809160)、[2019年の移転告知](https://gyeongju.go.kr/village/angang/page.do?mnu_uid=378&pageNo=5&pageOrder=0&pagePrvNxt=1&pageRef=0&parm_bod_uid=167961&parm_mnu_uid=0&srchBgpUid=-1&srchColumn=&srchEDate=9999-12-31&srchEnable=1&srchKeyword=&srchSDate=1960-01-01&srchVoteType=-1&step=258)を参照しました。石造外装の格子、中央キャノピーと上部の窓、左の幅広い窓群と右の細い縦窓、暗色の四方に傾斜する屋根を分けました。窓の寸法・間隔・色と屋根の高さは概算で、専門測量ではありません。側面と背面は外形を閉じ、未確認の窓や入口は設けません。
- [OSM way 175377159](https://www.openstreetmap.org/way/175377159) は義谷2ギル5のため現庁舎には使いません。現棟に合う別の OSM 面は確認できませんでした。[北を上にした Esri 航空 z18](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/18/103159/225039)では公式ピン東の横長の暗い屋根を、接続する東側福祉棟とは別に読み取りました。4点は (20.7,152.7)、(104.2,162.1)、(98.9,198.9)、(15.1,189.4)、中心は北緯35.75577761°・東経129.04435726°です。軒基準約41.38×17.98 m、内に寄せた外壁約38.95×15.82 mはモデル値です。地番・棟の区別は確認しましたが、測量や竣工図と同じデータではありません。
- 配布中の地域 DSM assets/gyeongju.glb（Git blob 936fec0a7e2bb40502693912f4f647e30812f7dd）と同じバイトから三角形を解凍しました。中心385.360、外壁四隅384.800–385.921、基壇上面基準385.991はビューアーの表示高で、現地標高ではありません。外壁直下でのみ各隅に自然につなぎ、DSM や周辺道路・林・広場を変更、被覆、削除していません。建物への投影三角形の重なりと市街モデルに属する候補はともに0。ローカル市街比較と異なり地域 DSM は配布と同一です。

## 編集と検証

- models/sannae-office.blend は前面石材、暗い不透明な窓、窓枠、キャノピー、屋根、公開名称板の文字を個別編集できます。一般書体で描き直し、ロゴや写真は入れていません。写真とは別に Noto Serif CJK から文字メッシュを作りました。閉じた非可動面で、GLB に照明、人物、外部 URI、単独地面はありません。
- assets/sannae-office.glb はワールド座標の Meshopt、175976 B、三角形24,478、18材質、ドローコール51 → 18です。実 Cycles 2カットと WebGL キャプチャーは docs/renders/sannae-office-{front,portico,browser}.jpg。Chromium の ?place=sannae-office でモデル取得1件・選択・読み込まれたレイヤーを確認します。Node は実バッファとレイで旧 OSM 棟の混入防止、航空座標、DSM の基壇、削除のない範囲、2層の窓、中央ガラスと左右の不透明性を確認します。

```sh
python scripts/derive-sannae-office.py /path/osm.xml /path/official-map.html data/sannae-office.json
node scripts/inspect-sannae-context.ts assets data/sannae-context.json
blender -b -t 8 --python-exit-code 1 --python scripts/build-sannae-office.py -- out/sannae --render
python scripts/prepare-sannae-place.py out/sannae/grade.json src/sannae-office-place.json
node_modules/.bin/gltfpack -i out/sannae/sannae-office.glb -o assets/sannae-office.glb -cc -vp 16 -vn 10 -km
node --test tests/sannae-office.test.mjs
npm run build
CHROMIUM=/path/to/chromium SHOT_DIR=docs/renders node tests/browser-sannae-office.ts
```
