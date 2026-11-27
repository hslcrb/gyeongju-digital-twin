# 慶州タワー：慶州エキスポ大公園の公開外観

[原文](GYEONGJU-TOWER.ko.md) · [English](GYEONGJU-TOWER.en.md) · 日本語

皇龍寺九層木塔のシルエットが外装を貫きます。青緑のガラスに黒い塔を描いたのではなく、両側のカーテンウォールを九つの軒の輪郭に合わせて分割し、奥行きのある切り欠きを作りました。中央から空と景色が見えます。四方のガラス格子、外部基壇、短い舗装だけをモデル化し、館内階層、動線、装置、一般の出入りや実施設計は再現しません。

## 根拠

- [慶州市文化観光](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4865)、[慶州マガジンのエキスポ大公園紹介](https://www.gyeongju.go.kr/webzine/GJstory/vol151/html/sub1-2.html)、[慶尚北道文化観光公社公式リーフレット](https://www.gtc.co.kr/resources/templates/front/assets/file/leaflet.pdf)は高さ82 m、皇龍寺九層木塔を陰刻した外観を記載。別地点の慶州ワールド・ドラケンや皇龍院ではありません。
- [慶尚北道建築旅行SEA](https://spaceexperience.kr/project/gyeongju-tower/)は空洞を中心とした設計意図と**伊丹潤（ユ・ドンリョン）**を紹介します。[公開の正面・航空写真](https://www.nocutnews.co.kr/news/5678314)と[斜めの航空画像](https://www.kkday.com/ko/product/116340)で外から見える開口の角度と外装比率・ガラス色を参照しました。写真をテクスチャにせず、独自の形状と材質で制作しました。
- © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)、[建物・基壇 way 566064609](https://www.openstreetmap.org/way/566064609)。中心は北緯35.8314235°、東経129.289294°、主要四隅で外幅約47 m。基壇を除くガラス部の幅38.4 m、奥行き31.4 m、向き約2.30°と軒の高さ・曲線は写真と地図による近似で、公式施工寸法ではありません。高さ82 mのみ公式寸法です。

## 利用と地形接合

- `gyeongju-tower.blend` はメートル単位の編集原本で、レンダー専用の公園背景を持ちます。`gyeongju-tower-city.blend` と `gyeongju-tower-city.glb` は配布座標、外装、外部基壇、舗装、地面接合だけを含みます。ワールド1単位＝1 km、xは東、yは高さ、−zは北。
- 地域の粗いDSM中心は**プロジェクトの表示高**で約238 mです。公式の地表高ではありません。中心で数m傾くため、基壇と接する範囲だけを水平にし、既存境界の面と滑らかにつなぎました。
- 配布アセットが描画可能な場合だけ `gyeongju.glb` の `경주시_전역_·_Copernicus_DSM` に `[7.0321307242, .0300675980, 7.1001307242, .0980675980]` の切り抜き窓を適用します。基壇付近±34 mで、道路、海、他施設、任意の代替形状は隠しません。元アセットに別のタワー代替形状は確認されていません。焦点とカメラ例は `gyeongju-tower-placement.json`。
- 再現：プロジェクトのThree.jsで `node extract-tower-dsm.ts assets/gyeongju.glb packed-terrain.json`、次に `blender -b --python-exit-code 1 --python build-gyeongju-tower.py -- packed-terrain.json out` と `gltfpack -i out/gyeongju-tower-city-raw.glb -o out/gyeongju-tower-city.glb -cc -kn -ke -noq`。`TOWER_REPO` でThree.jsを含むプロジェクトディレクトリを指定可能。Cyclesフレームは実モデルの証拠レンダーです。
- 検証：開口の高さごとに両方向へレイを飛ばし、各軒の外側は透過し、その下は当たることを確認。空中の表皮でなく反対側までつながる切り欠きであることを検査します。配布GLB二つをThree.jsで開き直し、地形接合も比較します。接合誤差は現場測量の誤差ではありません。

[編集原本の慶州タワーシーン](../../../models/gyeongju-night-facilities-06.blend)

![九つの軒が貫通する輪郭の実Cyclesレンダー](../../renders/gyeongju-tower-axis.jpg)
![公開敷地から斜めに見た側面の実Cyclesレンダー](../../renders/gyeongju-tower-oblique.jpg)
