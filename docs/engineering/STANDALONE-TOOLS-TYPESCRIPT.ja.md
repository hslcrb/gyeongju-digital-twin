# オフラインのパッケージ化・検証ツールを TypeScript に移行

[原文](STANDALONE-TOOLS-TYPESCRIPT.ko.md) · [English](STANDALONE-TOOLS-TYPESCRIPT.en.md) · 日本語

各地点の GLB や元データを変更せず、オフラインツール28本を Node で直接実行できる .mts に移しました。色と法線の量子化、パッキング原点、合成条件、検証のしきい値、レポート形式は従来どおりです。Blender 用の Python スクリプトは変更していません。

- **GLB パッカー20本：** 普門の3ツール、奉吉・北川・尺沙・全村・下西・ヨンオルム、甘浦市場、東宮東庭園、冠城、鶏林、断石山、皇城公園、五陵・三陵、西川、横断歩道の塗装、吐含山。
- **検証ツール5本：** 仏国寺の接合部、大陵苑の石垣、皇城現代第1団地、羅井キャンプ場の地面、羅井案内施設と道路の重なり。
- **仏国寺の補助ツール2本：** 原本メッシュのサンプラーと、既存頂点の法線と色だけを修正するパッチャー。既存のメッシュバイト比較を維持します。
- **施設ギャラリー用ランナー1本：** 既存の TypeScript レンダラーを localhost で実行します。HTTP の配信範囲と外部リクエストの遮断は従来どおりです。デフォルトの依存先は宣言済みの playwright-core で、PLAYWRIGHT_REQUIRE で差し替えることもできます。

Node の型消去だけで実行します。トランスパイルやパッキングアルゴリズムの書き直しは行っていません。glb-pack-types.ts は使用する glTF フィールドを宣言します。読み取らないフィールドの解析・再シリアライズ方法は従来どおりです。検証用の Meshopt 開発依存には meshoptimizer 0.22.0 を使いました。

## 検証

- erasableSyntaxOnly を含む strict TypeScript 検査を通過。公式チェックサムを照合した **Node 22.18.0** でパッカー20本と羅井案内施設の検証を実行しました。Node 24 でも同じパッキングテストが通りました。
- 近景・遠景メッシュ、インスタンス、鶏林の材質グループ、一般的な三角形など各ツール向けの入力を旧 JS と比較しました。**20本すべての出力 GLB がバイト単位で一致**し、Meshopt バッファーも再デコードしました。
- 東宮東庭園と甘浦公設市場の実際の Blender 作業原本を再パックし、1,052,204 B と 220,520 B の出力がそれぞれ一致しました。
- 実際の仏国寺入力で、3,506,596 B のパッチ済み GLB とメタデータが一致しました。接合レポート、大陵苑、皇城現代、羅井の2ツールの実出力も、それぞれ旧版とバイト単位で一致しました。
- 実際の Chromium で瞻星台の昼夜ギャラリーを再生成し、JPG 2枚と JSON レポートがすべてバイト単位で一致することを確認しました。全施設の一括レンダーは行っていません。

```sh
npm ci
npm run typecheck
node --test tests/standalone-glb-packs.test.mts
# 比較用の旧チェックアウトには従来の scripts と依存関係が必要です。
LEGACY_PACK_ROOT=/path/to/old/checkout node --test tests/standalone-glb-packs.test.mts
CHROMIUM=/path/to/chromium SHOT_FILTER='^cheomseongdae$' \
  node scripts/render-facility-gallery.mts . /tmp/gallery-preview
```
