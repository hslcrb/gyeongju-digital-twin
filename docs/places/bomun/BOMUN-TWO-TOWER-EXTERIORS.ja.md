# 普門の二つの塔の外装調整 · 抜いた慶州タワーと積み上げた中道タワー

[原文](BOMUN-TWO-TOWER-EXTERIORS.ko.md) · [English](BOMUN-TWO-TOWER-EXTERIORS.en.md) · 日本語

普門には、皇龍寺九層木塔から別々の発想を得た**現代建築が二つ**ある。エキスポ大公園の**慶州タワー**は、青緑ガラスの箱を塔形にくり抜いて反対側が見える。皇龍院の**中道タワー**は、現代構造に九重の屋根、金色の手すり、相輪を積む。皇龍寺跡の失われた実物木塔の復元ではなく、二施設の内部・運営・実際の入場や敷地全域も追加していない。

## 慶州タワー：くり抜きの奥行きを読み取りやすく

[慶州市の文化観光全景写真](https://www.gyeongju.go.kr/design/tour2019/img/sub/course/view5.jpg)を斜めから見ると、内側切断面の暗い紫・青銅色、外装の青緑、上部の暖色が分かれる。従来は明るい灰色パネルと帯のため、段状の内部が外装に近く見えた。切断面の頂点に外からの反射、中央の陰り、反った軒の裏の明度差を加えた。両側の既存切断面の境界は保ち、細い継ぎ目は側面のみ。上の外窓の一部は写真の色対比だけを反映し、内部の部屋・家具・照明は作っていない。[慶州市の施設案内](https://www.gyeongju.go.kr/tour/page.do?area_uid=40&cmd=2&code_uid=1011&listType=&mnu_uid=4715&pageNo=4&sortKwd=&srchKwd=)の**82 m**、位置、地形接合を維持した。色は近似で、実際の仕上げ材や塗料指定ではない。

同じ構図：[昼・前](../../renders/bomun-gyeongju-tower-city-base-day.jpg) · [昼・修正](../../renders/bomun-gyeongju-tower-city-revised-day.jpg) · [夜・前](../../renders/bomun-gyeongju-tower-city-base-night.jpg) · [夜・修正](../../renders/bomun-gyeongju-tower-city-revised-night.jpg)。

![青緑の外装と暗い青銅色の貫通部、昼の修正版](../../renders/bomun-gyeongju-tower-city-revised-day.jpg)

## 皇龍院の中道タワー：張り出す軒と金色の水平帯

[慶州市フォトギャラリー「中道塔」](https://www.gyeongju.go.kr/open_content/ko/page.do?mnu_uid=1650&pageNo=1&pageOrder=0&pagePrvNxt=1&parm_bod_uid=317405&searchEdep=&searchWrd=&srchBgpUid=-1&srchColumn=&srchEDate=&srchSDate=&srchVoteType=&step=258)、[皇龍院ステイ](https://www.staykorea24.com/)、[韓国観光公社](https://korean.visitkorea.or.kr/detail/ms_detail.do?cotid=8f73bbe8-db0f-4dfc-8abd-1a5ea0bb0c5b)で現代の塔の名称と外観を確認した。市の写真に明瞭な金色帯と暗い青灰瓦に合わせ、各階の明るい帯の地と正面の手すり・線を分けて調色。粘土色に近かった金を暖かい黄色へ、青灰色の屋根を落ち着いたまま暗くした。九つの屋根の大きさ、曲線の軒、花崗岩の基壇と相輪形状は維持した。写真の桜は外装パッチの対象外。

同じ構図：[昼・前](../../renders/bomun-gyeongju-jungdo-tower-exterior-base-day.jpg) · [昼・修正](../../renders/bomun-gyeongju-jungdo-tower-exterior-revised-day.jpg) · [夜・前](../../renders/bomun-gyeongju-jungdo-tower-exterior-base-night.jpg) · [夜・修正](../../renders/bomun-gyeongju-jungdo-tower-exterior-revised-night.jpg)。

![中道タワーの張り出す軒と金色の水平帯、昼の修正版](../../renders/bomun-gyeongju-jungdo-tower-exterior-revised-day.jpg)

## 二塔の位置と演出

![中心間約541 mの慶州タワーと中道タワーを比較するBlender画像](../../renders/bomun-two-towers-project-spacing.jpg)

二つの編集原本を一つのBlenderシーンに置き、プロジェクトの中心座標と高度を保った実Cycles画像。慶州タワーを手前、中道タワーを奥に任意配置したのではない。中心の水平距離は約541 m。比較のため地形・前景を入れず、合成空と仮想カメラを使用した。実際の湖畔、ドローン撮影、運用画面の再現ではない。

## Blenderとウェブの検証

| 項目 | 慶州タワー | 中道タワー |
| --- | --- | --- |
| Meshopt GLB | 930,784 → 967,336バイト | 3,032,352 → 3,032,356バイト |
| GLBの三角形 | 53,684 → 55,060 | 265,842を維持 |
| 分離WebGL検証メッシュ | 44 → 49 | 24を維持 |
| 配置 | 既存x・高さ・zとDSMの切り抜き範囲を維持 | 既存x・高さ・zと接地を維持 |

- 初めは接合線を直方体の梁にしたが、材質差だけで暗い溝は読め、隠れ面が不要だった。側面のみの浅い帯に変更し、試作品61,464三角形をBlender 55,064、ウェブ55,060に減らした。前後につながる面は生成していない。
- 慶州タワー原本を開き直し、中央貫通30、九つの軒の外側と下36、地形縁272を検査した。Three.jsの配信GLBでも九つの軒を双方向に貫通でき、上端82.000006 m、既存DSMとの境界80組の最大差0.25 mm以下と確認。これはアセット間の継ぎ目の差で実地測量の誤差ではない。
- 中道タワーは同じOSM基壇座標、接地、九層の軒、相輪頂点、Meshoptのまとめ方を維持。既存2テスト通過。色の変更時に高さや層構造を編集していない。
- Chromium WebGLで構図・時間照明を固定し、旧・新GLBから8枚をレンダーした。背景と照明は比較用で、現地写真や実際の夜間運用ではない。[資産ハッシュ・フレーム・ドローログ](../../../data/bomun-two-tower-render-report.json)。出典写真は参照のみで資産に含まない。

### 再生成

```sh
blender -b --python-exit-code 1 --python scripts/build-gyeongju-tower.py -- data/gyeongju-tower-reference-dsm.json build-tower --no-render
gltfpack -i build-tower/gyeongju-tower-city-raw.glb -o assets/gyeongju-tower-city.glb -cc -kn -ke -noq
blender -b --python-exit-code 1 --python scripts/build-jungdo-tower.py -- build-jungdo
gltfpack -i build-jungdo/gyeongju-jungdo-tower-exterior.glb -o assets/gyeongju-jungdo-tower-exterior.glb -cc -vp 16 -vn 10 -km
node tests/gyeongju-tower.test.mts
node --test tests/gyeongju-jungdo-tower-exterior.test.mts tests/bomun-two-tower-appearance.test.mts
blender -b --python-exit-code 1 --python scripts/render-bomun-two-towers.py -- build-tower/gyeongju-tower-city.blend build-jungdo/gyeongju-jungdo-tower-exterior.blend docs/renders/bomun-two-towers-project-spacing.jpg
```
