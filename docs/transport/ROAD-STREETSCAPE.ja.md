# 市街地の道路名板、信号機、舗装メッシュ

[原文](ROAD-STREETSCAPE.ko.md) · [English](ROAD-STREETSCAPE.en.md) · 日本語

遠くから道路が見える地図にとどまらず、近距離で車道と歩道の層を読み取れる慶州を目指す。既存の市道路タイルを残し、確認できる市街区間を別の地理参照レイヤーで補強した。

## 根拠と実装

- [OpenStreetMap公開地図API](https://api.openstreetmap.org/api/0.6/map?bbox=129.198%2C35.827%2C129.226%2C35.845)から2026-11-26の作業時に市街矩形を取得。[ODbL著作権表示とライセンス](https://www.openstreetmap.org/copyright)とともに再現可能な縮約データを提供する。原本SHA-256は[ローカルデータ](../../data/road-streetscape.osm.odbl.json.gz)のメタデータにある。道路線形・ノードID、公開道路名とローマ字、種別・表面タグ、信号ノードのみを保存した。ブラウザーもBlenderも運用中にOSM APIを呼ばない。
- [住所情報施設規則の別表2](https://www.law.go.kr/LSW/flDownload.do?bylClsCd=110201&flSeq=142695775&gubun=)から、青地、丸い角、白い縁、大きなハングルと補助ローマ字の比率を参照。.80 × .20 m、厚さ3 mmの板は編集可能な近似テンプレートである。原資料にない基礎番号や方向表示は入れていない。[別表6](https://www.law.go.kr/LSW/flDownload.do?bylClsCd=110201&flSeq=142695833&gubun=)の横型を参考にしたが、現場の取り付け位置や寸法を測量したわけではない。
- [道路交通法施行規則の別表3](https://www.law.go.kr/flDownload.do?bylClsCd=110201&flSeq=161794255&gubun=)の横型三色信号の筐体1,065 × 355 mm、レンズ径300 mmをモデル基準にした。三レンズ、奥行きのある遮光ひさし、補強腕、支柱、基礎を厚みのある形状にした。道路端を見つけて支柱を置き、車道側に腕を伸ばす。各交差点の実支柱数、配線、矢印の種類、周期は未確認。赤はモデルを判読するための固定例であり、リアルタイム信号や運転案内ではない。
- 原資料に `surface` のある市街44区間に路面を追加した。既存標高と道路表面の実三角形に沿って、厚いアスファルト路肩・骨材、石・砂利・コンクリート面、かみ合う舗装ブロック、分節コンクリート縁石を置いた。既存車線に重ならないようアスファルトは縁の帯だけ。縁石そのものはOSMで実測されたものではない。市全域の道路の近接詳細ではない。
- 路面を `Asphalt`、`AsphaltAggregate`、`Paving`、`Stone`、`Gravel`、`Concrete`、`GraniteCurb` などで区別する。断面は上面、両側、底、両端が閉じた立体。板、縁、文字、レンズ、遮光ひさし、舗装、骨材すべてがメッシュ。インストール済み公開Noto Sans CJKのベクトルを形状化し、GLBからテクスチャや外部フォントは要求しない。

## 確認範囲

| 項目 | 件数 |
| --- | ---: |
| 市街の公開道路・歩道way | 916 |
| 地図上の信号ノード | 38 |
| 統合後の交差点候補 | 19 |
| 道路外の路肩を確認できた信号モデル | 16 |
| 再利用道路名板 | 16 |
| OSM表面タグを用いた立体舗装 | 44 |
| 縁石 / 独立舗装ブロック / 骨材 | 990 / 4,838 / 13,546 |

支柱を置ける道路脇を確実に見つけられなかった三群には無理に信号を置いていない。サンプルGLBでは板と信号の共通メッシュを複製配置し、同じ道路名の文字も共有した。`road-streetscape.glb` は既存ワールド座標のkm単位。メートル編集版は分離しやすいようコレクションに保存した。[詳細インデックス](../../data/road-streetscape-metrics.json)に原本ノード・way IDと位置を記録した。

![慶州の布石路と瞻星路の交差部のメッシュ](../renders/gyeongju-road-streetscape.jpg)
![布石路の浮き出し文字メッシュと白縁](../renders/gyeongju-road-streetscape-plaque.jpg)

## 編集と再現

地図メニューの**布石路・瞻星路交差点**では信号と名板、**布石路1050番キル · 舗装路地**では個々の3D舗装ブロックを道から確認できる。[再利用Blenderライブラリ](../../models/road-streetscape-kit.blend)の板・文字・信号は共有メッシュで、別地点に置いたり全域アセンブリに読み込んだりできる。既存の全域Blender原本を上書きしない。

ルートでVite依存を入れる。Blender 4.3以上、展開済み原本GLB、ハングルフォントが必要。ローカルパスは環境に合わせる。

```sh
node scripts/unpack-world-glbs.mts out/world-editable
blender -b --python-exit-code 1 --python scripts/build-road-streetscape.py -- \
  --repo . --terrain out/world-editable --snapshot data/road-streetscape.osm.odbl.json.gz \
  --font /usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc \
  --blend out/gyeongju-road-streetscape.blend --glb out/road-streetscape-raw.glb \
  --stats data/road-streetscape-metrics.json
gltfpack -i out/road-streetscape-raw.glb -o assets/road-streetscape.glb -c -kn -km -ke -vpf -vp 20
node --test tests/road-streetscape.test.mts
```

最終ウェブGLBをNodeのThree.jsパーサーで読み、二つの共有枠が別支柱・別位置でも同じメッシュIDであること、境界と各材質が想定どおり、テクスチャなしを確認した。標識・信号・3D舗装をBlenderの市街データに重ねて目視した。レンダーの周辺建物は既存公開地図に基づく近似。

[布石路・瞻星路の車線 第2回：地表に沿う外側線・中央線・停止線](POSEOK-LANE-MARKINGS.ko.md)
