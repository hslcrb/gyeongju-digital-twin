# ウヤン美術館の公開正面：普門路484-7

[原文](WOOYANG-MUSEUM-EXTERIOR.ko.md) · [English](WOOYANG-MUSEUM-EXTERIOR.en.md) · 日本語

普門観光団地の美術館を認識できるよう、公開入口側の淡い石壁、高低の金属採光屋根、黒い石の曲面入口とガラス外装を作りました。ベージュ面、暗い石、低く広い入口、高さの違う銀灰色屋根を一緒に読める範囲です。運用室、ガラス内部、作品・彫刻、カフェの看板とロゴ、ヒルトンホテルや他棟は含みません。

## 公開根拠と建物の特定

| 資料 | 反映した内容 |
|---|---|
| [公式紹介](https://wooyangmuseum.org/introduction)、[公式全景](https://cdn.imweb.me/thumbnail/20250812/f1d5602a1585d.jpg) | **慶州市普門路484-7（新坪洞370）**、淡い石面、高低の金属屋根、明るい平らな笠と暗い曲面、入口舗装。テクスチャにはしていない。 |
| [韓国文化院連合会の現地正面](https://ncms.nculture.org/exotic-museums/story/8753) | 曲面下の暗い石板、下部ガラス、明るい縦柱、平らな入口庇。仮設ポスターと作品は除外。 |
| [慶州市文化観光](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4723) | 施設名と公開住所を再確認。 |
| [OpenStreetMap way 639679245](https://www.openstreetmap.org/way/639679245)、[Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) | 両屋根の向き、正面の後退部と曲面を航空z18・輪郭で照合。画素間隔からの実測ではなく、隣接OSMサービス道との干渉を検査。 |

同住所の公開POIの一部は約190 m南で、航空の本館とは一致しません。公式全景に合うOSM建物と航空画像を優先し、新しいWGS84の焦点は**東経129.2858428440、北緯35.8414299478**です。OSMは現地測量や地籍に代わりません。

## 再現基準

* 低い屋根4列、高い屋根4列の非対称曲線を閉じたメッシュにし、長い継ぎ目は連続した帯にしました。色照明や写真なしで亜鉛色金属、灰褐色石、炭色石、青緑ガラスの反射と粗さを分けています。
* 石目地、水平笠、縦枠・柱、淡色平庇、入口ガラス戸・取手、曲面部の低い多角採光覆いは外から見える範囲だけです。目地数・扉割り・反射色・屋根高は写真近似。高所視点で切れたり他棟と一体に見えたりしないよう、正面につながる二屋根だけに閉じた単純外装を置きました。背面内装、設備、通行は再現せず、ガラスの奥は透けません。
* 入口の狭い舗装だけを作りました。ランタイムの地域DSM三角形を抽出し、各角を補間面より約7.5 cm上げました。車道・公開水面を覆わず、造形物を撤去しません。
* GLBは標準原点**129.211 E／35.832 N**、X東、Y高、Z南、km。地域DSM表示座標を使用し、原本Z=0はワールド表示Y 208.64 mです。実海抜や敷居高ではなく、原本は美術館の軸に沿うメートル単位です。
* 道路、湖、木、地域GLBは維持。現行の専用代替形状がないためマスクは追加せず、他名所と別のwooyang-museum-exterior.glbにしました。src/wooyang-museum-places.jsonの公開外観リンクは地域・詳細GLBのロード後に表示します。

## ファイルと検証

* models/wooyang-museum-exterior.blendはメートル原本、assets/wooyang-museum-exterior.glbはワールド配置のMeshopt。元写真とそれを用いたテクスチャは収録しません。
* GYEONGJU_PROJECT_ASSETS=/path/to/gyeongju/assets node --test tests/wooyang-museum-exterior.test.mjs で実GLTFLoader/Meshopt、地表点、地域道路・水域との分離、OSMサービス道との最短距離、周辺施設・樹木・普門湖畔との干渉、入口カメラレイを検査。運用アセット変更時に再実行します。開発環境で実ソースGLBを使い、Cloudflare本番は変更・検証していません。

    node scripts/extract-wooyang-museum-ground.ts assets/gyeongju.glb data/wooyang-museum-ground.json
    blender -b --python-exit-code 1 -P scripts/build-wooyang-museum-exterior.py
    gltfpack -i out/wooyang-museum-exterior.raw.glb -o assets/wooyang-museum-exterior.glb -c -kn -km -ke -vpf -vp 20
    blender -b out/wooyang-museum-exterior.blend --python-exit-code 1 -P scripts/render-wooyang-museum-exterior.py

* [公開正面のCycles](../../renders/wooyang-museum-front-cycles.jpg) · [金属屋根と曲面入口のCycles](../../renders/wooyang-museum-roof-cycles.jpg)。地面は元DSM、補助車道はOSM線の中立表示で検査専用。実写合成はなく、Chromium携帯・PCも実地域・新GLBを同時にロードして確認しました。

地図形状 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)、ODbL 1.0。航空・正面写真は比較のみで再配布しません。
