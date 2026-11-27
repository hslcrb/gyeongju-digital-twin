# 皇理団キル生活文化センター：2026年9月整備後の正面

[原文](HWANGRIDAN-CENTER.ko.md) · [English](HWANGRIDAN-CENTER.en.md) · 日本語

皇南館のような伝統宿泊施設の外観では実物と異なります。この公共文化施設は曲面瓦と白い垂木の下に、厚い灰色の片持ち構造、現代的なガラス欄干、丸柱、黒い化粧レンガがあります。鮑石路1058-26、皇南館とは別の敷地です。

| 資料 | 確認箇所 |
|---|---|
| [慶州市の整備報道、2026-09-14](https://www.gyeongju.go.kr/news/page.do?mnu_uid=1335&pageNo=1&pageOrder=0&pagePrvNxt=1&pageRef=0&parm_bod_uid=332377&parm_mnu_uid=0&srchBgpUid=-1&srchColumn=&srchEDate=9999-12-31&srchEnable=1&srchKeyword=&srchSDate=1960-01-01&srchVoteType=-1&step=258) · [市提供写真を掲載した慶北新聞](https://www.kbsm.net/news/view.php?idx=533999) | 最新整備の記事と正面写真で明るい垂木、上部の吊りバナー、正面看板下の木製ルーバーと自動扉を照合。 |
| [韓国観光公社のバリアフリー観光、写真1～4](https://access.visitkorea.or.kr/ms/detail.do?cotId=f8e4ee7a-a2b3-44a9-bc5f-d3bb5583e68e) | 斜め写真で左入口上の張り出しバルコニー、右側の黒レンガ、欄干、階段と並行するスロープと手すり、自動ガラス扉、黄色い点字ブロックを確認。撮影日は断定しない。 |
| [慶州市の施設案内](https://www.gyeongju.go.kr/hwangridan/index.nm?contentId=517) · [OSM建物外周](https://www.openstreetmap.org/way/1481128675) | 住所と地上2階を確認し、公開地図の輪郭を中心・平面角度の基準にした。© OpenStreetMap contributors、ODbL。 |

## 制作範囲と解釈

- 張り出した左正面と後退した右側、スラブの高低差、ルーバーと瓦の溝、円柱、ガラス欄干の継ぎ目をメッシュにしました。下部窓は反射する外装材で、内部を透視するスキャンではありません。2階欄干は透過レイヤーとし、背後の白い欄干飾りと壁が見えます。
- 写真で確認したスロープは標識や塊ではなく、実際の傾斜メッシュ、段差、金属の手すりです。勾配、幅、扉幅の実測資料がなく、法令上のアクセシビリティ寸法や現地通行案内には使えません。自動扉は外観形状のみで、動作や内部探索はありません。
- 上部バナーは写真の大きさ、位置、色のバランスだけを参照し、絵やロゴの代わりに一般的な文字を入れました。報告にあるスロー郵便ポストは設置位置と外観を照合できず省きました。未確認の背面は中立的な壁で閉じ、正面位置はOSMの輪郭と接近方向から推定しました。元写真や地図タイルはテクスチャにしていません。
- 近接用の詳細GLBは場所選択時だけ送信します。それまでは慶州全体モデル一つで始まります。近接表示は背景の全店舗や実際の道路全区間の復元を意味しません。

## 再現手順

```sh
blender -b -t 8 --factory-startup --python-exit-code 1 --python scripts/hwangridan-center.py -- out-center --render
npx --no-install gltfpack -i out-center/hwangridan-center-raw.glb -o assets/hwangridan-center.glb -cc -vpf -vn 12 -kn -km
npm test
npm run build
node tests/browser-smoke.ts
```

Blender原本はメートル単位です。ウェブ座標は市街地OSM外周の中心と回転に合わせ、既存標高サンプルを使用します。Noto Sans CJK Boldは立体文字のメッシュにだけ使い、フォントファイルは配布しません。

![センター正面と階段・スロープのBlenderレンダー](../../renders/hwangridan-center-exterior.jpg)
![スロープ、自動扉、ガラスバルコニーのBlender近景](../../renders/hwangridan-center-ramp.jpg)
