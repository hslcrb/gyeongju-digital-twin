# 文武大王陵・大王岩：水面に見える岩礁と砕波

[原文](MUNMU-DAEWANGAM.ko.md) · [English](MUNMU-DAEWANGAM.en.md) · 日本語

[慶州文化観光の文武大王陵案内](https://www.gyeongju.go.kr/tour/page.do?chaNo=3274&cmd=2&mnu_uid=4798)は、奉吉里沖の大王岩の水上露出部を東西約35m、南北約36m、高さ約5.3mとしている。撮影角度によって複数の岩塊が重なって見えるため、[市の広報誌の公開写真](https://www.gyeongju.go.kr/webzine/GJstory/vol166/html/post/5081.html)、[Esri World Imageryの公開航空画像](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer)、[OSMの地点1503595843](https://www.openstreetmap.org/node/1503595843)を照合した。OSMの表示は観光地点であり、岩礁の全外郭や頂点の実測ではない。写真と航空画像は制作資料であり、テクスチャには含めていない。© OpenStreetMap contributors / [ODbL](https://www.openstreetmap.org/copyright)。

![Blenderで作り直した大王岩と途切れた白波](../../renders/munmu-daewangam.jpg)

- OSM地点で確認した岩礁の相対配置と主岩塊の寸法を基準に、球や平らなマーカーではなく、亀裂・突起・凹面のある断面を持つ七つのBlenderメッシュを制作した。岩と岩の間には四方向へ通じる水路を実際の形状として残した。個々の層理・位置・標高・水中構造は測量値ではなく、水中の石板、遺骨の位置、水深は再現していない。
- Blenderの静止画の白波は、岩礁の縁近くに制作した小さく途切れた砕波面。ウェブでは同じ岩礁境界からの距離と縁の陰影だけをGLBカラーに書き出し、既存の東海の波プログラムが波群と白波を表示する。この色は水深・潮汐・波高の実測を示さない。端では距離色が0に減衰し、既存の東海の水面が残る。
- 既存の東海・奉吉里の地形と全道路は削除していない。GLBは614,188B。Three GLTFLoaderで岩礁の頂部、開いた水路、距離マスクを個別に確認した。

```sh
blender -b --python-exit-code 1 -P scripts/build-munmu-daewangam.py -- data/munmu-daewangam-layout.json out/munmu
npx --no-install gltfpack -i out/munmu/munmu-daewangam.raw.glb -o assets/munmu-daewangam.glb -cc -kn -km -ke -vp 20 -vpf
node --test tests/munmu-daewangam.test.mts
```

生成にはBlender PythonのShapely 2.1が必要。陰影用の形状と間隔は近似なので、立ち入り、船舶の航路、文化遺産調査には使用しない。
