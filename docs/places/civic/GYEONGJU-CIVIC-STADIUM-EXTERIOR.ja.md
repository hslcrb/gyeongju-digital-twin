# 皇城公園・慶州市民運動場の公開外観

[原文](GYEONGJU-CIVIC-STADIUM-EXTERIOR.ko.md) · [English](GYEONGJU-CIVIC-STADIUM-EXTERIOR.en.md) · 日本語

楕円形の**慶州市民運動場**の外壁、明色の上部帯、外側の補強リブ、西側観客棟の暗いパネルと浅い緑系のひさし、照明塔の外形をモデリングしました。慶州室内体育館、皇城サッカー公園、芸術の殿堂は別施設で、含めていません。

## 公開資料と表現範囲

- [慶州市提供の空撮写真を掲載した2026年の慶州新聞記事](https://www.gjnews.com/news/view.php?idx=85139)で、楕円形の競技場を隣接施設と区別し、灰色と白の外周、高い西側、ひさしと照明塔の外形を照合しました。整備計画が完了したか、移転が決まったかを示すモデルではありません。
- [慶州韓水原 FC のホーム競技場公開写真](https://www.khnpfc.co.kr/cl/std_01.php)と[Haena96 の2024年公開写真（CC0、Wikimedia）](https://commons.wikimedia.org/wiki/File:Gyeongju_Civic_Stadium.jpg)は、楕円形の輪郭と上端の色帯の比較にのみ使用しました。屋内は作らず、外観写真も材質や成果物に組み込んでいません。
- [OpenStreetMap の慶州市民運動場 Way 640767501](https://www.openstreetmap.org/way/640767501)の外周18点（地図オブジェクトの更新は2023-10-28）を既存ワールド座標に投影しました。外周は約147.67×206.07m。元の点はすべて残し、点間の曲線だけを元の直線から最大0.65mの範囲で補間しました。壁高、コンクリートリブの間隔、色帯、照明塔の形と位置は写真を参考にした概算で、測量値ではありません。[© OpenStreetMap contributors, ODbL 1.0](https://www.openstreetmap.org/copyright)。
- **外形を特定できる資料が不足したため、出入口は省略しました。** 屋内、出入りや移動の動線、運営・保安、電光掲示板の内容、個別席、内部設備、実際の陸上トラック・フィールドラインは作っていません。上から見える観客棟の縁の色帯は外形の表現であり、座席配置ではありません。広域地形と既存の植生は変更していません。

## 結果と検証

- [編集用 Blender](../../../models/gyeongju-night-facilities-05.blend) · [外周全体の Cycles レンダー](../../renders/gyeongju-civic-stadium-exterior.jpg) · [西側外壁の Cycles 詳細](../../renders/gyeongju-civic-stadium-exterior-detail.jpg) · [Chromium の実際の地図キャプチャー](../../renders/gyeongju-civic-stadium-exterior-browser.jpg)。Blender の単色地面は外周確認用のプレビューで、GLB には含まれません。
- ウェブ GLB は未圧縮357,620 Bから Meshopt で167,756 Bに圧縮しました。座標の再量子化や三角形の簡略化は行っていません。Cycles の手続き型コンクリート凹凸は Blender のみで、ウェブでは同じ3D形状と色で表示します。
- 実際のローカルアプリで `?place=civic-stadium` を開き、専用外観 GLB が取得され地図に表示されることを確認しました。本番配信を確認したわけではありません。

```sh
python scripts/extract-gyeongju-civic-stadium.py --osm /path/to/public-osm-area.xml
blender -b --python-exit-code 1 --python scripts/gyeongju-civic-stadium-exterior.blender.py -- /tmp/gyeongju-stadium --render
node_modules/.bin/gltfpack -i /tmp/gyeongju-stadium/gyeongju-civic-stadium-exterior.glb -o assets/gyeongju-civic-stadium-exterior.glb -cc -noq -kn -km
node --test tests/gyeongju-civic-stadium-exterior.test.mts
npm run build
CHROMIUM=/path/to/chromium SHOT_DIR=/tmp/gyeongju-stadium node tests/browser-gyeongju-civic-stadium-exterior.ts
```
