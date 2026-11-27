# 慶州文化館1918の外観｜元花路の旧慶州駅

[原文](OLD-GYEONGJU-STATION-EXTERIOR.ko.md) · [English](OLD-GYEONGJU-STATION-EXTERIOR.en.md) · 日本語

慶州市元花路266の旧市街駅を、現在の公共文化施設として表現した。乾川邑でKTXが停車する現慶州駅は別のアセット・場所である。[慶州市の記録](https://www.gyeongju.go.kr/webzine/GJstory/vol150/html/sub1-1.html)によると、1918年に鉄道営業を始めた駅は2021年12月の廃駅後も駅舎を保存している。[市の再活用記録](https://www.gyeongju.go.kr/webzine/GJstory/vol158/html/post/2813.html)では、旧駅舎が2022年12月に慶州文化館1918として再開した。1918は鉄道営業開始を記念する数字で、現存する外壁や屋根の竣工年ではない。

![西側の公開広場から東側の駅舎を見たBlender画像](../renders/old-gyeongju-station-exterior.jpg)

## 保存駅舎と現在の文化空間を区別する

- [慶州市の2026年2月の紹介と外観写真](https://gyeongju.go.kr/tour/page.do?mnu_uid=4237)には、広い芝生の向こうの赤レンガ、中央の曲線を描く瓦屋根、淡い色の石造ポーチ、ガラス面、「(구) 경주역」（旧慶州駅）の看板が今も見える。同じ名称を文字メッシュにし、左右の低い付属屋根と道路側の高い屋根は階層を分けた。旧駅の看板と現在の文化施設名が共存する関係を保った。
- 地図上の建物底面は[OSM way 560878472](https://www.openstreetmap.org/way/560878472)を使用した。スナップショットの駅舎タグにも廃駅と文化施設の用途がともに記録される。モデル軸に沿った底面の境界ボックスは96.64 × 23.96 m。屋根勾配、付属棟と窓の区分、材料やレンガの単位は写真による近似で、実測や復元設計ではない。
- [市の芝生広場整備記録](https://www.gyeongju.go.kr/mayor/page.do?mnu_uid=1413&pageNo=79&pageOrder=0&pagePrvNxt=1&parm_bod_uid=255856)と[韓国観光公社資料（2026-11-13更新）](https://access.visitkorea.or.kr/ms/detail.do?cotId=3a76aca4-7645-4ed0-8977-9545c1cd01b7)で、前の広場が文化空間として使われることを確認した。公開航空画像（[Esri World Imagery](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer)）では緑の外周だけを大まかに追跡した。旧アスファルト面や過去の線路運用を現在として描かず、現行の展示日程や館内設備も復元しない。元写真や画像はGLB材質に組み込んでいない。

![OSMの屋根と前の芝生広場との関係を点検したBlender鳥瞰画像](../renders/old-gyeongju-station-aerial.jpg)

## 接地と検証

座標は `[129.21793182, 35.84440158]`、既存慶州モデルで東・北方向に `[625.605, 1378.212]` m。前の広場と建物底面は都市地形メッシュから高さをサンプリングした。表示上の地面高は実測値ではない。`old-gyeongju-station-focus` が屋外の場所の基準ノード。Cyclesで正面と鳥瞰を描画し、Three.jsで実際の圧縮GLBをデコードして地理基準点、外観、立体の範囲、画像への依存がないことを検証した。未統合の市街地プロキシや本番サイトは検証対象外。

公開地図の座標とタグは © OpenStreetMap contributors、[ODbL 1.0](https://www.openstreetmap.org/copyright)。スナップショットハッシュと参照リンクは `data/old-gyeongju-station-exterior.json` に記録する。

```sh
node scripts/unpack-world-glbs.mjs out/world-editable
blender -b --python-exit-code 1 -P scripts/build-old-gyeongju-station-exterior.py -- \
  --repo . --source data/old-gyeongju-station-exterior.json --terrain out/world-editable/city-detail.glb \
  --out out --font /usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc
npx --no-install gltfpack -i out/old-gyeongju-station-exterior.glb -o assets/old-gyeongju-station-exterior.glb -c -kn -km -ke -vpf -vp 20
cp out/old-gyeongju-station-exterior-metrics.json data/
node --test tests/old-gyeongju-station-exterior.test.mts
blender -b out/old-gyeongju-station-exterior.blend -P scripts/render-old-gyeongju-station-exterior.py -- \
 --terrain out/world-editable/city-detail.glb --metrics data/old-gyeongju-station-exterior-metrics.json --out docs/renders
```

市街地GLBには、旧OSMスナップショットから同じ駅舎外形を単純な建物にしたメッシュがあった。新外観が読み込まれると、該当区画と重なる既存の壁と屋根だけを除外する。元スナップショットの建物輪郭と設定したワールド窓との交差を調べ、隣接建物が窓と重ならないことを確認した。同じ市街地の道路と地形はそのままで、現在のKTX慶州駅のモデルは別地点にある。
