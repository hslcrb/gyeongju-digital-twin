# 冠城松林海水浴場：海を向くクロマツと砂の境

[原文](GWANSEONG-PINE-EDGE.ko.md) · [English](GWANSEONG-PINE-EDGE.en.md) · 日本語

陽南面の冠城松林海水浴場北側で、海岸から見えるクロマツ樹冠の一部と、既存砂浜の陸側に薄い地表を Blender メッシュで作りました。東海を作り直したものではなく、新しい道・施設・キャンプ運営・入場条件は実装していません。冠城の全松林や個体調査一覧でもありません。

## 公式資料・地図・航空画像

- [慶州市文化観光の冠城松林海水浴場](https://www.gyeongju.go.kr/tour/page.do?cmd=2&con_uid=264&mnu_uid=4715)の公式側面・海岸写真と位置情報、[慶州市のクロマツテーマ道の記事](https://search.gyeongju.go.kr/news/page.do?mnu_uid=1340&parm_bod_uid=133130&step=258)で、クロマツと砂・丸石の景観を確認しました。過去の開通記事は、このモデルに歩道があることや現在の施設アクセスを意味しません。周辺のキャンプ・私有施設の利用案内は別です。
- © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL。[冠城松林海水浴場568437409](https://www.openstreetmap.org/way/568437409)、[本土海岸線1322778692](https://www.openstreetmap.org/way/1322778692)、[隣接道路1515184239](https://www.openstreetmap.org/way/1515184239)と[Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) z18（x225335–225337/y103242–103244）を照合。砂丘の裏の高木群を基準とし、見える車道・進入線・屋根を別の除外マスクにしました。写真・タイルは配布しません。
- 参照範囲は原点から x 21,749.66–21,843.10m、北方向 y −18,832.48〜−18,725.43m。航空画像の樹冠外周1,964.98m²、陸側の既存砂地1,605.59m²。地図海岸線から砂メッシュ最小11.72m、樹冠配置候補から最小34.40m。実際の浜幅・砂丘形状と高さ・風の測量ではありません。

## モデルと既存要素の維持

- 元の地域 GLB の Copernicus DSM 上で三角形を交差させ、ごく薄い乾燥した砂・小石面を作りました。縁の色は元 DSM とつなぎ、接しない既存の水・波・海岸線は削除も再生成もしません。小石86個は個別の閉じた殻で、砂の細かな高低は表示用です。Blender の同じ DSM と東海の局所面は検査用で、ウェブ GLB に含めません。
- 実分布を参照したクロマツ型の座標35か所に近景・遠景16組を使用。低い非対称樹冠、曲がった幹、個別の枝、近景の曲がった針葉はメッシュです。遠景では同じ根と主枝の位置を使う軽量シルエットにします。元地面は消しません。葉数・個別座標・方向・高さは実測ではありません。
- 寸法・回転を含む樹冠投影が車道・屋根・駐車場などの除外境界に入らないよう、端の樹冠は縮小または省きました。既存の `oryu-pine-strips-city.glb`、甘浦自然、陽南柱状節理展望台、大王岩には影響しません。地域 ESA マスクはこの GLB と地域樹冠レイヤーが両方準備できたときだけ狭い対象範囲に適用します。

## 再現と検証

`extract-gwanseong.py` → `extract-gwanseong-terrain.ts` → `build-gwanseong.py` → `pack-gwanseong.mts`。公式地点メタデータと最小形状は `data/gwanseong-canopy.odbl.json`、地点と LOD は `src/gwanseong-*`。遊歩道、共有権限、その他の配信設定は変更しません。

`GWANSEONG_REGIONAL_ASSETS=assets node --test tests/gwanseong-pine-edge.test.mjs` で、地形・東海の実 GLB 2つと新砂面のレイ993組、根の行列、車道・店舗・ガードとの離隔を検証します。砂面の最大増加 +0.05284m、元水面との最小垂直距離7.2183m、地図海岸線とのサンプル水平最小11.904m、最大樹冠半径込みの除外境界最小間隔0.3487m。シーン整合の数値で、実際の安全距離、水位、砂丘の測量値ではありません。Cycles 2カットと Chromium デスクトップ・390px の近遠景および失敗時の検証を残しました。

Chromium のデスクトップ・390px は松と砂の画面が4/12（近/遠）、林の詳細が15/1、根の座標を変えない遠景が0/16、全域復帰が0/0。390px で正常に読み込めば ESA マスクが準備され、新 GLB を遮断すれば元の地域レイヤーを保持します。全域遠景サンプル数は両方38,293のため、既存樹木の一部が実際に消えたとは主張しません。

[第15回 Blender 編集原本](../../../models/gyeongju-night-facilities-15.blend)

![公開海浜と林の縁のうち検証した範囲、Blender Cycles](../../renders/gwanseong-cycles-overview.jpg)

[葉・枝の近景ウェブ画面](../../renders/gwanseong-pines-browser.jpg) · [同じ樹冠モデルの遠景](../../renders/gwanseong-browser-far.jpg)。周辺地形・波は既存状態のままです。
