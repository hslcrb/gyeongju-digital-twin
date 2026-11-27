# 甘浦公設市場の看板とひさしのメッシュ破損を修正

[原文](GAMPO-MARKET-MESH-PRECISION.ko.md) · [English](GAMPO-MARKET-MESH-PRECISION.en.md) · 日本語

甘浦公設市場の青い看板で白文字がばらばらになり、ひさしや窓枠も裂けて見える不具合を修正した。実際のウェブビューアで、同じ座標・構図から確認した。

| Chromium SwiftShader | 修正前 | 修正後 |
| --- | --- | --- |
| 1,280px | [正面](../../renders/gampo-market-base-1280.jpg) | [正面](../../renders/gampo-market-candidate-1280.jpg) |
| 390px | [正面](../../renders/gampo-market-base-390.jpg) | [正面](../../renders/gampo-market-candidate-390.jpg) |

## 原因と対策

- 看板はワールド原点から東へ約26.28 kmにある。以前のGLBは、km単位のワールド座標にMeshoptの浮動小数点量子化を適用していた。Blender原本では約26 mm厚の最初の文字が、GLBの復号後に前後1.719 mに変形し、板を突き抜けた。同じ現象は、細いひさしの帯と窓枠にも再現した。調査範囲（約43 × 68 m）の甘浦ベースGLBに、重なる壁や屋根のメッシュはなかった。
- 市場GLBの頂点だけをアンカー相対の**m**単位に移して、位置を16ビット浮動小数点で圧縮した。ルートには既存のアンカーと倍率0.001を記録した。配布ファイルは220,516バイト（従来132,608バイト）。Meshopt、全ノード名、ワールド座標、地形と道路は維持した。最初の文字は約26 mm厚に戻り、6文字すべてが板の前に正しく分離した。
- [慶州市の伝統市場写真](https://www.gyeongju.go.kr/design/tour2019/img/sub/tradiMarket5.jpg)に合わせ、中央の白い屋根の張り出しを看板の上・背面に移し、文字が実際に隠れていた部分も修正した。市場内部や店舗は創作していない。入口は外部のひさしと奥まった不透明な遮蔽板で表現した。実測した建物寸法ではない。
- 独立した回帰テストでは、旧GLBは文字の厚みチェックに失敗、新GLBは通過した。既存の地形接合・遮蔽・アスファルトの検証も通り、Blender原本を開き直して外装メッシュ31個を確認した。ブラウザー画像は既存アプリで甘浦の地形・市場・龍昇広場・Barada・甘浦邑事務所の応答を提供し、市場GLBだけを差し替えた局所比較であり、全体の運用検証ではない。画面では邑事務所の既存代替面10枚と、龍昇・Baradaの地形接合が維持された。
- 周辺の配信GLBの構造も確認した。甘浦邑事務所、龍窟、灯台などは市場と同じワールド単位の量子化を使っていなかった。広域の甘浦地形と海岸には独自の道路・所有権検証があるため、今回は再圧縮しなかった。

## 再生成

```sh
node scripts/sample-gampo-public-market.ts out/gampo-market-terrain.json
blender -b --python-exit-code 1 --python scripts/build-gampo-public-market.py -- out/gampo-market-terrain.json out/gampo-market --mesh-only
node scripts/pack-gampo-market-local.mts out/gampo-market/gampo-public-market-exterior-raw.glb out/gampo-market/gampo-public-market-placement.json assets/gampo-public-market-exterior-city.glb
node --test tests/gampo-public-market.test.mjs tests/gampo-market-world-precision.test.mts
```
