# 普門湖北岸：陸側の細い範囲の植生補強（B18）

[原文](BOMUN-NORTH-VERGE.ko.md) · [English](BOMUN-NORTH-VERGE.en.md) · 日本語

## 範囲と根拠

慶州市新坪洞の北岸にある既存の舗装遊歩道で、**陸側にあたる北東の植生だけ**を制作しました。基準はおよそ35.848569°、129.278832°（正確な値は `src/bomun-north-places.json`）。湖全体や道の両側を整備したわけではありません。西岸の B13 湖畔林、ムルノウル橋、水上公演場、普門亭、東宮園とは重なりません。

- [慶州市の湖畔道詳細](https://gyeongju.go.kr/tour/page.do?mnu_uid=4740)と[公開の周回地図](https://www.gyeongju.go.kr/design/tour2019/file/dullegil/dullegil_leaflet.pdf)で、水上公演場と普門湖畔広場を結ぶ公開区間と確認しました。[市のコース写真11](https://gyeongju.go.kr/design/tour2019/img/sub/bomun2Course11.jpg)は広いコースの参考で、候補の草や個々の木が写ると見なしていません。
- © OpenStreetMap contributors, [ODbL](https://www.openstreetmap.org/copyright)。[湖28419792](https://www.openstreetmap.org/way/28419792)、[既存歩行線441854114](https://www.openstreetmap.org/way/441854114)、[陸側樹冠1501239476](https://www.openstreetmap.org/way/1501239476)を[抽出 API](https://api.openstreetmap.org/api/0.6/map?bbox=129.2765,35.841,129.293,35.85)で取得します。道路・建物・障壁点は除外マスクのみで、運用状況は推定しません。道の両側に樹冠がある場所も、追加は陸側だけです。
- [Esri World Imagery の検査タイル](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/18/103076/225210)、z18 x225209–225211 / y103075–103077。OSM の舗装線と木陰・日が差す小空地3か所を照合し、不一致境界、整備花壇、空いた舗装を除外しました。空撮と市の原写真をウェブアセットや Blender 表面のテクスチャーには入れていません。
- 個体位置の実スキャンや樹種調査はありません。幅、高さ、根・葉の寸法は空撮で読める樹冠被覆を表す近似です。季節の開花、水深、水位、堤の実測高を主張しません。

## 実装

- 既存 `assets/gyeongju.glb` の実際の `Copernicus_DSM` の頂点と三角形に合わせました。追加の草地は3ポケット（合計63.10 m²）で元の三角形境界どおり細分し、縁で元の頂点色と追加色を混ぜます。元地形と湖のコピーは Cycles 検証用コレクションに残しますが、**ウェブには書き出しません**。リアルタイムの水や標高は変更していません。
- 航空樹冠の2ポケット423.06 m²に代表木13本。幹、太枝・細枝、折り畳みの葉を個別形状で作成し、点描や写真アルファではありません。下草194株も根と幅の異なる折れメッシュで作り、遊歩道へはみ出しません。
- Meshopt GLB の配置4組で詳細版と軽量版は同じ根座標・回転・寸法を共有します。配置中心から約48–83 m（追加±6 mのヒステリシス）では詳細葉、遠くでは共通骨格と葉の輪郭・色を維持します。全域へ戻っても一括して消しません。`bomunNorthCanopy` は GPU フレームの表示組数で、樹木数ではありません。
- 既存 ESA 樹木は、新 GLB の読み込み成功後に `setLocalPlantingPolygons` で重なる2ポケットのみ除外します。失敗・中断時には適用しません。道路・橋・柵・出入り・噴水・湖のメッシュを消す、または変更するコードはありません。

## 検証

- Node 4件：原 GLB から狭い範囲の三角形だけを取り出し、地形と既存の湖・歩行メッシュに**3,349点**を再レイキャスト。下草底の最大浮き0.05273m、既存表示水面から最小7.57167m、除外マスクから最小0.11992mで乾いた面と確認しました。表示上の高さです。保守的な樹冠包囲半径でも除外マスクから0.35m以上離れます。
- 既存との AABB 最短間隔は西湖畔林755.9m、ムルノウル橋1,104.2m、水上公演場381.8m、普門亭1,167.5m、東宮園1,278.7m。実 GLB を検査しました。
- 2カットは Blender Cycles。元 DSM の段差と250m級の簡略化で既存湖の端が地表に隠れる角度があります。水面・偽の反射や眺めを足して隠していません。低い2枚目は下草と接地の確認用です。
- リポジトリのコピーの Vite 本番ビルドを Chromium で開き、関連シーンとデータのみ許可して、無関係な大規模資産は遮断しました。デスクトップ・390px の遠景で軽量4組、近景で詳細4組、全域復帰後も遠景樹冠を確認。B13、ムルノウル橋、水上公演場は開け、新 GLB を止めると元の地域 GLB と ESA 森林が維持されました。配信サイトの結果ではありません。

## 再生成

```sh
python scripts/extract-bomun-north.py path/to/osm.xml data/bomun-north.odbl.json
node scripts/extract-bomun-north-terrain.ts assets/gyeongju.glb data/terrain.json
blender -b -t 4 --python scripts/build-bomun-north.py -- data/bomun-north.odbl.json data/terrain.json models --render
node scripts/pack-bomun-north.mts models/bomun-north-verge.raw.glb assets/bomun-north-verge.glb
BOMUN_REGIONAL_GLB="$PWD/assets/gyeongju.glb" BOMUN_ASSETS_DIR="$PWD/assets" node --test tests/bomun-north.test.mjs
```

Python Shapely 2.1+ を使います。Blender の Python と互換のディレクトリを `BLENDER_VENDOR` に指定してください。`scripts/prepare-bomun-north-integration.py` は適用先のコードからパッチを生成します。ベンチマークで実際のプレビュー URL とローカル Chromium を指定できます。

[第18回 Blender 編集原本](../../../models/gyeongju-night-facilities-18.blend) · [390px ブラウザー](../../renders/bomun-north-browser-mobile.jpg) · [近景の葉](../../renders/bomun-north-browser-near.jpg)。一部が隠れる普門湖の水面を、この植生変更で移動・拡大していません。
