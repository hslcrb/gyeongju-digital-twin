# 甘浦邑行政福祉センター本棟の公開外観

[原文](GAMPO-OFFICE.ko.md) · [English](GAMPO-OFFICE.en.md) · 日本語

## 範囲と根拠

- **慶州市甘浦邑甘浦路8ギル14-8**。現住所と名称は[慶州市の公式アクセス案内](https://www.gyeongju.go.kr/village/gampo/page.do?mnu_uid=352)で確認しました。同じ邑名を持つ別施設や学校ではなく、甘浦港の北西で内陸に入った現在の庁舎本棟です。
- [公開正面写真：慶州フォーカス、2021年3月](https://www.gjfocus.co.kr/news/photo/202103/15489_26243_5421.jpg)の外装だけを参照しました。中央の青いアーチ窓の放射分割、両翼2段の帯窓、石板と縦柱、丸いガラス角、暗い四角の庇と円柱2本が分かります。公式住所と公開地図・画像で同じ建物と確認しましたが、最近の外装材や入口の変更は未確認です。元写真、人物、宣伝幕、ロゴは含めず、名称は別に造形したハングルメッシュです。
- [OSM way 1499891752](https://www.openstreetmap.org/way/1499891752)、© OpenStreetMap contributors [ODbL 1.0](https://www.openstreetmap.org/copyright)。スナップショットの本棟四隅を使い、[Esri 公開航空タイル z18/103113/225372](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/18/103113/225372)で長軸、前の庇、南東の別棟を照合しました。本棟と別棟を分け、別棟は除外しました。航空画像は再配布しません。
- OSM のレベル1は既定値と同じで、正面の窓帯2段は説明できません。屋根・窓寸法、角の半径約1.48 m、最高11.65 m、ガラス色・施工区分は写真比率の概算で、測量・許認可図面ではありません。側面と背面は単純な石材外装で閉じました。
- 敷地、駐車場、階段、出入口・運営動線、設備、室内、警備、個人はモデル化していません。甘浦小学校は最近の公開正面写真を確認しにくく、2026年の外壁工事記録があるため除外しました。

## 接地、分離レンダー、検証

- 接地の参照は詳細甘浦 assets/gampo.glb のみです。Git blob 1caaa25126985f1cd417d6427d67c86032983f56、583,040 B、SHA256 b629580951fd27e6f53b6b5b71df00e354e7f5f2272655dc3fc74e1e55f75226。DSM 中心39.341123 m、足元4点39.515–41.860 m、外装基準40.94 mは表示高で、実際の海抜とは別です。低い支えは地形内までで、広い床板や道路変更はありません。
- OSM 基準43.83×13.24 m、中心 [26228.6425,-2728.825]、回転 -0.41648677225 rad。glTF は既存軸 (easting,height,-northing) / 1000、Blender 編集原稿はローカルの m 単位です。既存地表・道路の抽出三角形は別コレクションのプレビュー用だけで、本棟 GLB から除きます。
- 既存甘浦 OSM プロキシは一致する面だけを非表示にします。四隅と同じ高さの屋根を照合し、壁8面768..775（860面／1666頂点）、屋根2面280..281（304面／430頂点）を特定しました。パック済み元メッシュは OSM 点と最大0.85 m異なるため、重ならない半径0.89 mの四隅を選びます。同一の旧屋根高、元の SHA、メッシュインデックスと頂点数も検証します。元が相違・未読込ならプロキシを保持し外装は隠します。地形、道路、水、市場、ヨングル、ヨンオルム、防波堤の GLB はそのままです。既存甘浦詳細4件との境界ボックス非重複を検証しました。
- 編集用 models/gampo-office.blend は257,447 B／名前付き外装17メッシュ。Meshopt assets/gampo-office.glb は92,360 B、9,088三角形、50→13プリミティブと13材質です。放射窓枠、石目地、丸い角は画像面ではなくメッシュで、反射色は不透明面にあります。[正面](../../renders/gampo-office-facade.jpg)・[アーチ窓](../../renders/gampo-office-arch.jpg)は実 Blender Cycles、[ブラウザー](../../renders/gampo-office-browser.jpg)は実アプリの Chromium です。

### 実行

    node scripts/inspect-gampo-office.ts
    blender -b --python-exit-code 1 --python scripts/build-gampo-office.py -- out/gampo-office --render
    node_modules/.bin/gltfpack -i out/gampo-office/gampo-office.glb -o assets/gampo-office.glb -cc -vp 16 -vn 10 -km
    node --test tests/gampo-office.test.mts
    npm run build
    CHROMIUM=/path/to/chromium node tests/browser-gampo-office.ts
    CHECK_PROXY_FALLBACK=1 CHROMIUM=/path/to/chromium node tests/browser-gampo-office.ts

ブラウザー検証は詳細リンクの単一取得、甘浦元データの有効化、一致するプロキシ10面の置換、元ハッシュが異なる場合の詳細停止を確認します。

ウェブと Blender の両方で甘浦原稿を維持します。外側の三角形インデックスを照合し、該当10面だけ条件付きで除きます。2つの外装に同じインデックスを割り当てないよう合成前に防ぎます。Chromium に有効だがハッシュの異なる元データを渡すと、以前の甘浦・本棟プロキシが残り詳細外装は隠れました。Blender でも元の地形と確認済み10面を除いた入力をそれぞれ開き、両方の表示状態を確認しました。場所の根拠は公開写真で、施設自らの公式撮影とは主張しません。
