# 羅井の細砂海岸オートキャンプ場・案内所

[原文](NAJEONG-CAMP-INFO.ko.md) · [English](NAJEONG-CAMP-INFO.en.md) · 日本語

慶州市甘浦邑**東海岸路1976**のオートキャンプ場入口にある小さな赤い案内所。実際の外観写真に見える赤いひさしと縦パネル、濃い灰色のパネル、青緑の窓、銀灰色の枠を編集可能なBlenderメッシュにした。海岸側の別棟である管理センターや南側の便益棟は対象外。

![再配置した案内所のBlender Cycles正面レンダー](../../renders/najeong-camp-info-facade.jpg)
![赤いひさしとアルミ窓枠のBlender Cycles斜めレンダー](../../renders/najeong-camp-info-corner.jpg)

## 根拠とモデル

- [慶州市の開場告知](https://www.gyeongju.go.kr/open_content/ko/page.do?mnu_uid=416&parm_bod_uid=230561&step=258)と[GoCampingの案内](https://www.gocamping.or.kr/bsite/camp/info/read.do?c_no=100274)で住所を確認し、[公式の施設配置図](https://njcamping.or.kr/camping_facility/facility_map.php)で案内所と管理センターが別施設であることを確認した。
- [GoCampingの外観写真](https://gocamping.or.kr/upload/camp/100274/3077uVyqjb8O7uHzS7h4vrys.jpg)と[慶州市広報誌の斜め写真](https://www.gyeongju.go.kr/webzine/GJstory/vol151/html/images/sub1-6_img03.jpg)で、窓、ひさし、入口施設の配置を照合した。[公開航空画像](https://www.google.com/maps/@35.78243986545237,129.4906630218029,20z/data=!3m1!1e3)で屋根の4点と西の道路の関係を合わせた。[OSMのキャンプ場境界](https://www.openstreetmap.org/way/1507441182)と[進入路](https://www.openstreetmap.org/way/1505970033)は敷地・道路の補助根拠とした。
- 屋根の約5.76 × 4.60mと向きは航空画像に基づく近似。運営番号、機関ロゴ、仮の案内板、屋内、車両、ゲートは再現していない。写真や元の衛星画像はGLBに含まない。両レンダーの地形は角度を確認する周辺資料で、書き出した案内所には入らない。

## 道路と重なった理由と修正方法

最初は少数のローカル道路だけで案内所を合わせた。Pagesの全データで検証すると屋根・ひさしの下向き標本43点が道路に載り、案内所は編集用にとどめた。その後、全道路の投影診断で、西側の道路を描く`road-network-southeast.glb`の`Surface_Public_Asphalt_6_-2`に限って三角形6321–6323との干渉を確認。固定の屋根形状やひさしは縮めず、航空画像の原点から東へ約**0.36m**（屋根の局所X方向で−0.36m）だけ移動した。既存の路面・砂浜・海岸線・キャンプ区画は変更していない。公開画像と地図メッシュを整合させる補正であり、実測の位置や施工時の離隔ではない。

- [確認済みの道路三角形](../../../data/najeong-camp-kiosk-road-control.json)を再現した検査では、以前の屋根・ひさしと道路三角形の交差5組が**0組**になった。屋根・ひさしを覆う保守的な検査範囲は確認済みの三角形から約**9.4cm**離れる。地図メッシュ上の投影距離であり、配信道路の全件再読み込みを行う公開条件とは区別する。
- [キャンプ区画](NAJEONG-CAMPGROUNDS.ko.md)の実圧縮GLB三角形**8,510個**と、案内所・ひさしの範囲との最小平面離隔は約**1.05m**。案内所の再接地を含め、既存の海岸・砂浜・短い草の境界の照合標本**1,287点**で重複はなかった。
- 接地頂点**88個**は既存の甘浦DSMの下に約13.5cm入った状態を保つ。地形は変えていない。不透明な外壁・窓9か所、曲面ひさし10か所、屋根6か所を外から照合した。OSM道路・歩行路の標本1,438点とは衝突なしで、線形から案内所外形まで最短2.128m。これも地図照合であり、車線幅の実測ではない。
- 不完全な道路環境でモデルを有効にしないため、利用可能な全道路を読み込み、重複がないときだけウェブの地点一覧へ登録する。道路ファイルの不足や検査エラーがあれば公開しない。

## 再現

```bash
WORLD_ASSETS="$(pwd)/assets/" node scripts/sample-najeong-camp-context.ts scripts/najeong-camp-plan.json /tmp/najeong-camp-info-context.json
blender -b --python scripts/build-najeong-camp-info.py -- /tmp/najeong-camp-info-context.json /tmp/najeong-camp-info
npx --no-install gltfpack -i /tmp/najeong-camp-info/najeong-camp-info-exterior-raw.glb -o /tmp/najeong-camp-info/najeong-camp-info-exterior-city.glb -cc -kn -ke -vpf -vn 12
node scripts/verify-najeong-kiosk-registration.mts
node scripts/najeong-camp-road-projection.ts "$(pwd)/assets" data/najeong-camp-info-placement.json
```

最終ウェブアセットは46,420バイト、32メッシュ、3,432三角形。既存の海岸・道路・樹木アセットには変更なし。
