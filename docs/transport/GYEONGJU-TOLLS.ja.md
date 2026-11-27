# 慶州の高速道路ゲート4か所：外観メッシュ

[原文](GYEONGJU-TOLLS.ko.md) · [English](GYEONGJU-TOLLS.en.md) · 日本語

慶州、西慶州、東慶州、南慶州の料金所を別々にしました。西慶州はOSMに旧「乾川IC」が残る場所で、位置ではなく名称だけ更新。[市の西慶州IC改称発表](https://www.gyeongju.go.kr/mayor/page.do?mnu_uid=1413&pageNo=47&pageOrder=0&pagePrvNxt=1&pageRef=0&parm_bod_uid=296372&parm_mnu_uid=1334&srchBgpUid=-1&srchColumn=&srchEDate=9999-12-31&srchEnable=1&srchKeyword=&srchSDate=1960-01-01&srchVoteType=-1&step=258)の区分を使用し、[韓国道路公社の営業所一覧](https://ex.co.kr/portal/biz/bbs/layout8/selectBoardList.do?bbsId=BBSMSTR_000000000691)で運用名を参照しました。IC分岐と料金所の屋根は同じ座標とは限りません。

## 慶州：2025年開通後の外観

[道路公社の開通資料](https://www.ex.co.kr/portal/biz/bbs/layout1/selectBoardArticle.do?authFlag=Y&bbsAttrbCode=BBSA06&bbsId=BBSMSTR_000000000183&bbsTyCode=BBST01&nttId=29050&pageIndex=1)と[PDF3ページの開通後写真](https://itskorea.kr/downloadFile.do?fileId=FILE_000000000106189&fileSn=1)で、入口・出口各2車線の多車線Hi-passを確認。旧写真の仕切りを、この四つの広い車線へ転用していません。

中央の高い屋根と両側の低い屋根、明るい棟・妻・軒端は別メッシュ。瓦溝・垂木も写真ではなく立体です。ハングル額、誘導塗装、一般ブース、島の保護縁、フェンス、車線上フレームを作り、現地写真と比較できるようにしました。OSM屋根外周は幅63.37 m、奥行11.48 m。軒高と曲率、一般車線・ブースの位置と数、塗装、フレーム断面はモデル値です。**写真と外周に基づく近似で、現況実測や完全複製ではありません。** 道路公社の元写真は再掲載しません。

![慶州料金所のBlender検証](../renders/toll-exterior.jpg)

## 他の三か所は異なる地図外周

| 料金所 | 地図の屋根 | 幅×奥行 | 未確認 |
|---|---|---|---|
| 西慶州 | [OSM way 915302454](https://www.openstreetmap.org/way/915302454)、長方形 | 32.76 × 12.63 m | 高さ、ブース・標識・停止線位置、外装 |
| 東慶州 | [OSM way 862107433](https://www.openstreetmap.org/way/862107433)、ずれた複合屋根 | 29.45 × 15.82 m | 高さ、ブース・標識・塗装位置、外装 |
| 南慶州 | [OSM way 1531903380](https://www.openstreetmap.org/way/1531903380)、段付き屋根 | 32.46 × 15.96 m | 高さ、ブース・標識・塗装位置、外装 |

OSMベクターは地図で測量ではありません。この三か所は同時期の写真・設計図による外観検証をせず「公開地図の屋根輪郭・外装と車線は近似」と表示します。料金ノードがなくても確認された屋根wayを使い、共通部が推定の場合に他所の瓦屋根はそのまま複製しません。

![西慶州の輪郭によるBlender検証](../renders/seo-toll-exterior.jpg)
![東慶州の輪郭によるBlender検証](../renders/dong-toll-exterior.jpg)
![南慶州の輪郭によるBlender検証](../renders/nam-toll-exterior.jpg)

## 地図・Blender統合

- 四屋根の座標と元OSMハッシュは `data/gyeongju-toll-footprints.json`。© OpenStreetMap contributors、[ODbL 1.0](https://www.openstreetmap.org/copyright)。視点中心とサイズは `data/gyeongju-toll-metrics.json`。
- 広場・車線表示の高さは基本地形の描画三角形から取り、現地標高・施工断面ではありません。高速道路との統合では二重広場と旧韓屋テスト形状を地点別に除き、一般道路を切りません。
- `toll-focus-…` で地図位置を指定。ウェブは個別軽量GLB、統合Blenderは区画・形ごとの編集部品を保ちます。実際の運転、車線選択、料金案内には使わないでください。
- Three.jsで4アセットをデコードし、OSM ID、位置、カメラ基準とメッシュ高・数を確認しました。Blender画は制作モデルで、道路公社写真ではありません。全域地図と配備は別の検査です。

## 再現

```bash
node scripts/unpack-world-glbs.mts out/world-editable
blender -b --python-exit-code 1 -P scripts/build-gyeongju-tolls.py -- \
  --input data/gyeongju-toll-footprints.json --terrain out/world-editable/gyeongju.glb \
  --out out/tolls --font /usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc
for asset in out/tolls/*.glb; do
  npx --no-install gltfpack -i "$asset" -o "assets/${asset##*/}" -c -kn -km -ke -vpf -vp 20
done
node --test tests/gyeongju-tolls.test.mts
blender -b out/tolls/gyeongju-toll-gates.blend -P scripts/render-gyeongju-tolls.py -- \
  --metrics data/gyeongju-toll-metrics.json --terrain out/world-editable/gyeongju.glb --out docs/renders
```

## ウェブ統合

慶州の旧広域ゲートは詳細GLB成功時だけ隠します。西・東・南に座標を合わせた個別GLBと既定視点を用意しました。既存の進出入と料金所の接続は共通慶州座標です。四つのウェブGLBは合計415,828バイトで、[編集Blender](../../models/gyeongju-toll-gates.blend)には四外観が入ります。

![慶州料金所の実Chromiumレンダー](../renders/gyeongju-toll-web.jpg)

[西・東・南の現正面の資料再点検](TOLL-REFERENCE-CHECK.ko.md)で機関写真と名称を再照合。現正面を十分示さないため、三か所の地図ベース外観、道路、標識は変えませんでした。
