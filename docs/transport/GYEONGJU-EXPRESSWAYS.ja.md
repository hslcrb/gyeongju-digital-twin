# 慶州市の高速国道とインターチェンジ

[原文](GYEONGJU-EXPRESSWAYS.ko.md) · [English](GYEONGJU-EXPRESSWAYS.en.md) · 日本語

慶州市の行政境界内にある**京釜高速道路（1号）、東海高速道路の釜山–浦項区間（65号）、北部の大邱–浦項高速国道区間（20号）**で、方向別の本線と出入口ランプを独立したBlenderモデルにした。慶州・西慶州・東慶州・南慶州の各ICへの進入部と北部本線をカメラ位置として登録できる。市の告知に従い、2025年に韓国道路公社が承認した旧乾川ICの現名称、**西慶州IC**を使用した。本線・ランプ・橋の舗装アセットであり、料金所と営業所の建物は別レイヤーである。

## 公開根拠とモデルの範囲

- 原資料：© OpenStreetMap contributors / [ODbL 1.0](https://www.openstreetmap.org/copyright)。プロジェクトの道路線形のOSM way IDを、APIの現行バージョン・ノードID・車線／橋梁／トンネルタグと照合した。市境を横切るところだけで新たに切断し、ICの異なる経路種別は適当に接続せず、実際に共有するOSM座標でだけ結合した。反対方向の車道を一本の幅広い道路にまとめていない。
- 資料：[慶州市の西慶州IC名称変更告知](https://www.gyeongju.go.kr/news/page.do?mnu_uid=1336&parm_bod_uid=296372&step=258)、[国家交通情報センターの高速道路CCTV路線](https://www.utic.go.kr/guide/cctvOpenData.do?key=5ZkrPBAt9seZyfWiqj13dCD6C5G0cBvhTZhr1SGQ)、[国家法令情報センターの道路構造・施設基準](https://www.law.go.kr/LSW/lsInfoP.do?lsiSeq=286673)。
- `width` があれば優先し、なければタグの車線数と国の設計基準の最小幅を見た目の参考とした。車線数がないリンクには、数や区分を推定してデータを補わず、舗装には種別ごとの既定幅だけを使った。道路標示の位置・模様は別途測量した値ではない。
- アスファルト、路肩、側壁、底面が閉じた立体断面を形成する。橋梁タグを確認できたリンクは厚みのある別デッキ。標高は既存250 m Copernicus DSMと同じ三角形補間面を使い、一般区間の勾配が変わるところで追加サンプリングした。橋梁の高さは接続点間の近似で、橋脚や正確な構造は描いていない。
- OSMトンネル22リンクは元データに残すが、**地上に架空の道路は描かない**。未確認のトンネル内部、出入口建築、実際の路面幅、片勾配、料金設備まで100%同じとは言えない。地形表示用であり、運転・施設運用用ではない。

## 検証

実際のプロジェクト境界で切り出した257リンク（地上本線92、地上ランプ57、橋梁タグ86、トンネル22）と車線タグ194件。方向別中心線の合計は本線87.940 km、ランプ19.891 km、橋梁13.000 km、データのみに残るトンネル30.435 km。往復を合算した値であり、市域通過路線の公称延長とは異なる。実Meshopt GLBのカーブと区間形状、データソースの2件の検査に合格し、Blender Cyclesで四つのIC周辺の実際の経路を描画した。

アセットがロードされると広域概要GLBの `motorway` と `motorway_link` だけを置き換える。旧詳細道路タイルは道路種別ではなく材質でまとめているので、メッシュをすべて隠すと他の道路も消える。将来、詳細タイル一式を同時に有効化する場合は、生成段階で種別ごとに分け直し、重複を確認する必要がある。

```bash
# raw/wayids-*.json은 기존 gyeongju-scene.json.gz의 OSM ID를
# https://api.openstreetmap.org/api/0.6/ways.json?ways=... 에 묶음으로 요청한 응답.
# raw/repair.json은 타일 경계에서 분할된 추적용 원래 ID 확인 응답(시 내 우회 ID 없음).
python scripts/prepare-gyeongju-expressways.py data/gyeongju-scene.json.gz raw data/gyeongju-expressways.odbl.json.gz
blender -b --python-exit-code 1 -P scripts/build-gyeongju-expressways.py -- data/gyeongju-expressways.odbl.json.gz data/gyeongju-scene.json.gz out/expressways --render
npx --no-install gltfpack -i out/expressways/gyeongju-expressways.glb -o assets/gyeongju-expressways.glb -cc -vpf -vp 16 -vn 10 -kn -km -ke
node --test tests/gyeongju-expressways.test.mjs
```

## 本番用GLBとシーン品質

未圧縮のGLBは13,917,960バイト、本番用Meshopt GLBは1,790,376バイト（約87.1%減）。以前の圧縮設定より位置精度を高め、市域全体の座標で細い標示や端部の位置誤差が増えるのを抑えた。元メッシュを削除せず、本線やICの線形も変えていない。新ファイルの読み込み後にだけ広域の旧高速道路概要面2枚を非表示にし、鉄道と一般道路を残す。舗装材質で統合された広域道路タイルから高速道路だけを一括削除できないため、全アスファルトは切り抜かない。

![四つのICを比較した実際のBlender鳥瞰画像](../renders/gyeongju-express-interchanges.jpg)

![東慶州ICの実際のChromium画面](../renders/gyeongju-expressway-web.jpg)
