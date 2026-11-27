# 慶州五陵・崇徳殿本殿の公開外観

[原文](GYEONGJU-SUNGDEOKJEON-EXTERIOR.ko.md) · [English](GYEONGJU-SUNGDEOKJEON-EXTERIOR.en.md) · 日本語

慶州市塔洞77の**崇徳殿本殿（崇德殿）**1棟だけを制作しました。新羅始祖の朴赫居世を祀る朝鮮時代の祭殿で、五陵の既存墳丘5基や仁旺洞の崇恵殿とは別です。現存する正面三間・側面二間の切妻屋根、朱柱、緑の扉、小さな花崗岩基壇を造形しました。付属建物、紅箭門・迎崇門・粛敬門、祭祀・生活、境内の通行、室内・収蔵品は再現せず、入室できない閉じた外装です。

## 写真で本殿と門を見分ける

- [国家遺産庁の指定資料](https://www.heritage.go.kr/heri/cul/culSelectDetail.do?ccbaCpno=3413702540000&pageNo=1_1_1_1)と[慶尚北道の指定遺産解説](https://www.gb.go.kr/Main/open_contents/section/art/page.do?cmd=2&id=001321&mnu_uid=15676)で所在地、正面三間・側面二間切妻、本殿と付属門の区別を確認しました。道資料の1429年創建・1735年修理は、現存木材の年代や初期の姿を示すものではありません。
- 市公開の[写真1](https://www.gyeongju.go.kr/gyeongjuimage/page.do?cmd=2&con_uid=5339&mnu_uid=2421&pageNo=1)・[写真2](https://www.gyeongju.go.kr/gyeongjuimage/page.do?cmd=2&con_uid=5340&mnu_uid=2421&pageNo=1)は紅箭門と模様付き三門であり、本殿には使用しません。[慶州新聞の本殿写真](https://www.gjnews.com/news/view.php?idx=32356)と[内三門との区別を示す写真](https://dapsa.kr/blog/?p=60743)で木製緑扉3つ、朱柱、局所の丹青と扁額を照合しました。広い施設名や写真の題名だけで形を選んでいません。丹青模様、色、瓦、高さは近似で、写真、書体の拓本は同梱しません。
- [OSM 名称点 N4393043890](https://www.openstreetmap.org/node/4393043890)は東の三門外周 [W1430297524](https://www.openstreetmap.org/way/1430297524) にかかります。北向きの [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) と公開写真の庭・建物の関係から、約20.26 m西の [W1430297522 v1](https://www.openstreetmap.org/way/1430297522) を本殿と解釈しました。航空画像・OSM・公開写真による識別で、図面や測量ではありません。東向きと4点外周約12.44×7.62 mをワールドに反映しました。航空タイルと写真の原本は配布しません。
- 既存配布 `gyeongju.glb`、Git blob `936fec0a7e2bb40502693912f4f647e30812f7dd` の Copernicus DSM 2面から、中心表示高81.240824 mと各頂点を読みました。基壇下面は各地面より0.19 m下から始まり、手前の浅い石段は写真に見える範囲だけです。現地標高や段数の実測ではありません。
- ローカル既存の五陵・道路・市街 GLB の元三角形と余裕のある `14×9.1m` の外周を比較し、投影交差は0。4 mの余裕を加えた矩形でも五陵の木は最短37.8 m離れています。詳細市街 OSM に一致する建物候補はなく、五陵 GLB のバイト、森林・花壇、地面・道路・衝突規則は変更していません。

## 原稿と検証

20個の編集可能な部材で韓屋外装を制作しました。緑の扉は板、継ぎ目、金属輪を表現し、内面を省きました。瓦の列、軒丸瓦、見える垂木は別テクスチャなしの実メッシュです。外から見える扁額名は現代の公開書体で輪郭化しました。プレビューの地形・照明は Blender のみ。Meshopt と材質別結合で44→23ドローになり、32,430三角形を維持しました。

```sh
python scripts/derive-sungdeokjeon.py historic-public.osm data/gyeongju-sungdeokjeon-exterior.json
node scripts/inspect-sungdeokjeon-context.ts assets data/gyeongju-sungdeokjeon-context.json
python scripts/prepare-sungdeokjeon-place.py src/gyeongju-sungdeokjeon-exterior-place.json
blender -b -t 8 --python-exit-code 1 --python scripts/build-sungdeokjeon.py -- build-sungdeokjeon --render
gltfpack -i build-sungdeokjeon/gyeongju-sungdeokjeon-exterior.glb -o assets/gyeongju-sungdeokjeon-exterior.glb -cc -vp 16 -vn 10 -km
node --test tests/gyeongju-sungdeokjeon-exterior.test.mts
npm run build
CHROMIUM=chromium SHOT_DIR=build-sungdeokjeon node tests/browser-gyeongju-sungdeokjeon-exterior.ts
```

必要なら公開 Noto Serif CJK のパスを `--font` で指定してください。実アプリの `?place=sungdeokjeon` と既存の `?place=oreung-mounds`、Cycles で全景と丹青・三つの扉の正面を確認しました。範囲と色は公開写真に基づき、現在の出入りの案内ではありません。

[第14回編集用原稿の崇徳殿シーン](../../../models/gyeongju-night-facilities-14.blend)

| 公開全景 · Blender Cycles | 本殿正面 · Blender Cycles |
| --- | --- |
| ![崇徳殿正面と既存地形](../../renders/gyeongju-sungdeokjeon-exterior-overview.jpg) | ![朱柱の三間と屋根](../../renders/gyeongju-sungdeokjeon-exterior-facade.jpg) |

[五陵とは別の地点として選んだ実 Chromium](../../renders/gyeongju-sungdeokjeon-exterior-browser.jpg)。
