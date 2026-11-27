# 慶州南山・茸長寺谷三層石塔：公開外観と岩盤との接合

[原文](YONGJANG-PAGODA.ko.md) · [English](YONGJANG-PAGODA.en.md) · 日本語

内南面茸長里山1-1に現存する宝物、**慶州南山茸長寺谷三層石塔**1基と、その真下の露岩だけをモデル化しました。南山洞東西三層石塔、茸長渓第3寺址の塔、茸長寺谷の石造如来坐像・磨崖仏とは別です。旧寺院、階段、登山道とアクセス案内、発掘部材、樹木配置、塔内部、舎利孔は対象外です。

## 公開資料と近似の範囲

- [国家遺産ポータル](https://www.heritage.go.kr/heri/cul/culSelectDetail.do?VdkVgwKey=12%2C01860000%2C37&pageNo=1_1_1_0)と[国家遺産庁の解説](https://my.heritage.go.kr/public/commentary/culSelectDetail.do?ccbaAsno=0001860000000&ccbaCpno=1123701860000&ccbaCtcd=37&ccbaKdcd=12)で、別の下層基壇を築かず岩盤を使う現存三層塔と確認しました。[全景](https://digital.khs.go.kr/heri/imageViewObjectStorageFile.do?ctptNo=1123701860000&type=O&sn=1)、[正面](https://digital.khs.go.kr/heri/imageViewObjectStorageFile.do?ctptNo=1123701860000&type=O&sn=2)、[岩盤と外観](https://digital.khs.go.kr/heri/imageViewObjectStorageFile.do?ctptNo=1123701860000&type=O&sn=3)、[反対側](https://digital.khs.go.kr/heri/imageViewObjectStorageFile.do?ctptNo=1123701860000&type=O&sn=5)など同庁の公開画像6点は外形と岩盤接点の参照のみです。写真、航空タイル、外部テクスチャは収録していません。
- [韓国民族文化大百科事典](https://encykorea.aks.ac.kr/Article/E0002849)に基づき、高さ442 cm、岩盤上6 cmの受け、1段の上層基壇と面石7枚、甲石上の二段受け、塔身3つ、各屋蓋石の下の四段受けを反映しました。初層が長く2・3層が短く、軒先だけを軽く反らせています。相輪と内部は作らず、最上層の刹柱跡の深い穴は写真上の視認性・寸法不足で省きました。基壇の幅、細部比率、向き、岩盤の肌と外周は写真の概算で、測量・スキャンではありません。
- 公開の[OSM N6478262287](https://www.openstreetmap.org/node/6478262287) v4（北緯35.7811597°、東経129.2228455°）を使用しました。[北を上にした Esri 航空 z18](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/18/103136/225169)で影と明るい岩盤のある同じ尾根と照合しました。点はタイル (52.345,232.314)。明るい露岩は区別できますが、塔の外周と屋根中心は不明のため点を独自に動かしていません。約8°の方位は公開写真からの概算です。
- 配布と同じ assets/gyeongju.glb（Git blob 936fec0a7e2bb40502693912f4f647e30812f7dd）の Copernicus DSM を解凍し、三角形の高さを補間しました。点の表示高626.982 m、基壇四隅625.651–628.313 m、露岩上の塔基準約628.853 mはアプリの垂直スケール上の値です。粗い DSM の斜面を基壇に拡大せず、最高の隅より0.54 m高い小さな水平接点に接合しました。不規則な岩盤の13頂点外周を DSM に60 mm沈め、内側を滑らかにつなぎました。半径4.8 m以内の約8×7 mのみで、周辺 DSM・衝突面・道路・森林は変えません。広い覆い地形や人工垂直壁はありません。
- 実際に読み込んだモデルとの投影三角形に接触はなく、余裕込みの境界から三陵2,130 m、統一殿2,335 m、仏国寺9,756 m以上です。市街 OSM 建物の候補もなくマスクは不要です。都市の解凍はローカルコピー、地域 DSM は配布元と同一です。ウェブの背後の木は既存林で、他の角度では既存の手続き樹木が手前に来るため、初期カメラは露岩と塔が見える側に固定しました。

## 成果物と検証

編集元は models/yongjang-pagoda.blend。広域 DSM のプレビューと照明は文書用 Cycles シーンだけです。ウェブ用 assets/yongjang-pagoda.glb は塔と局所露岩だけで、光、カメラ、写真、地形はありません。Blender の手続き的な表面を glTF 化せず、直接記録した石色の基本パレットを使用します。61,912 B、5,330三角形を維持し、Meshopt の結合でドローコールを41から11に削減しました。実 Cycles 2カットと1152×800の WebGL は docs/renders/yongjang-pagoda-{outcrop,stonework,browser}.jpg にあります。Vite の ?place=yongjang-pagoda は同じワールド座標のアセットを一度だけ要求してレイヤーを表示します。

```sh
python scripts/derive-yongjang-pagoda.py /path/to/osm-bbox.xml data/yongjang-pagoda.json
node scripts/inspect-yongjang-context.ts assets data/yongjang-context.json
blender -b -t 10 --python-exit-code 1 --python scripts/build-yongjang-pagoda.py -- out/yongjang --render
python scripts/prepare-yongjang-place.py out/yongjang/grade.json src/yongjang-pagoda-place.json
node_modules/.bin/gltfpack -i out/yongjang/yongjang-pagoda.glb -o assets/yongjang-pagoda.glb -cc -vp 16 -vn 10 -km
node --test tests/yongjang-pagoda.test.mts
npm run build
CHROMIUM=/path/to/chromium SHOT_DIR=docs/renders node tests/browser-yongjang-pagoda.ts
```

[第18回 Blender 原稿の塔と露岩](../../../models/gyeongju-night-facilities-18.blend)・[南山の既存林とともに映した Chromium](../../renders/yongjang-pagoda-browser.jpg)。
