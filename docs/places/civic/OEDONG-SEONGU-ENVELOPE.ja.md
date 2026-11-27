# 外東邑入室里ソンウヴィラ・GIS外形の試作

[原文](OEDONG-SEONGU-ENVELOPE.ko.md) · [English](OEDONG-SEONGU-ENVELOPE.en.md) · 日本語

慶州市外東邑外南路1894-3の単一建物。[道路名住所索引](https://juso.zzxxccvv.com/a/%EA%B2%BD%EB%B6%81/%EA%B2%BD%EC%A3%BC%EC%8B%9C/%EC%99%B8%EB%82%A8%EB%A1%9C/1894-3)と[別の住所・階数索引](https://cdn.zippoom.com/%EB%B6%80%EB%8F%99%EC%82%B0/%EA%B2%BD%EB%B6%81-%EA%B2%BD%EC%A3%BC%EC%8B%9C-%EC%99%B8%EB%8F%99%EC%9D%8D-%EC%84%B1%EC%9A%B0%EB%B9%8C%EB%9D%BC/aeid69)は、建物の同定と地上4階の照合だけに使った。どちらも図面・外観・建築物台帳の代わりではない。

[OpenStreetMap w845876438](https://www.openstreetmap.org/way/845876438)の2026-11-24T21:21:23Zキャッシュから、位置、22個の固有頂点、4階・15m・セメントブロック・緑色屋根の**タグ**を読み取った。581.475m²は外形をプロジェクト座標に投影した面積で、台帳面積や実測高さではない。© OpenStreetMap contributors、[ODbL 1.0](https://www.openstreetmap.org/copyright)。別途測量座標は使わず、元の緯度経度ノードとタグをソースJSONに残した。

## 試作の範囲

- 外形をそのまま押し出した、閉じたBlenderメッシュ一つである。緑は地図タグの可視化で、中立グレーは実際の塗装色の推定ではない。平らな上面は外郭の中立な表現で、実際の屋根形状を断定しない。
- 窓・ドア・看板・バルコニー・世帯別情報・内部構造は制作していない。公開資料で詳細な外装を検証できたら、元のGISとは別に置き換えられる。
- 4,068バイトのMeshopt GLBは84三角形と二つのマテリアルのみ。局地の道路と地形は検証画像だけに含め、GLBには重複して入れていない。元の地形や道路の切り取り、既存建物の非表示は行わない。専用の拡大表示にだけつなげられる地点データを用意し、広域の自動表示や置換は行わない。

## 既存ワールドへの接合

広域DSMと市街地GLB、道路描画タイル5点と道路詳細、外東公設市場などのモデルを実際の三角形で検査した。この座標の周辺検証範囲を実際に横切る地形・道路入力の表面を使い、内部143点、境界912点を確認した。適用可能なヒューリスティックでGLB137点を走査し、鶏林の森と皇理団通りの小区画モデルはNodeの画像デコーダーの制約で読み取れなかった。両者は別の明記された地点のローカルモデルであり、外東の置換候補とはみなさなかった。必須検証アセットと確認した三角形のSHA-256を測定JSONに残した。

| 測定 | 結果 |
|---|---:|
| 既存の表示用地形モデルの高さ範囲 | 173.304–175.359 m |
| 屋根基準 | 地形中央値174.312 m + 高さタグ15 m |
| 地表に対する外形の最小埋め込み余裕 | 0.181 m |
| 最寄りの既存道路三角形までの平面距離 | 4.831 m |
| 道路と外形の重複面積 | 0 m² |
| 既存の隣接施設メッシュとの重複面積 | 0 m²（確認した検証範囲） |

地形高はデジタルツインの表示座標であり、実測標高ではない。同じカメラ・光・地形・道路で新しい建物だけを切り替えたCycles画像で、周囲全体を実写のように再現した場面ではない。

![既存の広域モデル：同じ位置に建物外形がない](../../renders/oedong-seongu-envelope-before.jpg)

![GIS試作：既存道路に侵入しない独立した外形](../../renders/oedong-seongu-envelope-after.jpg)

## 再現

```bash
PYTHONPATH=/path/to/pyosmium python scripts/derive-oedong-envelope.py \
  /path/to/south-korea.osm.pbf data/gyeongju-buildings-20261124.odbl.json.gz data/oedong-seongu-envelope.odbl.json
node scripts/inspect-oedong-envelope.ts assets data/oedong-seongu-envelope.odbl.json out/context.json
BLENDER_VENDOR=/path/to/blender-python-shapely blender -b --python-exit-code 1 \
  -P scripts/build-oedong-envelope.py -- data/oedong-seongu-envelope.odbl.json out/context.json out
npx --no-install gltfpack -i out/oedong-seongu-envelope-raw.glb \
  -o assets/oedong-seongu-envelope.glb -cc -vpf -vn 12 -kn -km -ke
node --test tests/oedong-seongu-envelope.test.mts
```
