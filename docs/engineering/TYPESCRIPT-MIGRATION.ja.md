# v0.2.0：厳格な TypeScript 移行と性能検証

アプリのソースと Pages 関数にはプロジェクト独自の JavaScript はない。`v0.2.0` ではさらに、ビルド検証、オフラインの地形・GLB ツール、テストを、動作の検証を伴って移行した。未検証のレガシーコードの拡張子だけを変えたり、`@ts-nocheck` で問題を隠したりしていない。

| 基準コミットから移行したプロジェクト独自の JavaScript ソース | 件数 |
| --- | ---: |
| Vite のビルド検証条件20、地形抽出28、その他のオフラインツール76 | 124 |
| Node のテストファイル | 98 |
| ブラウザ実行・計測ツール | 55 |
| WebGL 比較シーンの JavaScript | 4 |
| **移行済みの JavaScript ソース** | **281** |

別途、HTML 内のインラインモジュール7個を型付きモジュールに分離した。未移行の既存互換コードは、**スクリプト22個、テスト・補助ツール108個**で、残っているテストも引き続き実行する。Basis Transcoder の配布物と Vite が生成するブラウザ用 JavaScript は、プロジェクトが編集するソースではないため移行対象外である。関連する原本と再利用条件は[データ出典](../data/DATA-PROVENANCE.ko.md)を参照。

```mermaid
flowchart LR
  A["アプリと Pages 関数"] --> E["strict 型検査"]
  B["Vite とジオメトリツール"] --> E
  C["Node テストとブラウザ計測"] --> E
  E --> F["実際の GLB と従来の出力を比較して回帰を検証"]
  F --> G["Vite の本番ビルドとリリース"]
  D["残っている .mjs テスト"] --> F
```

## 実行方法と検証範囲

**Node.js 22.18 以上**と、ロックされた npm 依存関係を使用する。Node が型注釈を除去して実行することと、TypeScript が型を検査することは別である。プロジェクトでは先に `npm run typecheck` で検査する。テストとオフラインツールには、実行時の変換なしで解釈できる TypeScript 構文のみを使う。

```bash
npm ci
npm run typecheck
npm test
npm run build
```

- Vite の検証ツールだけを変えた隔離ビルドでは、共通の成果物**196点**のバイトが一致した。その後の最適化で変わる最終メインバンドルまで一致するという意味ではない。
- 地形抽出ツール28個、検査・サンプリングツール37個、その他の抽出ツール5個の結果を従来のツールと比較した。Meshopt のパッキング手法20個は、種類ごとの固定検証入力と一部の実アセットで試した。このリリースで公開施設・検証用の GLB や Blender メッシュは置き換えていない。
- ブラウザコードの移行後、任意のアンチエイリアスとモバイルメニューを実際の Chromium で個別に再確認した。すべての任意ブラウザテストを一括で再実行したわけではない。
- 最適化の比較は[植生 LOD](PAIRED-LOD-DISTANCES.ja.md)と[場所メニューの性能](PLACE-MENU-PERFORMANCE.ko.md)に分けている。画面が同じだったか、どの処理が減ったか、計測から何を主張できないかを各文書で確認できる。

[韓国語の開発記録](../devlog/DEVLOG.ko.md) · [ブラウザ検証コードの移行方法](BROWSER-TYPESCRIPT.ko.md) · [オフラインツール](STANDALONE-TOOLS-TYPESCRIPT.ko.md) · [静止画ギャラリー](../photo-gallery/STILL-PHOTO-GALLERY.ko.md)

## 2026-11-27★ · 追加で40ファイルを移行
上の表はv0.2.0公開時点の記録である。その後、[Blender再組み立て7件](https://github.com/hslcrb/gyeongju-digital-twin/pull/133)、[計測・検証9件](https://github.com/hslcrb/gyeongju-digital-twin/pull/134)、[地形・施設・車両の検証24件](https://github.com/hslcrb/gyeongju-digital-twin/pull/135)を厳格な型検査に加えた。同じ集計基準で移行済みは **411件中321件**。残る自前JavaScriptは**90件**（ツール6件、テストと補助コード84件）。外部のBasisトランスコーダーは原本のまま別扱いとする。[残りのファイル一覧](measurements/remaining-javascript.tsv)。

Nodeの統合テスト **561/561** と、既存設定によるVite本番用バンドルの生成を確認した。結果の同一性を確認した5件の性能改善と計測の範囲は[開発記録](../devlog/DEVLOG.ja.md)に記載した。ページ全体の速度や実機FPSに換算しない。
