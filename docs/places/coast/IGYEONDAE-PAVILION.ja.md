# 慶州・利見台：復元された利見亭の外観と公開眺望

[原文](IGYEONDAE-PAVILION.ko.md) · [English](IGYEONDAE-PAVILION.en.md) · 日本語

甘浦邑大本里661にある、**1970年代に復元された利見亭の外観**を制作しました。新羅時代の建物をそのまま復元したという意味ではありません。灰色の入母屋瓦屋根、外へ反る隅木、基壇、朱色の柱と手すり、公開の扁額を造形しました。亭の前から開放された柱間の先に文武大王陵・大王岩を望む固定視点も用意しています。別の墓域である大王岩や感恩寺跡、海、交通施設は変更していません。

![公開されている亭の外観、Blender Cycles](../../renders/igyeondae-pavilion-exterior.jpg)

## 根拠と近似

- [国家遺産ポータルの史跡・慶州利見台](https://www.heritage.go.kr/heri/cul/culSelectDetail.do?ccbaCpno=1333701590000&pageNo=1_1_1_1)、[デジタルサービスの正面と1978〜79年の整備履歴](https://digital.khs.go.kr/heri/heriDetail.do?ctptNo=1333701590000&ctptUid=13898859674979300780)、[慶州文化観光の外観・航空写真](https://www.gyeongju.go.kr/tour/page.do?chaNo=3275&cmd=2&mnu_uid=2517)。屋根、開放的な木柱、外部の基壇は韓国観光公社の[正面](https://tong.visitkorea.or.kr/cms/resource/73/2493173_image2_1.jpg)と[側面](https://tong.visitkorea.or.kr/cms/resource/76/2493176_image2_1.jpg)写真で照合しました。扁額は写真で確認できる右からの「利見亭」を文字輪郭にし、参照写真はテクスチャや配布物に含めていません。
- © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)、ODbL。[建物面1509828599](https://www.openstreetmap.org/way/1509828599)と[展望ノード1503595844](https://www.openstreetmap.org/node/1503595844)は別です。[Esri World Imagery](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer)のレベル18で現存の入母屋屋根の位置を照合しました。OSM 外周の13.76×9.39 mはモデル範囲の概算で、実測図ではありません。軒の層、石材、丹青は写真をもとに簡略化しています。
- 開放された亭の外から見える床と手すりのみで、新しい歩行経路、地形へのアクセス点、交通施設や危険情報はありません。周辺の別史跡も追加していません。大王岩はアプリ既存のアセットで、距離と角度は画面上の値です。Cycles 比較用では、概略 DSM が覆う海の一部を OSM 海岸線22493499でマスクしましたが、元のレンダー背景に限り、アプリには書き出しません。海岸線、波、泡、水深は変更せず、既存の海は静止背景の比較用だけです。

## 接合と確認

- 1ワールド単位は1 km、x=東、y=高さ、−z=北。アンカー [24.6091693584, .0243985733, 9.7529137587]。長軸方位は約24.06°で、OSM 外周から推定した24.89°とは約0.83°の差があります。基壇は実際に配布した `gyeongju.glb` の Copernicus DSM に高さを合わせ、斜面に応じて露出量だけを変えました。画像と外観を合わせたもので、実際の地理標高ではありません。
- 92地点で基壇が約0.178〜0.219 m埋まることを確認し、周囲に地形のマスクや切り取りはありません。柱間を通る9本のレイ、屋根12地点の高い中央と低い軒、大王岩方向の遮蔽、感恩寺跡・大王岩との位置の重複がないことも確認しました。
- ワールド座標の編集用 igyeondae-pavilion-exterior-city.blend と最適化 igyeondae-pavilion-exterior-city.glb は亭だけを含みます。ローカル編集元の比較用地形と海、照明、視点は配布モデルに含めません。位置は igyeondae-pavilion-placement.json です。
- 再現：公開 OSM で derive.py を実行し、sample.mjs で配布地面を抽出、Blender build.py でレンダーと原稿を生成して gltfpack -cc -kn -ke -vpf -vn 12 で圧縮します。Blender verify.py と Three.js verify.mjs の再読込ログを用意しています。

![亭の柱越しに見る既存の東海、Blender Cycles](../../renders/igyeondae-pavilion-vista.jpg)

[第12回 Blender 原稿](../../../models/gyeongju-night-facilities-12.blend)。都市ビューアーでは外観と大王岩の眺望を別々に選べます。約735 m先の大王岩を見ながら近くの柱が欠けないよう、この眺望カメラだけ近クリップ面を0.22 mにしました。近距離外観とほかの都市カメラの範囲は従来通りです。原稿用の地表サンプルは `node scripts/sample-igyeondae-ground.ts` で作成します。
