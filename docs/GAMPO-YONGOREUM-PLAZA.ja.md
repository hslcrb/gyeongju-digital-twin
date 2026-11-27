# 甘浦港ヨンオルム広場・陸側舗装と手すり（B21）

[原文](GAMPO-YONGOREUM-PLAZA.ko.md) · [English](GAMPO-YONGOREUM-PLAZA.en.md) · 日本語

## 現存施設の確認

甘浦港の南防波堤入口の陸側にある**現存のヨンオルム広場**の一部である。台風前の甘浦海上公園の一般写真にある風車群や旧シンボルは混ぜていない。[慶州市公式案内4701](https://gyeongju.go.kr/tour/page.do?mnu_uid=4701)の広場の項目には、既存の公園が台風被害後に改修されたとある。[慶州市の2025年イベント告知](https://www.gyeongju.go.kr/open_content/ko/page.do?mnu_uid=416&parm_bod_uid=292491&step=258)で同じ公開施設を甘浦里505-66と確認した。

- [市の最近の広場写真18](https://www.gyeongju.go.kr/design/tour2019/img/sub/tMonth_2025/202507-18.jpg)、[19](https://www.gyeongju.go.kr/design/tour2019/img/sub/tMonth_2025/202507-19.jpg)、[20](https://www.gyeongju.go.kr/design/tour2019/img/sub/tMonth_2025/202507-20.jpg)で、水辺の境界と陸側手すりの形を比較した。実際の「時間のトンネル」、橋、飛び石、カフェ、記念造形、建物、海岸施設全体は作り直していない。元写真のテクスチャは配布しない。
- [Esri World Imageryタイル例](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/18/103117/225374) z18 x225373–225375 / y103115–103117で、広場に特徴的な淡い灰色・水色の帯と海側の黄褐色舗装線を読み取った。水路側の細い手すりの痕跡から確認できる長さだけを選んだ。この色は**乾いた広場の舗装材**で、水ではない。
- © OpenStreetMap contributors、[ODbL](https://www.openstreetmap.org/copyright)：[海岸線576373406](https://www.openstreetmap.org/way/576373406)、[近くの自転車道1499891732](https://www.openstreetmap.org/way/1499891732)、[甘浦路2キル182033519](https://www.openstreetmap.org/way/182033519)、[南防波堤1500640502](https://www.openstreetmap.org/way/1500640502)。広場名・範囲は公式資料と航空画像に基づき、OSMの独立した広場ポリゴンとはしていない。

## 制作範囲と限界

- 約**3,726.25㎡**の5色の波形舗装と陸側の固定手すり約**60.87m**だけを実メッシュで制作した。新しい道、アクセス経路、水位・波・運用の再現はしていない。色、手すり間隔、縦の寸法は資料に見える形の近似で、施工図や測量ではない。細い手すりは航空画像に見える水路境界より内側の乾いた面に置いた。
- 既存の`gampo.glb`の海岸切り取りDSM三角形と舗装面を交差させ、1.05m刻みに細分化した。端の頂点色は既存地表色に自然に溶け込み、法線は既存地形の実値を補間する。断面の頂点色に焼いた凹凸は表示用。元地表の高さを置換せず、低解像度の元資料にない運河の詳細、石積み、実際の高さは復元していない。
- 元の甘浦GLB地形が正常に読み込まれたときだけ新広場を表示する。どちらかがなければ誤った高さに表示せず、元の海岸・道路も隠さない。別の水面・波・切り取り窓・水深・施設運用スクリプトはない。
- 調査中、羅井港などの別の漁港では元の広域DEMが水面を隠していた。防波堤を7〜14m持ち上げたり周囲の水面を新造したりせず、対象外とした。羅井の細砂海岸や既存の尺沙・松台末・田村とは別である。

## 実際の検証

- 元の甘浦地形と乾いた面の標本3,257組を比較した。最大浮き**0.02562表示m**、既存の東海表示平面上の元地表最低0.27353表示m、OSM海岸線から15.928m以上、法線偏差最大0.000498rad。既存の甘浦防波堤・アスファルトおよび自然海岸GLBとの交差は0。境界160点で近傍の線形RGB差は最大0.03135だった。
- 手すりの接地近くの頂点300個では、元地表から最大1.166m、OSM海岸線から41.109m以上。下の元の甘浦昼間シーンで、実際に表示された広場・手すりと実水路を確認した。既存の南防波堤灯台・甘浦市場・尺沙・羅井アセットの境界ボックスとも重ならない。
- Blender Cyclesの2カットと実際のVite production buildをChromiumで確認した。Cyclesにある既存の甘浦地形・海・道路・防波堤はQA専用で、納品GLBから除外した。足場や海の活動の安全性、運営状態を案内するモデルではない。

## 再生成

```sh
python scripts/extract-plaza.py path/to/park.osm data/gampo-yongoreum-plaza.odbl.json
node scripts/extract-plaza-terrain.ts assets/gampo.glb data/plaza-gampo-terrain.json
blender -b -t 4 --python scripts/build-plaza.py -- data/gampo-yongoreum-plaza.odbl.json data/plaza-gampo-terrain.json build --render
node scripts/pack-plaza.mts build/gampo-yongoreum-plaza.raw.glb assets/gampo-yongoreum-plaza.glb
GAMPO_ASSETS="$PWD/assets" node --test tests/gampo-yongoreum-plaza.test.mjs
npm run build
```

`BLENDER_VENDOR`はBlender内蔵Pythonに互換のShapely 2.1+ディレクトリーを指す。参考座標での広告・イベント開設、検索可能な地点の公開は行っていない。
