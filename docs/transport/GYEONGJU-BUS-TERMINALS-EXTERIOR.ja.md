# 慶州の二つのバスターミナル：別々の現役施設の公開外観

[原文](GYEONGJU-BUS-TERMINALS-EXTERIOR.ko.md) · [English](GYEONGJU-BUS-TERMINALS-EXTERIOR.en.md) · 日本語

慶州高速バスターミナルと慶州市外バスターミナルは、道路向かいの一つの停留所でも統合建物でもない。[慶州市の交通案内](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4836&wifiType=c)は**高速：太宗路685番キル2**、**市外：江辺路184**と区別する。[市の2026年資料](https://search.gyeongju.go.kr/news/page.do?mnu_uid=1334&pageNo=26&pageOrder=0&pagePrvNxt=1&pageRef=0&parm_bod_uid=312129&parm_mnu_uid=0&srchBgpUid=-1&srchColumn=&srchEDate=9999-12-31&srchEnable=1&srchKeyword=&srchSDate=1960-01-01&srchVoteType=-1&step=258)も現行施設と延期された統合構想を分けている。統合案はモデル化していない。

| 対象 | 公開出典と適用範囲 | ウェブ場所ID |
| --- | --- | --- |
| 高速バスターミナル | [OSM 1334007334](https://www.openstreetmap.org/way/1334007334)、[公式観光案内](https://www.gyeongju.go.kr/tour_bak/page.do?mnu_uid=2382)、[慶州市の現況位置図](https://www.gyeongju.go.kr/design/mayor2022/file/20240805_07.pdf#page=15)、[地図画像](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/19/206170/450310)で南側本館と低い北側屋根の折り返しを確認した。最近の公式正面近景は確認できず、外壁の帯や窓・扉は控えめに近似した。施設名は自作文字メッシュで表示し、現物の看板形状や店の商標はコピーしない。 | `busterminal`（既存リンク維持） |
| 市外バスターミナル | [OSM 1334007333](https://www.openstreetmap.org/way/1334007333)、[慶州市の写真・2022年公共デザイン事業](https://www.gyeongju.go.kr/webzine/GJstory/vol154/html/sub1-4.html)、[西の公開広場の地図画像](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/19/206168/450308)に合わせ、長い白壁、青の正面帯、緑の陸屋根、円柄の舗装広場を区別した。写真の政府・企業ロゴは省き、施設名だけをハングルのメッシュにした。 | `intercity-bus-terminal` |

OSM上の両施設は約160 m離れ、元地図の外形を維持した。高さや窓、舗装模様の寸法は実測でなく写真・地図からの近似。内壁、事務・運用空間、警備設備、時刻表、背面の車両動線、乗り場詳細、店舗、人物写真は作っていない。公開広場の描写は開放状況や実際の歩行経路を示さない。元写真も地図タイルも含まない。OSM contributors、[ODbL 1.0](https://www.openstreetmap.org/copyright)。

## 接地と既存プロキシ

`data/gyeongju-bus-terminal-context.json`の都市地表三角形を直接読み、基壇と舗装の高さを合わせた。元の都市モデル、道路、衝突体は変更していない。既存一般建物の所有者との一致は、長さとチェックサムを伴う別のマスクデータに保持する。市外22面（壁16＋屋根6）、高速25面（壁18＋屋根7）、計47面は検査済みの**ローカル基準GLBでだけ**有効。そのSHA256は `d845fc685b6bf06a3ec2df9a5eab2fa169f8995ec5c7f8da2d2ee12883a16486`。本番の異なるバイト列への適用は未検証。全SHA256とノードごとのインデックス順・ハッシュが一致しない場合に推定マスクは適用しない。同じ元データの別施設置換があれば、元インデックスから対象の和集合を求め、一度だけフィルターする。このフォルダーは本番マスクや既存モデルを置き換えない。

## 同じ都市原本で二つのモデルの面を結合

配布とBlender編集版の準備では、現在のチェックアウトの `city-detail.glb` を直接読み、両ターミナルの材質、壁・屋根の頂点、実際の面数を照合する。旧検証の順番はそのまま流用しない。校村と両ターミナルが一部の材質ノードを共有するため、未変更原本で和集合を求める。両オーバーレイが有効なら校村82面とターミナル47面、計129面だけを除く。未準備またはブラウザーの実ファイルハッシュが異なる場合は既存建物へ戻る。地形三角形60枚の中心高さの変動も照合する。

## 結果と検証

- [編集可能なBlender](../../models/gyeongju-night-facilities-09.blend)一つと配置済みウェブGLB一つの中に、二つの外観を別コレクションでまとめた。編集原点はメートル単位で、`coordinate_origin_world_metres` にワールド原点を記録する。ウェブGLBにはプレビュー地面、カメラ、照明を入れない。
- [高速ターミナルCycles](../renders/gyeongju-bus-terminals-exterior-express.jpg) · [市外ターミナルCycles](../renders/gyeongju-bus-terminals-exterior-intercity.jpg) · [高速Chromium](../renders/gyeongju-bus-terminals-exterior-express-browser.jpg) · [市外Chromium](../renders/gyeongju-bus-terminals-exterior-intercity-browser.jpg)。
- Chromiumでは新アセットと凍結した基準都市GLBを一緒に描画してローカル検証した。写真とマスクは本番配信確認ではない。統合では場所ごとのカメラを使い、アセット全体の境界で合わせ直さない。

```sh
node scripts/inspect-terminal-context.ts assets data/gyeongju-bus-terminal-context.json
python scripts/derive-terminal-proxy-candidates.py data/city-detail.json.gz data/gyeongju-scene.json.gz /tmp/terminal-owner.json
node scripts/derive-terminal-proxy-triangles.mjs assets/city-detail.glb /tmp/terminal-owner.json data/gyeongju-bus-terminal-proxy-triangles.json
blender -b --python-exit-code 1 --python scripts/build-gyeongju-bus-terminals.py -- /tmp/terminal --render
npx --no-install gltfpack -i /tmp/terminal/gyeongju-bus-terminals-exterior.glb -o assets/gyeongju-bus-terminals-exterior.glb -cc -noq -kn -km
node --test tests/gyeongju-bus-terminals-exterior.test.mjs
CHROMIUM=chromium SHOT_DIR=/tmp/terminal-web node tests/browser-gyeongju-bus-terminals-exterior.ts
```
