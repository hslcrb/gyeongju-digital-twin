# ソンデマル灯台の外観：甘浦港北の岬にある二つの灯台と岩礁

[原文](SONGDAEMAL-LIGHTHOUSE-EXTERIOR.ko.md) · [English](SONGDAEMAL-LIGHTHOUSE-EXTERIOR.en.md) · 日本語

[慶州市の案内](https://search.gyeongju.go.kr/tour/page.do?mnu_uid=4862)では白い円筒の旧灯台を残し、感恩寺址三層石塔を模した新灯台を2001年に建てたと説明しています。[甘浦周辺案内](https://www.gyeongju.go.kr/tour/page.do?area_uid=165&cmd=2&code_uid=1016&mnu_uid=4718&pageNo=2)でも**甘浦港南防波堤灯台**とは区別されています。二つの灯台は同じ岬に置き、既存の南防波堤や全村の洞窟には複製しませんでした。

![岬と近くの岩盤のBlenderレンダー](../../renders/songdaemal-lighthouse-shore.jpg)

## 写真の違いを立体にする

- **旧灯台。** [最近の公開写真](https://www.gjnews.com/news/view.php?idx=83586)と[市の公開案内](https://search.gyeongju.go.kr/tour/page.do?mnu_uid=4862)に見える先細りの白い円筒、下部モール、円形上部バルコニーと黒欄干、暗いガラス、明るい帽子状の頂部、小さな丸穴、階段のある外部入口だけを扱いました。
- **新灯台。** [海洋教育ポータル](https://www.ilovesea.or.kr/culture/culturemap/detail.do?ca01code=160417200049)が区分する韓屋形の基部と石塔由来の上部を制作。基部の暗い瓦と回廊、三段の明るい四角壁と張り出す軒、ガラス風の最上部を別メッシュにしました。灯器の特性や点灯は実装していません。
- **座標。** [OSMノード13729267611](https://www.openstreetmap.org/node/13729267611)を基準点にしました。航法・地図上の参照点で頂部中心の実測ではなく、[公開航空画像](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer)で新旧の屋根範囲と位置関係を確認しました。約15.13 mと16.56 mの表示高は写真比率による値で、灯高、海抜、公式塔高ではありません。
- **直下の自然岩盤。** [OSM海岸線 way 576409430](https://www.openstreetmap.org/way/576409430)、航空画像の露出岩盤、写真で見える低層と岩を参照し、確認できた岬付近だけを四つの別メッシュにしました。飛沫、水深、潮の範囲や遠方の岩礁を推定していません。

![白円筒の旧灯台と石塔形の新灯台を比較するBlenderレンダー](../../renders/songdaemal-lighthouse-towers.jpg)

## 甘浦地形への接合

甘浦詳細GLBにレイを飛ばし、各基壇の高さを採りました。下部は斜面に一部埋め、新灯台には急なDSMと基壇の間に狭い表示用斜面を追加。別の地物や実際のアクセス経路ではありません。基準 `[129.5114167, 35.8072778]`、東・北 `[27112.980, -2747.427]` m、地面Y `15.9016` m、ノード `songdaemal-lighthouse-focus`。

新アセットのロード成功時だけ、甘浦基本GLBの `송대말등대` で始まる近似構造と `RockShelf_Songdaemal` を隠します。他の地形、海岸、全村の洞窟、南防波堤、クロマツは維持。原写真・航空タイルはテクスチャや文書に含めていません。

Cyclesで灯台と海岸を描画し、Three.jsで実GLB二つを読み、座標、異なる建物構造、基壇と甘浦地形の接地を確認しました。公開外観の近似で、現地測量、水路図、内部モデル、航海資料ではありません。

OSM座標・海岸線 © OpenStreetMap contributors、[ODbL 1.0](https://www.openstreetmap.org/copyright)。範囲とハッシュは `data/songdaemal-lighthouse-exterior.json`。

```sh
node scripts/unpack-world-glbs.mts out/world-editable
blender -b --python-exit-code 1 -P scripts/build-songdaemal-lighthouse-exterior.py -- \
  --repo . --source data/songdaemal-lighthouse-exterior.json --terrain out/world-editable/gampo.glb --out out
npx --no-install gltfpack -i out/songdaemal-lighthouse-exterior.glb -o assets/songdaemal-lighthouse-exterior.glb -c -kn -km -ke -vpf -vp 20
cp out/songdaemal-lighthouse-exterior-metrics.json data/
node --test tests/songdaemal-lighthouse-exterior.test.mts
blender -b out/songdaemal-lighthouse-exterior.blend -P scripts/render-songdaemal-lighthouse-exterior.py -- \
  --metrics data/songdaemal-lighthouse-exterior-metrics.json --terrain out/world-editable/gampo.glb --out docs/renders
```
