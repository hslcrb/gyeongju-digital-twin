# 開発記録：西川左岸の南側接続

[原文](SEOCHEON-SOUTH-CORRIDOR.ko.md) · [English](SEOCHEON-SOUTH-CORRIDOR.en.md) · 日本語

興武公園前の既存シーンで、西川が南へ直線で途切れて見える箇所を修正しました。同じ水路で航空画像により接続を確認した隣接**159.474 m／22,349.87 m²**だけをつなぎました。ここでの水面積は3Dシーンの元ポリゴンで、実水面の測定ではありません。

## 確認資料と範囲

- 慶州市の[興武公園と西川のススキ原の写真](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4656)、[西川橋～東大橋の高水敷写真・公式説明](https://www.gyeongju.go.kr/news/page.do?mnu_uid=1331&parm_bod_uid=87769&step=258)で周辺景観を照合。市の案内全区間は制作していません。
- © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)、ODbL。[兄山江水面 way 42432304](https://www.openstreetmap.org/way/42432304)、[水系リレーション18648119](https://www.openstreetmap.org/relation/18648119)、右岸の歩道 [277271945](https://www.openstreetmap.org/way/277271945)、[361265511](https://www.openstreetmap.org/way/361265511)。[Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) z18 x225150～225152、y103079～103081の可視水面に合わせ、OSM境界内に絞りました。写真とタイルはモデルに貼っていません。
- 新南境界1,242.2088 m、既存接合線1,401.6830 m、北停止線1,587.7327 m（原点から北向き）。北の横断構造と南の橋は対象外。表示水面と右岸歩道の最短距離は6.37 mと12.91 m、右岸地面の緩衝幅は最大4.15 m。既存橋梁、車道、歩道、月精橋、南川、普門湖は変更していません。
- 実水位、断面、水深、流れ、洪水、水門は推定していません。二面共通の表示水位56.48 mと弱い頂点波紋は維持。旧南端の減衰だけをなくし、新停止線から30 mだけ既存地形高・色へ視覚的につなぎます。観測された上流・下流条件ではありません。

## 維持した動作

一つの `assets/seocheon-left-bank.glb` に既存・南側の二水面と共通の接合高水敷を収録し、片方だけロードされて隙間が生じるような別レイヤーは挟みません。二地点ID、植生数・根元、自由飛行の高さサンプラー設定を維持します。`src/seocheon-left-bank-cut.json` のみ拡大し、GLBのロード成功時だけ対象範囲を置換、失敗・アンマウント・全体表示では元の地形に戻します。

## 検証と再現

- DSMと外周396組で外部侵入・内部欠落0。陸地303組の最大Δ0.002295 m、外周の視覚遷移93組の最大Δ0.055749 m。水面接合145.2 m内の両側1 cm・363組で重複面・欠落0、最大Δ0.000030 m。水・砂・陸地の内部サンプルの重なり0。現実の測量精度ではなくデジタル上の整合値です。
- 従来と同じ近・遠景行列63組、ススキ・ヨシ型1,912個、ヤナギ型5個。新しい道は作っていません。
- `scripts/extract-seocheon-extension.py` はB10の `data/seocheon-left-bank.odbl.json` と同じOSM原本から拡張入力 `data/seocheon-corridor.odbl.json` を作ります。既存広域GLBの地表を使い `build-seocheon-left-bank.py` と `pack-seocheon.mts` を実行。テストは `node --test tests/seocheon-corridor.test.mts`、本番では `SEOCHEON_REGIONAL_GLB=assets/gyeongju.glb` を指定。
- Cyclesとブラウザーで同じカメラの前後像を別々に保存。全季節、平均流量、公開アクセスを証明するシミュレーションではありません。
- 実ブラウザーではデスクトップと390 px、二地点、近景植生15／48、全域0／0を確認。390 pxでGLBを強制失敗させると元の地形が表示されます。同距離・同方向の遠景では旧・新とも遠方の樹冠5個を保ち、水面だけが旧切断線を越えて続きます。

![同じ1280 pxブラウザー視点で南接続を比較](../../renders/seocheon-corridor-comparison.jpg)

[原シーンの接合断面](../../renders/seocheon-corridor-transect.jpg) · [拡張区画付近の植生](../../renders/seocheon-corridor-willows.jpg)。
