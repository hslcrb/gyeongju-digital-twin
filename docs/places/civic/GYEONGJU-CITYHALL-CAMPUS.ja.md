# 慶州市庁：本館に続き新館・増築館・別館の外観

[原文](GYEONGJU-CITYHALL-CAMPUS.ko.md) · [English](GYEONGJU-CITYHALL-CAMPUS.en.md) · 日本語

従来は石柱と太陽光屋根のある**本館正面**と低い西棟を表現していました。正面右で大きく曲がる建物、本館裏の低い建物、さらに高い後方棟はありませんでした。本館は描き直さず、公開写真で区別できる3つの外装を**同じ庁舎 GLB**に追加し、棟同士の高さと配置を見せました。

## 写真と地図の根拠

- 慶州市公式の[本館](https://www.gyeongju.go.kr/open_content/ko/page.do?mnu_uid=1582)、[新館](https://www.gyeongju.go.kr/open_content/ko/page.do?mnu_uid=1583)、[別館](https://www.gyeongju.go.kr/open_content/ko/page.do?mnu_uid=1584)の公開空撮外観を使用しました。本館右から東へ続く**新館**、奥の低い**別館**、その右奥の背が高く太陽光パネルを持つ**増築館**が分かります。元資料は公共ヌリ第1類型に従い、元写真はモデル・レンダー・リポジトリに入れていません。
- [2025年10月の公開正面](https://v.daum.net/v/20251015175513831)と[2025年7月の正面写真](https://www.seoul.co.kr/news/society/health-welfare/2025/07/09/20250709500166)で既存本館正面と東側の接合部の高さを比較しました。撮影・掲載時期が異なるため、一時的な広報物、自動車、人物、看板の内容は写さず、空撮の日付や後の塗装変更は断定していません。
- [OSM 接続外周1138401440](https://www.openstreetmap.org/way/1138401440)と[別館外周1333352590](https://www.openstreetmap.org/way/1333352590)からメートル単位の地図を作りました。本館正面の既存基準と全長53.58 mは維持しました。接続外周の元の14点で新館と増築館を分け、低い別館は独立した4点をそのまま使いました。屋根の境界線から推定した分割と高さは近似です。[© OpenStreetMap contributors, ODbL 1.0](https://www.openstreetmap.org/copyright)。
- 公開外観だけです。部署案内、実測平面図、保護施設、運営、通行経路、室内備品、駐車配置は実装していません。

## 編集と技術選択

| 外観 | 追加したモデル |
|---|---|
| 新館南の張り出し | 明るい石材外装、正面の帯窓、空色の屋根上面と浅い縁 |
| 新館中央 | 暗い曲面屋根の頂点変形と継ぎ目、軒の端の閉合、空撮に見える屋上床・緑地の近似 |
| 奥の増築館 | 高く明るい外装、見える面の濃い青緑格子、地表と明確に分かれる太陽光パネル列 |
| 奥の低い別館 | 独立した長い白い外装、低層と長い青緑の帯ガラス |

当初の曲面屋根は上から合っていても下側の断面が開いていました。中を想像で埋めず、写真の外装幅で終わる仕上げ帯を追加しました。増築館の太陽光列には、平面上で浮かないよう傾斜を支える屋根面と外装側面を設けました。細かな部材や窓枠を外装に付け、反射は不透明材で表現しました。

従来の背面構図は新館の手前を切っていたため、キャンパスの既定視点を少し高く後ろに移し、狭い画面でも横を見渡せるようにしました。従来の低い視点は同じ GLB を使う**慶州市庁・本館正面**として残しています。周辺地形、広域道路、本館正面と庇は置き換えていません。

## 検証と限界

- 元の配布 GLB の**45メッシュ**についてワールド変換後の三角形の指紋を比較し、すべて一致しました。**42メッシュ**を足し合計**87**です。Meshopt **1,382,640 B**で、写真テクスチャ、見通せる室内、プレビュー地面はありません。テストは位置範囲と元の全面の指紋を確認します。
- 新しい[実 Blender ファイル](../../../models/gyeongju-cityhall-campus.blend)を再度開き、プレビュー地面込みで**88メッシュ**、外部リンク**0**を確認しました。Cycles の比較は同じカメラ・レンズ・照明です。
- 近い公開 OSM 道路の12線分を確認し、新外周は**中心線**と交差せず、最短は**4.538 m**でした。歩道境界の距離や道路実測幅ではなく、本番の全道路タイル検証に代わるものでもありません。
- 実ローカル Chromium **1280px／390px**の詳細リンクから、庁舎 GLB が1回要求され同じシーンに入ると確認しました。比較で応答したのは周辺レイヤーのみです。本番配布や見えない全外壁の再現を示すものではありません。

| 同じ Cycles カメラ | 本館・西棟のみ | 外装を追加 |
|---|---|---|
| 楊亭路側上空から | ![変更前の本館と低い西棟](../../renders/gyeongju-cityhall-campus-before.jpg) | ![変更後の本館・新館・増築館・別館](../../renders/gyeongju-cityhall-campus-after.jpg) |

- [1280pxの実ウェブ](../../renders/gyeongju-cityhall-campus-1280-browser.jpg)・[390pxの実ウェブ](../../renders/gyeongju-cityhall-campus-390-browser.jpg)。

## 再実行

    python scripts/extract-cityhall-exterior.py --osm /path/to/public-osm-area.xml
    blender -b --python-exit-code 19 --python scripts/gyeongju-cityhall-exterior.blender.py -- /tmp/cityhall-before --scope main --proof --render
    blender -b --python-exit-code 19 --python scripts/gyeongju-cityhall-exterior.blender.py -- /tmp/cityhall-after --scope campus --proof --render
    node_modules/.bin/gltfpack -i /tmp/cityhall-after/gyeongju-cityhall-exterior.glb -o assets/gyeongju-cityhall-exterior.glb -cc -noq -kn -km
    node --test tests/gyeongju-cityhall-exterior.test.mts
    npm run build
    CITYHALL_ONLY=1 WIDTH=1280 CHROMIUM=/path/to/chromium SHOT_DIR=/tmp/cityhall-web node tests/browser-gyeongju-cityhall-exterior.ts
    CITYHALL_ONLY=1 WIDTH=390 CHROMIUM=/path/to/chromium SHOT_DIR=/tmp/cityhall-web node tests/browser-gyeongju-cityhall-exterior.ts
