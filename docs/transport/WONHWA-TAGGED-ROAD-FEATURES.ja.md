# 源花路の道路施設：way として登録された横断歩道と歩道ボラード

[原文](WONHWA-TAGGED-ROAD-FEATURES.ko.md) · [English](WONHWA-TAGGED-ROAD-FEATURES.en.md) · 日本語

## 修正した欠落

従来の広域道路生成は `highway=crossing` の**ノード**と塗装タグを読みました。OSM では道同士を結ぶ **way** 自体も横断歩道にでき、明示的な縞タグがあっても対応ノードにタグがないと欠落しました。道路分類や幅、`lanes=4` だけで描き足さず、欠落した型を読み実際の Blender 路面と照合しました。

2026年11月27日★の[中心部 OSM 地図 API](https://api.openstreetmap.org/api/0.6/map?bbox=129.1980000,35.8270000,129.2260000,35.8450000)には関連 way 13本、横断ノード20個、ボラードノード9個があります。`crossing:markings=yes` の6本は形不明のため縞にしません。`footway=crossing` と `crossing:markings=zebra` がそろう7本のうち、以下3本は路面検査にも通りました。

| 公開根拠 | 接続道路 | 線または設備 |
| --- | --- | ---: |
| [way 539994236](https://www.openstreetmap.org/way/539994236) | 源花路の両側接続区間 | 11 |
| [way 539994237](https://www.openstreetmap.org/way/539994237) | 源花路の一区間 | 7 |
| [way 539994240](https://www.openstreetmap.org/way/539994240) | 4車線タグのある源花路 | 14 |
| [node 903876985](https://www.openstreetmap.org/node/903876985) | [歩行者専用砂利道42437238](https://www.openstreetmap.org/way/42437238) | 固定ボラード1個 |

横断の**位置・種類**とボラードの**位置・固定の有無**は公開地図に基づきます。線の数・幅・間隔や金属の色・材質・寸法は図面・測量で確認していません。編集寸法は線0.40m、ピッチ0.86m、直交方向約3.05mで、柱の高さ0.77mも近似です。交通安全判断や実車運転の基準ではありません。

## 原資料と実モデル路面の照合

1. **抽出。** 同じ緯度経度原点で換算。XML の SHA-256 は `265d6e5d4dd4e99d42014e8948a59e7e0148a1d9d8b134288b8a10111f33f370`。必要な番号、リンク、タグを[公開根拠 JSON](../../data/tagged-road-features.osm.odbl.json)に保存し、アプリと Blender は実時間 API を呼びません。
2. **道路に合わせる。** 現行[中央道路 GLB](../../assets/road-network-central.glb) `7f6e98440fdeb6695ec8efd99f39da890936935a577ddef39116c8ea410aec4c` を GLTFLoader で読みます。横断 way と車道が共有する元ノードを特定し、車道接線と横断の曲がりで各線を向けます。道路と結果面をレイで調べ、浮く線、島を横切る線、地形・歩道がはみ出す線は作りません。実交通ではなく公開資料同士のモデル整合です。
3. **重複・曖昧さを拒否。** [539994242](https://www.openstreetmap.org/way/539994242)と[539994243](https://www.openstreetmap.org/way/539994243)は近くに明示ノードがあるため描きません。[539994238](https://www.openstreetmap.org/way/539994238)は複数方向の安全地帯で曲がり単純な帯にできず、[539994241](https://www.openstreetmap.org/way/539994241)は21線中14線のみ全面接地だったため全体を保留。ボラード8個は固定根拠、公開歩道との対応、車道外の支持のいずれかが不足しています。
4. **形と配置。** 白線は高い板でなく薄い閉メッシュです。初回0.02mの浮きで影が出たため再生成し、下を舗装に0.004m埋め、上は0.010mだけ出します。既存路面・塗装・材質・タイル・地形・施設は上書きしません。別の歩道の固定ボラードは基部・本体・帯を分け、基部を路面に埋めます。
5. **配信条件。** 全5タイルと既存 `road-detail.glb` がそろい、中央の SHA と Blender メタデータが一致した場合に表示します。既存横断面と新範囲を0.75m広げた形を照合し、重なる新横断だけ隠します。既存塗装・路面は維持。欠損やハッシュ変化では新レイヤー全体を隠します。他タイルの未確認路面・車線や照明の大量追加はありません。

## 検証

- 元の縞7か所から3か所・32線、位置確認済み固定柱1個。適合標本768点の支持を検査し、現行タイルの三角形番号を残しました。
- Meshopt 出力の実頂点3,216個を舗装にレイで照合。23,088 B で写真や外部フォント・テクスチャー要求なし。Blender 再開で閉メッシュ6個、3,220三角形を確認。
- 生成、原本欠損、交換、重複時の選択的復帰を検査。現環境に全塗装と広域3タイルがなく、**本番一式による重複検証はローカル未完了**です。全ファイルがある環境では下記が実 GLB で同じ条件を適用。ローカル Vite は通過し、欠損時は非表示を維持します。
- 以下は同じホストの実車道・歩道で新形状だけを切り替えた **Blender Cycles 比較**です。中立背景、照明は同じ。全塗装がないので本番画面、路上写真、道路設計図ではありません。

| 前 | 後 |
| --- | --- |
| ![元の源花路と横断経路](../renders/wonhwa-tagged-road-before.jpg) | ![同じ路面に縞タグに基づくモデル塗装](../renders/wonhwa-tagged-road-after.jpg) |

## ファイルと再生成

[Blender 編集原本](../../models/tagged-road-features.blend) · [ウェブ GLB](../../assets/tagged-road-features.glb) · [接地と保留の根拠](../../data/tagged-road-features.fit.json)

    # 新しい OSM XML では元データの確認とハッシュの更新が必要です。
    python scripts/extract-wonhwa-tagged-road-features.py source.osm data/tagged-road-features.osm.odbl.json
    node scripts/fit-wonhwa-tagged-road-features.mjs data/tagged-road-features.osm.odbl.json assets/road-network-central.glb data/tagged-road-features.fit.json
    blender -b --python-exit-code 1 --python scripts/build-wonhwa-tagged-road-features.py -- data/tagged-road-features.fit.json out/tagged-roads
    node_modules/.bin/gltfpack -i out/tagged-roads/tagged-road-features-raw.glb -o assets/tagged-road-features.glb -c -kn -km -ke -vpf -vp 20
    blender -b --python-exit-code 1 --python scripts/verify-wonhwa-tagged-road-features.blender.py -- out/tagged-roads/tagged-road-features.blend
    node --test tests/tagged-road-features.test.mjs
    # all five road-network tiles + road-detail present only:
    TAGGED_ROAD_REQUIRE_FULL=1 node --test tests/tagged-road-features.test.mjs

地図：[© OpenStreetMap contributors / ODbL](https://www.openstreetmap.org/copyright)。
