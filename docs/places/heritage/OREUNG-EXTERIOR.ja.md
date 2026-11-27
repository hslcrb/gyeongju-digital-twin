# 開発記録：慶州五陵の公開墳丘と松林の散策路

[原文](OREUNG-EXTERIOR.ko.md) · [English](OREUNG-EXTERIOR.en.md) · 日本語

慶州市塔洞の五陵で、**現在見える外部墳丘5基、南東の瓢箪型1基の2つの頂部、公開見学路の中心線、周辺松林**を追加しました。色や樹形は外観写真に基づく近似です。墳丘内部、被葬者、崇徳殿・祭祀施設、行事、入場運営は制作も断定もしていません。

![五陵の公開墳丘と松林の Cycles レンダー](../../renders/oreung-overview.jpg)

[芝生 Cycles](../../renders/oreung-lawn.jpg)・[松と道 Cycles](../../renders/oreung-pines.jpg)・[実デスクトップ](../../renders/oreung-browser-desktop.jpg)・[390px](../../renders/oreung-browser-mobile.jpg)・[遠景](../../renders/oreung-browser-far.jpg)・[松林の視点](../../renders/oreung-browser-trail.jpg)・[Blender 編集原稿](../../../models/night08-full/README.md)

## 資料からメッシュへ

- [国家遺産ポータルの五陵](https://www.heritage.go.kr/heri/cul/culSelectDetail.do?ccbaCpno=1333701720000&pageNo=1_1_1_1)、[デジタルサービスの解説・写真](https://digital.khs.go.kr/heri/heriDetail.do?ctptNo=1333701720000&ctptUid=13898859675106300791)、[慶州市の公開地図](https://gyeongju.go.kr/design/tour2019/file/tourMap/01/tourMap4_front.pdf)、[市の俯瞰写真](https://www.gyeongju.go.kr/design/tour2019/img/sub/tMonth_2021/210802_29.jpg)を照合しました。最も大きい墳丘は庁の案内の約10 mを基準にしました（モデルでは裾の中央値から10.03 m）。瓢箪型の番号は同庁と[韓国学中央研究院](https://encykorea.aks.ac.kr/Article/E0032846)で異なり、確定番号は付けていません。他の高さや比率、裾、双峰の低い鞍部は外観の近似です。
- [OSM 公園477256796](https://www.openstreetmap.org/way/477256796)内で[Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) z18、[公開の正射風補助写真](https://blog.naver.com/jw1405/222643339990)、公式眺望写真を照合しました。補助写真は道の交差点や屋根の角など公開地点6点で位置合わせし、残差は約2.55 mで測量誤差ではありません。5輪郭は測量・発掘記録でなく表面の判読です。地形を切り取ったり作り直したりせず、既存の慶州 DSM から裾と道の高さを読みました。
- 公開見学路 [372398307](https://www.openstreetmap.org/way/372398307)、[372398317](https://www.openstreetmap.org/way/372398317)、[941771649](https://www.openstreetmap.org/way/941771649)、[941771654](https://www.openstreetmap.org/way/941771654) の約912.6 mを祭祀施設と閉じた境内の外側に限って使いました。写真の低い幾何模様の欄干も公開側の一部だけです。幅や位置は近似で、実際の通行可能範囲は保証しません。© OpenStreetMap contributors、ODbL 1.0。元画像は配布していません。
- [五陵の植生研究](https://db.koreascholar.com/Article/Detail/334256)はマツなどを記録しています。OSM の林地 [941771655](https://www.openstreetmap.org/way/941771655)・[941771656](https://www.openstreetmap.org/way/941771656)・[941771657](https://www.openstreetmap.org/way/941771657)に336本を代表配置し、広場・散策路・崇徳殿境内は空けました。原型2種は曲がった幹、開いた枝、曲線状の葉群を共有し、近景だけ小枝と個別針葉を追加します。樹種分布、樹高、樹齢、個別位置の全数調査ではありません。

## 既存慶州への統合と検証

地域 GLB に五陵名の重複墳丘がなく東部市街アセットの外側です。DSM、道路、水、施設は削除・切除していません。**GLB の取り付けに成功した時だけ**同じ林や広場で重なる広域 ESA 樹木をポリゴンで除外し、失敗時は従来林を維持します。同行列の樹冠80バッチは61–96 mに分散した閾値、6 mの移行帯を使い、低ポリ樹冠を810 mまで、その先も同じ林床色を使います。地面と道は葉の詳細度に依存しません。

生 GLB の区分とインスタンス行列を維持し、色と法線を正規化8ビットにして Meshopt で可逆圧縮しました。1,509,900 B、テクスチャなし。3検査で5墳丘、双峰と鞍部・閉じた底、336本の元ポリゴンと近遠行列、広域林除外を確認しました。実 Chromium のソフトウェア WebGL と390pxで墳丘・遠景・松林・リセット後の近遠0を確認しました。地域 GLB と五陵を読み、無関係な市街詳細は外しました。実 ESA で失敗ケースを試し、成功時38,288本相当、五陵だけを遮断すると38,293本相当でした。代替の5本だけを除外した値で、現地本数ではありません。公開配布、見学案内、現地 FPS を意味しません。

## 再現

```sh
node scripts/extract-oreung-terrain.ts /path/to/gyeongju.glb raw/regional.json
PYTHONPATH=/path/to/shapely python scripts/extract-oreung.py /path/to/site.osm data/oreung-exterior.odbl.json
BLENDER_VENDOR=/path/to/blender-compatible-shapely blender -b -t 14 --python-exit-code 1 --python scripts/build-oreung-exterior.py -- data/oreung-exterior.odbl.json raw/regional.json models --render
node scripts/pack-oreung-keep-instances.mts models/oreung-exterior.raw.glb assets/oreung-exterior.glb
node --test tests/oreung-exterior.test.mjs
```

検証用の元 DSM とカメラは Blender 原稿にあり、ウェブ GLB にはありません。画像取得と正射風の照合はローカル再現専用です。
