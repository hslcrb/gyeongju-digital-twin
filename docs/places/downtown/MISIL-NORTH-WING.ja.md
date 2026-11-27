# カフェ・ミシル：中庭から見て右側の韓屋棟

従来の詳細は沙正路57番キル19の西棟の東向き立面です。中庭からそこを見ると、右側に北棟が見えます。今回は北棟の**南向きの木枠、窓、軒と屋根の斜面**を補強しました。店名や旧正面は複製せず、既存の詳細と都市の概略モデルを残します。背面、写真で隠れた開口、実際の動線、家具、屋内、屋上は対象外です。

## 根拠

- [慶州市の紹介記事](https://www.gyeongju.go.kr/hwangridan/article/view.nm?article_id=598&bbsId=6)に[2025年4月公開の中庭写真](https://gyeongju.go.kr/hwangridan/images/monthly/20250430031231115.jpg)があり、右の棟の真ちゅう色窓枠、暗色の木と垂木、低い敷居が見えます。[同記事の屋根写真](https://gyeongju.go.kr/hwangridan/images/monthly/20250430031231149.jpg)は瓦の色と外観の参考で、隠れた北面の独立した根拠ではありません。掲載日と撮影日は同じと断定しません。
- L字の [OSM W1480372764](https://www.openstreetmap.org/way/1480372764) と [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) を照合しました。中庭を向く外壁は OSM ノード13577620164 → 13577620163。寸法、木部・窓の間隔、ガラス色は視覚的な近似です。© OpenStreetMap contributors、ODbL。写真・航空タイルは配布しません。

## モデルと検証

編集用 .blend に5メッシュを追加し、地点アンカーと ID を維持しました。瓦と窓枠は実メッシュで、ガラスは不透明です。都市・舗装・道路はマスクも変更もしていません。実 Meshopt GLB の検証で従来の東向き屋根の一致する60点は高さ差0m。新屋根の垂直35レイは旧都市の屋根と離れ、壁の水平5レイは新外皮が先に当たりました。候補道路の投影三角形とは正面積の重なりなし。同じ Cycles カメラと実際の都市三角形71枚による比較で、現地測量・配信確認ではありません。

| 変更前 | 北棟を追加 |
|---|---|
| ![同じ視点の既存都市とミシル](../../renders/misil-north-wing-before.jpg) | ![南向きの窓、軒、屋根斜面を追加した状態](../../renders/misil-north-wing-after.jpg) |

## 再現

```sh
blender -b /path/to/baseline/misil-cafe-frontage.blend -t 3 --python-exit-code 1 --python scripts/build-misil-north-wing.py -- out/misil-north
gltfpack -i out/misil-north/misil.raw.glb -o assets/misil-cafe-frontage.glb -c -kn -km -ke -vpf -vp 20
node scripts/extract-misil-context.mjs assets/city-detail.glb out/misil-north/context.json
blender -b out/misil-north/misil-cafe-frontage.blend -t 4 --python-exit-code 1 --python scripts/render-misil-north-wing.py -- out/misil-north/context.json
MISIL_OLD_GLB=/path/to/baseline/misil-cafe-frontage.glb node --test tests/misil-cafe-frontage.test.mjs
```
