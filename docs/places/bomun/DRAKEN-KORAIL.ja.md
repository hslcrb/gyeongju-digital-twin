# 慶州ワールド・ドラーケン：ムグンファ号編成

[原文](DRAKEN-KORAIL.ko.md) · [English](DRAKEN-KORAIL.en.md) · 日本語

ドラーケン上のムグンファ号は、慶州ワールドや KORAIL の実際の提携・運行ではなく、**ファンプロジェクトの仮想乗車**です。原本は8200形電気機関車を着想源にした機関車とムグンファ号の客車モデルです。実車の実測図面ではありません。ウェブでは形状を保ち、シーンに合わせて等倍比で縮小します。以下の長さ・高さはファンモデルの計測値であり、実際の鉄道・アトラクションの設計寸法や互換条件ではありません。

## 実際に使った原本

- [Korail-digital-twin_Mugunghwaho の固定コミット 5d17fcc](https://github.com/hslcrb/Korail-digital-twin_Mugunghwaho/tree/5d17fcc750de13e9c26a41fc16bc542ae1992541) の `models/train.blend` をバイナリで読み、Git blob が `bacee08d79ab3e2dc038bdb2920ea685a7222a8e` であることを確認しました。エバーランド作業で再生成した Blender コンテナーや新造モデルではなく、**原本そのもの**の機関車と客車を開きました。開閉可能な扉の階層、台車、屋根上のパンタグラフ、客席・通路、運転室を保持しました。スタジオ照明、床、カメラ、KORAIL ツインの駅は除外しました。
- [原本 korail.svg](https://github.com/hslcrb/Korail-digital-twin_Mugunghwaho/blob/5d17fcc750de13e9c26a41fc16bc542ae1992541/korail.svg) の Git blob `60ed896f749f9470c108ce0da8714544da3955c0` も照合しました。実際に表示される SVG パスは3つです。二つのグラデーションパスのクリッピング輪郭は表示パスと同じなので、グラデーションや重複定義を除いても形状は変わりません。元のパスと変換を保ち、Blender で面に分割して厚さ5mmの閉メッシュにしました。左右で正しく読めるよう各シルエットを回転。両車両の明色帯に取り付け、車体の曲率に沿って突出量を一定にしました。色はつや消しに近い濃紺 `#102849` のみで、PNG や SVG テクスチャーはありません。
- [エバーランド T エクスプレスの作業記録](https://github.com/hslcrb/everland-resort-digital-twin/blob/main/docs/MUGUNGHWA-T-EXPRESS.ko.md)を原本車両、撮影視点、編成構成の先例として参照しました。T エクスプレスの線形や乗り場をドラーケンの線形と混用していません。

| 項目 | 編集・実行時の基準 |
| --- | --- |
| 機関車／客車ルート | `DrakenLocomotive`／`DrakenCoach` |
| GLB 座標 | メートル、+Y が上、+Z が前、車体中心 XZ 0 |
| Blender 座標 | メートル、+Z が上、−Y が前。比較作業用に客車ルートだけ X +5m に配置。 |
| 最低点 | 元の両車両とも GLB の Y 0.2m。ウェブ走行時の変換でアセットの車高を補正。 |
| 全長 | 連結部を含め、機関車約19.81m、客車約23.57m |
| ロゴ | 各車両の左右に2個ずつ。4個すべて Blender の非多様体エッジは0本。 |
| 圧縮 | Meshopt 単一 GLB、668,880バイト、外部画像リクエストなし |

## 再現

固定コミットから原本2ファイルを取得し、慶州プロジェクトのルートで以下を実行します。ジェネレーターは Git オブジェクトハッシュが異なる場合、ファイルを開く前に失敗します。

```sh
blender -b -t 4 --python-exit-code 1 --python scripts/draken-train.blender.py -- \
  --stock /path/to/upstream/models/train.blend --svg /path/to/upstream/korail.svg --out out/draken
npx --no-install gltfpack -i out/draken/draken-mugunghwaho-raw.glb \
  -o assets/draken-mugunghwaho.glb -cc -vpf -vn 12 -kn -km
blender -b -t 4 --python-exit-code 1 --python scripts/render-draken-train.py -- \
  --stock out/draken/draken-mugunghwaho.blend --out docs/renders/draken-korail-train.jpg
node --test tests/draken-train-asset.test.mts
```

ブラウザーと同じ Three.js Meshopt デコーダーで実際の配布 GLB を開き直しました。両車両のルートが原点、元のメートル寸法を維持、各車体に左右1個ずつのメッシュ、正確な濃紺の不透明材質であることを確認しました。下の画像は同じ車両・ロゴメッシュを Blender で撮影したものです。レールとスタジオ照明は配置の確認用で、GLB には含まれません。

![機関車と客車の明色塗装に濃紺 KORAIL ロゴメッシュを取り付けた検証レンダー](../../renders/draken-korail-train.jpg)
