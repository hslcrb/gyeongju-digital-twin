# 慶州・金蔵台：2012年に復元された楼閣の外観

[原文](GEUMJANGDAE-PAVILION.ko.md) · [English](GEUMJANGDAE-PAVILION.en.md) · 日本語

慶州市石長洞・山38-9の現楼閣を、公開されている外観に基づく独立アセットとして作りました。**正面5間、開口を支える赤い柱、黒灰色の入母屋瓦と反り上がる隅、青緑の格子欄干、「金藏臺」の扁額、直下の石垣**を実メッシュで分けています。目に見える立面と兄山江を向く固定視点だけで、新しい遊歩道や水辺施設は作っていません。

![復元金蔵台の外装アセット、Blender Cycles](../../renders/geumjangdae-pavilion-exterior.jpg)

## 資料と近似

- [慶州市の2012年復元竣工記録](https://www.gyeongju.go.kr/news/page.do?mnu_uid=1336&parm_bod_uid=89968&step=258)、[慶州文化観光の金蔵台](https://search.gyeongju.go.kr/tour/page.do?cmd=2&con_uid=187&mnu_uid=4715)、[公式の展望案内](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4865)で現楼閣が2012年の復元であることを確認しました。市が示す基壇の約18 × 10 mを参照し、旧跡や報告書にある推定建物の全体は再現していません。
- [韓国観光公社の正面写真](https://tong.visitkorea.or.kr/cms/resource/28/2757028_image2_1.jpg)、[2024年の公開斜景](https://ojsfile.ohmynews.com/STD_IMG_FILE/2024/0422/IE003291555_STD.jpg)、[慶州市の公開眺望写真](https://www.gyeongju.go.kr/design/tour2019/img/sub/course/view29.jpg)から、右側から見た扁額、欄干、柱、軒を照合しました。写真、地図タイル、フォントのバイナリは入れていません。瓦寸法、丹青の細部、側面の比率は見た目の近似です。
- © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)、ODbL。[考古学区域1196816764](https://www.openstreetmap.org/way/1196816764)と[史跡標識11104980876](https://www.openstreetmap.org/node/11104980876)は現楼閣の屋根外形ではないため、直接の配置には使いません。市の観光ピンも参考のみです。[Esri World Imageryのレベル19](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer)から屋根中心を約[35.86074385,129.20101047]、長軸を約53.41°としました。21.25 × 14.8 mの屋根外形は画面用のデザイン近似です。
- 固定視点には[兄山江のOSM水系353253952](https://www.openstreetmap.org/way/353253952)の方向だけを使います。既存の西川左岸詳細は興武公園の南で別の範囲を扱い、金蔵台直下の水面ではありません。合流部の水・水位、南川、公共交通、旅客施設、経路、照明運用は追加していません。参考レンダリングでは川の方角の地形が見えますが、近くの独立水面はありません。

## 実装と検証

- ワールド1単位は1 km、xは東、yは高さ、−zは北です。アンカー [−.9015678825,.0732588426,−3.1943615813]。実際のgyeongju.glbの広域DSMへレイキャストし、基壇の底を合わせました。現地の段差は測量しておらず、表示上の勾配で見える基壇が実際と同じ高さとは断定できません。
- ワールド編集用BlenderとGLBは楼閣の外観だけです。広域DSM、兄山江、西川、道路、歩道、水面を変更・切り抜きしません。川方向と外側からの固定視点は場所のJSONにあり、別の境内や水辺の動線には続きません。
- `scripts/derive-geumjangdae-pavilion.py` が公開航空資料とOSMからアンカーを配置し、`scripts/sample-geumjangdae-pavilion.ts` が実際の既存地表の接点を抽出します。Blenderの `scripts/build-geumjangdae-pavilion.py` は編集用ファイルとCyclesの2枚を作ります。ウェブGLBはgltfpack -cc -kn -ke -vpf -vn 12で圧縮。`scripts/verify-geumjangdae-pavilion.blender.py` と `tests/geumjangdae-pavilion.test.mts` は再度開いたBlenderと再読み込みしたMeshoptで、開放柱、屋根、アンカー、基壇の接地を確認します。

![楼閣の柱間から川の方を見た固定視点、Blender Cycles](../../renders/geumjangdae-pavilion-vista.jpg)

[第13回のBlender編集原本：楼閣と固定カメラ](../../../models/gyeongju-night-facilities-13.blend)。広域の高さを2倍表示するウェブの場所メタデータと、表示高さをそのまま記録するBlenderカメラを分けました。実ブラウザの画角で柱と欄干が見え、回帰テストには両カメラの初期目線と注視点を含めています。

![固定視点のWebGL検証、幅1280pxのChromium](../../renders/geumjangdae-vista-browser.jpg)
