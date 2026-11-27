# GLBの見た目を変えないレンダリング最適化

[原文](STATIC-GLB-OPTIMIZATION.ko.md) · [English](STATIC-GLB-OPTIMIZATION.en.md) · 日本語

地形、建物、道路などの静的GLBは、シーンが動いても内部変換がフレームごとに変わるわけではない。モデルの最上位ノードと親のワールド行列が前フレームと同じ場合、全子孫ノードのワールド行列の再計算を省く。上位の変換やモデル自体の位置・回転・スケールが変われば、即座に再計算する。可視性、マテリアル、明暗、影はそのまま。カメラ、海のアニメーション、移動するドラケン車両、ボーンやアニメーションを持つモデルは対象外。形状、材質、テクスチャ、認証ポリシーも変更しない。

### 再現手順

通常の開発ビルドは `npm run build`、単体テストは `node --test tests/static-glb-transforms.test.mts`。以下の計測用ビルドではブラウザー関数を一時的に追加する。別のワークツリーで実行し、公開しないこと。

```sh
mkdir -p out
cp src/main.ts out/production-main.ts
trap 'cp out/production-main.ts src/main.ts' EXIT
python scripts/instrument-static-glb-test.py --baseline
npm run build
mv dist out/baseline
cp out/production-main.ts src/main.ts
python scripts/instrument-static-glb-test.py
npm run build
mv dist out/optimized
CHROMIUM=/path/to/chromium SHOT_DIR=out/evidence node tests/browser-static-transform.ts
python scripts/compare-static-glb-scenes.py
```

実際のChromium + SwiftShaderを1280×850で動かし、両ビルドのモデルのバイト列と、時刻・カメラを固定したシーンを比較する。ウォームアップ後にワールド行列を80回ずつ3セット更新した。行列乗算はThree.jsの実呼び出し数、CPU時間はワールド行列を巡回する処理のみを示す。各視点で計測後、別のWebGLレンダーとキャンバスキャプチャーでドローコール・三角形・画素を確認した。フレーム制限、GPUの完了待ち、ブラウザー全体の速度は含まないため、FPSではない。

### 計測結果

| 視点 | 80回更新時のワールド行列乗算 | 乗算の削減率 | 行列処理CPU時間の中央値 | ドローコール / 三角形（同一） | 異なる画素 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 慶州全域 | 110,880 → 1,520 | 98.63% | 10.6 → 0.5ms | 1,241 / 1,522,535 | 0 |
| 吐含山 | 111,760 → 2,400 | 97.85% | 11.1 → 0.3ms | 28 / 1,173,917 | 0 |
| 瞻星台 | 112,400 → 3,040 | 97.30% | 16.1 → 0.4ms | 207 / 1,016,861 | 0 |

980×850のキャンバスから得たPNGは3組すべてバイト単位で一致した。比較ビルド内のGLB 23個（合計15,525,480バイト）もバイト単位で一致した。表示される三角形数・ドローコール・ダウンロード容量を減らしたのではなく、同一画面に不要なCPU処理を取り除いた変更である。

[最適化した全域画面](../renders/static-glb-optimized-overview.png) · [前後のPNGハッシュ](../renders/static-glb-pairs.sha256) · [計測の生データ](../renders/static-glb-measurements.json)
