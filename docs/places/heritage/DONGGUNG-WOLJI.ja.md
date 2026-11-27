# 東宮と月池の外観：3次元の水辺レイヤー

[原文](DONGGUNG-WOLJI.ko.md) · [English](DONGGUNG-WOLJI.en.md) · 日本語

[国家遺産ポータル](https://www.heritage.go.kr/heri/cul/culSelectDetail.do?ccbaAsno=00180000&ccbaCtcd=37&ccbaKdcd=13&pageNo=1_1_1_0)、[慶州文化観光の現地写真](https://search.gyeongju.go.kr/tour/page.do?cmd=2&con_uid=165&mnu_uid=4715)、[市の復元・整備記録](https://gyeongju.go.kr/news/page.do?mnu_uid=1334&pageNo=306&pageOrder=0&pagePrvNxt=1&pageRef=0&parm_bod_uid=126230&srchBgpUid=-1&step=258)で確認できる現在の復元楼閣3棟を外側から可視化しました。黒瓦、朱の木柱、緑・黄の丹青、水際の石垣は写真を参考に直接造形し、写真自体はテクスチャにしていません。

© OpenStreetMap contributors / [ODbL 1.0](https://www.openstreetmap.org/copyright)。[月池の水面 relation 10997588](https://www.openstreetmap.org/relation/10997588)の外周76732842と閉じた2島791968769・915306216のリングを使いました。楼閣3棟は way 477417217・477417218・477417219 の中心、回転、外周幅を基準に置きました。地図の見学アプローチ6本を分け、水面ポリゴン面積は12,990.35 m²です。施設公表の測量値ではなく、歴史復元記録の島数を現行ウェブ水面に足してはいません。

## 制作内容

- 四角い板で覆わず、島の穴が実際に開いた3次元水面と島の地形を作成しました。水位は視覚上の近似で、実測水深や浚渫データではありません。
- 三段の護岸、立体石材基壇、丸柱、手すり、組物と丹青外装、反り上がる瓦屋根、瓦の谷を別メッシュにしました。楼閣名は地図の相対位置 North/Middle/South です。図面未確認の細部寸法、組物、室内を再現したとはしていません。
- 既存の概略楼閣だけを除き、他の水面と月精橋はそのままです。地形置換はウェブワールドの `[1.225, -0.455, 1.556, -0.162]` に限定し、縁を親 DSM の高さに合わせました。
- 編集用 Blender は [Tevy Scots Pine](https://tevy.dev/models/scots-pine) の CC0 の枝・針葉を複製しています。現在の実際の個体位置・樹種ではなく、ウェブ GLB に重複木は追加していません。

## 再現と確認

```bash
curl -fL 'https://api.openstreetmap.org/api/0.6/map?bbox=129.224,35.831,129.230,35.838' -o raw/wolji.osm
python scripts/prepare-wolji.py raw/wolji.osm data/gyeongju-scene.json.gz data/donggung-wolji-layout.odbl.json
node scripts/prepare-forest-blender-stock.mts raw/blender-stock
blender -b --python-exit-code 1 -P scripts/build-donggung-wolji.py -- data/donggung-wolji-layout.odbl.json data/gyeongju-scene.json.gz out/wolji --pine-stock raw/blender-stock/pine.gltf --render
npx --no-install gltfpack -i out/wolji/donggung-wolji-raw.glb -o assets/donggung-wolji.glb -cc -vpf -vn 12 -kn -km -ke
node --test tests/donggung-wolji.test.mts
```

Blender 内蔵 Python にも Shapely 2.1 が必要です。記事や地図は変わるため、元モデルと同じ形は保存した縮小地図から再現します。実 GLB を開き、陸水境界、2島の水面の穴、3楼閣それぞれの別メッシュを確認しました。Blender Cycles で池の対岸と俯瞰を確認しました。

![月池の対岸から見る3楼閣、Cycles](../../renders/donggung-wolji-across-pond.jpg)

![月池の水面と島の Cycles 俯瞰](../../renders/donggung-wolji-overview.jpg)

## 接近時の瓦屋根の放射状の縞を修正

報告画像の高い灰緑の屋根、棟の四角い端、横の水と朱の木部を月池の楼閣に照合しました。元カメラは不明ですが、中の楼閣の近接レンダーで同じ放射状の開きを再現しました。端面の瓦幅を狭めて全列を棟の一点に集めた形が原因で、FXAA、TAA、解像度を上げても形状の扇は変わりません。

- 各楼閣の4つの屋根面で隅の座標を共有し、端面の瓦は平行に下がり、各隅で切れるようにしました。
- 四角い端に集まる棟に代わり、緩く反り上がって端が閉じた丸い大棟と隅瓦を Blender メッシュで造形しました。
- 軒の範囲、配置、木部、地形、散策路、水面を維持しました。GLB は782,944→804,240バイト、約2.7%増。分割を分けて瓦の形を維持しつつ、下地の過剰な分割を減らしました。
- 地域オフセットを含む大きな値で瓦を圧縮しないよう、屋根メッシュの原点を棟ごとに移しました。ウェブ配置と Meshopt 設定は同じです。
- 各楼閣の隅の両側を144本の垂直レイで調べ、接合横の欠落や二重面がないことを確認しました。圧縮後も端面三角形で幅方向がそろうことを確認し、旧 GLB は同検査で失敗しました。測量寸法や瓦一枚ずつの複製ではありません。

中央楼閣の同一 Cycles カメラ：

![変更前：瓦が棟端の一点に集まる](../../renders/wolji-middle-roof-before.jpg)

![変更後：平行な端面瓦、整った隅、丸い棟](../../renders/wolji-middle-roof-after.jpg)

近接視点は `blender -b out/wolji/donggung-wolji.blend --python-exit-code 1 -P scripts/render-wolji-roof-close.py -- data/donggung-wolji-layout.odbl.json docs/renders/wolji-middle-roof-after.jpg` で再現できます。

実 Chromium WebGL で圧縮 GLB を同じカメラで開き直し、既定4× MSAA、1,062×452で光源と周辺層を固定しました。ドローコール30→31、三角形71,037→71,647です。単一シーンの結果で機器の FPS 向上ではありません。遠い瓦にモアレは残りますが、大きな黒い扇は消えました。既定 MSAA と任意の `?aa=edge` は維持しました。

![ウェブ GLB の変更前](../../renders/wolji-web-roof-before.jpg)
![ウェブ GLB の変更後](../../renders/wolji-web-roof-after.jpg)

旧 GLB を `before/production.glb` に置き、`CHROMIUM=/path/to/chromium node tests/measure-wolji-roof-web.ts` で再現します。`WOLJI_BASELINE_URL` に別の検証サーバーも指定できます。
