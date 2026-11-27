# 文化文具：大陵苑正門横の路地から見える正面

[原文](MUNHWA-STATIONERY-FRONTAGE.ko.md) · [English](MUNHWA-STATIONERY-FRONTAGE.en.md) · 日本語

## 外観と確認範囲

鮑石路本線の店を重複させず、皇南洞**鮑石路1092番ギル62-4**の文化文具を追加しました。皇南パン、皇南サンド、リョミ、ミシルカフェとは別です。近隣のカフェ・ソルやビオッ、大陵苑入口施設は複製していません。

東路地からは白壁、縦板の木戸、黒枠の上下の札が見えます。上の屋根形マークと「문화문구 / 소품샵」、下の「慶州 / Boutique de cadeaux / Tourist shop / 문화문구 / 文化文具」は別部品です。正対写真がなく字形と字間は近似ですが、写真文字を切り抜かず薄いメッシュにしました。南面の明るい漆喰、黄褐色の格子と紙、低い縁側板と石台も別メッシュ。灰色の平瓦403枚（31列×13段）、丸瓦、軒端と垂木断面は建物全体を置換せず、写真で見えた斜面だけです。人、商品、可動小物、内部、営業、出入運用、庭の推定植栽は含めません。

## 根拠と限界

- [慶州市「月刊皇理団」の文化文具紹介](https://www.gyeongju.go.kr/hwangridan/article/view.nm?article_id=657&bbsId=6)で店名と住所を確認し、[路地の札](https://gyeongju.go.kr/hwangridan/images/monthly/202510/img_44.jpg)、[縁側と格子](https://gyeongju.go.kr/hwangridan/images/monthly/202510/img_46.jpg)、[軒下](https://gyeongju.go.kr/hwangridan/images/monthly/202510/img_42.jpg)の写真を照合しました。
- [同住所の新しい外観記録](https://im-bell.tistory.com/4?category=1358750)の中庭と[カカオの公開地点](https://place.map.kakao.com/1941791433)を照合。東経129.21487968、北緯35.83527922は南庭で、看板の測量点ではありません。
- [OSMの元建物 way 1481128577](https://www.openstreetmap.org/way/1481128577)、[東路地1573419804](https://www.openstreetmap.org/way/1573419804)。© OpenStreetMap contributors、ODbL。[Esri画像](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9)は路地・庭・外観の位置関係だけに使用し、写真やタイルの元画素は配布しません。
- 看板・材質・格子は写真で確認できますが、固定札の位置や寸法は測量でなく航空と路地断面の近似です。保存する道路に新しい壁や札が触れないよう試作から敷地側へ0.67 m後退。隣棟全体や背面は復元していません。

## 配置と実装

| 項目 | 値 |
| --- | --- |
| Place / GLB焦点 | munhwa-stationery-frontage / munhwa-stationery-frontage-focus |
| 路地の新しい焦点 WGS84 | 129.2149326289 E, 35.8352396674 N |
| ワールド基準 | E 351.12 m, N 364.77 m / 表示Y 86.72802734375 m |
| 地面変換前 / 観覧地点高 | 43.364013671875 / 44.039013671875 |
| 路地方向（Three） | [+0.99234216, +0.17, +0.12351938] |
| 慶州原点／軸 | 129.211 E, 35.832 N; x東、y上、−z北; m × 0.001 |

city-detail.json.gzから同じOSM建物の南二頂点を読み、その手前に薄い外装を合わせました。旧屋根の南前部だけが新屋根の下に隠れ、背面と隣棟は残ります。建物、道路、木、DSMのマスクや切断はありません。実Meshopt版で屋根前後のレイ、縁側基部12点の地面接触、札の文字、既存店舗・遺跡との分離を確認。元の路地と詳細道路のアスファルトが周辺にあることを確認し、三角形単位の2D分離軸検査を行いました。隣接道路・店舗を消したり、後で道路とずれる穴を開けたりしていません。旧カメラは向かいの壁を通ったため、隣棟を消さず焦点からx 4 m、y 1.15 m、z −0.25 mへ移動。地形・道路を読み込んだWebGL 1280 × 768と390 × 844で上下の札と木戸の見通しを確認し、カメラから7メッシュへのレイをNode検査に追加しました。

### ビルドと再現

1. Blender 4.3.2以上のヘッドレスでscripts/build-munhwa-stationery-frontage.pyを実行。展開した**実city-detail.glb**を --terrain、scripts/road-ground.pyを --ground-script、韓国語NotoSansCJK-Regular.ttcを --font、--out out/nativeを指定。
2. node_modules/.bin/gltfpack の -c -kn -km -ke -vpf -vp 20でassets/へ出力し、metrics JSONをdata/へコピー。
3. assets/に周辺の圧縮アセットを置き、MUNHWA_PROJECT_ASSETS=assets node --test tests/munhwa-stationery-frontage.test.mjs を実行。
4. 原本.blendを開いたヘッドレスBlenderでscripts/render-munhwa-stationery-frontage.pyを実行。--terrain、--ground-script、--metrics data/munhwa-stationery-frontage-metrics.json、--out docs/renders。Cycles CPU／48サンプル／1300 × 780。地面と空は検査専用で、カメラや光はGLBへ入れません。

![南側の漆喰・木格子・縁側](../../renders/munhwa-stationery-south-hanok.jpg)

![路地の黒枠札、白壁と木戸](../../renders/munhwa-stationery-alley-sign.jpg)
