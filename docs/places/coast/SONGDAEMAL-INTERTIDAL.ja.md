# 甘浦ソンデマル：岩礁とうねりが出会う水際

## 甘浦で確認した場所

[慶州市の2025年7月の甘浦港現地案内](https://gyeongju.go.kr/tour/page.do?mnu_uid=4701)にある[水際からの写真](https://gyeongju.go.kr/design/tour2019/img/sub/tMonth_2025/202507-13.jpg)と[上からの写真](https://gyeongju.go.kr/design/tour2019/img/sub/tMonth_2025/202507-14.jpg)を比較しました。同じソンデマルの岬で、赤褐色や灰褐色の岩、密な縦方向の筋、低く切り立った板状の面と、青緑色の水際の違いを確認しました。写真ごとの潮位、風、水深、水際で撮影した近接写真の正確な方位はわかりません。公開写真の背景、人物、色をテクスチャに転用していません。

[慶州市の海パランキル案内](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4742)もソンデマルを、灯台と多くの磯が並ぶ甘浦側の岬と紹介しています。既存のチョクサ北側モデルには海水から離れた乾いた岩のまとまりが三つあり、五柳コアラ・全村松林・羅井の砂浜とは別です。陽南の邑川・冠城を甘浦の代替としていません。写真に写る旧水族館の人工壁、出入りの動線、灯台の建物には手を加えていません。

`data/songdaemal-lighthouse-exterior.json` に記録済みの公開航空画像由来の四つの輪郭と、[OpenStreetMapの海岸線 way 576409430](https://www.openstreetmap.org/way/576409430)（© [OpenStreetMap contributors / ODbL](https://www.openstreetmap.org/copyright)）を維持しました。地表の高さと水を描画する範囲は概略データではなく、実際に画面に読み込まれる `assets/gampo.glb` のDSMと海面メッシュから取得しました。東経129.511…°、北緯35.806…°付近の岬の一部です。岩を一つずつ測量しておらず、写真から確定した輪郭の外に岩礁を増やしていません。

## 岩盤と水のメッシュ

数色で塗り分けた広い面と19個の四角い断片を、Blenderの閉じた岩盤メッシュ四つに置き換えました。0.47 mの格子で輪郭を変えず、その内側だけを細分しました。斜めの筋、深さの異なる側溝、低い稜線、海水が出入りする側面に変化をつけました。岩の色は頂点に持たせ、Blenderとウェブで同一の原本を使います。試作で上面と同じ解像度を底面にも重複して使っていた箇所は、**低い底部の縁を接続するだけ**に整理し、外から見えるディテールは残しました。

水の接触層は別の海ではありません。既存の甘浦海面ポリゴン内に限って描画する薄いメッシュです。三つの岩盤領域の外縁から17 m以内で、距離に応じて色と透明度を変えます。配布モデルは岩盤四つと接触層一つだけで、森林・灯台・道路・別の水や外部画像は含みません。水の頂点にかかるうねり、波向き、泡、日付に応じた光は既存の `east-sea.ts` の時計と共有します。遅れて現れる泡や引き波の泡は岩に沿って一時的に見え、高い部分は明るい乾いた色にしています。試作の接触層は表示高さ0.30 mで低い岩を隠しすぎたため0.18 mに下げ、わずかに重なる元の海面より下がってちらつかないよう、下降の上限だけを設けました。潮の観測、砕波の流体解析、水深図、水中岩礁図ではありません。

`scripts/intertidal-rock-kit.py` の `rock()` と `wash()` は甘浦の地名を含まず、投影した輪郭・地形サンプル・海面範囲を引数に取ります。日付に応じた環境を再利用する `src/rock-coast.ts` も地点座標を固定していません。新たな写真と地形資料がある海岸に、岩の形をそのまま複製せず同じ制作方法を適用できます。

甘浦の地形、既存のソンデマルアセット、新しい岩盤（頂点色付きの岩四つと接触水面一つ）がすべてロードされた場合にだけ置き換えます。失敗時は従来の岩盤を表示し、正常に置換しても灯台と遠方の海岸は既存のままです。自由飛行では泡の層を地面として扱わず、岩盤は従来の地表クリアランスと合成します。新しい太陽、カメラ、樹木、時計は配布レイヤーに追加していません。

## 再現手順

```bash
node scripts/unpack-world-glbs.mjs out/songdaemal-reference gampo.glb songdaemal-lighthouse-exterior.glb
BLENDER_VENDOR=/path/to/Blender-Python-compatible-Shapely blender -b -t 4 --python-exit-code 1 \
  --python scripts/build-songdaemal-rock-shore.blender.py -- \
  data/songdaemal-lighthouse-exterior.json out/songdaemal-reference/gampo.glb out/songdaemal
npx --no-install gltfpack -i out/songdaemal/songdaemal-rock-shore.raw.glb \
  -o assets/songdaemal-rock-shore.glb -cc -noq -kn -km -ke -kv
node --test tests/songdaemal-rock-shore.test.mjs
npm run build
CHROMIUM=/path/to/chromium PLAYWRIGHT_REQUIRE=/path/to/playwright-core \
  node tests/browser-songdaemal-rock.ts
```

GLBの位置量子化を強くすると、細い断片の角二つが同一点にまとまる場合がありました。縁が閉じたメッシュを保つため、最終版では位置量子化を無効にし、Meshopt圧縮だけを使用しました。元の `gampo.glb` のSHA-256は `b629580951fd27e6f53b6b5b71df00e354e7f5f2272655dc3fc74e1e55f75226`、変更していない旧・新灯台GLBのSHA-256は `1d4f030a9c503d46b89dafbc180687b7e76a09ff3cafeb55d35276f6ffeef46f` です。

## 検証レンダーと数値

| 比較 | 変更前 | 変更後 |
|---|---|---|
| 同じカメラ・Chromiumデスクトップ | [前](../../renders/songdaemal-rock-web-before.jpg) | [後](../../renders/songdaemal-rock-web-after.jpg) |
| 同じカメラ・Blender Cycles | [前](../../renders/songdaemal-rock-cycles-before.jpg) | [後](../../renders/songdaemal-rock-cycles-after.jpg) |
| モバイル、画面幅390 px |  | [後](../../renders/songdaemal-rock-web-mobile.jpg) |

![ソンデマルの岩と、うねりを共有する水面の接合を検証](../../renders/songdaemal-rock-web-after.jpg)

- 新ファイルは933,316バイトです。Blenderでは外部ライブラリなしで五つのメッシュとして再度開けました。閉じた岩盤四つの元の面数は7,862、2,583、5,815、2,275。水面の三角形2,569枚の中心からレイを飛ばし、すべて実際の甘浦GLBの海面に重なることを確認しました。接触水面用の追加テクスチャ要求は0件です。
- TypeScript、Vite本番バンドル、単体および実GLBの検査3件に合格しました。ローカルのディスク容量の制約から、Viteが公開ファイル全体を複製する代わりに元の公開ファイルを配信しましたが、ビルド設定とコードバンドルは同じです。
- Chromium WebGLでは、甘浦地形がなければ新レイヤーは保留され、新GLBがなければ従来の岩盤が維持されました。正常時は幅850 pxと390 pxで描画し、JavaScript・シェーダーエラーは0件でした。動きを抑える設定ではキャプチャ二枚がバイト単位で一致しました。動きを許可すると、岩と海面の領域で、二つのフレーム間のRGBいずれかの差が3/255を超えた画素はそれぞれ44,520、11,969でした。既存の東海の時計を共有するため、この数値は岩の材質だけの性能測定ではありません。
- Blender Cyclesでは共有する波のシミュレーターを動かさず、静止水の材質を検証しました。最初に利用できないOIDN後処理を指定してエラーになったため、基本の16サンプル設定で前後の画像を再生成しました。

追加検証：接触面でも上位の甘浦の海面と同じ海岸距離ベースの変位を使えるように、頂点色のRチャンネルに同じ範囲の海岸距離を別途記録しました。Gチャンネルの17 mの接触重みは引き続き泡と透明度だけに適用します。接触層を元の海面の外へ広げずに、二枚の水面が別の方向に突き抜ける見え方を減らしました。
