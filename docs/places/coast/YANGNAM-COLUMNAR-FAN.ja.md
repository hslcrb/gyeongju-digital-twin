# 慶州・陽南の扇形柱状節理：公開露頭

[原文](YANGNAM-COLUMNAR-FAN.ko.md) · [English](YANGNAM-COLUMNAR-FAN.en.md) · 日本語

邑川国立ジオパークの扇形露頭を表現した景観モデルです。海に向かって複数方向に伸びる柱は、板上の線や同じ角度の六角柱ではありません。それぞれ傾きの異なる立体で、両端には五角形・六角形を中心に四角形〜八角形の不規則断面、小さな破断、低い基部を作りました。灰褐色の風化帯と波で濡れた暗い部分を分けています。水深・潮汐・移動経路・アクセス条件、展望台や施設の内部・運営は対象外です。

## 根拠と限界

- [国家遺産庁・天然記念物第536号 慶州陽南柱状節理群](https://heritage.go.kr/heri/cul/culSelectDetail.do?ccbaAsno=0005360000000&ccbaCpno=1363705360000&ccbaCtcd=37&ccbaKdcd=16&pageNo=1_1_1_0)、[慶州市の指定遺産解説](https://www.gyeongju.go.kr/tour/page.do?chaNo=3889&cmd=2&mnu_uid=4799)：全体として水平に近い柱状節理と扇形の露出部が発達します。全長1.7kmの一覧ではなく、写真の代表的な露頭だけを制作しました。
- [慶州市文化観光の展望台ページ](https://www.gyeongju.go.kr/tour/page.do?cmd=2&con_uid=265&mnu_uid=4715)、[韓国観光公社の公開空撮画像](https://tong.visitkorea.or.kr/cms/resource/05/3083105_image2_1.png)、[国立ジオパークの公開映像](https://www.youtube.com/watch?v=4sDuWBGi0xY)は、外縁の扇の曲線、露岩の暗い水際、柱の向きの参考にのみ使用しました。公開ファイルや Blender 材質に元写真・キャプチャーを含めません。
- [チェ・ジョンムンほか、2011年秋季地質科学合同学術発表会235頁、韓国地質資源研究院公開文書](https://data.kigam.re.kr/ieg/cmmn/downloadFile.do?fileName=Z1113230.PDF)は、EC-2 の放射状配置と五角形・六角形の優勢を報告しています。EC-2 の公表基準座標は35.686088889、129.475302778。調査地点であり、OSM 露頭ポリゴンの頂点、モデルの外縁・配置中心とは同一視していません。
- © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)、[主露頭1210815300](https://www.openstreetmap.org/way/1210815300)、[北側隣接露頭1210831785](https://www.openstreetmap.org/way/1210831785)、[公開海岸線1322778692](https://www.openstreetmap.org/way/1322778692)、[公開展望地点ノード2478562998](https://www.openstreetmap.org/node/2478562998)。基準点は露頭ポリゴン内です。角度・柱の幅と長さ・標高・範囲は観察による視覚近似です。北側の岩は OSM 輪郭に沿って低く表現するだけです。個々の列に現地実測値は適用していません。

## 配置

- 地理配置は `yangnam-columnar-fan-city.blend`／`yangnam-columnar-fan-city.glb`。ワールド1単位＝1km、x は東、y は高さ、−z は北。基準 `[23.8182403429,.001,16.2302603792]`、詳細は `yangnam-columnar-fan-placement.json`。編集用 `yangnam-columnar-fan.blend` では Cycles 用の静止した泡・表示用の水・照明を別コレクションに入れ、書き出しません。
- 既存 `gyeongju.glb` の粗い DSM は、写真の水面と露岩を約8.5m高の滑らかな斜面で覆います。新 GLB が読み込まれた場合のみ露頭区画の `경주시_전역_·_Copernicus_DSM` に `[23.6812403429,16.0665603792,24.0452403429,16.3585603792]` を適用します。外縁は実配信の地域 GLB の三角形に合わせ、内陸地形は維持します。既存海面・道路は切りません。造形の下に元の水面が見えるのは表示上の切り欠きで、水深データではありません。
- 再生成は `python extract-yangnam-yard.py public-osm.xml outcrop.json`、`node extract-yangnam-regional-dsm.ts assets/gyeongju.glb packed-terrain.json`、`blender -b --python-exit-code 1 --python build-yangnam-fan.py -- outcrop.json packed-terrain.json out`、`gltfpack -i out/yangnam-columnar-fan-city-raw.glb -o out/yangnam-columnar-fan-city.glb -cc -kn -ke -noq`。必要に応じ Node スクリプトの `YANGNAM_REPO` に Three.js が入ったプロジェクトを指定します。
- Blender ネイティブで閉じた断面、実際の放射方向・傾き、陸地の維持、水面下の表示上の切り欠きを検査します。Three.js GLTFLoader と MeshoptDecoder で最終アセットと基礎を開き、継ぎ目の高さと水面・地形の関係を再検査します。メッシュ継ぎ目の誤差は現地形状の誤差ではありません。

[編集用 Blender バンドルの陽南シーン](../../../models/gyeongju-night-facilities-05.blend)

![陽南海岸から見た扇形露岩の Cycles レンダー](../../renders/yangnam-columnar-fan-oblique.jpg)
![多角形断面と放射状の柱が接する実際の Blender レンダー](../../renders/yangnam-columnar-fan-cross-sections.jpg)

入力形状と表示地形は[公開 OSM の露岩抽出](../../../data/yangnam-outcrop.odbl.json)、[地域 DSM 接合用の抽出](../../../data/yangnam-reference-dsm.json)、[軸と断面数の検査データ](../../../data/yangnam-columnar-fan-axes.json.gz)に記録しました。岩石全数の測量や水中モデルではありません。
