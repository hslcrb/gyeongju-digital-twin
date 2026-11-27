# 慶州芸術の殿堂の外観：韓屋の軒を現代建築へ

[原文](GYEONGJU-ARTS-CENTER-EXTERIOR.ko.md) · [English](GYEONGJU-ARTS-CENTER-EXTERIOR.en.md) · 日本語

皇城公園西側、アルチョン北路1の公演・展示施設を独立した外観アセットにしました。館内の公演施設や同公園の競技場ではありません。[慶州文化財団の施設案内](https://www.garts.kr/index.do?menuId=00000580)で公式住所と公開配置図を、[市の開館記録](https://www.gyeongju.go.kr/news/page.do?mnu_uid=1334&pageNo=480&pageOrder=0&pagePrvNxt=1&parm_bod_uid=87842)で噴水広場を確認しました。

![道路に面する主棟南正面の検証レンダー](../../renders/gyeongju-arts-center-facade.jpg)

## 外から読み取れる輪郭

- [AURUMの建築記録と現況写真](https://www.aurum.re.kr/Bits/BuildingDoc.aspx?mm=4&num=1898&ss=1)には、三友の設計と破砕モザイクタイル、アルミ屋根、複層ガラス外装が記録されています。韓屋の軒や陵園の柔らかい線を現代化したという説明を、外端が持ち上がる大屋根、南ガラス面内の白い曲面、上部の青緑の帯の関係に反映しました。屋根の上面・下面・端部、白い曲面外装、ガラス帯、枠と広場の階段は個別に編集できます。
- [OSM主棟535888372](https://www.openstreetmap.org/way/535888372)と[東別棟535888373](https://www.openstreetmap.org/way/535888373)の外周を使いました。主棟のモデル軸方向の外接寸法は約54.19 × 137.14 mで、公開地図からの計算値であり公式建築寸法ではありません。東の低い白い曲面別棟は分離し、南面に斜めのガラス外装を表現。[公開航空画像](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer)と配置図で二棟の相対位置と南広場の向きを照合しました。
- 噴水は[OSMノード5192889488](https://www.openstreetmap.org/node/5192889488)を使用。円環に深さと明暗を付けましたが、噴水の数、機械、水槽寸法、運用時刻は未確認なので省略または静的近似に留めました。配置図の施設名から架空の階は作っていません。

![主棟屋根と低い東別棟を見た検証レンダー](../../renders/gyeongju-arts-center-exterior.jpg)

屋根の高さ・曲率、カーテンウォール分割、白い曲面と背面、舗装と水辺の材質は写真による近似です。貫入模様を一つずつ複製したり、写真や衛星画像をテクスチャに入れたりしていません。内部、客席、舞台、施設運用は対象外です。

## 統合と検証

- 乾川邑の慶州駅とは座標・ソース・テクスチャを共有しません。市全体の基本地形から地面高を読み、`gyeongju-arts-center-focus` を地図視点の基準にします。基準は `[129.2061285, 35.8625373]`、プロジェクト東・北 `[-439.659, 3393.671]` m。
- Cyclesで南正面と南東からの鳥瞰を検査しました。Three.jsで実GLBをデコードし、基準点、地形単位、二棟と広場の元地物ID、テクスチャなしを確認。既存広域建物の重複非表示と最終配備は統合段階で検証します。
- OSM座標 © OpenStreetMap contributors、[ODbL 1.0](https://www.openstreetmap.org/copyright)。原本範囲とハッシュは `data/gyeongju-arts-center-exterior.json` に記録しました。

```sh
node scripts/unpack-world-glbs.mts out/world-editable
blender -b --python-exit-code 1 -P scripts/build-gyeongju-arts-center-exterior.py -- \
  --repo . --source data/gyeongju-arts-center-exterior.json --terrain out/world-editable/gyeongju.glb --out out
npx --no-install gltfpack -i out/gyeongju-arts-center-exterior.glb -o assets/gyeongju-arts-center-exterior.glb -c -kn -km -ke -vpf -vp 20
cp out/gyeongju-arts-center-exterior-metrics.json data/
node --test tests/gyeongju-arts-center-exterior.test.mts
blender -b out/gyeongju-arts-center-exterior.blend -P scripts/render-gyeongju-arts-center-exterior.py -- \
  --terrain out/world-editable/gyeongju.glb --metrics data/gyeongju-arts-center-exterior-metrics.json --out docs/renders
```
