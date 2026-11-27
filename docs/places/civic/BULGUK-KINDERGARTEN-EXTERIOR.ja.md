# 仏国幼稚園の外観：位置マーカーから写真に基づくメッシュへ

[原文](BULGUK-KINDERGARTEN-EXTERIOR.ko.md) · [English](BULGUK-KINDERGARTEN-EXTERIOR.en.md) · 日本語

タブル路379-25の既存マーカーを立体外観で補いました。[教育部の幼稚園情報公開](https://e-childschoolinfo.moe.go.kr/presch/preschSumry.do?pPresch=R100005897)と[園の公式サイト](https://school.gyo6.net/bulgukkids)は同じ住所です。吐含山の仏国寺や仏国寺小学校併設幼稚園とは別です。公表の運営区分と時期別統計が一致するとは解釈せず、**現在の運営状況はモデルに表示しません**。

![Blender で確認した外部メッシュ](../../renders/bulguk-kindergarten-exterior.jpg)

## 確認した外観と未確認範囲

- [慶州市第7期公約実践計画 PDF 136ページ・印刷126ページ](https://www.gyeongju.go.kr/design/mayor/img/sub/7th_plan_down.pdf#page=136)の2018年現況写真に、道路側の赤レンガ、長い緑ガラス帯、濃い窓、明るい上部帯が見えます。各部材を別の立体メッシュにしました。
- 同住所と道路に合う[Esri World Imagery](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer)の緑の屋根を手でトレースしました。周辺 OSM で明示的な建物外周が確認できないので OSM 建物面とは呼びません。輪郭作成時の撮影時期は不明で、小さな張り出しを省き主棟だけを扱いました。元写真や航空画像はテクスチャ・再掲載に使っていません。
- 高さ、地面と基壇の接点、窓寸法と間隔、見えない壁と手すりの仕上げは**表示のための近似**です。2018年の一方向の外観であり、現在の実測ではありません。室内、個人、運営動線はありません。

## 統合と再現

単独アセットの基準ノード `bulguk-kindergarten-exterior-focus` は既存ワールド座標を維持します。GLB があるビルドだけ詳細を登録し、なければ旧マーカーを使います。地形に合わせたモデルは慶州全体の Blender 原稿に統合できます。Blender レンダーと Three.js で GLB 解凍、位置、部材分割、画像依存がないことを検証しました。

```sh
node scripts/unpack-world-glbs.mjs out/world-editable gyeongju.glb
blender -b --python-exit-code 1 -P scripts/build-bulguk-kindergarten-exterior.py -- \
  --repo . --source data/bulguk-kindergarten-exterior.json \
  --terrain out/world-editable/gyeongju.glb --out out
npx --no-install gltfpack -i out/bulguk-kindergarten-exterior.glb \
  -o assets/bulguk-kindergarten-exterior.glb -cc -vpf -vp 16 -vc 16 -vn 12 -kn -km -ke
cp out/bulguk-kindergarten-metrics.json data/
node --test tests/bulguk-kindergarten-exterior.test.mjs
blender -b out/bulguk-kindergarten-exterior.blend --python-exit-code 1 \
  -P scripts/render-bulguk-kindergarten-exterior.py -- \
  --metrics data/bulguk-kindergarten-metrics.json --terrain out/world-editable/gyeongju.glb \
  --out docs/renders/bulguk-kindergarten-exterior.jpg
```

[編集用 Blender 原稿](../../../models/bulguk-kindergarten-exterior.blend)・[同じシーンを開く](https://twin.gyeongju.rhee.life/?place=bulguk-kindergarten&light=day)

初回の統合ブラウザー検査で広域斜面が道路側の下部を切っていました。公開写真に精密標高はないため舗装を作り話にせず、外縁が既存 DSM と等しく建物周りだけ穏やかな59 × 64 mの接合地形を追加しました。モデルを読み込んだ時だけ内側を置換し、道路と周辺は維持します。

![地形接合と位置の統合ウェブレンダー](../../renders/bulguk-kindergarten-web-grade.jpg)

## 2026年11月の外観再確認

[園の公式サイト](https://school.gyo6.net/bulgukkids/main.do)の[代表画像](https://school.gyo6.net/upload/ad/schl/bulgukkids/widg/img_5991vb10e=38veb=4fvca=b2v51=a80dv9e35v26c2_v3028.png)に2018年の市資料とは**異なる方向の外観**がありました。[公式住所案内](https://school.gyo6.net/bulgukkids/lm/location/locationMapView.do?mi=500834)と[教育部の住所公開](https://e-childschoolinfo.moe.go.kr/kinderMt/kinderSummary.do?ittId=1ecec08c-eed9-b044-e053-0a32095ab044)はいずれもタブル路379-25です。[Esri World Imagery、z19/206149/450362](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/19/206149/450362)で既存の屋根外周の丸い角と写真の青緑曲面を照合しました。供給元の撮影メタデータは2024-02-10、解像度0.46 mですが、外装色や扁額を確かめる角度ではありません。

外観写真のサーバー更新日は2023-11-07で、撮影日は非公開です。最新の住所公示は外装や利用状態を示さず、最新の撮影日と同じ建物であることを確認できる独立写真も見つかりませんでした。2018年の道路側赤レンガが白壁に替わった根拠はありません。道路側外観・座標を保ち、資料に写る**南西の青緑の曲面上部1区間**だけを当時の公開外観として足しました。既存20点外周の13→9の屋根角の範囲で、元壁に不透明の反射色ガラスと浅い窓枠を重ねています。隠れた下階、他の白い面、扁額、敷地、動線、施設は変更せず、公式バナーや航空写真を複製しません。

### 変更の検証

- 変更は薄い外装5メッシュ（76三角形）だけです。反射色は表現で、素材や2026年時点の状態を意味しません。19メッシュ、4,192三角形、Meshopt GLB は41,376バイト（以前の未圧縮125,180バイト）。圧縮前に従来14メッシュの材質名、座標、三角形の接続を照合しました。圧縮後の既存位置差は最大0.6677 mm、接合地形の RGB 誤差は最大0.0000076です。
- 既存 DSM と変更していない59×64 mの接合地形を個別にレイで調べ、4地点で窓枠下端が両地面より表示高4.315 m以上あり、外からの水平レイが元壁より先に新窓に当たることを確認しました。道路、既存地面、視点は再造形していません。
- [南西全景](../../renders/bulguk-kindergarten-southwest-facade.jpg)と[ガラス接写](../../renders/bulguk-kindergarten-southwest-detail.jpg)は実 Blender Cycles です。[回転したウェブ画面](../../renders/bulguk-kindergarten-southwest-web.jpg)は従来リンクから開き Chromium で回転して撮りました。
- 比較時は BULGUK_BASELINE に2018年写真に基づく従来 GLB の絶対パスを指定します（SHA-256 770804c12b9b6674cb20dfb1da15a2f067a72335503c4823127384e64eede690）。

    blender -b models/bulguk-kindergarten-exterior.blend --python-exit-code 1 \
      -P scripts/render-bulguk-kindergarten-southwest.py -- \
      --metrics data/bulguk-kindergarten-metrics.json --out out/southwest
