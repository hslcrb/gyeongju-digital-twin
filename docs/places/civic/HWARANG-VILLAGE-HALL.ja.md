# 花郎村 · 花郎展示館の外観

[原文](HWARANG-VILLAGE-HALL.ko.md) · [English](HWARANG-VILLAGE-HALL.en.md) · 日本語

慶州市の[施設配置図](https://www.gyeongju.go.kr/hwarang/page.do?mnu_uid=2010)の**5番・花郎展示館**のみを実装した。[市の紹介にある外観写真](https://www.gyeongju.go.kr/hwarang/page.do?mnu_uid=1946)と[韓国観光公社の公開外観写真](https://tong.visitkorea.or.kr/cms/resource/86/3501286_image2_1.jpg)で確認できる特徴を再現した。扉の先、展示室・公演場、宿泊棟、観覧者、周辺の民家はモデル化していない。扉が見えても、実際または仮想の立ち入りを提供しない。

## 位置と大きさの根拠

- © OpenStreetMap contributors / [ODbL 1.0](https://www.openstreetmap.org/copyright)。花郎展示館の地点 [8198918389](https://www.openstreetmap.org/node/8198918389)、花郎村の区域1167349086、来訪者のアプローチ [971088526](https://www.openstreetmap.org/way/971088526)を照合した。OSMに建物外周はなく、2026-11-18のOverture建物レイヤーでも対象小範囲に登録ポリゴンを見つけられなかった。
- [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9)ズーム18タイルの地理座標を用い、マーカー周辺に見える背面の矩形部、曲面の東屋根、屋上の歩行面パターン、東側舗装広場の外周をデジタイズした。元の画像と写真は検証用にだけ取得し、ウェブやBlenderに入れていない。計算上の屋根投影面積は3,170.85 m²であり、構造の実測面積・高さ・施設図面ではない。屋上韓屋、外壁の高さと厚みは写真に合わせた近似。
- [Copernicus DEM GLO-30](https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N35_00_E129_00_DEM/Copernicus_DSM_COG_10_N35_00_E129_00_DEM.tif)を既存慶州地形の原点と高さ倍率に合わせた。30 m標高では解像しない公開広場は、写真の平坦さを狭い範囲で近似した。地形差し替え範囲はウェブ座標 **[-2.981,-3.248,-2.863,-3.143]**、外周は広域DSMに接続する。既存の市街道路やほかの施設は隠さない。

## 作成したメッシュ

円形石壁を平面や画像で覆うのではなく、目地をずらした立体石材をめぐらせた。上端の胸壁、小さく暗い壁開口部、赤い丸柱、木の梁と垂木、曲面の瓦ひさし、不透明ガラスと外部標識、屋上庭園の歩行板、東屋二棟の屋根を別々に編集できる。開口部は写真に見える外観表現であり内部につながらない。最初の検証では一つのカメラが広域地形の下に入り遮られたため、同じシーンの公開広場の高さを調べてカメラを引き上げた。

## 再現と検証

保存した縮小資料のピクセル座標、タイル原点、航空画像ハッシュから元の境界を確認できる。建物と広場の輪郭に案内図イラストの寸法は使っていない。

```bash
curl -fL 'https://api.openstreetmap.org/api/0.6/map?bbox=129.172,35.854,129.185,35.867' -o raw/hwarang.osm
curl -fL 'https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N35_00_E129_00_DEM/Copernicus_DSM_COG_10_N35_00_E129_00_DEM.tif' -o raw/copernicus-N35.tif
python scripts/reference-ortho.py
python scripts/prepare-hwarang-village.py raw/hwarang.osm raw/copernicus-N35.tif data/gyeongju-scene.json.gz raw/esri-18.jpg data/hwarang-village-layout.odbl.json
blender -b --python-exit-code 1 -P scripts/build-hwarang-village-hall.py -- data/hwarang-village-layout.odbl.json data/gyeongju-scene.json.gz out/hwarang --render
npx --no-install gltfpack -i out/hwarang/hwarang-village-hall-raw.glb -o assets/hwarang-village-hall.glb -cc -vpf -vp 22 -vn 12 -kn -km -ke
node --test tests/hwarang-village.test.mts
```

Shapely 2.1とPillowを使う。BlenderのPythonがShapelyを読み込む場所はBLENDER_VENDORで指定可能。Noto Sans CJKがある環境では外部文字を別メッシュに変換し、フォントファイルは転送しない。実際のMeshopt GLBで詳細地形の端、舗装広場と上部覆いの分離、独立した柱・瓦・石壁を確認した。入口、建物と地形の関係、瓦ひさしの3シーンをCyclesで描画した。

[編集原本の花郎展示館シーン](../../../models/gyeongju-night-facilities-04.blend)

![公開入口のBlender Cycles外観](../../renders/hwarang-hall-entrance.jpg)
![周辺地形と展示館のBlender Cycles外観](../../renders/hwarang-hall-context.jpg)
![瓦ひさしと正面柱のBlender Cycles詳細](../../renders/hwarang-hall-canopy.jpg)

[別のモバイルChromium検査](../../renders/hwarang-browser-mobile.jpg)は実際のビューアと広域DSMで画面を比較した。撮影時は他の背景施設を制限しており、実機性能を示すものではない。
