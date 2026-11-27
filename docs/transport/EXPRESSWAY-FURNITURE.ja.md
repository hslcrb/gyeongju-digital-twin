# 慶州を通る高速国道1・20・65号線：路面標示、路肩、ガードレール

[原文](EXPRESSWAY-FURNITURE.ko.md) · [English](EXPRESSWAY-FURNITURE.en.md) · 日本語

慶州市内の本線とランプだけを対象としました。厚みのある既存アスファルト、路肩と橋面舗装は維持し、圧縮で潰れた車線・路肩表示を別の立体メッシュに戻しました。精密標示とガードレールは既存高速道路・東慶州料金所の原本バイナリを変更しません。

## 範囲と出典

[国土交通部の高速国道指定](https://www.codil.or.kr/filebank/files/202605/helpdesk/BBS_202605070859314910.pdf?atchFileId=FILE_000000000011066&fileSn=0)、プロジェクトのODbLスナップショット、正確な配布原本を照合しました。20号線は慶州北部の大邱～浦項区間です。市内の参照データにランプがなく、架空の進出入路は作りません。数は**方向別OSM wayと境界で切断した区間**で、実施設数や法定延長ではありません。

| 高速国道 | 地上本線 | 橋タグ | ランプ | トンネル：地表へ重ねない | 両側の推定ガードレール合計 |
|---|---:|---:|---:|---:|---:|
| 1 京釜 | 29 | 28 | 32 | 3 | 4.557 km |
| 20 大邱～浦項 | 14 | 12 | 0 | 2 | 2.166 km |
| 65 東海 | 49 | 46 | 25 | 17 | 15.790 km |
| 計 | 92 | 86 | 57 | 22 | 約22.51 km |

### 1. 消えていた車線と外側線
- 広域一括の位置圧縮で0.15～0.17 m級の標示が平面上の線になりました。3路線・6標示群を直接展開し、配布ファイルでは68,390個のうち32,627個だけが面積を保っていました。
- 制作時の生GLBから6群のXYを取り出し、圧縮済み道路と路肩の三角形高へ**68,390個すべてを接地し直しました**。12 mmは見た目と精度のためのモデル厚で、塗膜厚ではありません。上下・外周は立体で、高さや種類を確認できない標示は無理に貼りません。
- 380 m単位のローカル座標に分け、圧縮GLBを開くと68,379個（99.984%）が面積を維持。残る11個はほぼゼロで集計外です。
- 現地の線数、破線長、入口標識の実測ではありません。既存の制作位置・タグを残し、失われた形を復元しました。

### 2. ガードレールと舗装
- 既存モデルの正確な路肩で2,831点を検査し、車線へ入る候補は除外。主に橋端と、路肩外に段差が確認できた本線・ランプに亜鉛めっきW形板と鉄柱を別の立体で作りました。東慶州料金所の別検証範囲では走行路を優先します。
- 慶州、南慶州、東慶州、北部20号線の四狭域に `barrier=guard_rail` の線はありませんでした。**地形と接地条件からの推定表示**で、地上235 wayの現地検査やその通りに設置された証拠ではありません。
- 既存の一般・橋用アスファルトと路肩材質だけに、世界座標で骨材程度の色・粗さの変化を付けました。遠くでは細かさを抑え、ちらつきを防ぎます。Blenderも同名材質に近い尺度の二種類のNoiseを適用し、写真は使いません。

## 検証範囲

同じ三視点で広域地形、既存高速道路、新モデルの前後を比較しました。配布GLBの座標・形状を使いますが、一般道路と森林がすべてある本番ではありません。**既存の本線・橋の断面段差と、広域地形が道路を覆う問題は標示・柵だけでは解決しません。** 特に20号線の例に残ります。東慶州との整合維持のため、元道路を無理に切ったり全体の勾配を変えたりしません。トンネル内部、料金所運用設備は対象外です。

| 路線 | Chromium 前後 | Blender Cycles 前後 |
|---|---|---|
| 1号線 | [前](../renders/expressway-1-web-before.jpg) · [後](../renders/expressway-1-web-after.jpg) | [前](../renders/expressway-1-blender-before.jpg) · [後](../renders/expressway-1-blender-after.jpg) |
| 20号線 | [前](../renders/expressway-20-web-before.jpg) · [後](../renders/expressway-20-web-after.jpg) | [前](../renders/expressway-20-blender-before.jpg) · [後](../renders/expressway-20-blender-after.jpg) |
| 65号線 | [前](../renders/expressway-65-web-before.jpg) · [後](../renders/expressway-65-web-after.jpg) | [前](../renders/expressway-65-blender-before.jpg) · [後](../renders/expressway-65-blender-after.jpg) |

## 統合と再現

原本、地形、新GLBのSHA-256と3路線6モデルが一致した場合だけ切り替え、旧標示だけを隠します。元舗装・路肩・橋は表示を維持。東慶州補正が有効なら新65号線の標示・柵にも同じ切断を適用。三角形の組合せ不一致、条件違い、ロード欠落は元へ戻ります。Blender全体組み立ても元を確認してから重複標示を隠し、世界単位がmなら材質関数の単位引数は1とします。

```bash
# author.glb = 기존 Blender 원본의 고속도로 본선/램프/교량/차선 선택 내보내기
# 이 검증에서는 아래 문서에 기록한 SHA의 기존 제작 단계 원시 GLB 사용
node scripts/extract-expressway-surface-proof.mts assets/gyeongju-expressways.glb assets/gyeongju.glb author.glb /tmp/expressways-surface.json
blender -b --python-exit-code 1 --python scripts/build-expressway-furniture.py -- /tmp/expressways-surface.json data/gyeongju-expressways.odbl.json.gz /tmp/expressways-furniture
npx gltfpack -i /tmp/expressways-furniture/gyeongju-expressway-furniture-raw.glb -o assets/gyeongju-expressway-furniture.glb -cc -vpf -vp 16 -vn 9 -kn -km -ke
node scripts/finalize-expressway-furniture-proof.mts /tmp/expressways-furniture/gyeongju-expressway-furniture-proof.json assets/gyeongju-expressway-furniture.glb data/gyeongju-expressway-furniture-proof.json
EXPRESSWAY_FIXTURE_ASSETS=assets node --test tests/expressway-furniture.test.mjs
```

[制作根拠のハッシュと延長](../../data/gyeongju-expressway-furniture-proof.json) · [比較カメラ](../../data/expressway-sample-views.json) · [編集Blender](../../models/gyeongju-expressway-furniture.blend) · © OpenStreetMap contributors, ODbL 1.0.
