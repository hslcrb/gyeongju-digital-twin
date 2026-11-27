# 慶州・徐羅伐文化会館：金城路から見える正面

[原文](SORABOL-CULTURAL-HALL-EXTERIOR.ko.md) · [English](SORABOL-CULTURAL-HALL-EXTERIOR.en.md) · 日本語

対象は沙正洞の**金城路236にある徐羅伐文化会館**です。東部洞の旧観光案内にある慶州文化院・郷土史料館は、2022年以降の文化院の庁舎と異なります。現文化院の公式住所は沙正洞・瞻星路29ですが、新庁舎などが混在し現在の正面の写真を確実に特定できなかったため、市の案内で確認できる別の市民文化施設に対象を変更しました。徐羅伐文化会館は慶州芸術の殿堂や慶州教育支援庁とも別です。

## 根拠

- [市の生涯学習家族館施設案内](https://www.gyeongju.go.kr/gjlll/sorabol/html.do?menu_idx=1)、[市の2025-11-20フォトニュース](https://www.gyeongju.go.kr/news/page.do?mnu_uid=1331&pageNo=42&pageOrder=0&pagePrvNxt=1&pageRef=0&parm_bod_uid=308819&parm_mnu_uid=0&srchBgpUid=-1&srchColumn=&srchEDate=9999-12-31&srchEnable=1&srchSDate=1960-01-01&step=258)、[市提供写真を掲載した報道](https://v.daum.net/v/20251120163324190)、[公開正面写真](https://www.jungto.org/pomnyun/view/85719)で、1977年開館の本棟、長く浅い暗色屋根の反った角、明るい長い軒、赤茶色上部パネル、傾斜ガラスの列、銘板を確認しました。夜の明るさは当時の写真を参考にし、設置位置・運用・催事投影は写していません。
- [市による文化院移転記録](https://www.gyeongju.go.kr/news/page.do?mnu_uid=1336&parm_bod_uid=276660&step=258)と[慶州文化院公式サイトの住所](https://www.gjucc.or.kr/web/user.php?xque=terms)で東部洞と沙正洞の混同を避けました。
- [OSM 本棟1167498411](https://www.openstreetmap.org/way/1167498411)、[施設点368874490](https://www.openstreetmap.org/node/368874490)、[Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) z18で長軸・舗装・別棟を比較しました。© OpenStreetMap contributors。本棟の見える面に限り、屋根込みの高さ、材質色・れんが目地、軒と立面の高さ・比率は写真による作業値です。写真を GLB テクスチャーにせず、原本も配布していません。

## 制作と検証

本棟正面の構造柱、れんがと目地、不透明ガラスと外枠、傾斜ガラスひさし、入口の短い突き出しひさし、ハングル銘板をメッシュ化しました。作動する扉、内部、隣接する低い別棟、個人の動線、既存の車両面・駐車場は作りません。正面の短い敷石を実際の都市 DSM 上に置き、道路・草地に重なるものは除きました。小サンプルの樹木グリッドでは本棟は林に分類されず、既存森林は変更していません。

- WGS84 中心は緯度35.838806175、経度129.20777595。ワールド東 −290.6476m、北756.8121m、表示高77.4160m。2倍表示の Places 保存値は38.7080mで、現地標高ではありません。
- 地点キー `sorabol-cultural-hall`、フォーカス名 `sorabol-cultural-hall-focus`、ファイル `assets/sorabol-cultural-hall-exterior.glb`、原本は[第14回編集原本](../../../models/gyeongju-night-facilities-14.blend)。ビルダーは Noto Sans CJK の名称に必要な字だけを抽出でき、変換メッシュのみを書き出します。フォントファイルは含めません。
- **重なる既存都市プロキシ：** 元の OSM 建物1167498411の屋根6面・壁16面だけが候補です。周辺建物を矩形でまとめて消しません。`data/sorabol-proxy-source.json` は外形頂点・標高・周辺の所有候補を記録し、`deriveSorabolCurrentProxy` がビルドごとに実際の `city-detail.glb` から新しい SHA・基準・インデックスを算出します。他の既知の所有者3件とも照合します。ファイルが変わった場合や面同定に失敗した場合はオーバーレイを適用せず、既存都市を維持します。元から候補を再抽出する `scripts/derive-sorabol-proxy-candidates.py` も含めました。
- Node 4件で Meshopt、舗装接地、他所有者との照合、変形バイナリからの再導出、所有者不一致・重複・破損・欠損時の停止を確認しました。Chromium 実 WebGL の別 HTML で対応する都市・オーバーレイを読み、固定番号でなく実行時検証マスクで1280×768、390×844を確認。独立検証であり本番配信成功とは別です。`SORABOL_PROJECT_CITY` で都市 GLB を指定できます。
- 以下の Cycles は中心街全体の再建ではなく、モデルと都市 DSM の整合確認です。夜の黄色は資料の印象で、実際の照明設定や投影を再現していません。

| 昼の正面 | 明るさと軒が見える斜め上 |
|---|---|
| ![徐羅伐文化会館の正面作業レンダー](../../renders/sorabol-cultural-hall-front.jpg) | ![徐羅伐文化会館の夜間作業レンダー](../../renders/sorabol-cultural-hall-dusk.jpg) |

メインビューアーの初回レンダーでは空の配置ノードに寄り、周囲の道路しか見えませんでした。高さ2倍表示を逆算し、写真で確認した公開前庭側からのカメラを固定して、本棟すべてが収まることを確認しました。

![金城路側の実際の標準ビューアー、WebGL 1280px](../../renders/sorabol-cultural-hall-browser.jpg)
