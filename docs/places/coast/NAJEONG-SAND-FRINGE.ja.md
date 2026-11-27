# 羅井ゴウンモレ海水浴場：浜の裏手の乾いた砂と草の境目

[原文](NAJEONG-SAND-FRINGE.ko.md) · [English](NAJEONG-SAND-FRINGE.en.md) · 日本語

**中央部の西側で既存の松林と砂浜が接する、低い砂と草の一区間**だけを補いました。水際の海岸線、乾いた砂浜全体、波や泡、砂浜のシェーダー、既存の松林・景観路、周辺施設には変更を加えていません。

![砂浜から既存の松林側を見た低い境目のCyclesレンダリング](../../renders/najeong-sand-fringe-sand.jpg)

## 確認したこと

- [慶州文化観光](https://www.gyeongju.go.kr/tour/page.do?cmd=2&con_uid=262&mnu_uid=4715)と[韓国観光公社のバリアフリー観光情報](https://access.visitkorea.or.kr/ms/detail.do?cotId=6f1b1345-7a1f-4d98-8f5f-b6b5c6681bef)で場所、穏やかな砂地、浜の裏手の公開松林を確認しました。[慶尚北道の海水浴場案内](https://www.gb.go.kr/Main/open_contents/section/gboti/page.do?LARGE_CODE=1090&MEDIUM_CODE=10&SMALL_CODE=50&mnu_order=2&mnu_uid=15703)で北側の全村と区別しました。
- [2026年の現地写真を載せた羅井里の記事](https://www.yeongnam.com/web/view.php?key=20260501026381323)の浜と松林の2枚から、低い乾燥砂地に草が不規則に混じる様子と、浜の南にある別の港の護岸が人工物であることを確認しました。[Esri World Imageryの公開地図](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer)のレベル18で西の細い境目をなぞり、[OSM 564995118](https://www.openstreetmap.org/way/564995118)の砂浜・道と照合しました。© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)、ODbL。写真と地図タイルは材質にも配布ファイルにも入れていません。
- 南端の灰白色の直線的な護岸、石やコンクリートが自然の岩礁である根拠は足りず、作成していません。全村・五柳ゴアラとは施工範囲が重ならず、海岸GLBの既存RockShelfノードは松臺末にだけあります。羅井の砂浜裏を風でできた自然砂丘とは断定しません。設備、道、危険箇所、水深、潮位、リアルタイム波高は対象外です。

## 実装と検証

- モデル幅は約7.8 m、長さ約80 mで、実測ではありません。既存の有効地形から乾燥砂地と陸側の高さを読み取り、中央付近に約4〜15 cmの低い見た目用の層を加えました。既存三角形が届かない7点は隣の高さを補間しました。境目は既存面より約2.4 cm沈めてなじませています。新しい表面と草だけを加え、元の海岸線、水面、地形の切り抜きは変更していません。
- 針状の草は三角形で、透過画像の板は使用していません。地図上の既存景観路より海側だけにあり、OSMの歩道中心線に最も近い所で2.67 m、海岸線まで最小57.57 m、全村の砂浜境界まで約244 mです（プロジェクト平面換算）。歩行施設ではありません。レンダリングには比較用の既存海岸が写りますが、配布物は新しい表面と草の2メッシュだけです。背景の水は静止表現で、アプリ内の動く水面とは別です。
- ワールドはxが東、yが高さ、−zが北、1単位が1 kmです。アンカー [25.275, 0, 5.469] は公開資料に基づく技術用の基準点で、現地への案内座標ではありません。視点とQAサンプルは場所のJSONに記録しています。
- [植生配置データ](../../../data/najeong-sand-fringe-layout.json)から `node scripts/sample-najeong-sand-fringe.ts out/najeong-base-sampling.json` を実行します。Blenderの `scripts/build-najeong-sand-fringe.py` で作成し、gltfpackの `-cc -kn -km -ke -vpf -vn 12` で圧縮します。`node --test tests/najeong-sand-fringe.test.mts` は実際のGLBの接地と干渉の有無を確認します。

![草の境目と既存の砂浜を並べて見たCyclesレンダリング](../../renders/najeong-sand-fringe-fringe.jpg)
