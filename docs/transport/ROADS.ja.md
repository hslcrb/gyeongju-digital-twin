# 慶州の道路：Blender 原資料と可視化

[原文](ROADS.ko.md) · [English](ROADS.en.md) · 日本語

Geofabrik 韓国 OSM 抽出の複製番号 **4503**、**2026-11-24 21:21:23 UTC**、SHA-256 `5f698b9eecb45ca2365d8112f57e48939447c1fa4fb8d543a90845ccded03de8` を使用しています。ウェブから全国原本を要求しません。慶州市の境界コード `47130` の2ポリゴンと穴を含めた交差演算で線を切りました。可視化用の `data/road-detail.osm.odbl.json.gz` には、検算に必要な道路 ID、順序付き線形、許可した一般道路タグだけを残しました。

## 範囲と根拠

| 数値 | 対象 |
| --- | --- |
| 21,152 | 市境と交差する抽出道路・歩道 way の一意 ID。`access=private/no` を除外。 |
| 21,494 | 地上・地下を含む Blender の路面片。すべての入力 ID と片を検算。 |
| 21,116 | 直接表示する地上路面片。うち8個は地表と同じ高さの建物内通路。 |
| 378 | トンネル・地下道の路面片。Blender の別レイヤーにあり、標準ウェブ表示では要求しない。 |
| 1,371 | 橋または正のレイヤーに分類した way。標高は設計や実測でなく地形上の近似。 |
| 885 | 元に `lanes` のある way。長さと形の条件を満たした781片のみ塗装。 |
| 162 / 30 | 公開横断歩道ノード数／塗装タグがあり安定して道路に載る横断歩道数。 |
| 29 / 24 | 元の `lit=yes` 道路 way 数／地上・道路種別の条件を満たした片数。 |
| 0 / 546 | OSM に個別登録された街灯ノード数／`lit=yes` 区間上の表示用推定街灯数。 |

- `lanes` は車線数の根拠ですが、塗装の正確な位置、幅、色、破線の長さは示しません。登録済み `width` を優先し、なければ道路種別と車線幅による近似を使います。方向が分かる場合は対向車線を黄、同方向の分離を白にします。車線数がない道には描きません。
- `crossing:markings=zebra` などのタグだけを縞にします。`yes` など形が分からないタグは別の中立色で表示。標識も塗装もないノードを横断縞にはしていません。
- 個別の `highway=street_lamp` と道路照明の `lit=yes` は別です。このスナップショットの直接登録灯は**0個**。地上の `lit=yes` の約35m間隔の柱は位置・形・配置とも近似で、実際の柱の位置ではありません。`lit=no` や未記載の道路への一律配置はありません。
- 広域遠景は250m DSM グリッドの同じ2三角形補間を使い、都市詳細も同じグリッド関数から求めました。甘浦詳細では既存25m DSM を使います。境界では高さの差で道路の継ぎ目が残りえます。橋の高さ、中央分離帯、信号周期、立入制限、精密な交通案内を保証しません。
- 土地利用、送電設備、私有地の内部、全 OSM オブジェクト・関係を網羅していません。公開道路と歩道の線形、表示用塗装と照明が対象です。

## 編集とウェブ出力

一つの Blender 原本（復元方法は後述）に路面、車線・横断表示、街灯のコレクションを分けました。4 km の空間バッチごとにまとめ、同じバッチの接触点は共有します。統合慶州と原点・縮尺が同じなので配置時の追加変換は不要です。アスファルト、歩道舗装、コンクリート、未舗装は別材質。路面は中央・北西・北東・南西・南東の `road-network-*.glb`、塗装と街灯は `road-detail.glb` に書き出し、互いに同じメッシュを重複させません。個別の柱にはリアルタイム光源を複数置かず、弱い発光レンズ材質を使います。

## Blender の目視確認

![慶州中心部の建物の間の対面道路、白い破線、黄色い中央線、歩道脇の表示用街灯](../renders/gyeongju-roads-check.jpg)

既存都市 Blender の地形・建物と新しい道路を同じシーンに読み込んでレンダーしました。街灯は道路照明の近似で、OSM の実測位置ではありません。最初の遠景全体だけで判断せず、塗装の深さと柱の位置を縮尺に合わせて近距離から照合するための画像です。使用した Blender には OpenImageDenoise がなかったため、無効化した Cycles CPU レンダーを確認しました。

## 再現

```sh
# Python: osmium と shapely が必要。元 PBF のヘッダー順序番号と SHA-256 を検証。
python scripts/prepare-road-detail.py south-korea.osm.pbf data/gyeongju-scene.json.gz data/road-detail.osm.odbl.json.gz
node scripts/unpack-world-glbs.mjs out/world-editable

blender -b --python-exit-code 1 --python scripts/road-detail.py -- \
  --input data/road-detail.osm.odbl.json.gz --region data/gyeongju-scene.json.gz \
  --gampo data/gampo-dsm.json.gz --terrain-assets out/world-editable --out out/roads

for f in out/roads/*-raw.glb; do
  n=$(basename "$f" -raw.glb)
  npx --no-install gltfpack -i "$f" -o "assets/$n.glb" -cc -vpf -vn 12 -kn -km
done
node --test tests/road-detail.test.mjs
blender -b --python-exit-code 1 --python scripts/render-road-check.py -- out/roads/check.jpg
```

出典：[Geofabrik South Korea](https://download.geofabrik.de/asia/south-korea.html)、[© OpenStreetMap contributors および ODbL](https://www.openstreetmap.org/copyright)、[lanes](https://wiki.openstreetmap.org/wiki/Key:lanes)、[lit](https://wiki.openstreetmap.org/wiki/Key:lit)、[street_lamp](https://wiki.openstreetmap.org/wiki/Tag:highway%3Dstreet_lamp)。

### リポジトリの Blender 原本を開く

転送制限のため編集原本を6つのバイナリーブロックに分割しています。次のコマンドは順番どおりに復元し、元の SHA-256 が一致しない限り結果を書き出しません。

```sh
python scripts/reassemble-road-blend.py out/road-detail.blend
blender out/road-detail.blend
```

[連続ワールド](../engineering/CONTINUOUS-WORLD.ko.md)では路面5タイルがそろうまで古い道路を表示します。そろうと外縁だけに道路があった区画も同時に置換します。鉄道、料金所、防波堤は旧シーンに残り、車線と照明は表の分類に従います。

## 追加作業：従来省略した道路もメッシュ化

当初は地上道路の安定表示のため、トンネルと負レイヤー386片を省いていました。そのままでは21,152 IDとメッシュが対応しません。同じスナップショットから各 ID の境界切断片を検算し、過短・重複点など面を作れない片があれば、黙って飛ばさず OSM ID と片番号を出して生成全体を失敗させます。数値は2026-11-24の公開 Geofabrik 抽出で対象の**道路・歩道21分類**と元のアクセスタグ除外を維持したものです。OSM にない道、`access=private/no`、行政境外、建設予定の全線形を網羅しません。

負レイヤーでない `tunnel=building_passage` 8片は地表高の建物通路、その他のトンネル・負レイヤー378片は地下路面です。[OSM トンネルタグ](https://wiki.openstreetmap.org/wiki/Key:tunnel)と[レイヤータグ](https://wiki.openstreetmap.org/wiki/Key:layer)は相対高さを示し、測定深度ではありません。地下標高は同じ地表補間から1層につき3.2mを引く検討用近似。トンネルの断面・坑口・勾配・内壁の測量や走行シミュレーションではありません。根拠のない地下の塗装・街灯は追加しません。

`road-mesh-coverage.json` は元 PBF ハッシュと、way ごとに元の片順で `[分類, 面数]` を記録します。21,152 ID と21,494片が対応し、すべての片が少なくとも1面を生成しました。地下378片は同じ座標の別ファイル `road-below-grade.glb` です。統合 Blender の `City · road-below-grade` コレクションにあり既定で非表示。地下だけを見るときは Outliner でこれを有効にし、地形を隠します。旧地上代替メッシュは消さず、新タイルがそろうと既定で非表示です。ウェブの標準道路リストに地下 GLB はなく、地表が欠けたりカメラが下へ回っても不要な取得や露出はありません。

![Blender の道路網全数検査：青は地上、橙は検査用に上げた地下路面](../renders/gyeongju-road-coverage.jpg)

検討レンダーだけが地下路面を浮かせた平面図です。実原本・運用ビューアーにはこの補正はありません。圧縮後に変わった地上タイルは中央と南東だけで、車線・街灯 GLB と他の3タイルはバイト一致です。道路原本の6ブロックは SHA-256 `9941874110fe104da33265067aa07cc06d7ecddffe02c050c8bd214fd0484e5c` に復元されます。

```sh
node scripts/unpack-world-glbs.mjs out/world-editable
blender -b --python-exit-code 1 --python scripts/assemble-world.blender.py -- out/world-editable out/gyeongju-world.blend
blender -b --python-exit-code 1 --python scripts/render-road-coverage.py -- out/roads/road-detail.blend docs/renders/gyeongju-road-coverage.jpg
```

## 地形に埋まる路面の修正

従来の路面は中心線の高さを両端にコピーしていました。斜面で高い側が地面に潜り、地表が折れる場所では最長36mの面が途中の盛り上がりを横切りました。統合 Blender では広域と甘浦詳細の地形も重なっていました。道路各タイルの9面に1面を検査すると、73,445点中3,364点が描画地表より4cm以上低く、甘浦の重なりでは最大72.29mでした。

新しい書き出しはウェブ GLB の実地形三角形と、月精橋・学校の接合部を参照します。車道の両端、広い道の中央を別々に地表へ沿わせ、地形を横切る部分だけ細分します。三角形の中心と辺中点も検査し、必要なら同じ断面の高さを補正します。車線は新路面の三角形に従い、橋に薄い側面を付けます。地下は別レイヤーで、水面上に地下道を表示しません。Blender 統合版でもウェブ同様、中心街、甘浦、2か所の接合部を広域地形から切り重複を除きます。実測の車道標高でなく可視化用です。

```sh
node scripts/unpack-world-glbs.mjs out/world-editable
blender -b --python-exit-code 1 --python scripts/road-detail.py -- \
  --input data/road-detail.osm.odbl.json.gz --region data/gyeongju-scene.json.gz \
  --gampo data/gampo-dsm.json.gz --terrain-assets out/world-editable --out out/roads
# 上記 gltfpack コマンドで新 GLB を作り、その後統合版も再生成します。
node scripts/unpack-world-glbs.mjs out/world-editable
blender -b --python-exit-code 1 --python scripts/assemble-world.blender.py -- out/world-editable out/gyeongju-world.blend
blender -b --python-exit-code 1 --python scripts/check-road-ground-fit.py -- out/gyeongju-world.blend
```

最終検査では106,565点中154点（0.15%）が地表より4cm以上低く、従来は73,445点中3,364点（4.58%）でした。分割で標本数が変わるため、割合と最大値を比較しています。最大埋没は72.29mから0.63mに減少しました。甘浦の境界や地形の急変箇所には小さな交差が残る場合があります。
