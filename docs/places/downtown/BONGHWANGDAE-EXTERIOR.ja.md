# 開発記：路東里の鳳凰台と公開広場

[原文](BONGHWANGDAE-EXTERIOR.ko.md) · [English](BONGHWANGDAE-EXTERIOR.en.md) · 日本語

慶州市中心商店街の**鳳凰台（路東里古墳群）**を、市街地の基本地形に重ねる置き換えレイヤーとして作った。鳳凰路は二つの古墳群の間を通るが、鳳凰台は道路東側の路東里古墳群に属する。[慶州市の解説と現地写真](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4751)と[国家遺産の解説](https://my.heritage.go.kr/public/commentary/culSelectDetail.do?ccbaAsno=0000380000000&ccbaCpno=1333700380000&ccbaCtcd=37&ccbaKdcd=13)を根拠とする。皇南里・大陵苑16基のGLBには含まれず、その敷地外周から約140.6 m離れている。

## 現地資料からモデルへ

- [OpenStreetMap墳丘382249600](https://www.openstreetmap.org/way/382249600)（v5、2026-11-08）、[路東里古墳群42435533](https://www.openstreetmap.org/way/42435533)、[東側歩行広場76822319](https://www.openstreetmap.org/way/76822319)、公開の接続散策路76822321・76822322・76824329の座標を使用した。離れた76822320、敷地外の住宅や来訪者は追加しない。北東外縁の締め固めた道の一部は、[Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9)のz18タイルの判読線で別に示した。© OpenStreetMap contributors、ODbL 1.0。写真と航空タイルは照合だけに使い、成果物に複製していない。
- 国家遺産庁は高さ22 m・直径82 m、[国立文化遺産研究院の資料](https://portal.nrich.go.kr/kor/archeologyUsrView.do?idx=3695&menuIdx=567)は高さ21.1 m・東西83.9 mと記録する。画面では市街地地形との整合のため現在のOSM外形を維持した（投影東西幅78.71 m、境界面積4,835.26 m²）。市街地地形の表示高は2倍のままだが、墳丘高21.1 mには追加の誇張をかけていない。外部表面の最高点は裾の標本中央値から21.25 m。平面外形と墳丘の形は、実測に基づく精密復元ではない。
- 不規則な外周の全頂点を保持し、斜面と丸い肩を52段で形作った。研究院資料の頂上部のくぼみは、約0.66 mのパラメーターを使った浅い閉じた地表として表現した。深さは実測値ではなく、墳丘を登る道、石室、入口は作っていない。
- 慶州市の[夜景写真と案内](https://gyeongju.go.kr/tour/page.do?mnu_uid=4859)には大きな古木が複数ある。航空画像の樹冠と市の写真を照合し、斜面の各方向から見える代表的な樹形4つを、おおよその根元位置に作った。実測した本数、樹種、樹齢、幹の中心ではなく、色は検証用の季節表現である。樹冠は単純な球ではなく、分岐する幹・根・小枝・折り曲げた葉の実面を編集できる。

## 地形との接合と検証

圧縮された都市メッシュを実際のThreeデコーダーで展開した座標にレイを当てた。既存terrain/landと同じ三角形網に公開の芝・締め固めた道・広場を載せ、都市はそのまま残した。アセットが有効なとき、city-detail.glbのmapped-tomb-reliefearthのうち [-.07215,-1.07058,.00708,-.99149] だけをクリップする。境界をまたぐ他の古墳面はなく、既存の鳳凰台142面だけが切られることを確認した。

最適化GLBは13メッシュ、95,346三角形、1,629,296 Bで、外部テクスチャはない。統合都市・GLB検証3件とnpm run buildを実行し、実際のChromiumソフトウェアWebGLでデスクトップと390pxモバイルのマップ選択とフレームを検査した。ウェブの検証では広域gyeongju、市街地city-detail、このアセットを読み込み、無関係な詳細レイヤーだけを省略した。本番配信やモバイルFPS計測ではない。Blender Cyclesの画像は編集可能なメッシュと地形から直接生成した。

## 再現手順

```sh
node scripts/extract-bonghwangdae-city-terrain.ts /path/to/city-detail.glb raw/city-terrain-part.json
PYTHONPATH=/path/to/shapely python scripts/extract-bonghwangdae.py /path/to/osm.xml /path/to/daereungwon-exterior.json data/bonghwangdae-exterior.odbl.json
BLENDER_VENDOR=/path/to/blender-compatible-shapely blender -b -t 14 --python-exit-code 1 --python scripts/build-bonghwangdae-exterior.py -- /path/to/repo data/bonghwangdae-exterior.odbl.json models --render
node_modules/.bin/gltfpack -i models/bonghwangdae-exterior.raw.glb -o assets/bonghwangdae-exterior.glb -kn -ke -cc
node --test tests/bonghwangdae-exterior.test.mts
```

航空原本を照合し直すには、scripts/reference-bonghwangdae-ortho.pyでタイルをローカルにだけ読み込む。抽出・レンダー専用の一時ファイルと参照写真はウェブアセットに含めない。

[編集用Blender集の鳳凰台シーン](../../../models/gyeongju-night-facilities-05.blend)

![鳳凰台東側の開けた広場と古木のBlenderレンダー](../../renders/bonghwangdae-plaza.jpg)
![閉じた頂上のくぼみと古木のBlenderレンダー](../../renders/bonghwangdae-crest.jpg)
