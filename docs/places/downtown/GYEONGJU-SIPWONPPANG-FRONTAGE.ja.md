# ポソクロ1083の慶州十ウォンパン：黄色いひさしと木の看板

[原文](GYEONGJU-SIPWONPPANG-FRONTAGE.ko.md) · [English](GYEONGJU-SIPWONPPANG-FRONTAGE.en.md) · 日本語

[以前の外観比較](GYEONGJU-SIPWONPPANG-FRONTAGE-AUDIT.ko.md)では、写真に写る文字をBlenderの別部品として作り、場所は決めていませんでした。今回はポソクロ1083の**東を向いた小さな路面店**を、屋根、外壁、受け渡し窓、黄色いひさし、木の看板まで編集可能な個別メッシュで作りました。以前の店をそのまま北に移したものでも、同名のポソクロ1076-1やポソクロ1050番キル12-3の写真を使ったものでもありません。

## 住所、向き、確認できた範囲

- [KBSの番組案内](https://iaudience.kbs.co.kr/broadcast/10652)と[事業者名義の公開求人](https://jobs.daangn.com/job-posts/%EC%8B%AD%EC%9B%90%EB%B9%B5-%EC%A0%95%EC%A7%81%EC%9B%90-%EC%95%8C%EB%B0%94-%EB%AA%A8%EC%A7%91-%ED%95%A9%EB%8B%88%EB%8B%A4-xa5zvnkykq7t)の住所はポソクロ1083です。
- [2026年7月22日の現地写真](https://m.blog.naver.com/lovim_/224351088737)は道の向こうから、対象店、左の暗い別店舗、右の細い路地、向かいの壁を一画面に写しています。[同じ住所を訪ねた2023年の記事](https://tikntok.tistory.com/1817)は明るい黄色の看板だった当時の配置で、現外観の色と文字は2026年の写真を参照しました。
- [OSMの路地とポソクロ](https://www.openstreetmap.org/way/1480372812)と[Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9)を比較しました。地図のピンと緯度は近いですが、ピンを外壁座標にしていません。路地の南側にある細い明色のひさし候補を照合し、ウェブ内の広い道路モデルに外壁やひさしが重ならないよう約1〜2 m西に調整しました。以前のGLBの十ウォンパン店の原点は、新モデルより約14.8 m南です。
- 正面の実寸と地籍内の位置は未確認です。モデルは確認した向き、左右関係、形に合わせ、シミュレーション内道路を変えない**測量ではない近似**です。背面、パネル、平屋根の奥行きは観測が限られるため簡略化しました。

## モデル

小さな「경주」と大きな「십원빵」は別々の白い立体メッシュです。黒い溝、横板7枚、端の丸い装飾、突き出す看板台を設けています。斜めに折れた黄色いひさしの下に細い暖色照明を加えました。写真、貨幣の原図、商標画像、人物、広告文、支払い情報、店内は含みません。円盤は無地、または通常の数字「10」だけです。上の広告板・案内板は無地や線で代用しました。

- 編集用：[Blender原本](../../../models/gyeongju-sipwonppang-frontage.blend)
- ウェブ用：[Meshopt GLB](../../../assets/gyeongju-sipwonppang-frontage.glb)
- プロジェクト地盤座標の配置はE -120.55 m、N 651.05 m、H 78.9 m。回転+85°、本体幅4.82 m、奥行3.03 m。看板台込みの高さ約5.4 mはモデル寸法で、実物の寸法ではありません。
- GLB全頂点の平面外形を0.45 m広げ、実際のフォールバック道路・中央道路タイルの三角形とSATで比較しました。フォールバック31,752枚（近傍12枚）、中央105,814枚（近傍9枚）で交差0件。既存の地盤に向けた9本のレイは基壇内で接地し、浮きや地形修正はありません。検査はリポジトリのGLBだけを読み、外部アクセスや個人情報はありません。
- 画像は編集用原本を中立背景で撮ったBlender Cyclesの外観資料です。実際の通りの写真ではなく、配信や視認性の試験とも別です。

![正面：黄色いひさしと立体の店名](../../renders/gyeongju-sipwonppang-frontage-front.jpg)

![斜めから：厚みのあるひさし、木の看板、上の突出看板と側壁](../../renders/gyeongju-sipwonppang-frontage-oblique.jpg)

### 再生成

    blender -b --python scripts/build-gyeongju-sipwonppang-frontage.py -- --font /usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc --out out/sipwon
    node_modules/.bin/gltfpack -i out/sipwon/gyeongju-sipwonppang-frontage-raw.glb -o assets/gyeongju-sipwonppang-frontage.glb -c -kn -km -ke -vpf -vp 20
    blender -b out/sipwon/gyeongju-sipwonppang-frontage.blend --python scripts/render-gyeongju-sipwonppang-frontage.py -- --out docs/renders
    node --test tests/gyeongju-sipwonppang-frontage.test.mjs

配置の参照：© OpenStreetMap contributors、ODbL。参考の写真・航空画像の原本は収録していません。

市街地と店舗レイヤーを読み込んだ実際のローカルビューアでは、Chromiumの[390px](../../renders/gyeongju-sipwonppang-web-390.jpg)・[1280px](../../renders/gyeongju-sipwonppang-web-1280.jpg)で新しい店舗だけが有効でした。同じ地盤と両方の店舗レイヤーを確認できない場合は、元の店舗を残します。
