# 羅井ゴウンモレ海水浴場のオートキャンプ場：区画

[原文](NAJEONG-CAMPGROUNDS.ko.md) · [English](NAJEONG-CAMPGROUNDS.en.md) · 日本語

甘浦邑・東海岸路1976、羅井の砂浜のすぐ内陸側にある約192 × 20 mのキャンプ場舗装を再現しました。北の補助列と南の2列の区画、入口のブロック、舗装上のクジラ、円形や縞模様は、Blender で編集できるメッシュです。既存の海浜、水面、樹木、道路のファイルは変更していません。

![海側を向いてキャンプ場の舗装と区画を見た Blender Cycles レンダリング](../../renders/najeong-campgrounds-overview.jpg)
![キャンプ場南側の舗装を確認する Blender Cycles レンダリング](../../renders/najeong-campgrounds-arrival.jpg)

- [運営機関の施設配置図](https://njcamping.or.kr/camping_facility/facility_map.php)で、舗装の内側にA・B列があり、海辺の遊歩道・駐車場・案内所とは分かれていることを確認しました。[公開航空画像](https://www.google.com/maps/@35.78331088283695,129.49072390794754,18z/data=!3m1!1e3)で地理座標を対応づけた複数の観測点を使い、舗装の輪郭と南側のクジラの位置を合わせました。色付きの模様は現地で見える特徴を参考に簡略化した新規メッシュです。配置図や航空画像、元のテクスチャはリポジトリにも GLB にも含めていません。
- 配信用と同じ `Terrain_GampoNature_남부` の三角形を使い、地面と塗装の頂点の高さをそれぞれ合わせました。樹木と西側の進入路に触れないよう、画像で見分けられる舗装の内側に敷地の境界を揃えました。実測図面、運営者の予約用区画図、実際の仕上げ材を代替するものではありません。車両、利用客、屋内、電気設備、遮断機は含めていません。
- 案内所は、現地調査の代わりに公開写真を基に作成した別のアセットです。区画のモデルだけでは案内所と道路の離隔を確認できません。両者の衝突は別に検査します。

## 再現手順

```bash
WORLD_ASSETS="$(pwd)/assets/" node scripts/sample-najeong-campgrounds.ts scripts/najeong-camp-plan.json /tmp/najeong-campgrounds-context.json
blender -b --python scripts/build-najeong-campgrounds.py -- /tmp/najeong-campgrounds-context.json /tmp/najeong-campgrounds
npx --no-install gltfpack -i /tmp/najeong-campgrounds/najeong-campgrounds-raw.glb -o /tmp/najeong-campgrounds/najeong-campgrounds-city.glb -cc -kn -ke -vpf -vn 12
node scripts/verify-najeong-campgrounds.mts "$(pwd)/assets" assets/najeong-campgrounds-city.glb data/najeong-campgrounds-metrics.json --require-complete-roads
```

ローカルの道路アセット4点は main の Git blob と一致しました。道路三角形24,000枚との比較で重複は0件、実際の圧縮GLBの4,391頂点の高さは既存地形より約4.2–8.2 cm上で、砂浜と草の境界との重複も0件でした。残りの道路アセットを含まないローカル結果は本番検査を代替しません。`--require-complete-roads` を使う完全検査では、欠落または交差があれば失敗します。
