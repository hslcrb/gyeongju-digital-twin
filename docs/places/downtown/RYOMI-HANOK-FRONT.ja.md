# 皇理団キル・リョミ：南向きの公開韓屋正面

[原文](RYOMI-HANOK-FRONT.ko.md) · [English](RYOMI-HANOK-FRONT.en.md) · 日本語

慶州市が**リョミの外観**として公開した鮑石路1058-1の南向き韓屋正面1棟を制作しました。写真に写る暗い木柱、4区画の対の格子と左側のガラス区画、明るい垂木の木口、灰色瓦を参考にしました。同名で掲載される外門の写真は別構造なので、二つを合成していません。

## 参考資料と範囲

- [慶州観光のリョミ公式ページ](https://search.gyeongju.go.kr/tour/page.do?cmd=2&con_uid=7278&listType=list&mnu_uid=4829&pageNo=13&sortKwd=&srchKwd=)の住所、[慶州市の公開外観写真](https://www.gyeongju.go.kr/upload/content/thumb/20240102/E3EEF5D4AD4048C8B17C30F04CB20F5E.jpg)、[サンサン皇理団キルの紹介](https://www.gyeongju.go.kr/hwangridan/article/view.nm?article_id=584&bbsId=6)で対象を確認しました。観光公社の別公開資料にある門の写真は範囲の区分にのみ使いました。
- [OSM のリョミ地点](https://www.openstreetmap.org/node/6788063585)、[韓屋の OSM 外形](https://www.openstreetmap.org/way/1481128754)、[Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9)を比較しました。店舗地点と市案内地点は同じ敷地内で少し異なり、市の座標は長い韓屋の外形内にあります。写真の長い棟と韓屋南側の輪郭を対応させました。[OSM 著作権表示](https://www.openstreetmap.org/copyright)。
- 柱と梁、ガラス区画の木枠、重ね瓦の端部と丸い上段、棟の起伏と端の反りをメッシュで制作しました。ベージュは花崗岩基壇と木口に抑えています。追加は正面屋根の斜面だけで、ホストの背面屋根は維持します。
- 石敷きの道、前庭全体、門、隣の店舗、人、メニューや営業情報、家具と屋内は含めません。公式写真で正面に固定された大きな店名は確認できず、門の文字を移したり新しい看板を付けたりしていません。ガラスは暗い不透明面です。
- OSM 外形による正面幅は約14.75m。軒は約3.11m、棟本体は約5.24m。瓦面の形、木の色、格子密度は写真の比率による推定です。写真や店舗のグラフィックは使い回していません。

## 座標・地表・保存

- モデルルート原点から東 `-113.9m`、北 `402.515m`。表示用 WGS84 は `129.20973599501372, 35.83561724390144`、ワールド点は東 `-113.9498475119m`、北 `402.2191702761m`。Three.js は km、北は `-Z`。
- 実際の都市 DSM の表示 Y は `79.2548828125m`、既存地図の高度入力は `39.62744140625`。フォーカス `ryomi-hanok-front`、ルート `ryomi-hanok-front-focus`、Three の向き `[-.16615837,.16,.98609908]`。浅い花崗岩基壇は同じ地表サンプルと接合します。
- 既存都市の韓屋の壁・屋根にマスクは加えません。正面の木部は既存壁の前、新しい正面瓦は同方向の推定屋根の少し上に薄く配置。背面・側面・隣接建築・道路・歩道・樹冠を覆いません。瓦・基壇は飛行用の別地面レイヤーに登録しません。
- 既存の皇理団キル9か所セット、皇南パン本店とファンナムサンドの各 GLB との重なりを照合しました。敷地と各名所は別アセットで、既存の選択肢を置き換えません。

## 検証と再現

実際の都市パック GLB で新旧屋根のサンプルレイ30点、背面の保持、既存壁と新正面の前後関係、基壇と実 DSM の接地、現在の道路・既存立面との非重複を検査しました。格子と灰色瓦は写真平面ではなく Meshopt でデコードした実メッシュです。実際の地表をサンプリングした Cycles 画像を2枚制作しました。背景材質とカメラは制作確認用で、実際の観覧場所や動線案内ではありません。

![リョミ韓屋の正面](../../renders/ryomi-hanok-public-front.jpg)

![正面の瓦と木格子の斜めビュー](../../renders/ryomi-hanok-roof-oblique.jpg)

```sh
blender -b -t 3 --python-exit-code 1 --python scripts/build-ryomi-hanok-front.py -- --terrain "$DECODED_CITY" --ground-script scripts/road-ground.py --out out/native
gltfpack -i out/native/ryomi-hanok-front.glb -o assets/ryomi-hanok-front.glb -c -kn -km -ke -vpf -vp 20
cp out/native/ryomi-hanok-front-metrics.json data/ 
RYOMI_PROJECT_ASSETS=assets node --test tests/ryomi-hanok-front.test.mjs
blender -b out/native/ryomi-hanok-front.blend -t 5 --python-exit-code 1 --python scripts/render-ryomi-hanok-front.py -- --terrain "$DECODED_CITY" --ground-script scripts/road-ground.py --metrics data/ryomi-hanok-front-metrics.json --out docs/renders
```
