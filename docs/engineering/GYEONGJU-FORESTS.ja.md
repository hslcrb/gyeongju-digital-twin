# 慶州市全域の山と森：実際の衛星植生範囲と標高地形

[原文](GYEONGJU-FORESTS.ko.md) · [English](GYEONGJU-FORESTS.en.md) · 日本語

慶州市の行政境界（市郡区コード47130）内で、衛星資料に樹木被覆が観測された場所だけに森林レイヤーを載せた。山は既存の慶州Copernicus WorldDEM DSM地形に合わせている。**森林と山頂の位置は出典データに基づき、個々の樹種・樹齢・位置は実測でなく代表配置である。**

## 原資料と範囲

- [ESA WorldCover 2021 v200](https://esa-worldcover.org/en/data-access)（[データDOI](https://doi.org/10.5281/zenodo.7254221)、CC BY 4.0）の4タイル `N33E126`、`N33E129`、`N36E126`、`N36E129` を使用。© ESA WorldCover project 2021 / Contains modified Copernicus Sentinel data 2021。10 mラスター分類 `10 Tree Cover` を24 mのシーンセル中心で標本化し、行政境界で切り出した。森林1,625,380セル、約936.22 km²。標本セル面積の合計であり公式森林統計ではない。山林庁の[林相図公開一覧](https://www.data.go.kr/data/15093362/fileData.do)は確認したが、市郡別の原本申請が必要なので収録していない。2021年以降の変化や実際の樹種は反映しない。
- 高さはプロジェクトの[Copernicus DEM](https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM) DSMを再利用した。地形は約250 mの標高グリッドで、表示高は既存同様2倍。ESAの10 m森林分類は山地の3D精度が10 mという意味ではない。根元は既存DSMの三角形面と同じ方法で高さを求める。道路・海岸の既存高度は変更していない。
- [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)と[Geofabrik韓国公開PBF](https://download.geofabrik.de/asia/south-korea.html)の2026-11-24T21:21:23Zスナップショットから、市域内の名前付き `natural=peak` 204ノードを抽出した（ODbL 1.0）。吐含山・金鰲峰・高位峰・断石山・亀尾山・舞蔵山・三台峰・小金剛山・狼山のショートカットがあり、他はドロップダウンで探せる。OSM表記の山頂標高とDSM表示高は別で、OSM未登録の山頂まで網羅するものではない。
- ハッシュ、データバージョン、個体ごとの出典は[被覆マニフェスト](../../data/gyeongju-forest-coverage.json)、[樹木マニフェスト](../../data/gyeongju-tree-stock.json)、[山頂抽出資料](../../src/gyeongju-mountains.json)に記録した。

## 近景の樹木モデル

4種とも元の公開者がCC0で配布した。遠景では地形の衛星樹冠テクスチャと簡略インスタンス、中景では複数層の樹冠シルエット、近景では以下の立体メッシュと材質を使う。CSSの錯視や緑一色の面に置き換えてはいない。

| 種類 | 原本 | 適用 |
| --- | --- | --- |
| マツ | [Tevy Scots Pine](https://tevy.dev/models/scots-pine) | 同じマツ属の視覚的代用で、アカマツ（*Pinus densiflora*）の正確なモデルではない |
| ナラ | [3DAssets Oak Tree Mature](https://3dassets.dev/assets/dense-temperate-forest-flora-oak-mature-7bc940c3) | 一般的なナラの樹形。公開者がAIによる制作補助を明記 |
| サクラ | [Tevy Cherry Blossom Tree](https://tevy.dev/models/cherry-blossom-tree) | 開花した観賞モデルで、現在の開花状況や特定種を示さない |
| イチョウ | [Tevy Ginkgo Tree](https://tevy.dev/models/ginkgo-tree) | 秋の樹形。保護グレーチングと土モデルは森林配置から除外 |

標高と連続した森のパッチを考慮する固定シードで配置した。マツ・ナラが主体で、サクラとイチョウは低地にまれに現れる。慶州ワールド・甘浦の既存詳細シーンに重ねて植えず、データ自体には境界の穴を作っていない。4原本は合計約813KBで、Basisデコーダーと3Dモデルは近づいた場合だけロードする。サンプル最大は遠景38,293、中景2,600、近景510インスタンス。モバイルでは全域表示直後に原本の樹木メッシュをダウンロードしない。

## ローカル検証と証拠

- 山地・森林全域の[ブラウザー画面](../renders/gyeongju-forest-regional.jpg)、[吐含山](../renders/gyeongju-forest-tohamsan.jpg)、[狼山](../renders/gyeongju-forest-lowland.jpg)、[390pxモバイル](../renders/gyeongju-forest-mobile.jpg)。
- `node --test tests/gyeongju-forest.test.mts`：実マスクのハッシュ・境界、樹種と配置の再現性、CC0モデルのハッシュの3検査。`npm run build` と `node tests/browser-forest.ts`：実際のChromium＋ソフトウェアWebGLの1280px・390pxで、広域表示直後の3Dダウンロードなし、吐含山移動後のGLB4件とBasisのロード、シェーダーエラーなし、キャンバス1枚を確認。実機FPS測定や公開配信成功を意味しない。
- 別の[吐含山編集用Blenderサンプル](../../models/gyeongju-forest-sample.blend)は西斜面約2.0×1.7 kmのDSMと被覆の抜粋、4種の原本メッシュ・材質、編集可能なコレクションインスタンスを含む。[西斜面の実Cycles](../renders/gyeongju-forest-cycles-toham.jpg)、[4種の比較](../renders/gyeongju-forest-cycles-species.jpg)は左からマツ、ナラ、サクラ、イチョウ。検証用であり慶州市統合Blender原本を置き換えない。

### 再現手順

```sh
python scripts/derive-gyeongju-forest.py --region data/gyeongju-scene.json.gz --tiles /path/to/worldcover-tiles --output assets/gyeongju-forest.bin --manifest data/gyeongju-forest-coverage.json
python scripts/extract-gyeongju-mountains.py --pbf /path/to/south-korea-latest.osm.pbf --region data/gyeongju-scene.json.gz --output src/gyeongju-mountains.json
node scripts/prepare-forest-blender-stock.mts /tmp/gyeongju-forest-stock
blender -b --python-exit-code 1 --python scripts/gyeongju-forest.blender.py -- --stock /tmp/gyeongju-forest-stock --output /tmp/gyeongju-forest-cycles
```

土地被覆の生成には `numpy`、`shapely`、`pyproj`、`rasterio`、山頂抽出には `osmium`、`shapely`、`pyproj` が必要。入力タイルとPBFは元の配布元から取得し、リポジトリには複製しない。ブラウザー用テクスチャはBlenderへ取り込む前にPNGへ変換し、元のアルファ・法線テクスチャとメッシュを保った。

現在の接続方法と密度を増した吐含山の画像は[森林・道路・自由飛行の続報](GYEONGJU-WOODLAND-AND-FLIGHT.ko.md)を参照。以下は全域被覆の初回適用時の報告資料である。

## 報告用レンダーギャラリー

| 吐含山の西斜面 · Blender Cycles | マツ・ナラ・サクラ・イチョウ · Blender Cycles |
| --- | --- |
| ![実地形と衛星樹冠に沿って4種を配置した吐含山の実Cyclesレンダー](../renders/gyeongju-forest-cycles-toham.jpg) | ![Blenderに読み込んだ4種の原本の樹形と材質比較](../renders/gyeongju-forest-cycles-species.jpg) |

| 慶州市全域 · WebGL | 吐含山 · WebGL |
| --- | --- |
| ![全域の衛星森林分布と地形に沿った樹冠](../renders/gyeongju-forest-regional.jpg) | ![吐含山付近の樹木の実際のウェブ画面](../renders/gyeongju-forest-tohamsan.jpg) |

| 低地 · WebGL | 390px画面 · WebGL |
| --- | --- |
| ![狼山低地の樹冠配置](../renders/gyeongju-forest-lowland.jpg) | ![390ピクセルのモバイル表示での慶州森林検証](../renders/gyeongju-forest-mobile.jpg) |

### 高木層と下層植生を分ける

低木ばかりの山にならないよう、樹冠が観測された24 mセルごとに、背の高い代表樹冠を一つ残し、条件に応じて2本目の成木を混ぜる。シーンの成木高はマツ17〜29 m、ナラ16〜27 m。下層の若木は4.8〜12.5 m、低木は0.9〜3.7 m。サクラ12〜19 m、イチョウ15〜24 mの成木も使うが、従来どおり低地にまれに現れる。[国立生物資源館の韓国植物誌・アカマツ](https://www.nibr.go.kr/aiibook/access/ecatalogt.jsp?Dir=316&callmode=admin&catimage=&eclang=ko&start=186&um=s)と[慶尚北道樹木園のモンゴリナラ図鑑](https://www.gb.go.kr/Main/open_contents/section/art/page.do?BD_CODE=arbore_directory&B_LEVEL=0&B_NUM=34956500&B_STEP=34956499&Start=36&V_NUM=56&bdName=&cmd=2&dept_code=&dept_name=&key=4&mnu_uid=16277&p1=0&p2=0&word=)を樹高範囲の参考にした。慶州の個々の樹高・樹齢の観測値ではない。マツのアセットは引き続き同属の視覚的代用。

遠景の代表成木は近づいても同じ座標・樹種・高さを保つ。中景の高木は地面から樹冠まで幹があり、近くでは成木を優先して3Dメッシュに割り当てる。低木は別個の低く幅広い形で、近景メッシュ上限は510のまま。吐含山Blender例は同じ樹高範囲を使うが、ウェブと一本ずつ同じ位置ではない。

[吐含山・高木層Cycles](../renders/gyeongju-forest-tall-toham.jpg) · [大きさ比較Cycles](../renders/gyeongju-forest-tall-species.jpg) · [吐含山の地表近くを飛ぶウェブ画面](../renders/gyeongju-forest-tall-flight.jpg)

### 葉の間が見える距離別Blenderメッシュ

ウェブの遠景・中景・林床に使っていた不透明な多面体樹冠を取り除いた。マツの針葉と層をなす枝、ナラの広葉のまとまり、サクラの花びらのシルエット、イチョウの細長い樹冠を異なるパターンで制作した。[Blender原本](../../models/gyeongju-forest-leaf-lod.blend)に、4樹種×4距離段階の編集可能メッシュ16個、ナラ近景樹冠の追加メッシュ、アルファ付き512×384 PNGを内蔵する。葉と枝の隙間は透明。遠い山の薄い交差メッシュは4三角形、中景は22、近距離補助樹木は30、低木は8。すぐそばの主な成木には元のCC0立体葉・幹メッシュを使う。ただし不透明だったナラの樹冠は、同じ幹を残して葉の隙間が見える88三角形の近景樹冠に替えた。別ダウンロードは最初の葉LOD GLBの約90 KiBで、4つの成木原本は近づいたら読み込む。

遠景から中景は220 m、中景から近景樹冠は82 mの遷移帯内で、一本ずつ距離しきい値が違う。高度が上がると詳細範囲自体が曲線的に縮む。同じ木は配置座標・高さ・樹種を維持し、両段階の切替に同じ識別子としきい値を使って、重なりや円形の帯全体が同時に変わる現象を抑える。葉と枝の輪郭は視覚用モデルで、個々の実測葉データではない。

再生成：`blender -b --python-exit-code 1 --python scripts/build-forest-leaf-lod.blender.py -- --output /tmp/leaf-lod`。[Blender Cycles検証シート](../renders/gyeongju-forest-leaf-sheet.jpg)、[ブラウザーの吐含山](../renders/gyeongju-forest-leaf-toham.jpg)、[モバイルブラウザー](../renders/gyeongju-forest-leaf-mobile.jpg)。単体テスト7件では各メッシュのUV・三角形・内蔵PNGを検査した。実際のChromiumでは1280pxと390pxで遠景GLBが1件、近景は遅延読み込みとなることを確認した。
