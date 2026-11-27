# 慶州・金庾信墓：墳丘と十二支像の護石外観

[原文](KIM-YUSIN-TOMB-EXTERIOR.ko.md) · [English](KIM-YUSIN-TOMB-EXTERIOR.en.md) · 日本語

慶州忠孝洞・松花山の麓に**現在見える金庾信墓の墳丘1基**を制作しました。丸い芝の墳丘下の面石・支え石、外面の浅い十二支像、平石、二列の石欄干を別々の奥行きで表しました。太宗武烈王陵や拝洞三陵の移動・複製ではありません。墓碑、供物台、他施設、旧状、屋内、埋葬構造、地下、アクセス経路は含めていません。

## 出典と範囲

| 項目 | 資料 | 適用 |
|---|---|---|
| 指定名、円墳、外部石造物 | [国家遺産庁の指定](https://www.heritage.go.kr/heri/cul/culSelectDetail.do?ccbaCpno=1333700210000&pageNo=1_1_1_0)、[デジタルサービス](https://digital.khs.go.kr/heri/heriDetail.do?ctptNo=1333700210000&ctptUid=13898859673697200668)、[慶州文化観光](https://www.gyeongju.go.kr/tour/page.do?chaNo=3239&cmd=2&mnu_uid=4798) | 公開写真と説明から芝の丘、彫刻の有無を繰り返す護石、独立した石欄干を確認。 |
| 寸法と石の反復 | [国立文化遺産研究院の韓国考古学専門事典](https://portal.nrich.go.kr/kor/archeologyUsrView.do?idx=4920&menuIdx=797) | 直径15.80 m、高さ5.32 m、面石・支え石各24、欄干柱38を採用。[韓国観光公社の英語案内](https://english.visitkorea.or.kr/svc/contents/contentsView.do?vcontsId=92241)は境界柱の数が異なるため実地で全数を数えたとはしません。 |
| 外形と浮彫り | [地域N文化の写真・解説](https://ncms.nculture.org/stonecraft/story/5041)、[国家遺産振興院の公開写真](https://kh.or.kr/brd/board/741/L/menu/740?bbIdx=111408&brdType=R&searchField=&searchText=&thisPage=1) | 水平の段、二列の欄干、龍像の右側の動物頭部、衣のひだ、棒状の持ち物、浅い彫りを参照。元画像、拓本、スキャンなし。 |
| 位置 | [OSM 墳丘ノード](https://www.openstreetmap.org/node/4706090139)、[OSM 墓域](https://www.openstreetmap.org/way/525069070)、[Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) | ノードを画像の円形中心と照合。墓域面は概略境界だけに使用し、写真は検証用。[OSM クレジット](https://www.openstreetmap.org/copyright)。 |

国家遺産庁と市は約**30 m**、研究院は**15.80 m**と記載し、何の直径か資料は直接説明していません。30 mを強制せず、写真で分かれる芝の本体と石欄干を分離しました。芝裾直径は約15.8 m、護石最大半径約8.41 m、欄干中心半径9.69 m。芝の曲率、各石断面、石色、十二支頭部、衣のひだは近似です。龍像以外の損傷や方向誤差は個別に照合していません。配置は公開説明と一般の方位順に従い、12石の個別測量ではありません。

## 位置と接地

- WGS84 は `129.1909762 E, 35.8457494 N`。原点 `(129.211, 35.832)` から東 `-1805.1423699589m`、北 `1528.8635244069m`。Three.js は km 単位、北は `-Z`。
- 実パック地形の中央は `Y=134.008544921875m`。垂直2倍に対応する場所標高は `67.0042724609375`。その地面から墳丘と石造物をメートルで制作しました。
- 公開写真と違い広域 DSM は欄干両側で数 m落ち、護石が隠れます。`Yusin_DSM_PhysicalInset` で直下**22.70 m四方**だけ置換し、中央を平らにして外縁を既存地形に接続しました。格子境界16点を比較しました。
- 地表置換範囲は `[-1.8164923699588973,-1.5402135244068995,-1.7937923699588973,-1.5175135244068998]`。GLB 成功時だけ `gyeongju.glb` の DSM 面を置換し、失敗時は維持します。OSM 墓域内で近隣の道の中心線と交差せず、道路、樹冠、森林、市街モデルは隠しません。
- ランタイムの植生例外は追加しません。中央24 mの ESA セルに樹冠分類はなく、最も近い手続き樹木の幹は約10.74 m外側です。実際の樹木の観測位置ではありません。レンダープレビューのみ同じ ESA 分布の林影を置き、ワールド GLB には周囲の木がありません。
- 場所 `kim-yusin-tomb`、GLB ルート `kim-yusin-tomb-focus`、推奨カメラ方向 `[.366,.11,.931]`。飛行地面では `Yusin_DSM_PhysicalInset` の優先度2、`Yusin_GrassMound_Exterior` は5。石造物は飛行地面の入力外です。

## 検証

Meshopt 後に Three.js でアンカー、高さ、柱、欄干を確認しました。12彫刻の外部レイ、30°間隔、浅い表面起伏を検査しました。実パック DSM との境界16地点の誤差は4 cm未満で、上部衝突プロキシはありません。別ビルドで生成した未圧縮 GLB と計測 JSON はバイト一致しました。同じ編集原稿で Cycles を2カット、墳丘・欄干と龍像を撮りました。近接は模型検証で、見学位置の案内ではありません。

![墳丘と石欄干の Cycles](../../renders/kim-yusin-tomb-precinct.jpg)

![護石表面の浅い龍像の Cycles](../../renders/kim-yusin-tomb-hoseok.jpg)

再生成には解凍済み地形 GLB と `scripts/road-ground.py` が必要です。ウェブ検証はパック済み地形をそのまま使います。

```sh
blender -b -t 3 --python-exit-code 1 --python scripts/build-kim-yusin-tomb-exterior.py -- --terrain "$DECODED_TERRAIN" --ground-script scripts/road-ground.py --out out/native
gltfpack -i out/native/kim-yusin-tomb-exterior.glb -o assets/kim-yusin-tomb-exterior.glb -c -kn -km -ke -vpf -vp 20
cp out/native/kim-yusin-tomb-exterior-metrics.json data/
YUSIN_PROJECT_TERRAIN=assets/gyeongju.glb node --test tests/kim-yusin-tomb-exterior.test.mjs
blender -b out/native/kim-yusin-tomb-exterior.blend -t 5 --python-exit-code 1 --python scripts/render-kim-yusin-tomb-exterior.py -- --metrics data/kim-yusin-tomb-exterior-metrics.json --terrain "$DECODED_TERRAIN" --ground-script scripts/road-ground.py --forest assets/gyeongju-forest.bin --out docs/renders
```

[第16回 Blender 編集原稿](../../../models/gyeongju-night-facilities-16.blend)。高さが続いても芝色が四角く違えば境界が目立つため、同じ地域 GLB の実線形 RGB を縁の約2.45 mで徐々に混ぜました。元の高さ16点と内縁の色を別に検証し、最大 RGB ベクトル差は約0.189から0.0025に低下しました。墳丘、護石、既存木、道路はそのままです。

![外の地形とつながる墳丘、実アプリ](../../renders/kim-yusin-tomb-browser.jpg)

色の調整後も、急な部分は元地形と光の受け方が異なりました。同じ元三角形の表面方向も徐々に混ぜ、最大方向差は59.16°から1.04°に減りました。最終編集ファイルを開いてカスタム方向を確認し、Cycles とウェブを再撮影しました。
