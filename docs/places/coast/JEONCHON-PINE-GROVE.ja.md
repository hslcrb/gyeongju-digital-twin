# 全村松林海水浴場：地面に合わせた公開海岸の樹冠

[原文](JEONCHON-PINE-GROVE.ko.md) · [English](JEONCHON-PINE-GROVE.en.md) · 日本語

中央の砂浜裏、既存の東海岸路の両側にある、**公開写真と航空画像で照合できた樹冠2区画**だけを補強しました。この2区画では、従来の全域森林の250m概要高度と海浜専用 DSM の高さが合わず、木が浮いたり埋まったりしていました。地面に接する実メッシュに置き換えます。海浜詳細と新しい樹冠の両方を実際に読み込んだ後だけ、同じ区画の既存樹木を除外します。失敗またはファイル欠損時は従来の林を維持します。既存の全村の砂浜と泡、松台末、全村龍窟、羅井・梧柳コアラ海水浴場の配置は変更していません。

![二つの松林区画の Blender Cycles レンダー](../../renders/jeonchon-pine-edge.jpg)

## 公開資料

- [慶州市の夏の観光案内](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4863)、[市の公開松林写真](https://www.gyeongju.go.kr/design/tour2019/img/sub/pick6_img8.jpg)、[甘浦の海辺散歩案内](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4742)、[韓国観光公社の全村松林海水浴場の案内](https://access.visitkorea.or.kr/ms/detail.do?cotId=eabc5f15-afbc-4b9a-a460-0f628fe36092)。公開写真をもとに、折れ曲がったり傾いたりした中・大型の松の幹と、前面の狭い開口を表現しました。写真は材質にも配布パッケージにも含めていません。
- [Esri World Imagery レベル18](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer)の緑の樹冠と、[OSM 564995119 砂浜](https://www.openstreetmap.org/way/564995119)、[569372452 東海岸路](https://www.openstreetmap.org/way/569372452)を照合しました。道・自転車道・砂地に新しい幹の中心は置かず、道路と舗装は書き出しません。© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL。
- 面積は約1,686m²と2,468m²。行政上の公園境界ではなく、画像から絞った作業範囲です。17＋22本の根元・間隔・高さ・細かな樹種は造形上の近似です。道路状態、地盤・水深、風の変化、波高・潮位は実測していません。比較レンダーの地面はプロジェクト上の高さで、現地標高ではありません。

## 接地、置換、検証

- ワールド1単位＝1km、x は東、y は高さ、−z は北。基準 [25.220, 0, 4.951]。既存配信用 gampo-nature-coast の Terrain_GampoNature_남부 に垂直レイを当て、39本の根の接地点を決めました。針葉リボン、枝先、幹はすべて実メッシュで、距離によって樹冠中心や代替ビルボードに切り替えません。遠距離でも読めるよう針葉1枚の幅は広めです。ウェブ圧縮前に同じ枝先の針葉だけを規則的に間引き、三角形を削減しました。地上の範囲は既存の海浜詳細地形内だけです。
- 実際の全域森林の生成ルールで93本を検査しました。アプリの海岸地面との差は −12.84m〜+13.92m、新範囲内の58本は −12.84m〜+7.56mでした。区画内の一般樹木だけを除外し、区画外の比較用35本は座標も基本高さも維持します。条件が満たされない模擬経路では93本すべてを残します。
- 地形・海岸・水の材質マスクは追加しません。新 GLB と海浜詳細の実際の Mesh がそろった場合のみ、GLB を表示し森林置換ポリゴンを有効にします。ポリゴンは forestReplacementPolygons と別の footprints JSON にあります。エラー・呼び出し順は readiness.test.mjs、海浜 DSM・根・圧縮版は verify.mjs/verify.py で検査します。書き出しには既存海浜の背景・カメラ・照明を含めません。

![松林の幹と針葉メッシュ、2枚目の Cycles レンダー](../../renders/jeonchon-pine-canopy.jpg)

[Blender 編集原本](../../../models/night11-full/README.md)。現在のビューアーは指定の2メッシュが両方読み込まれた場合だけ置換します。再現には `scripts/sample-jeonchon-pine-ground.ts` と `scripts/build-jeonchon-pine-grove.py` を使用します。`node --test tests/jeonchon-pine-grove.test.mts tests/jeonchon-readiness.test.mts` で実際の範囲判定、失敗、順序、復帰を検査します。
