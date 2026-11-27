# 甘浦（カンポ）のビーチと自然海岸

## 位置とデータ

[慶州市海洋水産課の海水浴場案内](https://www.gyeongju.go.kr/open_content/ko/page.do?mnu_uid=202&parm_bod_uid=80129&step=258)、[慶州市政ニュースのビーチ案内](https://www.gyeongju.go.kr/news/page.do?mnu_uid=1336&parm_bod_uid=192548&step=258)、[慶州観光の海パランキル案内](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4742)に掲載された位置と海岸の特徴から、甘浦邑の**羅井（ナジョン）細砂ビーチ・全村（チョンチョン）松林ビーチ・五柳（オリュ）コアラビーチ**を区別しました。ソンデマルの磯と、全村の蛇龍窟（サリョングル）・単龍窟（タニョングル）も、実際の地点に個別の地形メッシュとして追加しました。

公開の海岸線と砂浜は、© OpenStreetMap contributors / [ODbL 1.0](https://www.openstreetmap.org/copyright)の海岸線way三つとビーチway三つ（羅井 `564995118`、全村 `564995119`、五柳 `569372453`）を使用しました。抽出範囲は東経129.48～129.53°、北緯35.779～35.844°。原点は従来の市街地と同じ東経129.211°／北緯35.832°です。高さは[公開Copernicus DEM GLO-30タイル](https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N35_00_E129_00_DEM/Copernicus_DSM_COG_10_N35_00_E129_00_DEM.tif)から補間し、プロジェクトの高さ倍率×2を維持しました。OSMポリゴンを切り出して得た作業上の面積は、羅井16,144 m²、全村20,153 m²、五柳33,685 m²です。施設の管理面積、水深・潮位・地質の実測値、洞窟の正確な断面を示すものではありません。

## メッシュとレンダー

- 三つの詳細区画では、陸地・浜・海の境界をOSMの海岸線で分けています。西・南・北の接合部は既存の250 m概略DSMの高さへ戻し、周辺地形につないでいます。
- 低い浜の断面を作り、乾いた砂と海水側の濡れた砂を別々の三角形メッシュで配置しました。波と明るい青緑色を表示する浅瀬の帯には、実際の海岸線までの距離を色属性として持たせ、海は一枚のメッシュに保ちました。砂丘の位置・標高や水中施設を観測していないため、別個の砂丘や水中岩礁を実測したとはしていません。
- ソンデマルには磯の岩と水面に近い岩盤を、全村には蛇龍窟・単龍窟それぞれの入口と周囲の岩を制作しました。洞窟内部の調査データがないため、入口だけの近似です。
- 編集用Blenderには、CC0の[Tevy Scots Pine](https://tevy.dev/models/scots-pine)の枝、樹皮、アルファマスク付きの葉メッシュを配置しました。見た目の代替であり、韓国のクロマツの樹種や一本ごとの位置を再現したものではありません。ウェブ版海岸GLBには二重ロードを避けるため含めず、既存の広域の葉メッシュを持つ森林を維持します。
- 最終ウェブGLBは203,508バイト、15メッシュ、外部画像0件です。Blender原本では海岸、水、マツ、岩、検証カメラを別のコレクションに分けました。

## 再現手順

```bash
curl -fL 'https://api.openstreetmap.org/api/0.6/map?bbox=129.48,35.779,129.53,35.844' -o raw/map-35.779.osm
curl -fL 'https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N35_00_E129_00_DEM/Copernicus_DSM_COG_10_N35_00_E129_00_DEM.tif' -o raw/dem.tif
python scripts/prepare-gampo-nature.py raw/map-35.779.osm raw/dem.tif data/gyeongju-scene.json.gz data/gampo-nature-shore.json.gz
node scripts/prepare-forest-blender-stock.mts raw/blender-stock
blender -b --python-exit-code 1 -P scripts/build-gampo-nature.py -- data/gampo-nature-shore.json.gz out/gampo-nature --pine-stock raw/blender-stock/pine.gltf --render
npx --no-install gltfpack -i out/gampo-nature/gampo-nature-coast.glb -o assets/gampo-nature-coast.glb -cc -vpf -vn 12 -kn -km -ke
node --test tests/gampo-nature.test.mts
```

OSM APIの元データは編集されると変わります。圧縮した派生データを収録し、既存の概略データと整合させた配置を再現できるようにしました。実際にGLBを解凍して、境界と三地点、浅瀬の色、岩メッシュが保たれること、海面の法線が上向きであること、ウェブ側で樹木を重複させたり外部アセットを要求したりしないことを確認しました。

## 検証レンダー

![Blenderで描いた五柳コアラビーチの地面と日差し](../../renders/gampo-nature-oryu.jpg)

![Blenderで描いた全村松林ビーチの海岸線と松林](../../renders/gampo-nature-jeonchon.jpg)

![Blenderで描いた羅井細砂ビーチの海岸線](../../renders/gampo-nature-najeong.jpg)
