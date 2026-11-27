# 皇理団キルのカフェ・ミシル：公開されている韓屋の正面

[原文](MISIL-CAFE-FRONTAGE.ko.md) · [English](MISIL-CAFE-FRONTAGE.en.md) · 日本語

慶州沙正洞、**沙正路57番キル19のカフェ・ミシル**で、西にある韓屋棟の中庭を向く東側正面だけを作りました。既存の皇南チョンドゥギと黄金十ウォンパンはそれぞれの住所で登録済みなので重ねていません。リョミ、皇南サンド、太宗路の皇南パン本店とも別です。

## 根拠と再現範囲

- [慶州市の皇理団キル記事](https://www.gyeongju.go.kr/hwangridan/article/view.nm?article_id=598&bbsId=6)の住所と[公開外観写真](https://gyeongju.go.kr/hwangridan/images/monthly/20250430031231115.jpg)から、長い縁側の枠、2方向の韓屋の継ぎ目、左の木窓、右の明るい入口ガラスと縦看板を確認しました。[同じ住所の別の2024年公開正面写真](https://www.diningcode.com/profile.php?rid=Bqia5MqJwlYJ)で縦書きの**미실**、ひし形の格子、金色の戸枠、ガラス上の**MISIL CAFE**を確認しました。
- [OSMのカフェ地点](https://www.openstreetmap.org/node/11513435022)、[L字形の建物外形](https://www.openstreetmap.org/way/1480372764)、[公開Esri航空画像](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9)を比較しました。北側の別棟は位置関係にだけ使い、西棟の東の角を写真と対応させました。カフェの代表点と表示位置は別です。[OSMの出典](https://www.openstreetmap.org/copyright)。
- 濃い古材、細い格子、真鍮色のガラス枠、低い花崗岩基壇、重ね瓦378枚、丸瓦と軒先瓦をメッシュ化しました。写真で確認できる2文字とガラスの英字を立体化し、店舗写真、ロゴファイル、実際の筆跡は複製していません。外装幅約7.3 m、軒・勾配・開口の比率は地図と写真からの推定です。
- ガラスは表面だけで、中は不透明です。中庭、屋上、家具、人物、営業時間などの案内、北棟、隣接店舗と道路は含めません。

## ワールド配置と既存資産の保持

- 既存シーンの原点に対する外壁中心は東`-163.84m`、北`685.795m`。表示WGS84は`129.2091856737273, 35.83816773775572`、モデルは`misil-cafe-frontage.glb`、視点は`misil-cafe-frontage` / `misil-cafe-frontage-focus`です。Three.jsのkm座標では北が`-Z`、正面カメラ方向は`[.99563024,.16,-.09338325]`です。
- 元の市街地DSMの表示Yは`78.69287109375m`、従来倍率用の場所高度は`39.346435546875`。浅い基壇を市街地の地表サンプル6点に合わせました。
- 既存のL字形建物、側面・背面の屋根、別棟は残します。新しい正面木部と戸は従来の外壁の外へ置き、元の屋根を保った上で、公開写真で確認できた前方の瓦勾配だけを追加しました。道路メッシュと重ならないよう軒の張り出しを縮めました。地形、交通、店舗GLBにはマスクをかけません。
- 既存の皇理団キル一式とリョミ、皇南パン、皇南サンドの個別メッシュ範囲を比較しました。既存の店や道路を非表示にしたり置き換えたりしません。

## 検証と再生成

Three.jsで圧縮GLBの縦看板、ガラスの文字、窓格子、不透明な面、瓦の枚数を確認しました。実際の圧縮市街地で、正面の前後のレイ、屋根の高さ20点、背面と別棟の既存屋根、道路と基壇の接触サンプルを検査しました。実舗装の三角形と新アセットの全三角形を水平に投影し、重なりがないことも確認しました。2枚は同じ市街地DSMから取得した地盤に編集モデルを置いてCyclesで描画したものです。照明と地面色は検証用で、アプリの地面や別店舗を変更しません。

![ミシルの韓屋正面](../../renders/misil-cafe-public-front.jpg)

![瓦、真鍮色のガラス戸枠、斜めから見た木格子](../../renders/misil-cafe-public-oblique.jpg)

```sh
blender -b -t 3 --python-exit-code 1 --python scripts/build-misil-cafe-frontage.py -- --terrain "$DECODED_CITY" --ground-script scripts/road-ground.py --font "$NOTO_CJK_BOLD" --out out/native
gltfpack -i out/native/misil-cafe-frontage.glb -o assets/misil-cafe-frontage.glb -c -kn -km -ke -vpf -vp 20
cp out/native/misil-cafe-frontage-metrics.json data/
MISIL_PROJECT_ASSETS=assets node --test tests/misil-cafe-frontage.test.mjs
blender -b out/native/misil-cafe-frontage.blend -t 5 --python-exit-code 1 --python scripts/render-misil-cafe-frontage.py -- --terrain "$DECODED_CITY" --ground-script scripts/road-ground.py --metrics data/misil-cafe-frontage-metrics.json --out docs/renders
```
