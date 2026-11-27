# 槿花女子中学校本館の背面にある矩形の地形境界

[原文](GEUNHWA-GRADE.ko.md) · [English](GEUNHWA-GRADE.en.md) · 日本語

## 画面の場所を特定した根拠
2件目の報告画像と実配信の本館メッシュを照合した。クリーム色の長く平らな面、両端の赤レンガ、白い二重屋根、屋根越しに見える正面の壁柱の並び、屋上の二つの突起が一致する。場面は皇城小学校ではなく**槿花女子中学校本館の背面**である。公開写真による正面中心のモデルなので、建具を含めた背面全体の実物を検証したとは解釈しない。今回は建物と突起を変更していない。

基準は`7ffe39132eff3176be2b6512c3a65c0fce721d4b`。元の地形切り取りはE 1,333〜1,517m／N 4,295〜4,424m。学校GLBの地面は小さな100×28mの平板と正面テラスだけである。実配信の広域DSMではE 1,384mと1,470m（N 4,393m）の標高は76.67mと103.51m。既存の正面平板は約91.61m。切り取り内N 4,400m、4,410m、4,423m、4,296mには本館モデルの地面がない。背後に他レイヤーが見えても広域地面とは正しくつながらない。値はプロジェクトの仮想高で、測量値ではない。

## 地面の補修モデル
- 建物メッシュ・配置・既存正面平板は維持する。広域地形を切り取る位置にE 1,310〜1,530m／N 4,265〜4,450mを埋める新しいBlenderメッシュを一つだけ追加。ワールドのE/Nであり、アプリのX/Z地形範囲は`[1.310,-4.450,1.530,-4.265]`。サブピクセルの隙間を防ぐため、シェーダーの切り取りを四辺で0.25mずつ内側にする。
- 実配信地形の三角形から新切り取り部の境界高・頂点色・広域頂点法線を合わせた。建物に接する地形は既存の91.61mの正面平板直下につなげ、建物と保護道路から離れるにつれて広域地形へ段階的に混ぜる。地形メッシュは4,799頂点／9,320面。舗装、標示、施設、建物は新たに重ねない。
- OSMの[槿花女子中学校・高校の進入路1238003411](https://www.openstreetmap.org/way/1238003411)、[元花路1165014312](https://www.openstreetmap.org/way/1165014312)、[槿花女子高校歩道橋958368684](https://www.openstreetmap.org/way/958368684)を別々に分類した。進入路・幹線・立体歩道の保護幅は各7m、15m、8m。地形を変更しない幅で、実車道幅ではない。
- 広域接合部80点と、覆われた道路末端を除くOSM進入路中心線で、従来の広域地形との差は最大0.000036仮想m。元の矩形切り取り内の空白点が地形に接したことも確認した。
- 東北原本タイルを同じ場面に置くと、以前の切り取りで宙に出ていた進入路末端の68標本が、元広域地形の下に最大1.881mあった。右側の幹線や本館全体は下げていない。進入路末端E 1,377.62〜1,393.55m／N 4,305.66〜4,314.82m付近で、既存アスファルトの正確な2三角形を基準に、局所地面を下げて横へ緩やかにつないだ。実舗装の頂点・面・標示ファイルは変更なし。

## 元道路を含む検証と配信条件
東北タイルの元Git blob `af62a8815646c45190eaf9b4d9ba340e48c6d905`（SHA-256：`9663e1fa14e3753f79ddcd7f87b9f9ad77d6d199f97d0bf2f627c9e0e8e5830a`）を実際にデコードした。正確な元道路タイル5点の表面範囲を比較し、当該地形窓の舗装が東北タイルに属することを確認した。北西・南西・南東・中央には同窓内の舗装面はなかった。

| 検証項目 | 結果 |
|---|---:|
| 実東北のアスファルト・砂利・敷石の標本 | 2,309点 |
| 修正後の埋没、新規被覆、検査失敗 | 各0点 |
| 正確な道路の上の最小余裕 | 0.3451仮想m |
| 進入路末端付近の局所切土の最大 | 2.2258仮想m |
| 進入路末端付近以外の道路下地面の最大変化 | 0.000036仮想m |

`scripts/geunhwa-grade-road-readiness.ts`は元SHAと実道路標本の確認後だけ補修地形を承認する。実舗装標本2,000点以上、新規被覆・埋没・確認不能の標本各0、末端外の変化と全体の上昇0.20仮想m以下が条件。タイル不足、ファイル変更、舗装衝突は自動失敗。ブラウザーは道路タイル層全体と学校オブジェクトが実際に読み込まれた後だけ、旧切り取りを新切り取りへ変える。

| 修正前 | 検証済み修正案 |
|---|---|
| ![槿花女子中学校の元の背面](../../renders/geunhwa-grade-web-980-before.jpg) | ![地面修正後](../../renders/geunhwa-grade-web-980-after.jpg) |
| [モバイルの従来版](../../renders/geunhwa-grade-web-390-before.jpg) | [モバイル修正案](../../renders/geunhwa-grade-web-390-after.jpg) |
| [Blender従来版](../../renders/geunhwa-grade-blender-before.jpg) | [Blender修正案](../../renders/geunhwa-grade-blender-after.jpg) |

同じ検証カメラで実学校、広域地形、東北道路タイルを比較した。従来レンダーの明るい水色は切れた地形の先の背景で、サイト全体では土や他レイヤーが一部を覆う。Blenderは同じ元道路の検証窓にかかる三角形のみ取り込んだ。森や周囲の全レイヤーを表示する市街地ビューではない。

## 再現
1. `node scripts/audit-geunhwa-ground.mts /path/to/baseline-repo`で実基準地形と学校原本を照合する。
2. [OSM入力](../../../data/geunhwa-grade-context.odbl.json)を使う。元データが必要ならファイル内のOSM APIアドレスで地図を取得し、`python scripts/collect-geunhwa-grade-context.py original.osm context.json`で準備する。© OpenStreetMap contributors、ODbL 1.0。
3. `node scripts/extract-geunhwa-published-terrain.ts <基準-gyeongju.glb> /tmp/renderer.json <原本-road-network-northeast.glb>`を実行。続けて`blender -b --python scripts/regrade-geunhwa-ground.py -- data/geunhwa-grade-context.odbl.json /tmp/renderer.json /tmp/geunhwa-grade`でBlenderとGLBを作れる。Blender PythonのShapely 2.1以上が必要。
4. `GEUNHWA_FIXTURE_ASSETS=/path/to/baseline-assets GEUNHWA_EXACT_NE=/path/to/road-network-northeast.glb node --test tests/geunhwa-road-grade.test.mjs`。ブラウザーはリポジトリルートで`npm run dev`の後、`CHROMIUM_BIN=chromium node scripts/geunhwa-web-proof/run-browser.ts`で確認する。元GLBとモジュールは現在のリポジトリパスから取得。
5. `node scripts/unpack-proof-meshopt.mjs <既存の槿花女子中学校GLB> /tmp/school.glb`はBlender検証用の非圧縮コピーだけを作る。`blender -b --python scripts/render-geunhwa-grade-proof.py -- after /tmp/school.glb assets/geunhwa-continuous-grade.glb /tmp/renderer.json after.jpg`または`before`で比較レンダーを作る。
