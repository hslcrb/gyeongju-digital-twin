# 植生 LOD：その場で見回す際の距離計算を省く

カメラの位置が同じで向きだけが変わった場合でも、一部の森林では画面外判定をするため距離に応じた切り替え値まで再計算していた。現在はカメラ位置が変わったときだけ植生の距離別の切り替えを更新し、向きだけが変わったときは画面内外の判定だけを行う。画面に一つだけ残りインスタンスのバッチが解ける場合は、元の個別メッシュに戻る。

カメラを移動する際も、距離の二乗で判定できる区間では平方根を計算しない。近距離と遠距離のモデルが混ざる区間、または徐々に消える区間では、従来と同じ距離と補間式を使う。樹木の数や位置、遠景のシルエット、マテリアル、視野、影の設定は変更していない。

## 実際の GLB と Chromium WebGL による検証

普門の森、五陵、皇城公園、北川の草花の GLB を、モバイル 390×300 とデスクトップ 900×520 で実際に描画した。各アセットで回転・移動をそれぞれ6回比較した。**どの比較でも変化したピクセルは0で、描画呼び出しと三角形数も同じ**だった。

| アセット | その場での回転時に行われたタイル距離計算の合計（前 → 後） | 移動フレームでの平方根呼び出し合計（前 → 後） |
|---|---:|---:|
| 普門の森 | 96 → 0 | 186 → 96 |
| 五陵 | 480 → 0 | 540 → 66 |
| 皇城公園 | 444 → 0 | 504 → 84 |
| 北川の草花 | 0 → 0 | 642 → 60 |
| 合計 | **1,020 → 0** | **1,872 → 306** |

検証した北川のシーンには回転中に検査するインスタンスのバッチがなく、以前も位置が同じなら計算しなかった。平方根は LOD 更新の区間で計測しており、一部の画面外判定処理も含む。テストで呼び出しが約84%減ったという数値であり、FPS、CPU の消費電力、全シーンのすべての経路での改善率ではない。

[計測値](measurements/paired-distance-measurement.json) · [普門 390px 変更前](../renders/paired-distance-bomun-390-before.jpg) · [変更後](../renders/paired-distance-bomun-390-after.jpg) · [900px 変更前](../renders/paired-distance-bomun-900-before.jpg) · [変更後](../renders/paired-distance-bomun-900-after.jpg)

```sh
node --test tests/paired-distance-threshold.test.mts
# 変更前の src/paired-model-lod.ts を proof/baseline.ts にコピー。
# 照合用のハッシュは計測 JSON の baselineSrcSHA256。
CHROMIUM=chromium PLAYWRIGHT_REQUIRE=playwright-core STATIC_BATCH_FS="$(realpath assets)" PROOF_IMAGE_DIR=/tmp/paired-proof node tests/measure-paired-distance.mts
```

比較するには、変更前の `src/paired-model-lod.ts` を `proof/baseline.ts` にコピーする。ファイル照合用のハッシュは計測 JSON の `baselineSrcSHA256` に記載している。
