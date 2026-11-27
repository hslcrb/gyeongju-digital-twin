# 甘浦中央道路の開通区間：本体がない橋側面12枚を除去

[慶州市の竣工記録](https://www.gyeongju.go.kr/news/page.do?mnu_uid=1334&parm_bod_uid=310160&step=258)で、田村交差点から五柳海水浴場まで3.97 km・事業幅15 m、2025年12月11日の開通、甘浦邑事務所から中高の三差路までの最後の730 mで舗装・法面・ソンテ橋工事を確認しました。式典写真は開通の根拠で、標示や欄干の位置資料ではありません。

## 公開資料と位置の限界

- [市議会第287回](https://gyeongju.go.kr/council/viewer/minutes.do?uid=10987)に先行350 m、擁壁180 m、橋の架け替えがあり、[第284回](https://gyeongju.go.kr/council/viewer/minutes.do?uid=10850)も初期350 m、残り385 m、橋1箇所を記録します。工事段階の値を合計して測量値とはしません。
- [市長第7期計画・印刷162–163ページ](https://www.gyeongju.go.kr/design/mayor/img/sub/7th_plan_down.pdf)は先行3.14 km・計画0.83 kmと異なる端点表記です。[2023年の公開航空計画図](https://cdn.kyongbuk.co.kr/news/photo/202301/2122227_561578_2349.jpg)では2-1 730 m、2-2 135 m、邑事務所と学校を区別できます。赤線は開通後の実測舗装端や標示ではありません。
- 2026-11-24の固定 OSM で[南側1499253493](https://www.openstreetmap.org/way/1499253493) → [橋1499253494](https://www.openstreetmap.org/way/1499253494) → [北側182033522](https://www.openstreetmap.org/way/182033522)と並行自転車橋 [1499891733](https://www.openstreetmap.org/way/1499891733)・[1499891735](https://www.openstreetmap.org/way/1499891735)を確認。中央はモデル E26,503.866 / N−2,526.364 m、約東経129.50467°、北緯35.80927°。橋の OSM 名称タグはなく、市資料からのソンテ橋候補です。施設住所は照合用で、アクセス点を足していません。© [OpenStreetMap contributors, ODbL](https://www.openstreetmap.org/copyright)。
- 国道4号の甘浦接続とは別です。15 mは事業幅で、車道・歩道幅とはしません。舗装色、標示、縁石、橋台、開口、自転車橋の相対幅・高さは新しい現地資料が必要です。

## 実アセットと修正範囲

広域、甘浦、接続軸、南東道路、標示の GLB を照合しました。中央で閉じた甘浦舗装は**モデル8.891 m**、旧広域面は**10.958 m**です。甘浦が有効な時に旧面を切り取っても別名の橋側面が残り、6本の帯が浮いていました。

- [配布と同じインデックス](../../data/gampo-central-edge-proof.json)の**586面中524–535の12面のみ**除去します。ビルドとブラウザーで両元 GLB のハッシュを照合し、道路の表示と元インデックス36個を確認します。欠落・不一致なら従来形状を維持します。
- 甘浦舗装は縦横147点で連続し、比較可能な断面の浮いた面との実モデル差は**1.723–2.183 m**でした。実橋の高さや桁下余裕ではありません。
- 甘浦舗装、地形、建物、標示、自転車橋は作り直しません。既存側面574枚と頂点・色・法線・UV を保持し、新 GLB を配布せずインデックスだけを変えます。
- [編集用 Blender 検証原稿](../../models/gampo-central-edge-review.blend)は実甘浦の局所形状と旧12面を別レイヤーにします。照明と色は比較用です。[面抽出](../../scripts/prove-gampo-central-edge.mts)、[5層380レイ確認](../../scripts/audit-gampo-central.py)、[レンダー](../../scripts/render-gampo-central-edge.py)で再現し、レンダーには解凍済み甘浦 GLB が必要です。実 Meshopt 解凍の3試験で、限定除去、復帰、不一致の拒否を確認しました。

| 同じ Blender Cycles 視点 | 変更前 | 変更後 |
|---|---|---|
| 橋候補と元の舗装 | ![浮いた古い側面帯](../renders/gampo-central-edge-before.jpg) | ![元の舗装を保ち帯だけ除去](../renders/gampo-central-edge-after.jpg) |

確認したのは開通記録、候補位置、デジタル合成の不具合です。公式730 mの全区間の外観や道路設計を再現したものではありません。

![道路レイヤーの重なりと浮遊面](../renders/gampo-bridge-layer-proof.svg)

[開通資料の年表と範囲](GAMPO-CENTRAL-ROAD-EVIDENCE.ja.md)
