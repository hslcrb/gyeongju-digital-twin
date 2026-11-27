# 慶州・城東市場：西側アーケード北口

[原文](SEONGDONG-MARKET-ENTRANCE.ko.md) · [English](SEONGDONG-MARKET-ENTRANCE.en.md) · 日本語

元花路281番キル側から見える**城東市場西側アーケードの北向き入口1か所**を制作した。慶州中央市場、旧市街の旧慶州駅、城東市場東側入口とは別である。市場全体や商店建物を置き換えず、複数の写真で確認できる鉄製正面と短いひさし付き入口だけを立体メッシュにした。

## 資料とモデル化の範囲

- [慶州文化観光の公式案内](https://www.gyeongju.go.kr/tour/page.do?cmd=2&con_uid=193&mnu_uid=4715)の[正面外観写真](https://www.gyeongju.go.kr/upload/content/thumb/20200626/34D88B8A6D7A41B2B1CAD8C1FA076C55.jpg)で、青いアーチの白字**경주성동시장**、オレンジ色の端板、アイボリー色の横板、金属ひさし、開いた開口を確認した。写真の仮設横断幕は含めていない。
- [慶州市の看板整備案内](https://www.gyeongju.go.kr/mayor/page.do?mnu_uid=1413&pageNo=166&pageOrder=0&pagePrvNxt=1&pageRef=0&parm_bod_uid=239376&parm_mnu_uid=1334&srchBgpUid=-1&srchColumn=&srchEDate=9999-12-31&srchEnable=1&srchKeyword=&srchSDate=1960-01-01&srchVoteType=-1&step=258)、[2022年公開の外観写真](https://m.newsprime.co.kr/section_view.html?no=571623)、[2025年公開記事の写真](https://www.yeongnam.com/web/view.php?key=20250430028203790)で、その後の両側のあいさつ**오이소! / 사이소!**、金色の下パネル、青い丸時計を照合した。記事の掲載日が撮影日とは限らない。
- [OSMの城東市場範囲](https://www.openstreetmap.org/way/477075258)、[OSMの公営駐車場](https://www.openstreetmap.org/way/1167341430)、[Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9)で、写真右の大きな建物と長いアーケード屋根の相対配置を照合した。慶州市の公開地図ピンは市場内部を指すため入口座標に使っていない。[OSMの貢献者](https://www.openstreetmap.org/copyright)。

写真はテクスチャに使っていない。ハングルはNoto Sans CJK Boldから個別の立体メッシュに変換した。青いアーチ、下の金色板、時計・花・王冠は自作ジオメトリー。二つの王冠はおおよその位置と色に沿った簡略化で、元のキャラクターアートやロゴの複製ではない。時計の針は固定され、実際の時間を示さない。

実測図がないため、正面幅約4.56m、最高5.54m、構造断面、正確な設置点は公開の航空画像・写真から推定した。外から見える屋根の縁だけを奥行0.82mまで制作した。仮想板で開口をふさがず、市場内部、商人と客、個別店・店名・販売情報、隣接道路の舗装は制作していない。

## 座標と接地

- WGS84 `129.21595841646194, 35.84581293674523`。既存原点から東`447.0004516289m`、北`1535.9284881320m`。Three.js座標はkm単位、北は`-Z`。正面はほぼ北向き（方位約2.8°）。
- 都心DSMの表示Yは`91.709716796875m`。既存の鉛直倍率用の地点標高は`45.8548583984375`。左右の柱はそれぞれDSM `91.79345703m`、`91.62597656m`に接し、上部フレームは水平を保つ。
- GLB `seongdong-market-entrance.glb`、地点`seongdong-market-entrance`、モデルの注目点`seongdong-market-entrance-focus`、Threeの向き`[.04884977,.14,-.99880614]`。正面看板を読むカットは入口から10〜12m外側で中央の高さ約2.5mを見る。
- 地形置換、道路マスク、市場全体の非表示、市街地代理モデルの切り取りはいずれも行わない。近くのOSM建物は駐車場で、同じ入口の代理ではない。実際のパック済み都市GLBでモデル下の格子を検査し、道路・建物レイヤーと重ならない結果を得た。歩行・飛行の地面は元のまま。

## 検証と再生成

Three.jsの`GLTFLoader`と`MeshoptDecoder`でワールドアンカー、六つのハングルメッシュの順序、二支点の接地、開口部の見通しとひさしの奥行を検査した。既存のパック済み都市DSMで柱脚の位置誤差3cm以内、正面直下の道路・代理モデルとの重複なしを確認した。二つの画像は編集用Blender原本を同じ都市地形に置いたCyclesの証跡である。背景の地表色はプレビュー用で、周辺店舗はレンダーに再現していない。

![城東市場アーケード入口の外観正面](../../renders/seongdong-market-front.jpg)

![アーチのハングル、あいさつ板と時計の斜め外観](../../renders/seongdong-market-sign-oblique.jpg)

```sh
blender -b -t 3 --python-exit-code 1 --python scripts/build-seongdong-market-entrance.py -- --terrain "$DECODED_CITY" --ground-script scripts/road-ground.py --font "$NOTO_CJK_BOLD" --out out/native
gltfpack -i out/native/seongdong-market-entrance.glb -o assets/seongdong-market-entrance.glb -c -kn -km -ke -vpf -vp 20
cp out/native/seongdong-market-entrance-metrics.json data/
SEONGDONG_PROJECT_TERRAIN=assets/city-detail.glb node --test tests/seongdong-market-entrance.test.mjs
blender -b out/native/seongdong-market-entrance.blend -t 5 --python-exit-code 1 --python scripts/render-seongdong-market-entrance.py -- --terrain "$DECODED_CITY" --ground-script scripts/road-ground.py --metrics data/seongdong-market-entrance-metrics.json --out docs/renders
```

[第17回のBlender編集用原本](../../../models/gyeongju-night-facilities-17.blend)。既存都市地面の読み込み後だけアーチを表示し、他の地元市場や旧慶州駅と同じキャンバスに残る。

![西側の北向きアーチと文字のBlender Cycles](../../renders/seongdong-market-front.jpg)
