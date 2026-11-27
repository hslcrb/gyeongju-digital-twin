# Chromium 検証コードの TypeScript 移行

[原文](BROWSER-TYPESCRIPT.ko.md) · [English](BROWSER-TYPESCRIPT.en.md) · 日本語

ブラウザー用ランナーと測定コード55本を TypeScript に移行しました。7つの WebGL 検証 HTML はファイル名と既存クエリを維持し、各インラインモジュールのみを TypeScript の別ファイルに分離しました。ビューアーのモデルや UI は変更対象外です。文書内の実行パスは移行後の .ts に更新しています。

- Playwright には playwright-core の Browser/Page/CDPSession の型を使用しています。既存の環境変数でブラウザーパッケージの実装を切り替えられます。Chromium のパスには CHROMIUM または各ランナーが従来使う CHROMIUM_BIN を指定します。
- Chromium DevTools を直接操作する検証には共通 WebSocket トランスポートを用意し、JSON の境界でイベントとスクリーンショットの構造を確認します。評価結果の型は呼び出し側で指定し、自分が管理する WebGL fixture は対応する TypeScript 関数の戻り値型を使います。数値比較、ブラウザー上のクリック条件、ローカルモデルの要件はそのままです。
- TypeScript は Node.js 24 以降で直接実行します。ブラウザー用 HTML は外部 TypeScript ファイルを変換できる Vite で配信します。ブラウザー検証用の設定はアプリの型検査とは別に実行します。
- ブラウザー内で実行する DevTools 評価式は、プロトコルに渡す文字列です。HTML に実行可能なインライン JavaScript モジュールを隠したり、型検査を無効化したりしたものではありません。GLSL と import map も JavaScript の移行対象外です。
- 森林比較に使う旧リリースのソースと一部の証明データは検証者が用意するため、本番ビルドには含めていません。実機や Cloudflare 本番環境で全ハーネスを再実行したという意味ではありません。

## 再現と確認

    npx tsc -p tsconfig.browser.json
    CHROMIUM=/path/to/chromium node tests/measure-spatial-aa.ts
    GJ_DOCK_URL=http://127.0.0.1:5202/ CHROMIUM=/path/to/chromium node scripts/smoke-mobile-dock.ts

- TypeScript 5.9 の strict/noEmit 検査はエラーなしで完了しました。型検査を抑止するコメントで問題を隠していません。
- 分離した空間 AA の TypeScript fixture を Chromium SwiftShader の DPR 1 と 2 で実行しました。平坦な画像のコピー、クロマエッジ、リサイズ、WebGL コンテキスト復旧を確認しました。
- ローカル本番ビルドのモバイルドックは縦 390×844 と横 844×390 で、実タッチスワイプと場所・飛行・歩行の切り替え、Chrome の safe-area、デスクトップ 1280×800 のサイドバー検証に合格しました。
