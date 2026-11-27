# 皇理団キルのスカンクワークス · 布石路1058-3の外観と韓屋の中庭

[原文](SKUNKWORKS-HANOK-CAFE.ko.md) · [English](SKUNKWORKS-HANOK-CAFE.en.md) · 日本語

布石路から見える皇理団キル店の三棟と間の中庭を再現した。緑屋根や遠景用の仮の韓屋ではなく、道から近づくと見える中庭側の軒、木製建具、敷石、屋外椅子が実際のBlenderメッシュである。西隣のRYOMI（布石路1058-1）、既存道路、皇南市場周辺は維持した。

## 現地写真で確認したこと

- [慶州市文化観光の店舗案内](https://www.gyeongju.go.kr/tour/page.do?cmd=2&con_uid=27&mnu_uid=4812)と[市の公開外観写真](https://www.gyeongju.go.kr/upload/ckuploads/2020/20200204/5444BAAFDB6E4B26AAB82023F77A2023.jpg)で、住所、三棟、車道側に開いた前庭、木の周りの石、明るい背付き椅子、白い基壇塀と灰黒の瓦、木製建具の対比を確認した。2020年は掲載ファイルパスの年で、撮影年の確定ではない。
- [店舗プロフィール](https://www.daangn.com/kr/local-profile/%EC%8A%A4%EC%BB%B9%ED%81%AC%EC%9B%8D%EC%8A%A4-9thbhgt2udvz/)と[公式チャンネル](https://www.instagram.com/skunkworks_official/)で支店を特定し、[2025-05-04の訪問記](https://gosary.tistory.com/260)の外写真で道路脇の低い白塀、踏み石、右の木製格子、長い軒裏を照合した。照明の点いた写真は窓と塀の形を読むだけに使い、営業状況や照明仕様の確認ではない。
- [OSM店舗ノード11539409273](https://www.openstreetmap.org/node/11539409273)、[右棟1481128744](https://www.openstreetmap.org/way/1481128744)、[左棟1481128745](https://www.openstreetmap.org/way/1481128745)、[奥棟1481128746](https://www.openstreetmap.org/way/1481128746)を照合した。[RYOMI 1481128754](https://www.openstreetmap.org/way/1481128754)は別輪郭。OSMは平面位置と範囲の根拠で、屋根高と曲率、椅子、材質、樹種、内部は測量されておらず近似または省略。© OpenStreetMap contributors、ODbL。

## Blenderで作った箇所

1. **三棟と地面：** 既存 `terrainland` の三角形から高さを読んだ。箱型の屋根一つにまとめず、棟ごとの長さ、向き、高さ、境界を合わせた。中庭側はガラスの反射、下部木板、柱、奥行きのある建具格子を分けた。裏の未確認面は単純な外壁。注文・客席の内部はない。
2. **軒と屋根：** 隅に向けて高さを次第に変え、谷を作る平瓦と覆う半円瓦を分離した。近くで見える露出面、水切り端、棟、丸い垂木断面は実メッシュ。隠れる裏面の繰り返しは省き、ウェブ三角形を削減した。
3. **中庭：** 敷石の切り縁と厚みを作り、目地の下に地形に合う別の下地を置いた。中央の木に支柱を置き、枝先に小葉の個別メッシュを作った。木・石の質感、石囲い、少しずつ回した丸テーブルと背付き椅子を分けた。幹・樹冠は写真を参考にし、樹種は特定していない。人、メニュー、宣伝、写真テクスチャは入れない。
4. **表面：** Poly HavenのCC0 [Granite Tile 04](https://polyhaven.com/a/granite_tile_04)、[Rock Boulder Dry](https://polyhaven.com/a/rock_boulder_dry)、[Dark Wooden Planks](https://polyhaven.com/a/dark_wooden_planks)を小さなアルベド・ノーマルに加工した。瓦の暗いアルベドは別途補正した。.blendとGLBに格納するが、店舗の木材や瓦を現地でスキャンしたものではない。

## 既存の街並みとの合成検証

- 元のOSM輪郭から街モデルの壁・屋根の三角形座標と材質の所属を計算した。追加モデルが準備できたときのみ、店の壁36面・屋根16面、計52三角形を隠せる。元の `city-detail.glb` は変更しない。手前と奥の屋根が同名でも住所・座標で各面を区別した。RYOMIを含む隣接22輪郭は不変。所有範囲の主張が重なれば、問題を隠さず置換レイヤーの準備を拒否する。
- 最終モデルをThree.jsとMeshoptで復号し、旧市街道路、残す隣接面、詳細RYOMI GLBと水平投影を照合。元の候補1,339面で正面積の重複は0。実アスファルト同士の自己比較で衝突を検出できることも確認した。現地で道路と地図が常にcm単位で一致するという意味ではない。
- 下のCycles二枚は既存の市街・道路・RYOMI実アセットから抽出した同じ空間とレンズを使用し、違いは52面と新外観の差し替えのみ。材質入り単体GLBの復号も確認した。運用画面や現地夜景の写真ではない。

| 以前の単純な外形 | 外観と中庭追加後 |
| --- | --- |
| ![布石路から見た旧建物輪郭](../../renders/skunkworks-before.jpg) | ![同じレンズで見た韓屋三棟と中庭](../../renders/skunkworks-after.jpg) |

![中庭の近くから見た個別の敷石、組み上げた屋根と建具](../../renders/skunkworks-courtyard.jpg)

## 次のカフェ候補

| 候補 | 実資料 | 追加前に残る確認 |
| --- | --- | --- |
| **カフェヌン**、布石路1068番キル3 | [慶州市資料](https://www.gyeongju.go.kr/tour/page.do?cmd=2&con_uid=26&listType=list&mnu_uid=2501&pageNo=29&sortKwd=name&srchKwd=)、[住所が一致する写真付き訪問記](https://k-sein.tistory.com/158) | 旧「皇南湯」の看板と屋上手すりが要点。時期の異なる写真の外観を合わせ、店舗と隣店の輪郭を確定する。 |
| **カベヒャンジュ**、布石路1063 | [慶州市の焙煎店紹介と外観](https://search.gyeongju.go.kr/tour/page.do?cmd=2&con_uid=6866&mnu_uid=2287) | 現行の正面は維持。次は灰色れんが、奥行きのあるガラス枠、歩道入口との整合。スカンクワークス風の瓦に一律変更しない。 |
| **オリーブ**、沙正路57番キル7-6 | [慶州市の庭写真](https://www.gyeongju.go.kr/tour/page.do?cmd=2&con_uid=7295&listType=list&mnu_uid=2287&pageNo=1&sortKwd=&srchKwd=)、[庭と入口が見える訪問記](https://jamb0ng.tistory.com/entry/%EA%B2%BD%EC%A3%BC%ED%99%A9%EB%A6%AC%EB%8B%A8%EA%B8%B8-%EC%B9%B4%ED%8E%98-%EC%98%AC%EB%A6%AC) | 現行モデルは不変。次は入口の石塀から本棟・別棟の庭境界と大木の位置を確認する。 |
| **ビファコーヒー**、沙正路50番キル6 | [市の店舗一覧](https://www.gyeongju.go.kr/hwangridan/user/storeList.nm?tpbizNm=%EC%B9%B4%ED%8E%98)、[店舗による設備写真と文](https://www.daangn.com/kr/local-profile/%EB%B9%84%ED%99%94-wnp41jdtqn2m/) | 螺鈿の内部より境界と看板を先に。反対側の路地写真を得た後、不明な裏庭と背面は省く。 |

## 再生成

```sh
node scripts/extract-skunkworks-host.ts assets /tmp/skunkworks-host.json
blender -b -t 6 --python-exit-code 1 --python scripts/build-skunkworks-exterior.py -- \
  --plan data/skunkworks-facade-source.json --host /tmp/skunkworks-host.json \
  --materials assets/materials/skunkworks --out /tmp/skunkworks
npx --no-install gltfpack -i /tmp/skunkworks/skunkworks-raw.glb \
  -o assets/skunkworks-hanok-exterior.glb -cc -vp 13 -vt 12 -vn 9 -kn -km
node --test tests/skunkworks-hanok-exterior.test.mjs
```
