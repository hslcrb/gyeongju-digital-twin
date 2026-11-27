# 皇理団キル・ファンナムサンドの公開正面

[原文](HWANGNAM-SAND-STOREFRONT.ko.md) · [English](HWANGNAM-SAND-STOREFRONT.en.md) · 日本語

皇理団キルの**ファンナムサンド、慶州市皇南洞・鮑石路1074-2**で道路側に見える西向きの外壁一面だけを作った。太宗路783の皇南パン本店、ファンナムチョンドゥギ、シボンパン、オリーブ、ノーワーズ、カベヒャンジュとは別の店舗である。

## 資料とモデルの範囲

- [運営会社DDJ Projectの店舗ページ](https://www.ddjproject.co.kr/brand/%ED%99%A9%EB%82%A8%EC%83%8C%EB%93%9C)にある同じ住所と屋外写真で、店名、細長い赤レンガ、左の大きなガラス面、暗い庇の下の右側入口、オレンジ色の突き出し看板、ガラス下部の文言を確認した。[別の公開正面写真](https://hand-over.tistory.com/240)で同じ外壁の色と開口部配置を照合した。
- [韓国観光公社コンテンツ2989012の公開地図複製](https://www.ktourmap.com/spotDetails.jsp?contentId=2989012)、[店舗に接するOSM建物](https://www.openstreetmap.org/way/1480931698)、[Esri正射画像レイヤー](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9)を比較した。観光地点座標は西側道路の近くにあり、実際のフォーカスは道路側外壁の中央に設定した。[OSMの著作権表示](https://www.openstreetmap.org/copyright)。
- 赤レンガは段ごとにずらし、浅い面取りと目地をメッシュにした。青灰色の庇、窓枠、ドア枠、小型の屋外照明、不透明な反射ガラス、敷居も個別に作った。ハングルの `황남샌드` とガラスに繰り返される `THE SPECIALITY OF KYUNGJU` は読める内容だけを立体文字にした。実ロゴファイルはコピーせず、Noto Sans CJKの輪郭で書体を近似した。
- 幅約7.36 m、最高部約3.58 mは推定値。詳細寸法、街灯の色、ガラスの映り込みは公開写真に基づく近似で、元写真、人物、商品、ポスター、店内、運営情報はアセットに含めていない。外壁越しに屋内は見えない。

## 都市シーン上の座標と接続

- OSM上の既存西壁中心は原点から東に `-107.375m`、北に `550.47m`。新しい前面中心は東に `-107.5595094775m`、北に `550.4834630121m`、WGS84で `129.2098068807526, 35.836950616719875`。
- Three.jsの単位はkmで、北は `-Z`。表示上の地表Yは `79.18212890625m`、場所入力高度は `39.591064453125`。場所IDは `hwangnam-sand-storefront`、ルートは `hwangnam-sand-storefront-focus`、推奨カメラ方向は `[-.99734853,.13,-.07277304]`。
- 既存壁の手前に薄い独立メッシュを追加する。既存のOSM建物全体と推定屋根、隣接店舗、道路、歩道、樹冠は残す。既存メッシュや地表は隠したり置き換えたりせず、広域の飛行用地面メッシュにも入れない。道路の反対側からの視点はレンダー検証用で、実際の通行案内ではない。

## 確認

実際のMeshopt GLBをThree.jsで読み込み、ハングル看板とガラスの文字がメッシュであることを確認した。幅と高さを組み合わせた20本のレイが、新しい正面と既存の壁・屋根に順に当たり、既存形状を保ったまま表示できることを確認した。実際の舗装メッシュや従来の皇理団キルの正面との重複がないこと、敷居がDSMに接地することも調べた。2枚ともBlender原本の実メッシュを同じ市街地DSMに載せ、Cyclesで描画した。地表の色と照明は確認用で、比較元の実写真や他店舗の内部は描画していない。

![ファンナムサンド正面のCyclesレンダー](../../renders/hwangnam-sand-public-front.jpg)

![庇・レンガ・ガラスを確認できる斜めからのCyclesレンダー](../../renders/hwangnam-sand-public-oblique.jpg)

```sh
blender -b -t 3 --python-exit-code 1 --python scripts/build-hwangnam-sand-storefront.py -- --terrain "$DECODED_CITY" --ground-script scripts/road-ground.py --font "$NOTO_CJK_BOLD" --out out/native
gltfpack -i out/native/hwangnam-sand-storefront.glb -o assets/hwangnam-sand-storefront.glb -c -kn -km -ke -vpf -vp 20
cp out/native/hwangnam-sand-storefront-metrics.json data/
HWANGNAM_SAND_PROJECT_ASSETS=assets node --test tests/hwangnam-sand-storefront.test.mjs
blender -b out/native/hwangnam-sand-storefront.blend -t 5 --python-exit-code 1 --python scripts/render-hwangnam-sand-storefront.py -- --terrain "$DECODED_CITY" --ground-script scripts/road-ground.py --metrics data/hwangnam-sand-storefront-metrics.json --out docs/renders
```

[第19回の編集用Blender原本](../../../models/gyeongju-night-facilities-19.blend)。既存の市街地詳細地形の準備ができた場合にのみ正面を表示する。別の重複マスクは使用しない。
