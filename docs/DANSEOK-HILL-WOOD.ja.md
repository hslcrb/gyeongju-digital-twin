# 断石山南の花郎の丘：草地の樹冠と低木

[原文](DANSEOK-HILL-WOOD.ko.md) · [English](DANSEOK-HILL-WOOD.en.md) · 日本語

## 制作したシーン

断石山頂に森を新たに塗ったわけではない。山頂POI（35.7946190°N、129.0889232°E）は元の位置と広域地形を保つ。約2.69 km南、花郎の丘の乾いた草地の孤立した樹冠を補強した。中心はWGS84の35.770481°N、129.090310°E付近。「断石山南の草地の樹冠」と「松葉と樹皮」は同じ地理モデルを異なる距離・角度から見る。瞑想岩自体、崖の実測、新仙寺、展望台、施設、人、水衣池、歩行・登山路の形状は追加していない。

| 根拠 | 使用範囲 |
|---|---|
| [慶州市のおすすめ景観](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4870)、[花郎の丘の草原の公式写真](https://www.gyeongju.go.kr/design/tour2019/img/sub/course/bestshot4.jpg) | 古い曲がった松、背の高い広葉樹、高さの違う小さな樹冠という景観の組み合わせだけを判断。案内板は作っていない。 |
| [慶州市報・慶州国立公園提供資料](https://www.gyeongju.go.kr/webzine/GJstory/vol169/html/post/6101.html) | 断石山頂と新仙寺の入口を南の花郎の丘と区別。南稜の草地に古い松が点在するという説明を照合した。 |
| [国立公園公団の慶州探訪地図](https://www.knps.or.kr/front/portal/visit/parkMap.do?parkId=121900) · [国立公園のOSM境界](https://www.openstreetmap.org/relation/13117408) | 主峰とOK研修院方向の南稜の関係を確認。登山案内には転用していない。 |
| [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) z18 x225071–225073/y103145–103147 | 樹冠と緑地境界の手がかり。航空画像の代表的な樹冠中心22点を地上の根元位置の近似に使った。画像や航空表面の生成物はバンドル・原本に再収録しない。 |
| [OSMの地域地図](https://www.openstreetmap.org/#map=17/35.7705/129.0904) | 草地の境界を読むため、地図上の平面線形10本をモデルの保護範囲としてのみ使用。通行権、開放状況、舗装幅、登山状態は推定も表示もしない。要約ODbL値とway IDは `data/danseok-hill.odbl.json`。© OpenStreetMap contributors。 |
| 広域 `assets/gyeongju.glb` のCopernicus DSM | Blender・WebGLとも既存の表示高度に接地する。プロジェクトの表示倍率を含み、樹木ごとの実測高度ではない。 |

傾斜した元の景観の水平座標を保つ一方、個別の樹種・高さ・幹位置・当日の季節色を航空写真だけで判別したわけではない。写真に見える樹冠タイプを代表的に再構成した。22本は代表表現で、全数調査ではない。元DSMの粗い稜線は変更していない。

## Blenderで制作したもの

- 松の形6つに、曲がった連続する幹・樹皮の溝、高さごとの枝・小枝、細い松葉の実メッシュを用意した。高木3本は広がった多幹型の広葉樹。若木6本と低木7本は別形状で、近くからも葉と茎の大きさを区別できる。草地5か所に計15,008面の草葉リボンを接地させた。平面の色板、背景写真、単色緑の塊は使っていない。
- 22本すべてで簡略メッシュと詳細メッシュのワールド行列を一致させた。遠くでも同じ幹と樹冠外形になるよう、枝先座標と個々の葉の分布を合わせながら三角形を減らした。切替距離を木ごとに少し変え、ヒステリシスを適用した。周辺に不要な動的植生ループは追加しない。
- 高木・若木の樹冠半径付近だけを小さなESAマスク15個で重複除去した。低木のために高木を消してはいない。新GLBの正常な読み込み後だけ適用する。遠景の市域森林、無関係な林縁、DSM、水、道、他地点の認証・配信には影響しない。
- 二つの視点に限り、既存の太陽光で幹と元の地形の間に影を落とす。元地形のメッシュ、色、法線、高さは変えず、選択を離れると元の影設定に戻る。地形・建物・樹木を実測で置き換えたわけではない。

## ファイルと検証

- ブラウザー：`assets/danseok-hill-wood-edge.glb`、2,510,580B。Meshopt位置圧縮誤差の上限1 mmをエンコード時に検査。独立背景、画像、道路、水はない。
- 編集：`models/danseok-hill-wood-edge.blend`。木を個別オブジェクトにし、高木・小型樹冠・草と検証カメラを分離した。元DSMの小さな検証用複製はBlender編集・描画文脈だけにあり、GLBへ出力しない。
- Cycles実画像1110×720：`models/danseok-wood-hill.jpg`、`models/danseok-wood-pine.jpg`。新植生と元地形の一部だけを検証した。現地写真やブラウザー画像ではない。
- Chromium SwiftShader実WebGL：`models/danseok-browser-{desktop,mobile,detail}.jpg`。760pxと390pxで遠景に簡略版22本をすべて表示し、近景では同じ22本の一部が詳細版に替わる。Nodeで接地、既存経路面と実樹冠最大半径の最小0.600 mの分離、実glTFデコード後の22個の同一ワールド行列、枝・葉のLOD境界維持を確認。元DSMへの根元22本のレイは設計接地67 mmに対し最大誤差0.454 mm、草の根元974点は最大8.46 mm、22樹冠の投影幅変動は最大0.576 m。本番ビルドのChromiumで遠景0/22、近景9/13、全域復帰、旧断石山頂、三陵、新GLB失敗を含む6シナリオが成功した。
- 生成：`scripts/extract-hill.py`（OSM・航空判読点）→ `scripts/extract-hill-terrain.ts`（既存DSM）→ Blender `scripts/build-hill.py` → `scripts/pack-hill.mts`（Meshopt）→ `scripts/meta-hill.py`（視点と植生マスク）。Blender PythonにShapelyが必要で、`BLENDER_VENDOR` でインストール先を指定する。
