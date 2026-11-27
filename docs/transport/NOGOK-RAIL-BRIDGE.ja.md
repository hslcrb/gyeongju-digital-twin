# 蘆谷鉄道橋：地形に沿う線路帯を浮いた橋梁メッシュへ

[原文](NOGOK-RAIL-BRIDGE.ko.md) · [English](NOGOK-RAIL-BRIDGE.en.md) · 日本語

## 位置と確認資料

- 慶州市内南面蘆谷里で国道35号・盤亀台路を越える東海線の蘆谷橋であり、同名の道路橋ではありません。[国家鉄道公団の当時の記録](https://www.kr.or.kr/boardCnts/view.do?boardID=52&boardSeq=1103440)には全長178m、国道35号上の鋼合成径間55m、両側の PSC 径間が記載されています。[施工写真](https://www.kr.or.kr/boardCnts/fileDown.do?fileSeq=dcd2dbf842cd62f61c8c93f36a2ca27d)の緑の鋼材とコンクリートを外観の参考にしました。緑色は施工当時で、現在の塗装は未確認です。
- [OSM 654466308](https://www.openstreetmap.org/way/654466308) と [OSM 692532464](https://www.openstreetmap.org/way/692532464) は同じ場所で国道を越える別々の線路です。両端で各2つの既存 way とノードを共有しているため別路線には接続していません。OSM の構造タグ区間は約190mで、公式より長くなっています。178mだけを上部構造とし、余りは既存の高さに接続する路盤です。[KORAIL の運行路線](https://info.korail.com/info/contents.do?key=1612)の東海線とも照合しました。
- 地域ファイルの `rail` は全域で15,450面の一枚の帯です。この区間では地形に沿って上がり、平たい帯で車道を越えていました。道路は変更せず、舗装を所有する既存南西タイルと橋を別レイヤーにします。

## モデルと所有範囲

1. OSM の二つの中心線の位置と間隔を維持。実体レール4本、各線の内側軌間1.435m、枕木、砕石、手すり、コンクリート床版、支承、橋脚・橋台、接続路盤を Blender で作りました。中央55mは別鋼桁、両側は PSC の形・材質です。外側径間の分割、橋脚寸法、絶対標高、取付勾配は公開位置・写真・地形からの表示用近似で、運行・構造設計ではありません。
2. 最低桁が道路と重ならないよう南西舗装の実際のモデル高を確認。橋脚6か所の底は元の道路面境界を避けます。舗装の車線、ランプ、座標、高さ、面番号は変更していません。
3. 配信前に地域原本、南西道路原本、橋梁 GLB のハッシュを照合。ビューアーも `rail` の頂点・インデックス数と対象38面の正確なインデックス組を確認します。不一致なら橋を隠し旧鉄道帯を維持。一致した場合のみ15,450面中38面を可逆的に除き、他は同順のままです。他の橋・トンネル・線路は変更しません。
4. Blender 編集でも同じ所有範囲を使います。単一都市に組む場合も原本ハッシュ・インデックスが合う版に限り、旧帯と新橋を同位置に二重表示しません。

## 検証

| 項目 | 結果 |
|---|---:|
| 元の南西道路の対象高さ検査 | 2,952点 |
| 桁と元道路のモデル最小間隔 | 5.55仮想m |
| 圧縮した配信用 GLB の独立検査 | 40点、最小5.556仮想m |
| 既存線路帯との接続高の誤差 | 最大0.070仮想m |
| 局所置換する鉄道面 | 38 / 15,450 |
| 編集用の地形・構造分離 | 22メッシュ群 |
| テストと実ブラウザー | Node 4件、Chromium 3視点の前後、エラー0件 |

高さは縦方向を誇張したデジタルモデル値で、国道の実際の通過高さではありません。同じカメラで元の地域地形・線路・南西道路と新橋だけを比較し、本番全レイヤーや周辺林のすべては動かしていません。

| 変更前の道路視点 | 変更後の道路視点 |
|---|---|
| ![地形と同じ高さの帯](../renders/nogok-rail-bridge-web-980-road-before.jpg) | ![道路と物理的に分離した橋](../renders/nogok-rail-bridge-web-980-road-after.jpg) |
| [変更前の上空](../renders/nogok-rail-bridge-web-980-track-before.jpg) | [変更後の上空](../renders/nogok-rail-bridge-web-980-track-after.jpg) |
| [変更前のモバイル](../renders/nogok-rail-bridge-web-390-road-before.jpg) | [変更後のモバイル](../renders/nogok-rail-bridge-web-390-road-after.jpg) |
| [変更前の Blender](../renders/nogok-rail-bridge-blender-before.jpg) | [変更後の Blender](../renders/nogok-rail-bridge-blender-after.jpg) |

## 再現

```sh
# data/nogok-rail-bridge.odbl.json = OSM 入力 way とノード位置（元応答ハッシュを含む）
node scripts/extract-nogok-rendered-faces.ts assets/gyeongju.glb assets/road-network-southwest.glb data/nogok-rail-bridge.odbl.json /tmp/nogok-rendered.json
blender -b --python-exit-code 1 --python scripts/build-nogok-rail-bridge.py -- data/nogok-rail-bridge.odbl.json /tmp/nogok-rendered.json /tmp/nogok-model
# プロジェクトの Meshopt ビルドツール
npx gltfpack -i /tmp/nogok-model/nogok-rail-bridge.glb -o assets/nogok-rail-bridge.glb -cc -kn -km -ke
node scripts/finalize-nogok-proof.mts /tmp/nogok-model/nogok-rail-bridge-metrics.json assets/gyeongju.glb assets/nogok-rail-bridge.glb data/nogok-rail-bridge-metrics.json
NOGOK_FIXTURE_ASSETS=assets node --test tests/nogok-rail-bridge.test.mjs
```

Blender Python には Shapely 2.1以上が必要です。ブラウザー比較はルートで `npm run dev` 後に `CHROMIUM_BIN=chromium node scripts/nogok-web-proof/run-browser.ts`。Blender は `scripts/render-nogok-rail-proof.py` に `before|after /tmp/nogok-rendered.json data/nogok-rail-bridge-metrics.json out.jpg` を順に渡します。変更後の撮影では修正 .blend を先に開きます。

入力地図 © OpenStreetMap contributors, ODbL 1.0。[元データ](../../data/nogok-rail-bridge.odbl.json) · [橋と原本の検証値](../../data/nogok-rail-bridge-metrics.json) · [Blender 原本](../../models/nogok-rail-bridge.blend)
