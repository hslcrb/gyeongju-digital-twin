# 校村マウルの慶州崔富者宅：舎廊棟と庭から見える現在の外観

[原文](GYOCHON-CHOI-EXTERIOR.ko.md) · [English](GYOCHON-CHOI-EXTERIOR.en.md) · 日本語

国家民俗文化遺産の**慶州崔富者宅**である。独立記念館資料では独立運動家・崔浚の生家とされる。周囲の崔氏古宅を同一施設として扱わない。現写真で確認できる舎廊棟、西へ続く外観、高門側の屋根、庭の東の物置外観を制作した。写真の小さな石塀、低い花壇、土の庭も含む。室内、母屋・祠堂内部、隣の私有建物、出入りや管理動線、元の99間の姿、瑤石宮は再現していない。

## 出典と精度

- [国家遺産庁の公式指定情報](https://www.heritage.go.kr/heri/cul/culSelectDetail.do?ccbaCpno=1483700270000)と[国家遺産デジタルサービスの航空全景](https://digital.khs.go.kr/heri/heriDetail.do?ctptUid=13898859685422301676)で名称、屋根の向き、舎廊棟・公開庭・物置の関係を確認した。[独立記念館資料](https://i815.or.kr/images/2023/2023%20%ED%98%84%EC%B6%A9%EC%8B%9C%EC%84%A4%20%EC%8B%A4%EB%AC%B4%EC%9E%90%20%EC%97%AD%EB%9F%89%EA%B0%95%ED%99%94%20%EC%84%B8%EB%AF%B8%EB%82%98.pdf)は崔浚の生家をこの国家遺産と特定している。
- [慶州市の公開現地写真](https://www.gyeongju.go.kr/tour/page.do?cmd=2&con_uid=697&mnu_uid=4715)と[市の校村観光地図](https://www.gyeongju.go.kr/design/tour2019/file/tourMap/tourMap2_250821.pdf)は舎廊棟正面、高門と塀、物置の露出木部、小さな植栽庭園の視覚根拠。現地画像や人物写真は同梱せず、不明な扁額文字は推測で書かなかった。
- 現場の無名OSM Way [1483493689](https://www.openstreetmap.org/way/1483493689)、[1483493690](https://www.openstreetmap.org/way/1483493690)、[1483493691](https://www.openstreetmap.org/way/1483493691)、[1483493692](https://www.openstreetmap.org/way/1483493692)の屋根外形を[公開地図画像](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/19/206184/450329)と国家遺産航空写真で照合した。慶州市の観光ピンは施設案内用で、実際の建物配置原点とは異なる。各棟の外形は元地図を維持し、軒高、装飾、個々の瓦、庭・植栽の大きさは写真による近似。OSM貢献者、[ODbL 1.0](https://www.openstreetmap.org/copyright)。
- 広域地面ではなく**実際の`city-detail.glb`地表三角形12面**を読み、土の庭を元三角形に沿って分割し、6.5cmの表示用オフセットを設けた。基壇も同じ地形に接続。基準の地形・河川・道路・橋は置換しない。[月精橋のOSM面](https://www.openstreetmap.org/way/712570832)と基準広域GLBの橋ノードにも範囲交差はない。単体Cycles画像にはこの地形と演出用背景面だけを入れ、近隣建築は再現しない。

## 正確に重なる低ポリゴン建物面だけを除去

検証済みの四つの外形と範囲内の隣接壁・屋根の根拠は`data/gyochon-proxy-source.json`にある。ビルド時にチェックアウト中の`city-detail.glb`を実際に展開し、そのSHA-256と三角形一覧を生成する。位置はThree.jsの`GLTFLoader`が展開した一メッシュ内の三角形番号（インデックス配列オフセット÷3）。旧ミラーの`data/gyochon-choi-proxy-triangles.json`は当時の照合記録としてのみ残す。マテリアル選択式、元OSM頂点、DSMと階数による高さ式で所有者を確認した。位置許容差0.15m、高さ許容差0.02mは元圧縮GLBの精度を考慮した比較誤差。同じ辺は正確な上下の高さで区別し、一つの三角形に二候補が属するケースは0件。

| OSM所有者 | 壁 | 屋根 |
| --- | ---: | ---: |
| 1483493689 | 18 | 7 |
| 1483493690 | 26 | 11 |
| 1483493691 | 8 | 2 |
| 1483493692 | 8 | 2 |

5ノードの**82面だけ**を判定し、ウェブで隠す。隣接建物全体、マテリアルノード、大きな長方形を切り取らない。各ノードの三角形・頂点数、元および残ったインデックスのUInt32 LE SHA256も記録した。現行バイナリーで四つの外形と壁・屋根ごとの面数を再証明できない場合は、旧番号を使ったりSHAだけを変えて合わせたりしない。詳細レイヤーの失敗時は既存建物を残す。ビューアーはリポジトリとブラウザーで元SHA-256を確認し、新モデルも装着された時だけ82面をメモリーから外す。配列検証失敗時や新モデル不在時は元都市の面を描画する。ダウンロードされる元の都市GLBは変わらない。下の比較用WebGL画像は元地形に正確な除去を適用した別のローカル画面である。都市Blenderを組む場合、`scripts/unpack-world-glbs.mjs`は両モデルを準備した場合だけ元GLBの検証済み82インデックスを隠す。準備マークのない元都心データでは二モデルを重ねず、詳細外観を隠す。

## 検証と再生成

- [編集可能なBlender](../../../models/night08-full/README.md)、[実Cycles全景](../../renders/gyochon-choi-exterior-compound.jpg)、[実Cyclesの庭](../../renders/gyochon-choi-exterior-yard.jpg)、[実Chromiumの比較用WebGL](../../renders/gyochon-choi-exterior-browser.jpg)。
- Blender原本は局地メートル単位で`coordinate_origin_world_metres`と回転属性を保持する。ウェブGLBは同じ慶州座標に合成し、再移動・再回転はしない。瓦・木材・石材は実メッシュで、gltfpackの三角形削減オプションを適用しない。
- Viteの`gyochon-choi`は今回のビルドで実証したバイナリーにのみ登録する。添付の比較ブラウザーは新GLBと既存都市GLBを使った**ローカル検証画面**で、本番ドメインの確認ではない。

```sh
node scripts/inspect-gyochon-choi-context.ts assets /tmp/gyochon-context.json
python scripts/derive-gyochon-proxy-candidates.py data/city-detail.json.gz data/gyeongju-scene.json.gz /tmp/gyochon-owners.json
node scripts/derive-gyochon-proxy-triangles.ts assets/city-detail.glb /tmp/gyochon-owners.json /tmp/gyochon-mask.json
blender -b --python-exit-code 1 --python scripts/build-gyochon-choi-exterior.py -- /tmp/gyochon --render
npx --no-install gltfpack -i /tmp/gyochon/gyochon-choi-exterior.glb -o assets/gyochon-choi-exterior.glb -cc -vp 16 -vn 10 -kn -km
node --test tests/gyochon-choi-exterior.test.mjs
CHROMIUM=chromium SHOT_DIR=/tmp/gyochon-web node tests/browser-gyochon-choi-exterior.ts
```
