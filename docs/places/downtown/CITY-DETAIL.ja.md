# 皇理団通りから慶州旧市街まで・拡大レイヤー

[原文](CITY-DETAIL.ko.md) · [English](CITY-DETAIL.en.md) · 日本語

## どこをなぜ作り直したか

250m間隔の既存市全域地形と南西の歴史地区の外形は維持する。拡大用の別Blenderアセットは同じ原点（129.211°E、35.832°N）と鉛直強調（2倍）を使う。横1.97km・縦2.72kmの範囲を切り出し、鮑石路と周辺の路地、大陵苑付近、鳳凰台・中心商店街、城東市場・皇吾洞の市街地構成を読み取れるようにした。[慶州市の皇理団通り案内](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4722)は鮑石路・皇南洞・沙正洞の路地と大陵苑西の石垣沿いを一緒に説明している。[皇吾洞の紹介](https://www.gyeongju.go.kr/webzine/GJstory/vol168/html/post/5765.html)は鳳凰台、路東・路西の古墳、クムリダン通りと都心商圏の関係を確認するために使った。公式写真や案内図は配布アセットに複製していない。

公開OSM Map XMLの二区域の形状はIDで重複を取り除き、共通座標に登録した。編集者名、住所タグ、連絡先、店名、居住者や生徒の情報はスナップショットに入れない。舗装と道路幅はメートルとして読める地図タグか分類別近似、屋根の傾斜・色と階高は明示入力を除いてモデル上の仮定である。タグのない下部構造、地下遺構、家の内部、公開写真で確認できない実際の材料、実際の車線、高さや通行情報は創作していない。今回の拡大範囲外の学校外観と甘浦港は独立アセットのままとする。

## データと表面

| 区分 | Blender最終生成数 | 形状と実測の有無 |
|---|---:|---|
| 建物 | 4,000形状 | 公開地図の外形を切り取り有効性を確認。階数タグがなければ規模別近似 |
| 傾斜屋根 | 508個 | 地図のgabled/hippedまたは鮑石路付近の低く整った候補。平均長軸・棟と軒は推定 |
| 道路と道 | 1,116 way | 公開線形を使用。幅と色は分類別の表示用で、橋とトンネルは拡大面から外す |
| 地図上の塀 | 34 way | 線形が位置の根拠。石壁の色と簡略な笠は表示上の近似 |
| 古墳外形 | 59個 | `historic=tomb`の公開外形を丸みのある形で表示。墳丘の高さと埋葬の特徴は実測せず |
| 緑地・木 | 62区域、木43点 | 緑地境界と記録済みの木の位置。樹種・樹冠形状・高さは近似 |
| 描画負荷 | 材質・用途27グループ、82,828面 | 元の188,100面から座標の重複を除き、屈曲点にだけ接合ファンを適用 |

既存地図地形の三角形補間を使った。30mグリッドは既存250m標高をより滑らかに描くための補間で、新取得のDEM解像度ではない。道路面を長くすると地形に埋もれるため、10m以下の線分に分割した。初回は直線の分割点にも八角形の接合面を置き、面を浪費した。最終版は接合点の両側ベクトルで本当の屈曲を判定し、同じ材質・用途内の同一頂点を一度だけ保持する。Blender原本とGLBのサイズ、道路表示の不要な重なりが減った。再利用できるが、複雑な道路接続や一部地表投影にはさらに精密なデータが必要である。

| 鮑石路・大陵苑 | 鳳凰台・皇吾洞の街区 |
|---|---|
| ![Blenderで実際に生成した皇理団通りと古墳周辺](../../renders/hwangridan-nightfall.jpg) | ![Blenderで実際に生成した北側都心街区と緑地](../../renders/gyeongju-north-blocks.jpg) |

## 再生成

既存の`data/gyeongju-scene.json.gz`と下記都心スナップショットがあればオフラインで再生成できる。Shapely 2.1.2のwheelは導入済みBlenderの内蔵Python ABIに一致させること。作業環境のBlender 4.3.2は3.13で、既存の3.12 wheelは使えなかった。GLBには編集用カメラや照明を入れない。

```sh
# 원자료를 다시 취득할 때에만:
curl -fsSL 'https://api.openstreetmap.org/api/0.6/map?bbox=129.201,35.827,129.226,35.840' -o /tmp/citysouth.osm
curl -fsSL 'https://api.openstreetmap.org/api/0.6/map?bbox=129.201,35.839,129.226,35.854' -o /tmp/citynorth.osm
python scripts/city-source.py data/city-detail.json.gz /tmp/citysouth.osm /tmp/citynorth.osm
# 기준 환경 Blender 4.3.2 / Python 3.13 / Shapely 2.1.2:
BLENDER_VENDOR=/absolute/path blender -b --factory-startup --python-exit-code 1 \
  --python scripts/city-model.py -- data/gyeongju-scene.json.gz data/city-detail.json.gz out/city --render
cp out/city/city-detail.blend models/
npx --no-install gltfpack -i out/city/city-detail.glb -o assets/city-detail.glb -cc -vpf -vn 12 -kn -km
```

元データの取得範囲とSHA-256は圧縮JSONの`inputs`に入れた。OSM © OpenStreetMap contributors、[ODbLと著作権](https://www.openstreetmap.org/copyright)。CopernicusワールドDEMの出典と表示は[既存の出典文書](../../data/SOURCES.ko.md)を参照。地名はシーン移動用カメラの注目点で、ナビゲーションや施設現況の案内ではない。城東市場は公開地図ポリゴンの頂点平均、鳳凰台は公開墳丘外形の頂点平均を中心商店街側カメラの基準にした。3Dモデルと観察画面は配布・検証時点の保護されたプロジェクト成果物であり、サイトの公開設定を変更しない。
