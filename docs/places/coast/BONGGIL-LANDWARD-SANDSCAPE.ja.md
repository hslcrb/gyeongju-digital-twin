# 奉吉大王岩海岸の陸側の砂と短い草・開発記録

[原文](BONGGIL-LANDWARD-SANDSCAPE.ko.md) · [English](BONGGIL-LANDWARD-SANDSCAPE.en.md) · 日本語

奉吉大王岩海岸の全体は作り直さず、大鐘川河口と大王岩の間にある北側砂浜の陸寄りの一角だけを、新しいBlenderメッシュで補強した。乾いた砂の色、小石、航空画像で確認できる陸側の細い草地の一部である。既存の海岸線、海の波、文武大王陵の岩礁、利見台のビューは変更していない。

## 根拠と範囲

- 慶州市の[慶州の海岸](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4713)、[海岸の公開案内と写真](https://www.gyeongju.go.kr/tour/page.do?area_uid=157&cmd=2&code_uid=1016&mnu_uid=4718&pageNo=2&sortKwd=)、[海岸の小石に関する市の現地説明](https://www.gyeongju.go.kr/news/page.do?mnu_uid=1342&parm_bod_uid=169042&step=258)。文書が紹介する海岸全体の寸法は、新モデルの実制作範囲ではない。
- © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)、ODbL。公開海岸[564995117](https://www.openstreetmap.org/way/564995117)と本土の海岸線[22493499](https://www.openstreetmap.org/way/22493499)から、実際の砂浜の内側だけを切り出した。[Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) z18 x225358–225359/y103172–103173で砂の色と小さな緑の接点を確認し、地図上の道路・建物・駐車場・農地に重なる箇所は除いた。写真と航空タイルは配布ファイルに入れていない。
- 砂・小石の景観2,308.78m²、草地16.04m²。作業範囲はx 24,548.99–24,634.20m、北向きy -10,076.71〜-9,985.25m。水側の端は保守的にOpenStreetMap海岸線から9.50m以上内側とした。現地の樹種、個別の茎、精密地表、水位、波高は推定していない。

## 描画メッシュと既存ファイル

- 元の広域`gyeongju.glb`のCopernicus DSM三角形にそのまま沿う薄い実表面。各ポリゴンの端は既存DSMの頂点色へ減衰し、海岸線を新たに切り取らない。画面基準で最大数cmの浮きはZファイティング防止と近景の細かな起伏のためで、砂の実測高さではない。
- 四つのグループは乾いた砂の地面、小石の立体155個、狭い草地の土面、低い草47株。海へ続く道、新しい階段・橋・障壁・水・波・建物はない。水への進入や大王岩へのアクセスを説明するモデルではない。
- 既存の`munmu-daewangam.glb`、`igyeondae-pavilion-exterior-city.glb`、`gampo-nature-coast.glb`、羅井・吾柳の詳細モデルと、新モデルの境界ボックスは重ならない。ウェブの実行時はViteの地点メタデータとモデルだけを追加し、東海の波、広域シェーダーと合成、他地点は変更していない。Blender内の元DSMと元の東海の局地コピーは編集検証用だけに残し、GLBから除く。

## 再現と検証

`extract-bonggil.py`（OSMと独立した航空資料）、`extract-bonggil-terrain.ts`（既存の実GLB）、`build-bonggil-landward.py`（編集可能なBlenderとCycles画像2枚）、`pack-bonggil-landward.mts`（Meshopt GLB）。位置と資料の範囲は`data/bonggil-landward.odbl.json`。参考用の元DSM・海面は書き出さない。

`BONGGIL_REGIONAL_ASSETS=assets node --test tests/bonggil-landward.test.mjs`は実際のWebGL用GLBを開き、元海岸のDSMと水面を対になるレイで参照する。周辺施設5点のGLBに接しないか実際の3次元範囲を調べ、砂浜に新しい水モデルが重複したり、根拠のない進入路があったりしないことも確認する。実際のChromiumで砂浜・草地の地点、大王岩・利見台の眺めを確認した。サイトの仮想シーンであり、リアルタイムの砂浜の状態ではない。

最終標本1,115組（草89）：元地形より上の最大値+0.04102m、元の東海の表示平面から最小垂直間隔4.758m、元海岸線の参照点から最小水平距離9.563m（標本基準）。既存モデルとの衝突検査に使うシーン値で、水文・水深・現地水位の観測値ではない。広域DSMの粗い海岸周辺の色と形は元のままで、ウェブの茶色い砂パッチは該当する陸地内だけを表示し、海岸線全体を写実化したわけではない。

Chromium実機能検証：デスクトップと390pxの砂・草地点、広域復帰、既存大王岩／利見台での元GLB、新GLBのダウンロードを強制失敗させても元の都市と東海が維持されること。Cycles画像2枚と実WebGLキャプチャーは別に保管した。

[第14回の編集用Blender](../../../models/gyeongju-night-facilities-14.blend)

![陸側の砂と小さな草地、実Blender Cycles画像2枚](../../renders/bonggil-cycles-overview.jpg)

[実Chromiumの2種類の幅](../../renders/bonggil-web-overview.jpg) · [既存の大王岩](../../renders/bonggil-browser-reef.jpg) · [既存の利見台の眺め](../../renders/bonggil-browser-pavilion.jpg)。今回の範囲外の砂浜・広域地形は元の表現なので、色や質感が異なることがある。地面の上に載せた高さは最大0.04102mで、島や新しい水路は追加していない。
