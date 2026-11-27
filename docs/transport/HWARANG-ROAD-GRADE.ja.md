# 花郎展示館の周辺地形とソッキョン路接続の補正

[原文](HWARANG-ROAD-GRADE.ko.md) · [English](HWARANG-ROAD-GRADE.en.md) · 日本語

花郎村の展示館が四角い穴に落ち、進入路が別の黒い帯に見える問題を再現しました。両側を隠す代わりに、敷地と進入路の高さ基準を合わせました。道路本体と周囲の山の原本は変更していません。

## 原因
- 基準コミット `7ffe39132eff3176be2b6512c3a65c0fce721d4b` の実地域 `gyeongju.glb`、中部道路 `road-network-central.glb` と既存展示館詳細で再現。道路・地形のSHA-256は[再現メタデータ](../../data/hwarang-grade-summary.json)。
- 旧詳細は約118 × 105 mを置換し、幅約16 mで境界を調整。外周80点は−0.029～+0.138 mでしたが、内部の一部は周囲より表示座標で22～34 m低くなりました。消失ではなく短距離の急傾斜です。
- E −2,880 m／N 3,175 mでは敷地舗装162.75 m、中部道路188.27 m。標本の差は最大27.36 m。**縦を誇張した表示座標**で現地標高ではありません。
- [市の施設配置図](https://www.gyeongju.go.kr/hwarang/page.do?mnu_uid=2010)で施設を確認。[進入路OSM way 971088526](https://www.openstreetmap.org/way/971088526)はサービス道路で幅と中央線タグがなく、代替舗装には既存既定3.3 mのみを使用。未確認の車線、停止線、標識は追加しません。

## 敷地と道路をつなぐ
- 置換範囲はE −3,110～−2,715 m／N 3,000～3,405 mへ拡張。配布メッシュ境界の高さを固定し、内部は道路断面と前庭基準を[Copernicus GLO-30](https://spacedata.copernicus.eu/collections/copernicus-digital-elevation-model)勾配へ滑らかにつなぎました。
- 中部道路の実三角形から入口近くの3点の中央値と0.18 mの余裕を使用。展示館基準面は162.246 mから183.864739 mへ。建物・庇・額の水平位置と意匠は維持します。
- 地形12,624面、前庭364面、代替舗装221面。中部道路ロード時は代替だけを隠します。別の実測新道路ではなく、中部道路未選択時だけ中心線に沿って表示し、橋、トンネル、他地域には適用しません。
- 原本や出力の検証失敗時は置換しません。道路オブジェクトと飛行用地面は表示と同じメッシュを選びます。

## 数値と画面の検証
| 項目 | 結果 |
| --- | --- |
| 新地形接合80点、最大偏差 | 0.030 m未満 |
| 既存舗装と新路盤31点 | 既存舗装が0.324～0.390 m上 |
| 既存道路に接する代替舗装の点 | 既存舗装の0.045 m以内 |
| 既存中部道路 | 原本・メッシュのまま |
| Chromium WebGL 980 × 660／390 × 844 | 前後ロード、ページエラー0、既存道路と代替条件を確認 |

同じ検証カメラを使用。実地形・道路・展示館の三レイヤーを分離したWebGL検証で、本番全体の端末性能ではありません。

| WebGL修正前 | WebGL修正後 |
| --- | --- |
| ![デスクトップ前](../renders/hwarang-grade-web-980-before.jpg) | ![デスクトップ後](../renders/hwarang-grade-web-980-after.jpg) |
| [モバイル前](../renders/hwarang-grade-web-390-before.jpg) | [モバイル後](../renders/hwarang-grade-web-390-after.jpg) |

[Blender前](../renders/hwarang-grade-blender-before.jpg) · [Blender後](../renders/hwarang-grade-blender-after.jpg)

## 再現
1. 基準の地域地形・中部道路・展示館GLBを保存し、`node scripts/extract-hwarang-published-terrain.ts assets/gyeongju.glb assets/road-network-central.glb /tmp/hwarang-renderer.json` で三角形を抽出。
2. [道路・DSM入力標本](../../data/hwarang-grade-context.odbl.json)を使用。再抽出では `scripts/prepare-hwarang-grade-context.py` に元OSM XML、GLO-30 GeoTIFF、配置JSON、出力先を順に渡します。OSM © OpenStreetMap contributors、ODbL 1.0。
3. 旧Blenderで `blender -b <기존-전시관.blend> --python scripts/regrade-hwarang-village.py -- data/hwarang-village-layout.odbl.json data/hwarang-grade-context.odbl.json /tmp/hwarang-renderer.json /tmp/hwarang-grade-build`。Blender PythonにShapely 2.1以上。最終GLBはプロジェクトのMeshopt。
4. `HWARANG_FIXTURE_ASSETS=/path/to/baseline-assets node --test tests/hwarang-road-grade.test.mjs`。比較は `blender -b <해당-전시관.blend> --python scripts/render-hwarang-grade-proof.py -- before /tmp/hwarang-renderer.json before.jpg`、修正後は `after`。
5. `scripts/hwarang-web-proof` のViteシーン、三つの元GLB、新GLBを同じパスで用意して `CHROMIUM_BIN=/path/to/chromium PROOF_URL=http://localhost:5191/ node scripts/hwarang-web-proof/run-browser.ts`。必要なら `PLAYWRIGHT_REQUIRE` にplaywright-core。

## 全域道路：次の検証手順
広域代替地形、道路5タイル、標示・設備の詳細、施設制作道路を別々に記録します。同座標の舗装高、共有三角形、標示の出典を比較して橋やトンネルを重複として消さないようにします。開発環境に広域タイルや詳細が不足する場合は全域検査合格とはしません。成果物のタグと実塗装・標識・柵も別です。今回の範囲は根拠がある展示館・ソッキョン路接合部です。

### 別件の近花女子中学校本館背面境界
- 依頼の二枚目は `geunhwa-middle-exterior.glb` の本館背面。クリーム色、両端赤レンガ、二層白屋根と柱上端の並びが一致。小さな茶色の突起は柱上端で、排気口に変える根拠ではありません。
- 地形置換メッシュはなく100 × 28 mの平坦な前庭だけですが、E 1,333～1,517 m／N 4,295～4,424 mに広域切り抜きがあります。既存広域DSMの両端E 1,384 mと1,470 m（N 4,393 m）は76.67 mと103.51 m、板の基準は91.61 m。N 4,400、4,410、4,423、4,296 mの切り抜き内に詳細面はありません。
- `node scripts/audit-geunhwa-ground.mts /path/to/baseline-repo` で再現。原因の特定で修理完了ではなく、本館を保ち、任意の板で埋めず正確な道路面と敷地境界高を先に合わせます。
