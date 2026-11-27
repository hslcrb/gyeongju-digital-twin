# 慶州デジタルツイン開発：斜めエッジ補整と動きの残像

[原文](SPATIAL-AA.ko.md) · [English](SPATIAL-AA.en.md) · 日本語

![現在フレーム補整とTAA・アップスケーラーのデータ経路](diagrams/SPATIAL-AA-PIPELINE.svg)

## 方針

標準はネイティブMSAAのまま。`?aa=edge` のときだけ**現在フレームの空間エッジ補整**が有効です。解像度、最大DPR 1.65、カメラ投影、深度、地形・建物、天気、UIは変更しません。市街の最終色を小さな境界で整える実験で、FXAA/TAA/FSR/DLSSやフレーム生成ではありません。

既定フレームバッファに元シーンを描いてから、[Three.js r180のFramebufferTexture](https://github.com/mrdoob/three.js/blob/r180/src/textures/FramebufferTexture.js)で複製します。既存の色管理とMSAA解決後で、ネイティブ表示座標に合うためsRGB変換やトーンマッピングは再適用しません。画面上の三角形一枚が色を出し、CSS・HTMLは従来どおりブラウザーで別に合成します。

## 適用条件と除外

1. 中央と上下左右の輝度範囲を見ます。低コントラスト、ほぼ無彩色の境界、外周1ピクセルはそのままです。
2. 横と縦の勾配優勢を比較。軸に沿う線や反対方向の変化が対称な細字・細線は通し、斜め候補だけ四隅を追加して輪郭を確かめます。
3. 明確な斜めで接線方向両側最大0.69デバイスピクセルをサンプルします。二点とも中央より急に明暗が変わるなら細線や角を背景に混ぜる恐れがあり、適用しません。他も中心値を保つ部分ブレンドだけ。低コントラストや細い直線を消したり、鮮鋭化の輪を出したりしないことが目的です。
4. 過去画像・行列、ジッター、速度バッファ、拡大、再構成履歴はありません。同じ現在画面は履歴順に依存しません。波や物体が動いてもこのフィルターでは残像を作りませんが、モデルの見かけの引きずり、フレームちらつき、モニター応答は別です。

既定でないバッファ、scissor、部分viewport、XRでは元の描画を維持。185万デバイス画素を超えると複製テクスチャを確保しません（4 B/pxで約7.40 MB、キャンバスとドライバー内部は別）。複製失敗は描画済みフレームを残し、合成例外時はネイティブで再描画します。失敗したコンテキストはネイティブのまま、WebGL復元時に再検査します。

## 技法の比較

| 方式 | 入出力 | 残像・細線 | 慶州ウェブでの適用 |
| --- | --- | --- | --- |
| ネイティブMSAA | 画素内の複数カバレッジ、同解像度 | 履歴残像なし。シェーダーや一部テクスチャのちらつきは残る。 | 標準。機器・ドライバーでサンプル数差。 |
| [FXAA原理とThree.js参照](https://github.com/mrdoob/three.js/blob/r180/examples/jsm/shaders/FXAAShader.js) | 現在色のエッジ推定と補間、同解像度 | ジャギーを減らすが細線・小文字もぼけ得る。 | 現在色のみという考え方を参照し、FXAAコードは実行しない。 |
| [Intel CMAA2](https://github.com/GameTechDev/CMAA2) | 一枚の色でパターンを判断し選択的に置換 | 全エッジを一律にぼかさない条件が重要。 | D3D計算シェーダーの参照実装は移植しない。 |
| [TAAとThree.js蓄積例](https://github.com/mrdoob/three.js/blob/r180/examples/jsm/postprocessing/TAARenderPass.js) | 複数のサブピクセルと履歴。一般に速度・深度で過去色を再投影。 | 他の面へ移る画素で残像。単純平均は固定視点向けで、水や列車のリアルタイムTAAではない。 | 未導入。 |
| [AMD FSR 1](https://gpuopen.com/fidelityfx-superresolution/) | 現在の低解像度AA色→空間拡大EASU→鮮鋭化RCAS | 時間残像はないがサブピクセルを常に復元できない。 | 拡大・鮮鋭化なし。 |
| [AMD FSR 2](https://gpuopen.com/manuals/fsr_sdk/techniques/super-resolution-temporal/) | 現在の低解像色・深度・動き、履歴、任意の反応マスクと露出→目標解像度 | 遮蔽解除や速度のない波・透明材に履歴が残り得る。 | 未実装、必要バッファなし。 |
| [NVIDIA DLSS Super Resolution / DLAA](https://github.com/NVIDIA-RTX/Streamline/blob/main/docs/ProgrammingGuideDLSS.md) | 専用SDK、現在色・深度・モーション・ジッター・露出。DLAAは空間縮小なしのAA。 | 互換SDK、ランタイム、GPU配備が必要。 | 未実装。「DLAS」は不明で同一視しない。 |
| [Intel XeSS Super Resolution](https://github.com/intel/xess/blob/main/doc/xess_sr_developer_guide_english.md) | SDKが時間情報、速度・深度を扱い目標解像度へ。 | 動き・深度・ジッターの整合が重要。SDKはWebGL 2フィルターと別。 | 未実装。 |
| [Epic TSR](https://dev.epicgames.com/documentation/en-us/unreal-engine/temporal-super-resolution-in-unreal-engine) | 履歴再投影・棄却、選択的な高サンプル | 透明材・高周波変化に履歴を使い過ぎない。 | 将来研究。 |

時間方式にはカメラ・物体変換が一致する速度パス、深度境界での履歴棄却、視点飛び・レイヤー切替・可変解像度での破棄、波・植生・街灯の反応マスクが必要です。一つでも未検証なら動きの多い場所は空間方式を維持し、SDKを別名にしたり未対応機能を約束したりしません。

## 測定

Chromium WebGL 2／SwiftShaderの色バッファを直接比較しました。同シーンに斜線、細い平行線、固定DOM標識、動く物体を置きました。CSSは288 × 196。各モードのバッファの線形寸法4倍を描き、面積平均縮小したものを参照とし、画素ごとの最大RGBチャンネル誤差の平均を示します。

| 端末DPR | 実バッファ | MSAAサンプル | Native→Edge参照誤差 | 過去順序を変えた同じ現状態 | 近似中央値 |
| --- | --- | --- | --- | --- | --- |
| 1 | 288 × 196 | 4 | 0.3474→0.2963（−14.7%） | 3組で差分画素0 | 0.1→0.2 ms／0.1→0.1 ms |
| 2 | 475 × 323（DPR上限1.65） | 4 | 0.4173→0.3903（−6.5%） | 3組で差分画素0 | 0.1→0.1 ms |

ウォームアップ後25組を交互に実行し、`renderer.render()` から `gl.finish()` までを測定。タイマー精度、範囲の重なり、小画面のため速度向上やFPSとは解釈しません。既存15ドローに任意の合成1回を加えるだけで、復旧以外は再描画しません。投影行列、DOM標識の文、位置、寸法は同じです。軸沿い細標識の中央312 px・924 px、均一背景182 px・529 pxはそれぞれ一致。複製を強制失敗させても画素差0、`WEBGL_lose_context` による実喪失と復元後の再有効化も確認しました。他解像度、機器、遠景テクスチャでは差があり、高解像参照との画素分布差から最大誤差が増える点もありました。DPR1の8ビット最大誤差は例として56→61です。

| DPR1静止 | DPR2（1.65上限）移動 |
| --- | --- |
| [既存](../renders/spatial-aa-dpr1-native.png) · [補整](../renders/spatial-aa-dpr1-edge.png) | [既存](../renders/spatial-aa-dpr2-motionNative.png) · [補整](../renders/spatial-aa-dpr2-motionEdge.png) |

[生の測定値](measurements/spatial-aa-measurements.json) · 再現：

```sh
node --test tests/spatial-aa.test.mjs
CHROMIUM=/path/to/chromium SPATIAL_AA_CAPTURE_DIR=/tmp/spatial-aa node tests/measure-spatial-aa.ts
```
