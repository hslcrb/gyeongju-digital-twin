# 甘浦公設市場・海側の公開外観

[原文](GAMPO-PUBLIC-MARKET.ko.md) · [English](GAMPO-PUBLIC-MARKET.en.md) · 日本語

慶州市甘浦邑甘浦路115の**甘浦公設市場**を、甘浦港の活魚直売場・防波堤・灯台と区別した。青いアーチ型の共用看板、中央で折れた白い屋根の翼と赤い頂部、青緑色の日よけと低い左右の立面を制作した。海側の看板前の小さな舗装だけを既存の甘浦のアスファルトに合わせた。市場内部、個別店舗・商人情報と営業状況、屋内通路と入場案内は含めない。

![公開立面のBlender Cyclesレンダー](../../renders/gampo-public-market-facade.jpg)

## 根拠と近似

- [慶州市文化観光の伝統市場案内](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4826)、[慶州市の公開正面写真](https://www.gyeongju.go.kr/design/tour2019/img/sub/tradiMarket5.jpg)、[韓国観光公社のVisitKorea](https://korean.visitkorea.or.kr/detail/ms_detail.do?cotid=bf7b91bc-7048-4db7-8e74-3c95acb324b2)、[公開写真](https://tong.visitkorea.or.kr/cms/resource/28/2757128_image2_1.jpg)。共用看板の韓国語・英語・漢字表記、アーチ、両側へせり上がる外部の屋根翼と日よけを確認した。個別店舗の広告の代わりに、無名の不透明な建具と新たに描いた波模様を使った。写真はテクスチャに含めていない。
- [2024年の市場建具の整備に関する慶州市政ニュース](https://www.gyeongju.go.kr/news/page.do?mnu_uid=1335&parm_bod_uid=284110&step=258)は整備履歴の確認にのみ使った。市場内部の写真は複製していない。
- [OSM 1500640493の公開市場範囲](https://www.openstreetmap.org/way/1500640493)と[Esri World Imagery](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer)のズーム18による屋根と前面の余白を照合した。OSMの敷地範囲は建築図面ではない。向き・屋根の分割・色・高さ・舗装範囲は表示用の近似である。公式写真と航空画像の撮影時期は異なる場合があり、現況や実際の入場案内を示すものではない。© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)、ODbL。
- 幅約38m・奥行約62m・高さ約8.5mはモデル寸法。日よけの裏には短い目隠しと完全に不透明な外皮だけを置いた。看板文字はNoto Sans CJKからメッシュに変換し、フォントの読み込みなしで動く。

## 接合と再現

- ワールドの1単位は1km、xは東、yは高さ、−zは北。アンカーは[26.2817432533, .0135390103, 3.0888610849]で、高さは配信版の甘浦`gampo.glb`の局地DSMを基準とする。同じ場所の概観DSMはより高いため、**既存の甘浦詳細地形を先に読み込む**必要がある。地形の追加切り取り、道路置換、建物除去は不要。既存詳細地形の元の置換ルールを維持する。
- 市場下部の帯を既存地表へ埋めて接地させた。外部舗装は道路脇の局地地表に合わせた。比較用の既存の地表・道路・照明はローカルのBlender描画シーンにのみあり、配信用GLBは追加メッシュのみを含む。
- 再現：node sample.mjsで配信版甘浦地形を抽出し、Blenderでbuild.pyを実行してgltfpack -cc -kn -ke -vpf -vn 12で圧縮する。verify.pyではBlenderで開き直し、外皮・日よけ・文字のメッシュを確認する。verify.mjsではThree.jsでMeshopt圧縮版を再読み込みし、既存地形・道路との接合と不透明な目隠しを確認する。

![外皮と屋根、2枚目のCyclesレンダー](../../renders/gampo-public-market-roof.jpg)

現在のビューアーは配信用の甘浦詳細DSMを読み込んだとき、市場を同じ場所に合成する。再現時は`node scripts/sample-gampo-public-market.ts out/gampo-market-terrain.json`で実際の地表を確認し、`scripts/build-gampo-public-market.py`への入力にする。`node --test tests/gampo-public-market.test.mts`で、現地の標高ではなく実際のGLB地表と舗装面との非接触をあらためて確認する。
