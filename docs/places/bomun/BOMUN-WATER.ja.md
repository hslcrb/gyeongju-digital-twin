# 普門湖：淡水面を一つの実メッシュへ置き換える

[原文](BOMUN-WATER.ko.md) · [English](BOMUN-WATER.en.md) · 日本語

## 元データをそのまま保った範囲

普門湖は慶州市の観光案内が示す大きな人工湖である。今回は見える水面の改善で、水位観測や水中地形の復元ではない。[慶州文化観光の普門観光団地](https://www.gyeongju.go.kr/tour/page.do?cmd=2&con_uid=239&mnu_uid=4715)、[普門湖畔道](https://www.gyeongju.go.kr/tour_bak/page.do?mnu_uid=2557)、[OpenStreetMapの水域way 28419792](https://www.openstreetmap.org/way/28419792)を参照。湖岸データ © OpenStreetMap contributors、ODbL。市資料の湖面積は現地の説明で、以下はリポジトリから実際に読み込んだ境界の投影面積であるため同じ数値ではない。

既存の`gyeongju.glb`をMeshoptで展開し、名前が正確に`수역_28419792`の水域の連結境界だけを抽出した。陸地・山・橋・公演場・他の池・東海は変更していない。北岸の整合地形とムルノウル橋も既存アセットに残す。広域GLBのバイト列を維持したため、道路・学校・路面の所有権検証の固定ハッシュも変わらない。

- 投影面積は原本1,440,233.588㎡。原本279頂点・277三角形から、新Blenderの13,115頂点・25,017三角形にした。
- 新境界頂点と元境界線分の距離は1mm未満、実GLBの面積差は0.03㎡未満。細分化は湖岸の外を埋めない。
- 静止メッシュの高さは`195.49560546875`表示m。本リポジトリは広域標高を2倍に強調しており、この値は観測水位ではない。
- 圧縮GLBは一つのメッシュと湖岸までの距離を収めるUVだけを含む。別の地形、新しい湖底、空、外部テクスチャはない。別送のBlender原本にはUV、編集できる水マテリアル、波紋バンプを含む。
- GLB取得失敗や名前・頂点・UV・配置の検証失敗時は既存水面を隠さない。元の名前と同じ正確な一湖を確認してから独立GLBが画面上の表現を引き継ぐ。

## 淡水らしく見せる方法

東海の長いうねり、海岸の砕波、白泡のコードは再利用しなかった。Blenderで湖岸の内側を11mグリッドに合わせて再三角形化し、ブラウザーの頂点シェーダーで浅い交差波群により各頂点を最大約0.48m動かす。岸に近い浅い範囲ほど変位が0へ近づく。フラグメントでは短く不規則な風の波紋を、一方向に偏らせずに重ねる。微細な周波数はピクセルの占有範囲に応じて除き、遠くで波線が密集しないようにした。

初稿では平面の上下へ波形を出した。遠景で広域DSMの**水そのものをサンプリングした表面**と深度テストで交互に競合し、湖全体がモザイク状になった。最終版は湖岸の元の高さを維持し、波が発達する範囲だけにわずかな正の変位を付け、重なる水面標本で波が切れ続けないようにした。強制的に前へ表示する深度テスト解除や任意のDSM削除は使わない。残った目立つ湖岸近似を水面拡張で覆い隠してもいない。

- 上から斜めに見ると天気と日光角度に応じて光沢が増し、岸を真下に見下ろすと既存の実地表が透けやすい。内側には青緑がかった灰色が多く残る。この深さの遷移は湖岸からの距離による光学的近似。水深実測を仮定したり、地形を貫いて下を描いたりはしない。
- 水面下では視角により上方を見通す窓と暗い青緑の反射を分ける。カメラの地面余裕3.2mと建物衝突は従来どおり。DSMが水面に接する大半の範囲では潜れず、モデルに実際の空きがある場所だけで水面下を見られる。水中地形の考証、体積散乱、屈折による画面変位、シーンの反射キャプチャーは提供しない。
- 一つのメッシュと一回の透明描画を維持する。両面可だが一度だけ描き、既存の不透明地表の深度が優先される。別の水反射パス、固定解像度テクスチャ、地形全体の再転送はない。カメラが3kmを超えて離れる、水面が視錐台外、または文書がバックグラウンドなら、水専用の再描画を要求しない。システムの動き軽減では固定フレームを使う。

## 再現

```bash
node scripts/extract-bomun-water-outline.ts assets/gyeongju.glb /tmp/bomun-outline.json
BLENDER_VENDOR=/path/to/blender-compatible-shapely blender -b --python-exit-code 1 \
  --python scripts/build-bomun-water.blender.py -- /tmp/bomun-outline.json /tmp/bomun-build
npx gltfpack -i /tmp/bomun-build/bomun-water.glb -o assets/bomun-water.glb -cc -noq -kn -ke -kv
node --test tests/bomun-water.test.mjs
npm run build
CHROMIUM=/path/to/chromium PLAYWRIGHT_REQUIRE=/path/to/playwright-core \
  node tests/browser-bomun-water.ts
# 개발 확인 전용 카메라 주입. 공개 번들에 이 파일을 적용하지 않는다.
npx vite build -c tests/bomun-water-viewer-proof.config.ts --outDir dist-pose
WORK_DIST=dist-pose BOMUN_POSE_PROOF=1 CHROMIUM=/path/to/chromium \
  PLAYWRIGHT_REQUIRE=/path/to/playwright-core node tests/browser-bomun-water.ts
```

BOMUN_POSE_PROOFの最初の位置だけをテストツールで指定する。下降と地面停止は製品と同じ自由飛行ボタン・キー入力で試す。都市・全施設のFPS検証ではなく、普門地域を別に再現し、既存地形と関連アセットを有効にしたChromiumソフトウェア描画の検査である。

## 検証結果とレンダー

- Blender原本を開き直し、唯一の水面オブジェクトが`MESH`で、13,115頂点・25,017面・`ShoreOptics01` UV、外部ライブラリー0であることを確認。同じメッシュの配信GLBは108,308バイト。
- TypeScriptとVite本番ビルド成功。Node検証4/4：元ハッシュ・メッシュ面積・境界距離、不正な置換モデルと読み込み失敗時の元水面維持、カメラ内外と再生停止、既存飛行地面制限の実DSM値。
- Chromiumの900px・390pxで北岸の動きと動き軽減を確認。同じ固定時刻のキャプチャー2枚はバイト一致。通常モードの静止カメラ2フレームでは、少なくとも一つのRGBチャンネルで3/255を超えて差が出たピクセルがそれぞれ7,782個・4,876個。プログラム・シェーダーエラーは0。動きの検証であってFPSではない。
- 西岸の表示座標（X, Z）≈（5,037.55, −1,771.20）mの実地面は187.45m。自由飛行でQを押して192.32mへ降りると水の裏が見え、押し続けても190.65mで停止し、実地面から3.20mを維持した。実測水深とは解釈しない。
- 初期の再キャプチャーでChromiumの同時実行によりスクリーンショットプロトコルエラーが一度起きた。正確なキャンバス範囲を取得し限定的に再キャプチャーするよう改め、最終本番シーンと飛行検証シーンは別々に通った。

| ビュー | 元水面（置換GLBをブロック） | 新水面 |
|---|---|---|
| 普門湖全景 | [原本](../../renders/bomun-overview-before.jpg) | [昼](../../renders/bomun-overview-after.jpg) |
| 北岸の同じカメラ | [原本](../../renders/bomun-north-before.jpg) | [昼](../../renders/bomun-north-after.jpg) · [夜](../../renders/bomun-north-night.jpg) · [390px](../../renders/bomun-north-mobile.jpg) |
| 西側の自由飛行検証 | | [水面上](../../renders/bomun-west-above.jpg) · [実際に飛行下降した水面下](../../renders/bomun-west-below.jpg) |

![普門湖西岸の低い視点で見た風の波紋](../../renders/bomun-west-above.jpg)
