# ソルゴ美術館の外観 | 阿平池に面した段状の建築

[原文](SOLGEO-MUSEUM-EXTERIOR.ko.md) · [English](SOLGEO-MUSEUM-EXTERIOR.en.md) · 日本語

慶甘路614の慶州エキスポ大公園内にあるソルゴ美術館を、独立した外観アセットにした。[美術館の沿革と公式外観写真](https://www.gjsam.or.kr/programs/page/page.aspx?mnu_uid=83)で、阿平池の近くで2015年に開館した建物を確認できる。運営機関の最近の[案内](https://www.gjsam.or.kr/programs/page/page.aspx?mnu_uid=76)には、慶州APEC記念公園という名称もある。二つの名称を別々の美術館として扱わない。

![阿平池側から低い美術館外観と地形を見たCyclesレンダー](../../renders/solgeo-museum-lakeside.jpg)

## 建築資料と地図で確認した範囲

- 承孝相の設計事務所IROJEの[設計コンペ記録](https://iroje.com/newsletter/vol-112/)は西側のアプローチと東の阿平池の関係を、[設計経過の記録](https://iroje.com/newsletter/vol-114/)は傾斜地で高さを分けた建築の背景を説明する。公式外観写真に見える明るい打ち放しコンクリート、低く暗い屋根、幅広いガラス帯、一部の木製目隠しを別々のメッシュにした。計画時の敷地の高低差約12 mを、竣工時の屋根高や造成寸法として転用していない。
- 建物全体の明示的なOSM輪郭は見つからなかった。[公開航空画像](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer)の屋根を公式空撮と照合し、**見える屋根の9区画を手作業でトレース**した。独立した9棟や法定の建物外形を意味しない。屋根高、各壁の階高、ガラスやルーバーの奥行き、目地は推定値。美術館前の代表写真用マーカーではなく、阿平池西側で確認した建物位置を座標の基準にした。
- [美術館の公開散策路案内](https://www.gjsam.or.kr/programs/page/page.aspx?mnu_uid=164)とOSM歩道 [1009211879](https://www.openstreetmap.org/way/1009211879)、[1009742243](https://www.openstreetmap.org/way/1009742243)、[1009633328](https://www.openstreetmap.org/way/1009633328)の敷地周辺区間を用いた。航空画像で見える舗装の一部も加えたが、離れた区間を任意につないだり、現地の通行可否や推奨経路を案内したりはしない。水面の輪郭は[阿平池 way 1009742242](https://www.openstreetmap.org/way/1009742242)とし、西側の岸は写真を基に露出した石だけをおおまかに作った。水深、水位、展示室内からの景観は実装していない。

![西側の公開アプローチから舗装と各棟を見たCyclesレンダー](../../renders/solgeo-museum-approach.jpg)

## 統合と検証

外観モデルの基準ノードは `solgeo-museum-focus`、経緯度は `[129.28918004,35.828848112]`、プロジェクトの東・北座標は `[7055.846,-350.276]` m。広域地形に接地させ、西側アプローチと東側の水辺からCycles検証画像を作成した。Three.jsで実際のGLBを開き、ワールド位置、9つの屋根区画、近くの散策区間3つ、池のOSM IDを確認した。

美術品、内部、屋外彫刻の複製、非公開施設、実際の運営情報は含めていない。元写真や地図タイルをテクスチャとして再公開していない。OSM座標とタグ © OpenStreetMap contributors、[ODbL 1.0](https://www.openstreetmap.org/copyright)。資料のハッシュとトレース範囲は `data/solgeo-museum-exterior.json` に記録した。

```sh
node scripts/unpack-world-glbs.mts out/world-editable
blender -b --python-exit-code 1 -P scripts/build-solgeo-museum-exterior.py -- \
  --repo . --source data/solgeo-museum-exterior.json --terrain out/world-editable/gyeongju.glb --out out
npx --no-install gltfpack -i out/solgeo-museum-exterior.glb -o assets/solgeo-museum-exterior.glb -c -kn -km -ke -vpf -vp 20
cp out/solgeo-museum-exterior-metrics.json data/
node --test tests/solgeo-museum-exterior.test.mts
blender -b out/solgeo-museum-exterior.blend -P scripts/render-solgeo-museum-exterior.py -- \
  --metrics data/solgeo-museum-exterior-metrics.json --terrain out/world-editable/gyeongju.glb --out docs/renders
```
