# 慶州統一殿：現存する本殿正面と前庭

[原文](TONGILJEON-EXTERIOR.ko.md) · [English](TONGILJEON-EXTERIOR.en.md) · 日本語

南山の麓、七仏庵キル6に1977年に建てられた記念殿閣で、新羅時代の建物、書院、寺院の復元ではない。慶州市の公開正面写真から読み取れる、暗色の瓦と入母屋屋根、淡い黄土色の円柱6本と5間、暗い中央間と明るい両端間、低い花崗岩の基壇・中央階段、芝の間の石舗装を造形した。両側の回廊は写真で本殿の背景・左右の端へ続く面の一部だけ。展示室、肖像、記録画、部屋、背面の動線、扉の開閉機構、立ち入り管理設備、池、外側の庭園は含まない。

| 資料 | 確認した内容 | モデルで近似した内容 |
|---|---|---|
| [慶州市文化観光の紹介](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4865)、[公開正面写真](https://search.gyeongju.go.kr/tour/page.do?mnu_uid=3408)、[韓国学中央研究院の資料](https://dh.aks.ac.kr/Encyves/wiki/index.php/%EA%B2%BD%EC%A3%BC_%ED%86%B5%EC%9D%BC%EC%A0%84) | 現存する殿閣の沿革、基壇・回廊・芝・扁額が見える前面の構成 | 高さ、瓦の谷の曲線、木材の色調、舗装の割り付け、基壇の石材や目地は外観上の近似。扁額の文字は写真の複製ではなくフォントを立体化した。 |
| [OSM本殿712571649](https://www.openstreetmap.org/way/712571649)、[回廊712571654](https://www.openstreetmap.org/way/712571654)、[中央舗装軸712571648](https://www.openstreetmap.org/way/712571648)、[Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) | 中心・方向、長方形の本殿、回廊、短い正面舗装の位置をz18航空画像と照合 | OSM輪郭の約21×17 mは測量寸法ではない。軒の出と見える範囲の境界は写真を参考にした。© OpenStreetMap contributors. |

元画像・航空画像は回転、幅、色調の参考に限って使い、写真も地図もモデルのテクスチャに含めていない。写真に写らない奥行きや現在の現地状況は断定しない。

## 都市地形、検証、統合

- 中心はWGS84緯度**35.79849180**、経度**129.23878745**。慶州プロジェクト原点から東へ2505.03 m、北へ-3725.94 m（南へ3725.94 m）。元のDSM表示高さは212.9297 m、本殿基壇下の表示地面は212.0297 m。いずれも地形を2倍にしたプロジェクト上の値で、現地標高ではない。
- 既存の広域DSMは傾斜が大きく、本殿をそのまま載せると片側が地形に隠れる。編集原本の `Tongiljeon_DSM_PhysicalInset` は写真で分かる低いテラスと狭い前庭を近似し、周囲4辺で元のDSM標本高さに戻る。法的な境界ではなく、範囲外の南山地形はそのまま。広域DSMはこの補正メッシュがロードされたときだけ、metricsの `terrainCutKm` 矩形を隠す。飛行用地面サンプルも統一殿の補正を既定DSMより先に参照する。
- 場所キーは `tongiljeon`、フォーカスノードは `tongiljeon-focus`、ビューアー用ファイルは `assets/tongiljeon-exterior.glb`、Blender原本は `out/native/tongiljeon-exterior.blend`。統合都市Blenderへこのオブジェクトを結合できる。ソース名検索では公開正面・前庭と重なる既存固有の殿閣プロキシは確認されなかった。
- `node --test tests/tongiljeon-exterior.test.mts` でThree.js Meshoptロード、座標、ノード、配布済み広域DSMと補正面の四辺の高さ、テラス内と前庭の高さ、主要メッシュと瓦屋根の幅を検査する。別の作業フォルダーでは `TONGILJEON_PROJECT_TERRAIN` に配布用 `gyeongju.glb` を指定する。
- 扁額の文字を再生成する場合は、システムのNoto Serif CJK Bold（フォントはアセットに同梱しない）から `pyftsubset /usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc --font-number=1 --text=統一殿 --output-file=plaque.otf` で必要な文字だけを用意し、Blenderビルダーの `--plaque-font` に指定する。配布モデルには変換済みの文字メッシュだけが入る。

| 本殿正面 | 前庭と回廊 |
|---|---|
| ![統一殿正面の作業レンダー](../../renders/tongiljeon-facade.jpg) | ![統一殿を斜め上から見た作業レンダー](../../renders/tongiljeon-courtyard.jpg) |
