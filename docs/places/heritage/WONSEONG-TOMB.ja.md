# 外東の元聖王陵（掛陵）：現存する墳丘と外部石造

[原文](WONSEONG-TOMB.ko.md) · [English](WONSEONG-TOMB.en.md) · 日本語

史跡**慶州元聖王陵（掛陵）**の現在の墳丘外部に限った3Dメッシュ。金庾信墓・太宗武烈王陵とは対象・位置が異なる。墳丘、すぐ接する円形の護石と笠石、細い扇形石板帯、円形欄干、正面やや東の四角い石像だけを含む。内部、地下、発掘遺構、伝説の池、新たな進入路や散策路は作っていない。中心から約80 m離れた獅子像、人物像、石柱群も収録しない。

## 資料と位置検証

- [国家遺産庁のポータル](https://www.heritage.go.kr/heri/cul/culSelectDetail.do?ccbaCpno=1333700260000&pageNo=1_1_1_1)、[慶州市の解説](https://www.gyeongju.go.kr/tour/page.do?chaNo=3244&cmd=2&mnu_uid=4798)、国家遺産庁公開の[航空写真](https://digital.khs.go.kr/heri/imageViewObjectStorageFile.do?ctptNo=1333700260000&type=O&sn=1)、[正面](https://digital.khs.go.kr/heri/imageViewObjectStorageFile.do?ctptNo=1333700260000&type=O&sn=2)、[近くの四角い石像](https://digital.khs.go.kr/heri/imageViewObjectStorageFile.do?ctptNo=1333700260000&type=O&sn=3)、[欄干近景](https://digital.khs.go.kr/heri/imageViewObjectStorageFile.do?ctptNo=1333700260000&type=O&sn=4)、[護石浮彫の近景](https://digital.khs.go.kr/heri/imageViewObjectStorageFile.do?ctptNo=1333700260000&type=O&sn=5)を照合した。写真・航空画像の原本や文様画像は成果物に含めない。
- [韓国民族文化大百科事典](https://encykorea.aks.ac.kr/Article/E0002826)の直径23 m、高さ6 m、約95 cmの護石、二つの面石の間にある十二支の浮彫石、約1.1 m幅の石板帯、現存25本の石柱、現在の復元欄干2段を基準とした。公式写真では武装姿の浅浮彫が見える。公開写真の馬像は南面に別の浅彫りで表現し、残る11体の体と帽子の輪郭は浮彫の存在と位置のみを示す。全動物の頭部・姿勢・摩耗を確認した複製ではない。
- [OSMの掛陵ノード](https://www.openstreetmap.org/node/5923867886)と[Wonseongピン](https://www.openstreetmap.org/node/5923867786)は名称確認のみ。実際の墳丘中心よりそれぞれ約54.82 m、27.68 m南にある。[Esri北向き航空画像z18](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/18/103156/225240)と[北の隣接タイル](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/18/103155/225240)で円形縁の見える弧を公式航空写真と照合した。タイル (39.5, 22.1) を中心とし、計算座標は35.75978985°N、129.32028025°E。小さな四角い石像のタイル座標 (46.2, 52.5) は東に約3.24 m、南に約14.71 m。測量値ではなく、北側は林で一部隠れている。
- 配布版と同じ assets/gyeongju.glb Git blob 936fec0a7e2bb40502693912f4f647e30812f7dd のCopernicus DSMをデコードした。中心237.755、欄干柱周辺235.804–239.794、正面石像中心235.402は表示上の高さで、現地標高や実測ではない。アプリ内で約4 mの高低差があるため、石基壇・欄干・石板帯を各地形三角形に合わせた。文献どおりの現地水平面や細部石材の高さを再現したとはしない。頂上は中心DSM +6 mで、滑らかな曲面の端だけ石基壇へつなげた。DSMを切ったり大きな外部平面を敷いたりしていない。
- 既存モデルとの投影三角形の重複なし。周囲4 mを含む保守的な基準で金庾信墓まで約15.04 km、武烈王陵13.90 km、五陵12.14 km、仏国寺3.39 km。都市建物マスクの候補はない。都市モデルは当時のローカルファイルを検証し、配布版との同一性を確認したのは広域DSMだけ。周囲の地表・道・森林の元資料は変更していない。再構成メッシュが読み込まれた場合のみ、墳丘の半径13 mに入ったESAベースの仮想下層樹冠9個を除外して、墳丘上に木が生える誤表示を解消する。同じサンプルの37 m以内にある外の根元43個と、さらに遠い森は維持する。ロード失敗時はこの例外を適用しない。

## 編集と検証

- models/wonseong-tomb.blend：編集可能な11メッシュとCycles比較カメラ。元DSMプレビューは別コレクションで、墳丘GLBには入らない。墳丘は単色ではなく曲面と頂点の芝色を使う。外の石の目地・浮彫・二段欄干・正面の四角い石像は実メッシュ。
- assets/wonseong-tomb.glb：156,680Bのワールド座標Meshopt、26,292三角形、8材質、ドローコール24 → 8。写真・カメラ・外部URI・独立地面なし。メッシュは中心から半径17 m未満。
- docs/renders/wonseong-tomb-{mound,stonework,browser}.jpg：実際のCycles全景・護石近景、Chromiumの ?place=wonseong-tomb でのロード、リクエスト1回、レイヤー状態。NodeでOSMのずれ、航空座標の逆投影、欄干2段の高さと25個の末端石、墳丘高・頂点色、石像の接地を確認した。

```sh
python scripts/derive-wonseong-tomb.py /path/to/osm-bbox.xml data/wonseong-tomb.json
node scripts/inspect-wonseong-context.ts assets data/wonseong-context.json
blender -b -t 8 --python-exit-code 1 --python scripts/build-wonseong-tomb.py -- out/wonseong --render
python scripts/prepare-wonseong-place.py out/wonseong/grade.json src/wonseong-tomb-place.json
node_modules/.bin/gltfpack -i out/wonseong/wonseong-tomb.glb -o assets/wonseong-tomb.glb -cc -vp 16 -vn 10 -km
node --test tests/wonseong-{tomb,forest}.test.mjs
npm run build
CHROMIUM=/path/to/chromium GYEONGJU_NIGHT_WONSEONG_AND_CHEOKSA_ONLY=1 node tests/browser-smoke.ts
```
