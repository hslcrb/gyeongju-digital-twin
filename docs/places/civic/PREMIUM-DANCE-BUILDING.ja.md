# プレミアムダンス学院 · 中央路29番キル4の東側外観

[原文](PREMIUM-DANCE-BUILDING.ko.md) · [English](PREMIUM-DANCE-BUILDING.en.md) · 日本語

慶州市**中央路29番キル4、路東洞104-2**の既存OSM輪郭と、公式に確認した学院の2階位置を維持した。旧モデルでは南側の路地壁に未確認の看板と窓を貼り、2階の上に屋根を置いていた。今回は道路画像から読んだ中央路側の東立面と地上3階をBlenderメッシュにした。

## 場所と立面を確認した根拠

| 区分 | 確認資料と範囲 |
| --- | --- |
| 学院の住所と階 | [学院公式チャンネル](https://www.youtube.com/channel/UCBatunD4YgAwzy8Xrd1ucOw)と[公式発表会案内](https://www.youtube.com/watch?v=Oo0stoH4yKY)は中央路29番キル4の2階と案内。[同住所の道路名・地番照合](https://findby.co.kr/details/38154-471304716089-st-652b12fc8c641f9e388efc9e)。 |
| 建物輪郭と階数 | 既存の[OpenStreetMap輪郭1479834501](https://www.openstreetmap.org/way/1479834501)を使用。[住所別の公開建築台帳要約](https://juso.zzxxccvv.com/a/%EA%B2%BD%EB%B6%81/%EA%B2%BD%EC%A3%BC%EC%8B%9C/%EC%A4%91%EC%95%99%EB%A1%9C29%EB%B2%88%EA%B8%B8/4)は地上3階、地下1階、鉄筋コンクリート、1994年使用承認とする。実測図や階高は未入手。 |
| 東側の学院立面 | [Kakao Map中央路ロードビュー南側](https://map.kakao.com/link/roadview/35.84263,129.211656) 1187221224、**2024-10-31**。西を見ると、2階の白い長いハングル看板、角張ったマーク、幅広い窓、南端の小さな白い看板、地上の別ガラス扉にある「PREMIUM DANCE STUDIO」の3行が見える。 |
| 同じ建物の東側店舗と上階 | [Kakao Map中央路ロードビュー北側](https://map.kakao.com/link/roadview/35.842681,129.21161) 1187221220、**2024-10-31**。暗い外装、立体のWELLMADE文字と別のショーウィンドー、薄灰色パネル、青緑の窓帯、赤茶の屋根端を照合。[2026年9月の公開店舗一覧](https://www.114.co.kr/life/localBillStore/detail/522831)は同住所にウェルメイド慶州店を記載する。 |

## 作成したもの

- 東面南端の学院のガラス扉、三行文字、小さなハングル入口板、2階の大看板、見える図形マークを別々に編集できるメッシュにした。横長窓の奥行き、方立、下の手すり輪郭を分けた。
- 1階衣料店の扉・窓、黒い横ひさし、上部の独立したWELLMADE立体文字、3階の薄灰色目地パネル、青緑の窓枠、赤茶のパラペットを作った。階数は確認済みだが、高さや区切り、窓幅、色は写真比率の近似。
- OSM平面は移動していない。入口が隣接路面より低かったため、中央路の道路GLBの直接サンプルで敷居を上げた。基礎は既存DSMまで延ばし、北の低い道に向け敷居を傾斜させた。これは**デジタル地形への調整**で実測標高ではない。
- 根拠の乏しい南・西・北面と屋根上面は中立的な外形に留めた。内部、階段動線、地下、広告、連絡先、人、写真や著作権のある原本テクスチャはない。**2024年10月の観測**が基準で、その後の看板交換や現在の営業は保証しない。

## 同じカメラでのBlender比較

| 従来：空白の東面 | 今回：日付の分かる画像と照合した東面 |
| --- | --- |
| ![旧モデルの中央路側の空の東面と2階の高さ](../../renders/premium-dance-front-before.jpg) | ![3階、東の学院看板、ウェルメイドの窓があるBlender画像](../../renders/premium-dance-front-after.jpg) |

![東面南端の別ガラス扉、三行の立体文字、小さな入口板を南東から見たBlender画像](../../renders/premium-dance-entry-after.jpg)

## 検証と再現

- [独立Blender原本](../../../models/premium-dance-building.blend)は外部ライブラリなしで開ける78メッシュ（レンダー地面2個を含む）。[既存の5シーン統合版](../../../models/gyeongju-schools-gampo.blend)も他の4シーンを保持し、学院のみ置換した。
- [Meshopt GLB](../../../assets/premium-dance-building.glb)は208,944バイト、76モデルメッシュ。QA地面、カメラ、外部参照は書き出していない。
- Three.jsのNodeテスト3件で3階、閉じたOSM輪郭と基礎境界、ハングル看板と別入口のワールド位置、Meshopt、画像なしを確認。敷居は隣の道路標本より0.079 m高い。入口付近の垂直108点に公共車道投影はなかった。OSM南東角と中央路モデルの投影は一部ずれるが、住所も道路も移動していない。同地点の新しい上部張り出しは道路から6 m超離れる。
- OSM原本 © OpenStreetMap contributors（ODbL）。文字はシステムのNoto Sans CJKとLiberation Serifを使用し、フォントと参照写真は複製していない。

```sh
blender -b --python-exit-code 1 --python scripts/build-premium-dance-building.py -- /tmp/premium-dance --render
npx --no-install gltfpack -i /tmp/premium-dance/premium-dance-building.raw.glb -o /tmp/premium-dance/premium-dance-building.glb -cc -kn -ke -vpf -vn 12
node --test tests/premium-dance-building.test.mts
```

旧版東面も比較する場合は生成スクリプトに `--before /path/to/prior/premium-dance-building.blend` を追加する。5シーン版の学院だけを替える場合は既存ファイルを先に開き、新しい学院ファイルと別の出力先を指定する。

```sh
blender -b models/gyeongju-schools-gampo.blend --python-exit-code 1 --python scripts/refresh-focused-dance-scene.blender.py -- models/premium-dance-building.blend /tmp/gyeongju-schools-gampo-refreshed.blend
```
