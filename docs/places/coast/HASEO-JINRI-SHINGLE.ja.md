# 下西・真里海辺：乾いた丸石と砂の帯の開発記録

[原文](HASEO-JINRI-SHINGLE.ko.md) · [English](HASEO-JINRI-SHINGLE.en.md) · 日本語

陽南の下西港と下西川の間にある公開の真里海辺で、陸側の一区画だけに砂・丸石・低い草の Blender メッシュを作りました。扇形の柱状節理、冠城松林、奉吉、梧柳・全村とは別地点です。港、防波堤、ムルビッサラン橋、キャンプ・店舗・車道、新しい散策路や入水経路、海岸線と波は対象外です。

## 根拠と範囲

- [慶州市のムルビッサラン道・真里海辺案内](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4677)と[掲載されている現地写真](https://www.gyeongju.go.kr/design/tour2019/img/sub/tMonth_2023/20230629_6.jpg)から、乾いた砂に丸石と低い緑の帯が混じる様子と、港・下西川の間という位置を確認しました。[韓国観光公社の下西港案内](https://korean.visitkorea.or.kr/detail/ms_detail.do?cotid=a2fcf3e3-39c7-44c8-ab24-d10ef0b5ea94)にも近隣海浜に丸石と砂が混ざるとあります。写真内のテント・人・施設は再現しません。
- © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL。地図上の[本土海岸線1322778692](https://www.openstreetmap.org/way/1322778692)、[下西川40049034](https://www.openstreetmap.org/way/40049034)、[進入路1513549846](https://www.openstreetmap.org/way/1513549846)・[1513549849](https://www.openstreetmap.org/way/1513549849)は対象外側の境です。[Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) の z18 x225346–225348/y103227–103229 に乾燥区間の外周と低草地を合わせました。OSM にない海浜ポリゴンを OSM の値とはしません。色と個体配置は写真・航空画像による近似です。
- 選択範囲は約7,111.10m²、写真から読み取った低草地3か所は約937.14m²。作業矩形は x 23,012.31–23,127.05m、北方向 y −17,054.58〜−16,931.09m。地図の海岸線から選択した砂の外周まで最小24.48m、下西川の地図線から148.76m。現在の潮汐・濡れ際・粒子分布・施設利用は測定しておらず、写真とタイルは配布しません。

## 実装と維持

- 元の地域 Copernicus DSM の実三角形を細分し、その上に砂を置きました。周囲は元の頂点色へフェードさせます。草地は同じ地面に頂点色でつなぎ、床を重ねず草葉166株を配置しました。高さ・分布は写真を参考にした演出で、種の標本ではありません。
- 丸石帯を同じビーズ状メッシュで埋めず、大きさ・平らさの異なる閉じた石の殻を514個作りました。航空画像で見える帯に沿って小粒が集まる部分だけ密度を上げ、残りは個別位置を特定しない代表的な散布です。
- 元の地域地形、水面、動く波・シェーダー、港、柱状節理と他海岸の GLB は変更していません。Blender だけにある実 DSM と元の水は比較用で、ウェブ GLB には含めません。サイトに地点メタデータと Meshopt 地表モデルを追加し、新モデルを取得できなくても都市・海は残ります。

## 再現と実検証

`extract-haseo.py`（最小限の OSM・航空画像境界）→ `extract-haseo-terrain.ts`（元 GLB の DSM・東海）→ `build-haseo-jinri.py`（編集用 Blender と Cycles 2カット）→ `pack-haseo-jinri.mts`（頂点の Meshopt と量子化）。元写真と地図タイルは配布しません。

`HASEO_REGIONAL_ASSETS=assets node --test tests/haseo-jinri-shingle.test.mjs` で元 DSM・水と新地表に1,831本の対応レイを走らせました。表示上の最大変化は +0.03854m、元の東海平面からの最小垂直間隔4.575m、海岸線との検査点最小25.249m、下西川との最小150.034m。いずれもシーン上の数値で、実際の潮位や地表実測ではありません。丸石殻514個を保持し、他の海岸 GLB 7個と重ならないことを確認します。実際の Cycles 2カットとモバイルを含むブラウザー画面を残しました。

[第16回の編集原本](../../../models/gyeongju-night-facilities-16.blend) · [実際の Chromium デスクトップと390px画面](../../renders/haseo-jinri-web-overview.jpg)。陽南の扇形柱状節理と冠城松林は別モデルのままです。新 GLB のリクエストを拒否しても元の地表と東海が残ります。
