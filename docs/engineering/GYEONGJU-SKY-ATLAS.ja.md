# 慶州の自然システム：予報で変わる空

[原文](GYEONGJU-SKY-ATLAS.ko.md) · [English](GYEONGJU-SKY-ATLAS.en.md) · 日本語

慶州中心（北緯35.837°、東経129.210°）の**時間別予報**を読み、アクセス時刻に合う空を同じ3Dシーンで自動選択します。メイン画面に天気バナーや時刻操作パネルは増やしません。必要な場合は既存の**資料とモデル範囲 → 空のプレビュー**で日時の調整やマジックアワーを確認できます。

## 慶州の予報からシーンへ

1. Cloudflare Pages の同一オリジン `/api/weather` が [Open-Meteo Forecast API](https://open-meteo.com/en/docs) から4日分の毎時 WMO 天気コード、雲量、視程、降水を取得します。プロジェクトの固定地点を使い、利用者の位置は求めません。上流キャッシュとブラウザーの再確認はいずれも45分です。外部取得に失敗すれば直近の有効予報、なければ季節・時刻による計算に切り替わります。[無料・非商用 API の条件](https://open-meteo.com/en/terms)と出典は文書・サイトに表示します。
2. 太陽の高度・方位、夕方の地平線色、星の高度・方位は**日付と慶州の座標**から都度計算します。固定 CSS 夜間フィルターではありません。マジックアワーは現地の日没計算の約9分前です。地形に太陽が隠れる厳密な瞬間、月、実測雲位置は予測しません。
3. **快晴・部分的な雲・曇り・霧・雨・雪・マジックアワー・夜**を予報で選びます。各系統に太陽高度・散乱・回転・雲量・色合いが異なる12プリセットがあり、日付によって同系統内でも切り替わります。視程と降水は霧と外装の粗さに反映し、雲が多いほど星明かりを抑えます。雨や雪の粒と積もり方は未実装です。

## 96の Blender ワールドと実レンダー

- [編集可能な Blender ワールドライブラリー](../../models/gyeongju-weather-worlds.blend)：8系統×12シーン、計96。パノラマ4枚を内蔵し、名前は `clear-01` や `golden-12` などです。共通カタログを Blender の Nishita・写真ノードにつなぎ、ウェブは Three.js で対応値を使います。Blender のピクセルをそのまま再生する方式ではありません。
- [快晴12種・マジックアワー12種の実 Cycles レンダー](../renders/sky-atlas-clear-golden.jpg) · [残り72種の実 Cycles レンダー](../renders/sky-atlas-weather.jpg)。
- 撮影パノラマ：[快晴](https://polyhaven.com/a/kloofendal_43d_clear_puresky)、[部分的な雲](https://polyhaven.com/a/kloofendal_48d_partly_cloudy_puresky)、[曇り](https://polyhaven.com/a/kloofendal_overcast_puresky)、[夜](https://polyhaven.com/a/moonless_golf)。Greg Zaal・Jarod Guest / Poly Haven CC0。実写の空ですが慶州撮影ではありません。夜の撮影素材は星が見えないほどぼかし、天頂色のみを採り、星位置は慶州向けに計算します。[共通プリセット](../../src/gyeongju-sky-presets.json)で回転と正規化を再現します。

```sh
python scripts/sky-presets.py
blender -b --python-exit-code 1 -P scripts/build-gyeongju-sky-lab.py -- out/sky-lab --render
node --test tests/street-astronomy.test.mts tests/street-weather.test.mts
npm run build
```

## レンダー一覧

![快晴12種とマジックアワー12種を比較した実 Blender レンダー](../renders/sky-atlas-clear-golden.jpg)

![部分雲、曇り、霧、雨、雪、夜を各12種比較した実 Blender レンダー](../renders/sky-atlas-weather.jpg)

## 同じ夜の霧・雨・雪を区別

夜の天体計算と夜間プリセットは維持します。従来は降水・視程によらず夜がほぼ同じ明るさでした。同じ雲量でも WMO コード・降水・視程が地平線散乱・星光減衰・選択地点の空気の奥行きを変えます。天体の方位・時刻、96プリセット、雲の回転、既存地形は維持します。薄明時に徐々に作用し、全域カメラの近距離霧の既存上限も維持します。実測視程やリアルタイムの星の遮蔽を検証したものではなく、雨雪粒子・積雪も追加しません。

11月26日22:00 KST、同一カメラ、夜11番に固定し、雲量4%で快晴・濃霧・強い雨・雪の応答を入力しました。900・390px の実 Chromium で星の透過係数は **1.000 / 0.037 / 0.240 / 0.747**。地表付近の霧値も異なりました。900px 快晴夜の検査範囲（600×650）は変更前後で**変化0ピクセル**。濃霧・雨・雪はそれぞれ別のピクセル変化が出ました。以下は実観測でなく回帰検査入力です。

![同じカメラ・日時で4予報を比較した実 Chromium の夜空](../renders/night-weather-browser-comparison.jpg)

[Blender の光学比較原本](../../models/gyeongju-night-optical-lab.blend)にも夜11番から複製した編集用4シーンがあります。光学係数はウェブから書き出した同じ例です。Cycles は空の材質を確認するもので、実時間計算の天体位置や地点の霧はこの比較ファイルの機能ではありません。既存96プリセット原本は変更していません。

![実 Blender Cycles の4シーンによる夜光比較](../renders/night-weather-blender-comparison.jpg)

```sh
mkdir -p out
node scripts/export-night-optics.mjs > out/night-optics.json
blender -b --python-exit-code 1 -P scripts/build-night-optical-lab.blender.py -- models/gyeongju-weather-worlds.blend out/night-optics.json out/gyeongju-night-optical-lab.blend --render
node --test tests/night-weather-optics.test.mts tests/street-weather.test.mts tests/street-astronomy.test.mts
npm run build
# Playwright と Chromium を導入した環境での実レンダー検証
node tests/browser-night-weather.ts
```
