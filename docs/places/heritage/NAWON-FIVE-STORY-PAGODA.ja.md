# 慶州・羅原里五層石塔：現存する外観

[原文](NAWON-FIVE-STORY-PAGODA.ko.md) · [English](NAWON-FIVE-STORY-PAGODA.en.md) · 日本語

玄谷面にある国宝、羅原里五層石塔（羅原白塔）だけを制作しました。感恩寺跡・高仙寺跡の三層石塔や獐項里五層石塔とは別です。現存する二重基壇、五層の塔身と屋蓋石、頂上に残る低い露盤と短い痕跡を個別に編集できます。基壇の各面には下段に3本、上段に2本の中柱形を設けました。屋蓋石の下はすべて五段の受けとし、隅をわずかに反らせました。初層の塔身は上層より高く、上に向かって幅と層高が小さくなる比率です。花崗岩の明るさと風化は材質・頂点色で表現しました。内部、失われた相輪、旧寺院、埋蔵構造、通行経路は未実装です。

## 根拠と限界

- [国家遺産庁デジタルサービス](https://digital.khs.go.kr/heri/heriDetail.do?ctptUid=13898859666068200034)、[国家遺産ポータル](https://www.heritage.go.kr/heri/cul/culSelectDetail.do?ccbaCpno=1113700390000)、[国立文化遺産研究院の知識イウム](https://portal.nrich.go.kr/kor/stoneUserView.do?menuIdx=738&stone_idx=10)を、純白の花崗岩、二重基壇と五層の塔身、段状の受けの数、屋蓋石の隅、露盤の根拠としました。研究院の公開正面写真で縦の比率を目視確認し、[韓国学中央研究院の資料](https://encykorea.aks.ac.kr/Article/E0041006)の石材の区分も参考にしました。
- デジタルサービスの寸法表にある高さ10000と縦5500を約10 mと5.5 mと読み、設計基準としました。[研究院の保存管理ページ](https://portal.nrich.go.kr/kor/stoneUserView.do?menuIdx=738&stone_idx=10)の13.4 m、[国立国語院の用語資料](https://kli.korean.go.kr/term/trgtWord/indexTrgtWord.do?trgtWordNo=2085861)の8.8 mとは異なります。差の理由は未確認のため現地測量値とは断定しません。層ごとの寸法、向き、素材色は資料に基づく作業上の推定です。
- [OSM ノード10690523546](https://www.openstreetmap.org/node/10690523546)は名称の確認に使用しました。中心は約6.9 m離れた[国家遺産庁 Open API を出典とする位置](https://www.treasuremap.co.kr/treasures/NK-0039/n-39)、北緯35.893608、東経129.212255です。[Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9)の z18 で明るい基壇の痕跡と照合しました。画像の誤差、角度、撮影時期は異なり得ます。© OpenStreetMap contributors。元写真や航空画像はモデル・リポジトリに含めていません。

## 地形、編集、試験

- プロジェクト原点から東113.1380 m、北6850.4970 m。地域 DSM の表示標高は157.8191 m、表示地形の2倍スケールに対応する Places の標高値は78.9095 mです。現地の標高ではありません。
- 地域 DSM は基壇下を斜面にします。`Nawon_DSM_PhysicalInset` 補正メッシュで写真の小さな庭を近似し、基壇下の傾斜を抑えて4辺で既存 DSM につなぎました。この GLB を読み込んだときだけ地域地形の `terrainCutKm` 範囲をマスクし、重なりを防ぎます。飛行時の地面判定は補正メッシュを優先します。集落・道路・森林の地形は再制作していません。
- 場所キー `nawon-five-story-pagoda`、焦点 `nawon-five-story-pagoda-focus`、ブラウザー用 `assets/nawon-five-story-pagoda.glb`、編集元 `out/native/nawon-five-story-pagoda.blend`。両レンダーは検証用の背景にプロジェクト DSM を使い、GLB に含むのは近傍の庭だけです。
- `node --test tests/nawon-five-story-pagoda.test.mts` で Three.js/Meshopt 読み込み、二重基壇、五層の屋蓋石と幅の変化、残る露盤、配布 DSM との4辺の接地、基壇の4地点を検証します。別フォルダーでは `NAWON_PROJECT_TERRAIN` に配布版 `gyeongju.glb` を指定してください。

| 石塔の斜め正面 | 山裾と近傍の地面 |
|---|---|
| ![羅原里五層石塔の現存外観の作業レンダー](../../renders/nawon-five-story-pagoda-face.jpg) | ![羅原里五層石塔の地面の作業レンダー](../../renders/nawon-five-story-pagoda-slope.jpg) |
