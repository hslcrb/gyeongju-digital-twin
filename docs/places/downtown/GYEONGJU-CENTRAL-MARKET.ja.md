# 慶州中央市場：花郎路の北側外観と夜市入口

[原文](GYEONGJU-CENTRAL-MARKET.ko.md) · [English](GYEONGJU-CENTRAL-MARKET.en.md) · 日本語

ミント色の扇形アーチと細いリブ、青い金属ルーバー、赤い立体ハングル、柱、浅いひさしをそれぞれ Blender メッシュにしました。「중앙야시장（中央夜市）」の標識と公開歩行面も別メッシュです。外の簡易売り台と壁画は雰囲気を伝える表現で、正確な店舗配置、屋内、非公開の動線を示すものではありません。

![慶州中央市場の北側立面を描いた Blender Cycles レンダリング](../../renders/gyeongju-central-market-exterior.jpg)
![中央夜市入口の Blender Cycles レンダリング](../../renders/gyeongju-central-market-gate.jpg)

## 確認した点と推定した点

- [慶州文化観光の中央市場紹介](https://gyeongju.go.kr/tour/page.do?mnu_uid=4826)による住所は金城路295です。[市の公開写真](https://www.gyeongju.go.kr/upload/content/thumb/20200629/FE34D730E5024104B59B30C670B7032E.jpg)で色とアーチの種類を確認しました。写真のアップロード経路は2020年6月で、最近の塗装状態を示す資料ではありません。
- [2022年の慶州市政ニュース](https://www.gyeongju.go.kr/news/page.do?mnu_uid=1336&pageNo=1&pageOrder=0&pagePrvNxt=1&pageRef=0&parm_bod_uid=246931&parm_mnu_uid=0&srchBgpUid=-1&srchColumn=&srchEDate=9999-12-31&srchEnable=1&srchKeyword=&srchSDate=1960-12-31&step=258)は、花郎路北側の既存アーケード75 mと金城路東側の整備事業90 mを区別しています。モデルは北側外観の62.4 mであり、北側75 m全体や東側90 mではありません。
- [慶州市の広報誌の中央夜市記事](https://www.gyeongju.go.kr/webzine/GJstory/vol149/html/sub3-2.html)と[韓国観光公社のバリアフリー観光情報](https://access.visitkorea.or.kr/ms/detail.do?cotId=cc6715a7-13dc-4ea2-9ec7-f8be5600993b)で、公開入口と近づく方向を確認しました。標識の細かな材質や正確な離隔は、見える比率からの推定です。
- 市場敷地は [OSM 477075259](https://www.openstreetmap.org/way/477075259)、北側の輪郭は [1414187048](https://www.openstreetmap.org/way/1414187048)、共用歩道は [1167540438](https://www.openstreetmap.org/way/1167540438)を使用しました。© [OpenStreetMap contributors / ODbL](https://www.openstreetmap.org/copyright)。モデルの基準点は北緯約35.8445657°、東経約129.2062394°です。店名、現地写真、ダウンロードしたテクスチャは組み込んでいません。

## 再現手順と検証

市場 GLB の読み込みに成功した後だけ、既存の市街地合成の壁・屋根のうち補正窓 `[-0.46113, -1.40388, -0.39811, -1.39560]` 内の重複部分を除きます。隣接地形や一般道路には適用しません。新しい歩行面は既存の街の地面より約3.4 cm上にあり、基準原本と照合して舗装頂点414個を確認しました。Blender は60メッシュ、34,139三角形、ウェブ用GLBは約569 KBです。現地測量や運営案内ではありません。

```sh
blender -b --python-exit-code 1 -P scripts/build-central-market.py -- out/city-detail.blend out/central-market
npx --no-install gltfpack -i out/central-market/gyeongju-central-market-city-raw.glb -o assets/gyeongju-central-market-city.glb -cc -kn -ke -noq
node --test tests/gyeongju-central-market.test.mts
```

出力元は市街地作業の編集用 Blender ファイルから `terrain/land` を読み込みます。透視図で使う向かい側の背景とスタジオ用小物は GLB に含めません。
