# 慶州ファベク国際会議センター：普門路側の現公開外観

[原文](GYEONGJU-HICO-EXTERIOR.ko.md) · [English](GYEONGJU-HICO-EXTERIOR.en.md) · 日本語

普門観光団地、**慶州市普門路507**にあるHICOの本体です。公開写真と地図で確認できる非対称の曲面青色ガラス、銀色の立面フィン、銅色と灰白色の上部帯、縞状の屋根、正面に接する舗装だけを制作しました。屋内、管理空間、警備、イベント配置、車両・歩行動線、出入りの情報、実際の運営は対象外です。慶州タワーや慶州ワールドなど周囲の建物を結合していません。

## 根拠と範囲

- [HICO公式サイト](https://www.hico.or.kr/)と[慶州国際会議複合地区の施設案内](https://www.ggcl.or.kr/web/facility.do?fid=2)で施設名と道路名住所を確認しました。イベント情報と座席配置は使っていません。
- [韓国観光公社の公開外観](https://access.visitkorea.or.kr/ms/detail.do?cotId=8a983a9b-f580-4a89-95b3-9e62777d08aa)、[慶州市の代表外観写真](https://gyeongju.go.kr/programs/apecweb/file.do?section_cd=FIELD_MAJOR&mnu_uid=4920&file_sn=967&size=view)、[公開地図画像](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/18/103085/225216)を照合しました。2つの視点に共通して見える構造だけを反映し、会議当時の装飾・設備や計画案は含めていません。
- [本体のway 639680027 v5](https://www.openstreetmap.org/way/639680027/history)、[南西の小屋根way 1394158960](https://www.openstreetmap.org/way/1394158960)、[上屋根way 1394158961](https://www.openstreetmap.org/way/1394158961)を使い、本体外形の角16点と屋根の輪郭を記録しました。地図とモデルの位置は公開情報に限り、高さ、金属パネル、意匠、舗装範囲、材質は公開写真からの近似です。地籍境界や公認の建築寸法ではありません。
- 元写真や地図画像は配布に含めず、ロゴのベクター・画像・イベント文言も複製していません。ハングルの施設名は一般フォントをメッシュ化した独自の表記です。OpenStreetMap contributors / [ODbL 1.0](https://www.openstreetmap.org/copyright)。

## 接地と近隣アセット

ローカル基準の `gyeongju.glb` から実際のCopernicus DSM三角形8枚を読みました。建物外周の足元と舗装の各頂点を三角形ごとに合わせ、その上6.5 cmに見た目用の舗装だけを配置しました。従来の地盤、道路、衝突形状は変更しません。基準バイナリのSHA-256は[検証メタデータ](../../../data/gyeongju-hico-context.json)にあり、別の配信バイト列はこの検査の対象外です。

同じローカル座標で、慶州タワーのモデル範囲と674 m以上、普門亭と172 m以上、慶州ワールドの地理参照範囲と150 m以上離れています。市街地の簡略レイヤー外にあり、基準の広域モデルに同名の簡略施設は見つかりませんでした。広域の別施設の非表示・切り抜きは追加していません。

## 成果物と検証

- [編集可能なBlender](../../../models/gyeongju-night-facilities-10.blend)。単独編集ではメートルとローカル回転を使い、配置値を `coordinate_origin_world_metres` と `world_rotation_degrees` に残しています。ワールド位置で出力済みのGLBを再回転したり、オフセットを追加したりしません。レンダリング背景の地盤と照明はウェブに出力していません。
- [Blender Cycles全景](../../renders/gyeongju-hico-exterior-overview.jpg) · [Blender Cycles正面](../../renders/gyeongju-hico-exterior-front.jpg) · [Chromiumの実際の本番ビルド](../../renders/gyeongju-hico-exterior-browser.jpg)。
- Viteは `hico` の詳細GLBを条件付きで登録し、ファイルがある場合に既存シーンから独立して読み込みます。Chromiumの画像はローカルの実ビルドで `?place=hico` を開いた検証であり、実サイトへの配信結果ではありません。

```sh
node scripts/inspect-hico-context.ts assets data/gyeongju-hico-context.json
blender -b --python-exit-code 1 --python scripts/build-gyeongju-hico-exterior.py -- /tmp/hico --render
npx --no-install gltfpack -i /tmp/hico/gyeongju-hico-exterior.glb -o assets/gyeongju-hico-exterior.glb -cc -noq -kn -km
node --test tests/gyeongju-hico-exterior.test.mts
npm run build
CHROMIUM=chromium SHOT_DIR=/tmp/hico-web node tests/browser-gyeongju-hico-exterior.ts
```
