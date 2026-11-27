# 慶州中央市場：花郎路北側の外観と公開夜市アーケード

[原文](CENTRAL-MARKET-PUBLIC-ARCADE.ko.md) · [English](CENTRAL-MARKET-PUBLIC-ARCADE.en.md) · 日本語

金城路295の中央市場の**花郎路北側**に見える扇形の緑屋根と青灰色ルーバーは維持し、従来は装飾屋台三つだけだった屋根下の公開区画を補強しました。北側の広い眺めと、庇の下を低い目線で進む**夜市アーケード**を同じワールド・GLBで選べます。東の金城路の雨よけ事業、各店の営業や内部全体を実装したものではありません。

| 前後比較（実Chromium） | 390 px | 1,280 px |
| --- | --- | --- |
| 北側変更前 | [昼](../../renders/central-market-day-base-390.jpg) | [昼](../../renders/central-market-day-base-1280.jpg) |
| 北側変更後 | [昼](../../renders/central-market-day-candidate-390.jpg) | [昼](../../renders/central-market-day-candidate-1280.jpg) |
| 同じアセットの新しいアーケード視点 | [夜](../../renders/central-market-arcade-night-candidate-390.jpg) | [夜](../../renders/central-market-arcade-night-candidate-1280.jpg) |

[Blenderの単体レンダー](../../renders/central-market-arcade-blender.jpg)も収録。ブラウザーの全景比較は各地点の**既定構図**を使いました。実際のローカルViteアプリに関連する地形・都心詳細・市場の三GLBだけを配信し、地点選択、単一ワールドとキャンバス、形状を確認。外部本番や端末GPUの実測ではありません。

## 根拠と範囲

- [市の公式観光案内](https://www.gyeongju.go.kr/tour/page.do?area_uid=61&cmd=2&code_uid=1012&mnu_uid=4716)は北側アーケードと約20の韓屋風売台、低い平座を説明。公開表示区画には代表売台8台と低い平座4台だけを制作しました。個数とX/Yは画面上の構成で、公式配置ではありません。
- [市の北側資料写真](https://www.gyeongju.go.kr/upload/content/thumb/20200629/FE34D730E5024104B59B30C670B7032E.jpg)、[市の夜市マガジン](https://www.gyeongju.go.kr/webzine/GJstory/vol149/html/sub3-2.html)、[観光公社のバリアフリー資料](https://access.visitkorea.or.kr/ms/detail.do?cotId=cc6715a7-13dc-4ea2-9ec7-f8be5600993b)を参照。看板・仕上げは時期で変わるため緑の正面は公開写真の時点を基準とします。「중앙야시장」「Welcome to」「Gyeongju Jungang Night Market」は写真でなく立体文字、小さな夜の標識は自作です。実店舗名、人、広告、リアルタイム営業時間は入れていません。
- [OSM北側建物外周](https://www.openstreetmap.org/way/1414187048)と既存都心DSMを維持。新しい台は既存庇の下で、道路・横断歩道・外側の地形を削除・拡張せず、従来の近似形状の切り抜きも拡げません。© OpenStreetMap contributors、ODbL。

## 実装と検証

1. 薄い天井と折れた照明線、補強溝、瓦・レール、金属調理棚、地面高に応じた平座の脚を独自メッシュにしました。道路からの中央接近部（X −13～+1.8 m、Y 2～5.75 m）が塞がれないかレイで確認しました。
2. 二地点は同じ建物GLBを共有。昼の太陽・大気照明を維持し、夜は二地点だけ距離制限つきで影なしの点光源二つを点灯。ロード前と他地点では点灯しません。営業時間とは無関係な表示です。
3. 初回は英小文字や文様に大文字と同じベベル分割を使い52,417三角形となり、38,000上限に不合格。不要な分割を削り最終28,169枚（旧34,139枚、−17.5%）、**568,912→333,128 B（−41.4%）**にしました。座標と法線の精度は別。甘浦のように大きな世界座標を各頂点に焼かず、Blenderのメートル頂点と既存世界変換を分けています。フレーム速度の数値ではありません。
4. Blenderを開き直し原本74メッシュと地面414点を確認。舗装は中心地面より33.64～34.35 mmで目標+34 mmを維持。Meshoptを実際に展開し、範囲、売台8、入口干渉0、夜の材質、既存市街地に遮られない視線27本、光の範囲・時刻・場所条件を検証しました。元写真と外部画像はありません。

## 再現

```sh
blender -b --python-exit-code 1 --python scripts/build-central-market.py -- out/city/city-detail.blend out/central-market --mesh-only
npx gltfpack -i out/central-market/gyeongju-central-market-city-raw.glb -o assets/gyeongju-central-market-city.glb -cc -kn -ke -vpf -vp 16 -vn 12
blender -b --python-exit-code 1 --python scripts/verify-central-market.py -- out/city/city-detail.blend out/central-market/gyeongju-central-market-city.blend
node --test tests/gyeongju-central-market.test.mts tests/central-market-arcade.test.mts tests/central-market-lighting.test.mts
```
