# 大陵苑の外観：墳丘と散策路を同じ地図上に

以前の大陵苑は、一つの地点の周囲に仮の墳丘を五つ置いた概念表示でした。新しい場面では、[OSMの大陵苑境界 way 42435919](https://www.openstreetmap.org/way/42435919) 内で確認できる墳丘と屋外の歩道を、市街地と同じ座標に配置しています。[慶州市の史跡案内](https://gyeongju.go.kr/tour/page.do?mnu_uid=4729)によると、大陵苑には23基の古墳があります。このレイヤーは地図上で形状や輪郭を確認できたものだけを対象とし、23基すべての測量モデルではありません。

![地図上の大陵苑の境界内にある墳丘と散策路のBlenderレンダー](../../renders/daereungwon-exterior.jpg)

## 半球の複製ではなく、記録に基づいて断面を区別

| 対象 | 根拠とモデルに使用した値 |
| --- | --- |
| 天馬塚（チョンマチョン） | 位置は[OSM way 382249601](https://www.openstreetmap.org/way/382249601)、墳丘の直径47 m・高さ12.7 mは[国立文化遺産研究院の天馬塚解説](https://portal.nrich.go.kr/kor/archeologyUsrView.do?idx=11258)を参照。OSMの輪郭より記録の47 mを優先し、裾からの斜面は滑らかな推定曲線とした。このレイヤーには内部展示、通路、入口の断面は含まれない。 |
| 皇南大塚 | [OSM way 382249596](https://www.openstreetmap.org/way/382249596)の地表輪郭を1 m間隔でサンプリングし、[国立文化遺産研究院の解説](https://portal.nrich.go.kr/kor/archeologyUsrView.do?idx=5506&menuIdx=567)にある南墳22.24 m・北墳22.93 mを二つの頂部の高さとした。記録上の全体120 × 80 mと、モデルのOSM外接矩形約97 × 97 mは異なる範囲を測った値である。周辺の散策路との位置関係を保つためにOSMの輪郭を採用しており、考古学的な実測値120 × 80 mの再現ではない。二つの頂部を結ぶ稜線と斜面は近似。 |
| 味鄒王陵・剣塚など | モデル化した16基のうち残りは、[味鄒王陵 way 382249593](https://www.openstreetmap.org/way/382249593)、[剣塚 way 382249575](https://www.openstreetmap.org/way/382249575)など、個別のOSM地表輪郭に従った。名称タグのない墳丘に新しい地名は付けず、高さの資料がない墳丘は底面積から推定した範囲内の高さとした。 |

輪郭は[慶州市総合観光案内図](https://gyeongju.go.kr/design/tour2019/file/tourMap/01/tourMap1_front.pdf)と[公開航空画像](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer)でも照合しました。元の地図や写真をテクスチャに転用していません。

![皇南大塚の二つの頂部を結ぶ外部断面のBlenderレンダー](../../renders/daereungwon-mounds.jpg)

## 散策路と池の描画

古い古墳モデルのように直径や長さだけを合わせた線は引いていません。OSMの歩行路を公園境界で切り、墳丘と重なる部分を除外しました。生成した屋外17区間の中心線を合計すると約2.53 kmです。重複を除いた一つの見学コースや、実際の歩行距離を示すものではありません。途切れた箇所に任意の線は追加せず、内部、階段、リアルタイムの通行制限も推定していません。`paving_stones` タグのある区間は石材色、不明の区間は中間色です。個々の幅、材質、通行可否を現地調査したものでも、施設の運用案内でもありません。[池の way 1301227262](https://www.openstreetmap.org/way/1301227262)には地表メッシュに合わせた表示用の面だけを加え、水深と水面標高はモデル化していません。

## 検証と再生成

Blenderでは市街地の3D地形に合わせて配置をレンダリングしました。Three.jsでは圧縮GLBを実際に開き、地理座標の基準点、天馬塚の幅47 m、墳丘・散策路ごとのメッシュ数とテクスチャ非依存を確認しました。ウェブではロード成功時に限り、大陵苑の従来の概念表示ノードだけを非表示にします。この詳細アセットはBlenderの全体原本にも統合できます。

OSMの座標・タグ © OpenStreetMap contributors、[ODbL 1.0](https://www.openstreetmap.org/copyright)。スナップショットの境界範囲、原本のハッシュ、地名別のway、参照標高は `data/daereungwon-exterior.json` に収録しています。

```sh
node scripts/unpack-world-glbs.mts out/world-editable
blender -b --python-exit-code 1 -P scripts/build-daereungwon-exterior.py -- \
  --repo . --source data/daereungwon-exterior.json --terrain out/world-editable/city-detail.glb --out out
npx --no-install gltfpack -i out/daereungwon-exterior.glb -o assets/daereungwon-exterior.glb -c -kn -km -ke -vpf -vp 20
cp out/daereungwon-exterior-metrics.json data/
node --test tests/daereungwon-exterior.test.mts
blender -b out/daereungwon-exterior.blend -P scripts/render-daereungwon-exterior.py -- \
  --city out/world-editable/city-detail.glb --out docs/renders
```
