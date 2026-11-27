# 東慶州料金所：斜面で割れて見えた路面と車線

[原文](DONGGYEONGJU-TOLL-APPROACH.ko.md) · [English](DONGGYEONGJU-TOLL-APPROACH.en.md) · 日本語

利用者が撮影した東慶州料金所を同じ位置の本番ビルドで開きました。正面下では広場から別の斜面へアスファルトが続き、中央では複数の線が競合し、脇では進入路が地面を出たり潜ったりしました。ポリゴンを浮かせたり AA を変えたりして隠す問題ではありません。

| 従来の本番形状 | 接地して一つの路面を合成した後 |
| --- | --- |
| ![従来の進入路、広場の重なりと途切れる塗装](../renders/dong-toll-approach-before.jpg) | ![新しい進入路、連続する広場と整った両端](../renders/dong-toll-approach-after.jpg) |

## 重なりの原因

- 従来の定幅の広場は250m級の表示 DSM を直接参照していました。屋根とブースは同じ OSM 位置ですが、勾配と横幅は別に調整されていませんでした。
- 南東道路タイル、高速国道65号のランプ・塗装、料金広場が同じ場所で描画されました。高さ、幅、車線が一致せず、遠方から複数の縁や塗装が交互に見えました。
- 初修正でも旧広場が残りました。GLTFLoader が空白を下線へ変え、多材質ランプは無名の子が描画していたためです。デコードした親子を追跡し対象舗装・塗装を特定。キャノピー、ブース配置、東海高速道路本線・橋は維持し、旧高で浮沈していた柱・ブースの下だけ新広場に合わせました。
- 最初は数式だけで境界を調べましたが、実圧縮 GLB のレイでは DSM 接合に最大約10cm、樹木面に陰影差がありました。以後は元の三角形と頂点色を使います。地形には既存森林シェーダーを適用し、舗装脇の根は修正地形を参照。近遠景の木の ID・位置は変更しません。

## 制作と安全条件

OSM の両ランプ [389527422](https://www.openstreetmap.org/way/389527422)・[550097604](https://www.openstreetmap.org/way/550097604)、[短い連絡路](https://www.openstreetmap.org/way/1010955825)、[業務用地上路の2分岐](https://www.openstreetmap.org/way/1010955826)を同じ座標に合わせました。[業務用地下連絡](https://www.openstreetmap.org/way/1010955828)は地上に作りません。線形は © OpenStreetMap contributors、[ODbL](https://www.openstreetmap.org/copyright)。地形は既存 DSM と [Copernicus DEM GLO-30](https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM) の比高を使います。

Blender で両ランプと広場を一枚の実表面にし、側面と底を付けて立体にしました。旧矩形広場と推定車線は置換。白い縁は視覚上の境で、実車線数や通行方式ではありません。屋根外形、ブースの位置と形、4支柱の上端を維持し、下端だけ接地。路肩土は同じ高低関数で切盛し、**325×330m**で旧 DSM に戻します。ウェブと自由飛行は土・路面を同じ準備条件で使用します。

補正資産、正確な地域モデル、南東道路、外縁道路・高速道路、元料金所のバイトを照合。不足・不一致なら置換せず、既存の利用可能な道路を残します。指紋は実測位置・標高の証明ではありません。

## 配信用モデルを再検証

- 圧縮 GLB と原地形の接合6点は最大 **0.0032m**、両ランプの左右4点は南東道路の実三角形から最大 **0.067m**。広場4点の差は約 **0.20m**。モデル値であり測量誤差や施工基準ではありません。
- 実ウェブで屋根と連絡路を保全。旧舗装・塗装・柵5個を非表示にし、ブース・支え7組は位置と上部を残して路面に接合。南東ファイルを欠かせると置換地形と舗装が無効になります。
- [編集用 Blender](../../models/dong-toll-approach.blend)には地形、閉じた路面、縁塗装、接地した既存構造のメッシュがあります。[Cycles 確認](../renders/dong-toll-approach-blender.jpg)では旧キャノピーを参照リンクしました。
- [4料金所の重複監査](measurements/toll-road-overlap-baseline.json)は ±56m を2m間隔で検査。3レイヤー交差は慶州288、西慶州196、東慶州198、南慶州197。高さ差1m超は東30、ほか0。残りは別途検査し、立体交差も平面上重なるため自動で切りません。

## 再生成

1. 外部 TIFF があれば **scripts/prepare-dong-toll-approach.py** に GLO-30 TIFF、公開 OSM、出力 JSON の順で渡します。派生サンプルと現地線形はリポジトリにあります。
2. **node scripts/sample-dong-toll-approach.ts assets/gyeongju.glb assets/road-network-southeast.glb** で実三角形を JSON に抽出します。
3. Blender バッチの **scripts/build-dong-toll-approach.py** に context JSON、慶州 DSM 要約、実原本サンプル JSON、既存 models/gyeongju-toll-gates.blend、出力先を順に渡します。Blender Python に Shapely 2.1 を入れ、**BLENDER_VENDOR** で指定。**gltfpack -cc -vpf -vp 20 -vn 10 -kn -km -ke** でパックします。
4. **node --test tests/dong-toll-approach.test.mjs** で三角形・境界・マスク・失敗状態を確認。基準再監査は **node scripts/audit-toll-road-overlap.mts** です。
