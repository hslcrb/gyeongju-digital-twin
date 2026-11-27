# 開発記：西川左岸、興武公園前の公開河川敷

[原文](SEOCHEON-LEFT-BANK.ko.md) · [English](SEOCHEON-LEFT-BANK.en.md) · 日本語

現在のウェブでは[南へ159 mを実際につないだ後続シーン](SEOCHEON-SOUTH-CORRIDOR.ko.md)を使用している。以下は初回作業の記録で、そのときのレンダーと範囲を残している。
興武公園前の兄山江の公開景観の一部を、編集可能なBlenderメッシュにした。川面、航空画像で露出している砂州、既存地形とつながる河川敷、秋のススキ・ヨシ風植生、水面側に枝垂れる樹木を区別した。西川全体、実際の水深・水位・洪水・水門や堰の運用、新しい散策路、現在の季節や植生は再現していない。砂州も参照航空画像の一時点を表す。

## 資料と範囲

- 慶州市の[西川のススキ現地写真](https://www.gyeongju.go.kr/mayor/page.do?mnu_uid=1413&parm_bod_uid=86616&parm_mnu_uid=1334&step=258)、[左岸河川敷の公開資料](https://www.gyeongju.go.kr/mayor/page.do?mnu_uid=1413&parm_bod_uid=86547&parm_mnu_uid=1334&step=258)、[2020年の現地写真](https://www.ohmynews.com/NWS_Web/View/at_pg.aspx?CNTN_CD=A0002681815)で自然群落の形と色を参照した。配布ファイルに写真は含めない。
- © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)、ODbL。[興武公園1334116510](https://www.openstreetmap.org/way/1334116510)、[兄山江の可視水面42432304](https://www.openstreetmap.org/way/42432304)、[水系リレーション18648119](https://www.openstreetmap.org/relation/18648119)から外形を抜き出した最小データと元のSHAは `data/seocheon-left-bank.odbl.json` に収録。対岸の公開歩行線は照合にだけ使い、新たな歩行線は作っていない。
- [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) z18で露出砂州と群落の位置を照合した。個々の樹種・位置・樹冠の詳細は実測値ではない。地図タイル自体は含めない。
- プロジェクトのxは−1,305.345〜−940.784 m、北方向yは1,401.683〜1,587.733 m。左岸河川敷16,853 m²、可視水面約29,707 m²、露出砂州5,821 m²、自然群落4区画で約8,498 m²。左岸7.70 m、右岸4.15 mの狭い接合帯の外は変更しない。両端30 mの色と高さの減衰は連続地形を滑らかにつなぐ表示上の処理で、上流・下流の水位や堤防を示さない。

## 実装と互換性

- Copernicus DSMの実地形から三角形と補間した頂点色を取り出し、見える河川敷をパッチ外の既存地形へ接続した。元の広域GLB自体は変更しない。56.48 mはシーンの表示配置値で、水面の測量標高ではない。流域・渇水・洪水モデルでもない。
- 新GLBの正常読み込み後にだけ既存広域地表の該当矩形を除外する。失敗、初期ロード、詳細を閉じた場合は元の地表を維持する。月精橋、南川、道路、既存歩行線は変更していない。自由飛行が旧DSMに沿って誤って進入しないよう、河川敷・表示水面・砂州の3面を広域DSMより優先する変更を `flight-only.patch` に分けた。
- ヨシ型1,912個とヤナギ型樹冠5個の茎・枝・葉・穂はメッシュ。GPUインスタンス63組の位置・回転・根元は近景と遠景LODで同じ。距離によって植栽面を消さず、なだらかな元の地面色も残す。葉単位の詳細はカメラ近傍だけ。画像ビルボードは使わない。
- 選択する場所は「慶州西川・興武公園前の河川敷」「慶州西川・秋のススキ河川敷」。撮影日や現地運用の案内ではない。

## 再現と検証

`extract-seocheon.py`（OSMと検証範囲）→ `extract-seocheon-terrain.ts`（実広域GLB）→ `build-seocheon-left-bank.py`（Blenderシーン、未圧縮GLB、Cycles）→ `pack-seocheon.mts`（ウェブGLB、Meshopt、インスタンスLOD）。Blender原本とウェブGLBは別に保管する。

`node --test tests/seocheon-left-bank.test.mts` では実広域GLBと新GLBに垂直レイを当て、境界の重なりがないこと、内部水面と砂州の投影が重ならないこと、63組が一致することを調べる。Chromiumでは実サイトのコードにモデルを統合し、デスクトップ・390px・近景／遠景・全域復帰を検証する。意図的に要求を遮断する場合を除き、水と植生は実GLBから読む。

結果：広域矩形外周396点で新モデルの侵入0、直内側も地面欠落0。元DSMとの差は陸地293組で最大0.001199 m、両端の遷移部103組で最大0.055749 m。シーン同士の数学的比較で、地図精度ではない。中央水面749点と露出砂231点を含む内部サンプルの投影重複は0。Chromiumの近景で近／遠15/48、デスクトップと390pxでロード、全域復帰で0/0。390pxでGLBを意図的に失敗させると元の広域表示を維持した。現地写真ではなく直接描画したCycles 3枚とブラウザー画像を記録する。

[全体Blender Cycles](../../renders/seocheon-cycles-overview.jpg) · [秋の植生拡大](../../renders/seocheon-reeds.jpg) · [実際のChromium](../../renders/seocheon-browser-desktop.jpg) · [390px](../../renders/seocheon-browser-mobile.jpg) · [失敗時の既存地形](../../renders/seocheon-browser-failed.jpg)。西川全体を遠くから見下ろすと、小モデルの端が見えることがある。対象水面の左右は同じ精度でつないでいない。

都市編集用Blenderでは遠景植生の配置と原型を残し、レンダーだけをオフにした。実際の広域・市街地・西川の3層を合わせた版を開き直し、同じ根元を使う遠景オブジェクト1,917個と原型4個が二重に描画されないことを確認した。
