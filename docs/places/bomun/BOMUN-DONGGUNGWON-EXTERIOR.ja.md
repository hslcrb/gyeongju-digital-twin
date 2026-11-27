# 普門・慶州東宮園の外観 | ガラスで表した新羅風の屋根

[原文](BOMUN-DONGGUNGWON-EXTERIOR.ko.md) · [English](BOMUN-DONGGUNGWON-EXTERIOR.en.md) · 日本語

普門観光団地入口の北軍洞、普門路74-14にある**現代の観光施設・慶州東宮園**の温室2棟の公開外観を表現した。[慶州市の東宮園紹介](https://www.gyeongju.go.kr/epg/portal/page.do?menuId=520)にあるように、史跡の**東宮と月池**がモチーフだが同じ場所ではない。史跡、別施設のラウォン、バードパークや動物施設は対象外。

![本館正面から見た二段のガラス屋根とアプローチのアーチ](../../renders/bomun-donggungwon-main.jpg)

## 本館と第2館は方向も構造も別

- **本館。** [慶州市の2025年12月の写真](https://www.gyeongju.go.kr/open_content/english/page.do?mnu_uid=1371&parm_bod_uid=310361&step=258)で、西北西向きの正面、二段屋根、低い石基壇、主なガラス格子、ひさしと手前の複数のアーチを確認した。屋根両端の暖色の飾り、正面の石灯籠2基、外側の踏み石は写真を参考に作ったメッシュ。小さな細部や彫刻の位置をすべて推測で追加したわけではない。
- **第2館。** [慶州市による2016年の開館案内](https://www.gyeongju.go.kr/mayor/page.do?mnu_uid=1413&pageNo=338&pageOrder=0&parm_bod_uid=101257)で別棟と確認。[公開正面写真](https://commons.wikimedia.org/wiki/File:Gyeongju_Donggungwon_20191111_05.jpg)にある低く幅広い平屋風の外観、低い入口ひさし、ガラスの桟、石舗装を別に構成した。写真は2019年撮影で、最新の現地悉皆測量ではない。看板の名称は現行空間を区別するためのもので、過去のカフェや催事の案内を再現していない。
- **配置。** [本館のOSM way 1005942369](https://www.openstreetmap.org/way/1005942369)と[第2館のOSM way 1005942367](https://www.openstreetmap.org/way/1005942367)の輪郭を基壇に反映した。地図の軸に合わせたモデルの矩形はそれぞれ72.19 × 41.58 mと37.96 × 32.00 m。[World Imagery](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer)と写真の前庭配置で正面方向を照合した。ガラス製作寸法や公式延べ面積ではなく、細部の高さ、屋根曲率、格子間隔、外部広場の幅は推定。

![植物園第2館の広場側の低い外観](../../renders/bomun-donggungwon-second.jpg)

![二棟の位置と外観を比較するBlender俯瞰レンダー](../../renders/bomun-donggungwon-overview.jpg)

## 3D統合と限界

本館基準点は `[129.26426612, 35.85054925]`、プロジェクトの東・北座標は `[4807.333, 2061.415]` m。2棟は `bomun-donggungwon-focus` の下に別々の地図IDを保持する。市全域の地形メッシュで接地高を求め、本館正面では高い所に基壇が浮かないよう進入面の勾配も反映した。地形表示上の座標であり、測量標高ではない。

ガラス色は外壁の格子を読み取れるようにした不透明材。元写真はテクスチャに使わず、内部の植栽や動物、動線、運営情報も作っていない。2棟の正面と俯瞰をCyclesで描画し、Three.jsで実GLBを復号して座標、独立したID、建物の大きさ、テクスチャ非依存を確認した。ウェブアプリ全体の配備と運用ページは別途検証する。

© OpenStreetMap contributors、[ODbL 1.0](https://www.openstreetmap.org/copyright)。地図原資料の範囲、ハッシュ、参照写真は `data/bomun-donggungwon-exterior.json` を参照。

```sh
node scripts/unpack-world-glbs.mjs out/world-editable
blender -b --python-exit-code 1 -P scripts/build-bomun-donggungwon-exterior.py -- \
  --repo . --source data/bomun-donggungwon-exterior.json --terrain out/world-editable/gyeongju.glb \
  --out out --font /usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc
npx --no-install gltfpack -i out/bomun-donggungwon-exterior.glb -o assets/bomun-donggungwon-exterior.glb -c -kn -km -ke -vpf -vp 20
cp out/bomun-donggungwon-exterior-metrics.json data/
node --test tests/bomun-donggungwon-exterior.test.mts
blender -b out/bomun-donggungwon-exterior.blend -P scripts/render-bomun-donggungwon-exterior.py -- \
  --metrics data/bomun-donggungwon-exterior-metrics.json --terrain out/world-editable/gyeongju.glb --out docs/renders
```
