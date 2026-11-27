# 鶏林：公開されている林内の道と樹冠

[原文](GYERIM-WOODLAND.ko.md) · [English](GYERIM-WOODLAND.en.md) · 日本語

[慶州文化観光の鶏林紹介](https://gyeongju.go.kr/tour_bak/page.do?mnu_uid=2490)と[韓国学中央研究院の鶏林解説](https://encykorea.aks.ac.kr/Article/E0002821)を参照しました。[公開 OSM の史跡境界 382133881](https://www.openstreetmap.org/way/382133881)内にかかる6本の道、延べ約692 mを抽出しました。境界内の面積は、地図を投影して計算した約32,454 m²です。© OpenStreetMap contributors / [ODbL](https://www.openstreetmap.org/copyright)。

![Blender Cycles で描いた鶏林の道と木の影](../../renders/gyerim-woodland.jpg)

- 道は、既存の市街地の標高メッシュを1.15 m以下の間隔でサンプリングして配置しました。色にわずかな変化のある砂利面、縁、底面は別々のメッシュです。幅1.28 m・1.65 mと地面の材質は実測ではなく推定です。通行可能な時間やアクセシビリティは保証しません。
- CC0 の [3DAssets のオーク](https://3dassets.dev/assets/dense-temperate-forest-flora-oak-mature-7bc940c3)の幹・枝と、独自の[葉のシルエットのアトラスとメッシュ](../../engineering/GYEONGJU-FORESTS.ko.md)を使用しました。個体の位置、樹種、高さは現地調査値ではありません。樹木91本の大きさと向きを変え、広場や道を避けて配置しました。緑の球を重ねず、半透明の葉の間に隙間を残しました。
- ウェブでは遠近で同じ Blender の樹木を使い、幹と樹冠を合わせてGPUインスタンシング5バッチで描画します。このレイヤーの読み込みに成功してから、鶏林の境界内にある全域レイヤーの樹木を除外します。GLB に既存の市街地の地面や近隣建物は重複収録していません。碑閣は位置を確認できなかったため、推測で配置していません。

## 再現手順

```sh
curl -fL 'https://api.openstreetmap.org/api/0.6/map?bbox=129.2155,35.8297,129.222,35.8355' -o out/gyerim.osm
python scripts/extract-gyerim-woodland.py out/gyerim.osm data/gyerim-woodland.odbl.json
node scripts/unpack-world-glbs.mjs out/world-editable
node scripts/prepare-forest-blender-stock.mts out/blender-stock
blender -b --python-exit-code 1 -P scripts/build-gyerim-woodland.py -- \
  --data data/gyerim-woodland.odbl.json --city out/world-editable/city-detail.glb \
  --oak out/blender-stock/oak.gltf --leaf-atlas assets/forest-leaf-lod.glb \
  --blend out/gyerim-woodland.blend --glb out/gyerim-woodland.raw.glb --render docs/renders/gyerim-woodland.jpg
npx --no-install gltfpack -i out/gyerim-woodland.raw.glb -o out/gyerim-woodland.packed.glb -c -km -ke -vp 20 -vpf -mi
node scripts/pack-gyerim-woodland.mts out/gyerim-woodland.packed.glb assets/gyerim-woodland.glb
node --test tests/gyerim-woodland.test.mts
```
