# 慶州市庁舎・本館の公開正面外観

[原文](GYEONGJU-CITYHALL-EXTERIOR.ko.md) · [English](GYEONGJU-CITYHALL-EXTERIOR.en.md) · 日本語

これは本館正面の初回作業記録。新館・増築棟・別館を追加した最新版は[庁舎外装の続編開発記録](GYEONGJU-CITYHALL-CAMPUS.ko.md)を参照。

既存の慶州市庁舎の位置マーカーを、公開写真に見える本館正面と西側の低い接続部の立体外観で補強した。縦長の明るい石柱、その後ろの暗い格子状ガラス、上部の細い窓列と明るい帯、屋根の太陽光パネル列、正面の浅い石製ひさしは分離可能なBlenderメッシュである。前面地面は写真と既存の慶州の地形を参照した薄い表示用の舗装・緑地で、実際の駐車枠や車両通行を示すデータではない。

## 比較資料と範囲

- [慶州市公式の庁舎航空外観図](https://www.gyeongju.go.kr/open_content/ko/page.do?mnu_uid=1584)で本館を周囲の建物と区別した。資料の公共ヌリ第1類型表示に従い、航空写真は建物の区別にだけ参照し、画像原本は埋め込んでいない。庁舎の部署案内や実際の屋内配置・運用は使っていない。
- [2022年の浦項CBS外観写真](https://ph.nocutnews.co.kr/news/5691175)、[2024年の慶北新聞外観写真](https://www.kbsm.net/news/view.php?idx=438956)、[2025年10月の公開正面写真](https://v.daum.net/v/20251015175513831)を比較し、変わらない建築輪郭を確認した。一時的な横断幕、電光掲示板の内容、車両やその配置、人、旗はモデル化していない。ガラス面は不透明で内部空間はない。
- [OpenStreetMap Way 1138401440](https://www.openstreetmap.org/way/1138401440)には庁舎の複数の接続部が含まれる。公式航空写真を参照し、主正面と西側の低い棟の外形を分けた。地図から求めた主正面の長さは約53.58m、後方への奥行は約18.56m。接続部の区分線、外装部材の高さや詳細寸法、前面の舗装・植栽位置は実測ではなく視覚的な推定である。[© OpenStreetMap contributors、ODbL 1.0](https://www.openstreetmap.org/copyright)。楊亭路や広域地形は切り取っていない。
- 他の庁舎建物・部署・内部の運用・出入り管理・保護設備は除外した。固定式の外部銘板には公共機関名だけを表示した。

## 成果物と確認

- [編集用Blender](../../../models/gyeongju-night-facilities-04.blend) · [全景のCycles静止画](../../renders/gyeongju-cityhall-exterior.jpg) · [正面詳細のCycles静止画](../../renders/gyeongju-cityhall-exterior-detail.jpg) · [実際の地図のChromiumキャプチャー](../../renders/gyeongju-cityhall-exterior-browser.jpg)。
- ウェブの`assets/gyeongju-cityhall-exterior.glb`は、座標の量子化・三角形の簡略化なしに、元の2,526,700 BからMeshoptで1,007,624 Bに圧縮した。Blender原本はメートル座標で編集でき、GLBは慶州地図の既存座標とCopernicus DSM表面に直接合う。Blenderの手続き的な壁・石の細かな凹凸はウェブに埋め込まず、参照写真も含めていない。
- Chromiumの実際のローカルビルドを`?place=cityhall`で開き、専用モデルを読み込むことを確認した。配信完了を示すものではない。

```sh
python scripts/extract-cityhall-exterior.py --osm /path/to/public-osm-area.xml
blender -b --python-exit-code 1 --python scripts/gyeongju-cityhall-exterior.blender.py -- /tmp/cityhall --render
node_modules/.bin/gltfpack -i /tmp/cityhall/gyeongju-cityhall-exterior.glb -o assets/gyeongju-cityhall-exterior.glb -cc -noq -kn -km
node --test tests/gyeongju-cityhall-exterior.test.mts
npm run build
CHROMIUM=/path/to/chromium SHOT_DIR=/tmp/cityhall node tests/browser-gyeongju-cityhall-exterior.ts
```

銘板の文字はローカルのNoto Sans CJK（OFL 1.1）を使ってメッシュに変換した。フォントバイナリーは成果物に含まない。必要なら`--font`で同じフォントファミリーのインストール先を指定できる。
