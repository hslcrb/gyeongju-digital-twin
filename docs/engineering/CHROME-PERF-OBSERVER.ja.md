# 慶州ツインのパフォーマンス観測ツール

[デスクトップ版 Chrome 拡張 ZIP](https://github.com/hslcrb/gyeongju-digital-twin/releases/download/chrome-observer-v1.3.0/gyeongju-chrome-observer.zip) · [ソース](../../tools/chrome-observer/) · [パフォーマンス報告フォーム](https://github.com/hslcrb/gyeongju-digital-twin/issues/new?template=03-performance.yml)

1. ZIP を展開し、`chrome://extensions` を開きます。**デベロッパー モード → パッケージ化されていない拡張機能を読み込む**で `chrome-observer` フォルダを選びます。
2. [慶州ツイン](https://twin.gyeongju.rhee.life/)を開き、拡張機能で **측정 시작**（測定開始）を押します。2 秒後に 5 秒間記録します。カメラを動かすときはポップアップを閉じ、測定後に開き直してください。途中でタブを切り替えたり再読み込みしたりすると、結果は破棄されます。
3. 測定後に操作を任意で選び、**GitHub에서 제보 계속하기**（GitHub で報告を続ける）を押します。ログイン済みなら指定フォームが開きます。未ログインなら GitHub 公式の認証を行い、同じタブで入力済みのフォームに戻ります。タブを閉じた場合は **제보 양식 다시 열기**（フォームを開き直す）を使えます。復元できるのは数値と選択した操作だけで、30分間有効で、すぐに削除できます。拡張機能はパスワード、認証コード、セッション情報、トークンを取得・保存しません。公開 Issue の送信は GitHub の **Create** で確認します。

| 指標 | 測定内容 |
| --- | --- |
| TTFB / loadEventEnd | 読み込み開始から最初の応答までと、load イベント終了までの時間。測定できない値は表示しません。 |
| LCP | ブラウザが観測した、最も大きい表示要素の描画時点。3D の準備完了とは異なります。 |
| 最初の広域シーン | 広域 GLB をシーンに追加した後、最初の描画呼び出しが戻った時点。GPU や画面への実際の表示時刻ではありません。 |
| 3D FPS / p95 | 5 秒間に描画を送信した回数を秒あたりに換算し、描画間隔の 95 パーセンタイルも表示します。静止中に描画を省く場合があるため、同じ操作で比較してください。 |
| ブラウザ rAF FPS / p95 | ブラウザのアニメーションコールバックの頻度。3D FPS とは別です。 |

**報告例（架空の数値）：** ノート PC の Chrome で初回表示、1920 × 1080 CSS px、DPR 1.0。標準の広域シーンでカメラを 5 秒間回転。TTFB 280 ms、LCP 1,880 ms、最初の広域シーン 2,600 ms、3D 41.8 FPS、p95 31.2 ms。再訪時も同じ操作で別に記録すると比較できます。

恒常的なサイト権限、Cookie・トークンや閲覧履歴の参照、計測サーバーはありません。バックグラウンドの通信は公開 GitHub Releases 一覧の匿名確認だけで、計測値・画像・閲覧 URL は含みません。計測値は Issue フォームを開いたときだけ渡します。フォームの URL が閲覧履歴に残ることがあります。

Android/iOS の通常の Chrome では、端末内でこの拡張機能を実行できません。Android 実機は [USB リモート DevTools](https://developer.chrome.com/docs/devtools/remote-debugging/) の Performance で計測し、フレーム計測時はスクリーンキャストをオフにします。実機とデスクトップのエミュレーションは区別してください。

## キャプチャーと更新

**화면 캡처 (PNG)** を押すと、表示中の慶州ツインのタブを Chrome のダウンロード先へ保存します。画像は Issue の URL に追加されません。個人情報が写っていないか確認してから GitHub のフォームに任意で添付してください。途中でタブを切り替えると保存しません。

### OS の予約設定なしで更新を通知

Chrome が起動中で拡張機能が有効なとき、Chrome のアラームが [公開リリース一覧](https://github.com/hslcrb/gyeongju-digital-twin/releases)をおよそ1時間ごとに確認します。ZIP と SHA-256 ファイルがそろった新しい正式版があれば、アイコンに **NEW** が表示され、ポップアップから両ファイルを開けます。ファイルの自動取得やコードの自動インストールは行いません。スリープなどで確認が遅れることがありますが、OS のスケジューラーは不要です。

**1.2.0 以前から移行する場合:** [1.3.0 リリース ZIP](https://github.com/hslcrb/gyeongju-digital-twin/releases/tag/chrome-observer-v1.3.0)を一度ダウンロードし、読み込み済みと同じパスの `chrome-observer` フォルダーの内容と、隣の `chrome-observer-updater.py` を両方置き換えます。旧更新ツールが新しい `alarms` 権限とバックグラウンドファイルを拒否するのは仕様です。**chrome://extensions → 再読み込み**を押し、Chrome に求められた場合は権限の追加を許可します。以降、更新の確認は Chrome が行います。

その後に同じ場所のファイルを置き換える Python ツールは任意です。Windows では `py -3 chrome-observer-updater.py --check` で確認し、`py -3 chrome-observer-updater.py --apply` で適用します。macOS/Linux では `py -3` の部分を `python3` に変更します。適用後は **chrome://extensions → 再読み込み**が必要です。ツールはタグ、マニフェスト、パス、ZIP の SHA-256 を検証し、バックアップを保つ一方、ZIP 内のプログラムは実行しません。

バックアップはインストール先の隣の `.chrome-observer-previous-…/chrome-observer` に残ります。強制終了した場合は更新処理が停止したことを確認し、元のフォルダーがなければバックアップを同じ場所へ戻してから、残った `.chrome-observer-update.lock` を削除します。チェックサムは同じ HTTPS リリースの完全性を確認するもので、独立した署名ではありません。
