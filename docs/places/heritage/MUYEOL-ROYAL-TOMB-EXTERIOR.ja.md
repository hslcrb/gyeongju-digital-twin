# 慶州・武烈王陵：墳丘と公開石造物の現状外観

[原文](MUYEOL-ROYAL-TOMB-EXTERIOR.ko.md) · [English](MUYEOL-ROYAL-TOMB-EXTERIOR.en.md) · 日本語

西岳洞で写真から確認できる**武烈王陵の墳丘1基**、周囲に点在する丸く粗い自然石、短い石敷き、北東に離れて残る陵碑の見える面と碑閣外観を制作しました。芝の墳丘が中心で、石は連続した護石壁にしていません。現存する亀趺と螭首は別々にし、失われた碑身・文字・拓本は追加していません。甲羅の六角模様と螭首の縁は形を示す簡略な自作メッシュです。見学動線、旧建築、内部・埋葬構造、隣接する西岳洞古墳はモデル化していません。

## 資料

- [国家遺産庁・慶州武烈王陵](https://www.heritage.go.kr/heri/cul/culSelectDetail.do?ccbaCpno=1333700200000&pageNo=1_1_2_0)、[慶州市の公開写真と説明](https://www.gyeongju.go.kr/tour/page.do?chaNo=3238&cmd=2&mnu_uid=4798)、[韓国学中央研究院の公開写真・文献](https://encykorea.aks.ac.kr/Article/E0032815)で、丸い墳丘、まばらな自然石、高さ約13m・周囲約112mを確認しました。芝の凹凸や石の位置・寸法は個別の実測ではなく外観の近似です。
- [国家遺産デジタルサービス・太宗武烈王陵碑](https://digital.khs.go.kr/heri/heriDetail.do?ctptNo=1113700250000&ctptUid=13898859665971200026)、[慶尚北道の陵碑解説](https://www.gb.go.kr/Main/page.do?cmd=2&id=000012&mnu_uid=15593)、[公開現地写真](https://www.ohmynews.com/NWS_Web/View/at_pg.aspx?CNTN_CD=A0003134188)で、亀の上に螭首が載る現状と、台石約3.80m×2.49m、高さ1.03mを参照しました。個別彫刻や元の銘文は模写していません。碑閣は上部屋根・赤い柱・外から見える面だけです。
- [OSM 遺跡面477256798](https://www.openstreetmap.org/way/477256798)は対象範囲の確認用で、墳丘外周には使っていません。[韓国学中央研究院の墳丘座標](https://dh.aks.ac.kr/~heritage/wiki/index.php/%EA%B2%BD%EC%A3%BC_%EB%AC%B4%EC%97%B4%EC%99%95%EB%A6%89)と[公開国家遺産 API の碑の地点](https://www.treasuremap.co.kr/treasures/NK-0025/n-25)を、[Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) z18 の円形墳丘と小屋根に照合しました。古い航空画像では屋根と樹冠が重なるので軸と寸法は概算です。OSM 投稿者に感謝します。原画像や航空画像はモデル・リポジトリに含めません。

## 地形と検証

- 地点キー `muyeol-royal-tomb`、フォーカス `muyeol-royal-tomb-focus`。墳丘中心は WGS84 (35.824965, 129.187725)。慶州原点から東 −2098.2375m・北 −782.2563m。地形の表示高103.5410m、表示標高2倍の Places 値51.7705m。陵碑は緯度35.825134、経度129.188548（東 −2024.0442m・北 −763.4644m）。プロジェクト高は実測標高ではありません。
- 墳丘の縁は元の地域 DSM に沿い、少し地中で終わります。碑閣の水平な石床は、深さのある縁の基壇で地面につなぎました。地域地形と道路は切りません。飛行モードでは `Muyeol_Royal_Mound_GrassExterior` を周囲の DSM より優先して索引し、芝の墳丘を飛行で貫かないようにします。既存市街地・拝洞三陵などは移していません。
- Blender 原本は[第13回編集原本の墳丘・碑閣シーン](../../../models/gyeongju-night-facilities-13.blend)、最適化版は `assets/muyeol-royal-tomb-exterior.glb`。`node --test tests/muyeol-royal-tomb-exterior.test.mts` で Three.js/Meshopt、位置、幅・高さ、亀趺位置、碑文・碑身なし、配信用 DSM との墳丘10点・碑閣4点の接合を検査します。別フォルダーでは `MUYEOL_PROJECT_TERRAIN` に原本 GLB を指定します。作業レンダーには周囲の森林や建物を追加していません。

| 墳丘 | 外から見た陵碑 |
|---|---|
| ![墳丘の作業レンダー](../../renders/muyeol-royal-mound.jpg) | ![亀趺と螭首の作業レンダー](../../renders/muyeol-stele-exterior.jpg) |

ビューアーでは墳丘と碑閣外観を別視点で提供します。墳丘面を飛行高度計算に含め、既存地表は切りません。低い碑閣屋根と自動樹冠が重ならないよう、詳細 GLB がある場合だけ碑閣上の約10.7m四方を除外します。周辺の既存林は維持します。
