# 普門湖北岸：既存水面と元 DSM の局所整合（B19）

[原文](BOMUN-NORTH-SHORE.ko.md) · [English](BOMUN-NORTH-SHORE.en.md) · 日本語

## 観察と範囲

新坪洞の北岸では250m級の元の地域地表が水平な湖メッシュより高く、航空画像で水と確認できる部分まで隠していました。実際の洪水や水位変化ではなく、**二つの入力モデルの表示の干渉**です。B18 は陸側の草と樹冠のみを追加し、この問題は解決していませんでした。

- [慶州市の湖畔道詳細](https://gyeongju.go.kr/tour/page.do?mnu_uid=4740)と[市の公開地図](https://www.gyeongju.go.kr/design/tour2019/file/dullegil/dullegil_leaflet.pdf)で同じ北岸と公開動線を確認しました。[市の例示写真](https://gyeongju.go.kr/design/tour2019/img/sub/bomun2Course11.jpg)は水と陸を見分ける参考で、修正断面の高さの資料ではありません。
- © OpenStreetMap contributors, [ODbL](https://www.openstreetmap.org/copyright)。[湖28419792](https://www.openstreetmap.org/way/28419792)と[歩行線441854114](https://www.openstreetmap.org/way/441854114)を照合。元水メッシュと OSM 湖岸線の基準水位は異なるので境界を同一視しません。
- [Esri World Imagery の確認タイル例](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/18/103076/225210)、z18 x225209–225211 / y103075–103077。淡い湿った堆積面は水とみなさず、水門や桟橋がなく明確な青緑色の水側にさらに約3–5px入った部分だけをトレースしました。オルソ画像や公式写真の画素はモデル・テクスチャーとして配布しません。
- 水面基準は**元 GLB `수역_28419792` の表示195.49560546875mのまま**です。2026年11月の実水位・水深・貯水量でも公式基準でもありません。水メッシュを作り直さず、高さ・材質・波・詳細表示順も変更しません。

## モデリング

- 表示座標 x 5850〜6082、北 y 1760〜1905m の小さな DSM 区画を同じ元三角形と色で置換します。補正面は OSM 湖内側2m以上、元湖メッシュ内側1.5m以上で、航空画像の明確な水面を同時に満たします。遊歩道から最小16.95m、B18 植生ポケットから置換矩形まで16.84m以上です。B13、水上公演場、ムルノウル橋、他の地形・橋・道を覆いません。
- 元の DSM 頂点平面を許容ポリゴンと三角形の交線で分け、約1.05m間隔で細分しました。補正面が保護面にはみ出しません。元から水が見える部分へ緩やかにつながる重みで必要部分だけを下げ、十分に低い地面は上げません。元水面の表示0.28m下を下限とする**見た目の遮蔽防止オフセット**であり、水底の測量ではありません。
- 置換矩形外の元テクスチャー・色・方向はそのまま。内側にも元頂点色を補間します。法線は滑らかな傾斜と元法線を混ぜて継ぎ目を整えます。水面以下の変形は元の水が隠します。局所試験なので隣接未修正 DEM の粗い岸までは解決しません。
- ワールド GLB は `Terrain_BomunNorthShore_Reconciled` のみ。本体の読み込み成功時だけ既存合成処理を通じて元 `Copernicus_DSM` に狭いクリップ矩形を追加します。浮動小数誤差の隙間を防ぐ元 DSM の0.25mの接合帯を重ね、深度優先でちらつきを減らします。湖や道は切りません。失敗時は新地形もクリップもなく元レイヤーが出ます。既存飛行の `Terrain_` 優先順位により、この区画では置換地表が優先です。

## 検査

- 基準2mグリッドは約8,012点。うち7,219点で元地形が既存水面を隠しており、最初の狭い北岸検証窓3,225点ではすべて表示 +2.58〜+8.19mでした。
- 実際の最終・元 GLB を1m密度で33,640組比較。元から隠れた29,817点のうち17,325点で既存水面が新たに見え、既に見えていた2,831点とすべてつながります。格子上の孤立した水たまりは0。対象外の保護面2,035点の高さは保持しました。小数はモデル検証用です。
- 有効クリップ4辺の1,508組で最大高さ差0.000556表示m、頂点色1.78e-8線形 RGB、法線0.000118 rad。Node の実 Meshopt GLTFLoader で新水面なしに既存水面の位置と高さが保たれたことを確認しました。
- Cycles の2視点と同一カメラの前後比較を保存しました。Blender の元 DSM・水コレクションはレンダー確認用で、最終 GLB にはありません。同じカメラでは孤立して見えた水の断片が元の水面につながります。
- ローカル Vite 本番ビルドを実 Chromium/WebGL で検証。関連アセットのみでデスクトップ・390px、全域復帰、B18・B13・水上公演場・ムルノウル橋の維持、新 GLB 強制遮断時の元地形の維持を確認しました。同じデスクトップカメラでの水色画素比較は補助で、正確な面積測量ではありません。実サイト配信や現況を示すものではありません。

## 再生成

```sh
node scripts/extract-bomun-shore-terrain.ts assets/gyeongju.glb data/bomun-north-shore-terrain.json
python scripts/analyze-bomun-shore.py path/to/osm.xml path/to/bomun-north.odbl.json
blender -b -t 4 --python scripts/build-bomun-shore.py -- --render
node scripts/pack-bomun-shore.mts models/bomun-north-shore.raw.glb assets/bomun-north-shore.glb
BOMUN_REGIONAL_GLB="$PWD/assets/gyeongju.glb" node --test tests/bomun-north-shore.test.mjs
python scripts/prepare.py path/to/repo > integration.patch
```

Blender Python に合う Shapely のパスを `BLENDER_VENDOR` に指定します。分析には B18 の `bomun-north.odbl.json` が必要です。Node CLI とブラウザーで今回の補正のみを独立検証します。

[第19回 Blender 編集原本の普門湖地表シーン](../../../models/gyeongju-night-facilities-19.blend)。ウェブでは成功したときだけ同じ地面範囲が変わり、自由飛行は新しい地面を参照します。元水面は変更しません。新地面から既存の最低飛行余裕3.2表示mを適用し、元水面より下がる量は最大0.28表示mです。

![同一カメラで隠れていた湖を比較した実 Chromium の補正前後](../../renders/bomun-north-shore-browser-comparison.jpg)
