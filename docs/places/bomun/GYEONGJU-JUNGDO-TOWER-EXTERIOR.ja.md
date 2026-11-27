# 皇龍院・中道タワーの現存する公開外観

[原文](GYEONGJU-JUNGDO-TOWER-EXTERIOR.ko.md) · [English](GYEONGJU-JUNGDO-TOWER-EXTERIOR.en.md) · 日本語

**慶州市新坪洞エキスポ路40**の現存中道タワーだけを制作しました。皇龍寺の旧九層木塔を現代的に解釈し、2016年に公開された建物です。慶州エキスポ大公園の陰刻状の**慶州タワー**、別の研修棟、皇龍寺跡の現存遺構、皇龍寺歴史文化館、新羅時代に失われた実物の塔ではありません。屋内、商業運営、構内動線と出入り、元ロゴ、外部施設全域は対象外です。窓は内部を見通せない閉じた外装です。

## 確認したこと

- [韓国観光公社 Korea Unique Venue](https://k-mice.visitkorea.or.kr/uniquevenue/main/sub.kto?lang=ko&uvid=36)と[VisitKorea の皇龍院](https://korean.visitkorea.or.kr/detail/ms_detail.do?cotid=8f73bbe8-db0f-4dfc-8abd-1a5ea0bb0c5b)：住所、対象、公式公開外観写真。
- [慶州市写真ギャラリー、2026-04-04の中道塔](https://gyeongju.go.kr/open_content/ko/page.do?mnu_uid=1650&parm_bod_uid=317405&step=258)：鮮明な層間の金帯、金色の相輪、反った軒先を確認しました。元写真・航空タイルは参照のみで配布しません。
- [OpenStreetMap W566064600 v3](https://www.openstreetmap.org/way/566064600)、[名称点 N12905895387](https://www.openstreetmap.org/node/12905895387)、[Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9)で基壇4点の位置と向き、約26.55×26.28 mを確認しました。別の[研修棟 W566064596](https://www.openstreetmap.org/way/566064596)と[慶州タワー W566064609](https://www.openstreetmap.org/way/566064609)は除外しました。航空画像は基壇と屋根の向きに使い、高い塔による見かけの位置ずれを平面座標とはしません。
- [2016年の公開報道](https://www.yna.co.kr/view/AKR20160706128600053)と[高さの内訳を示す報道](https://www.kookje.co.kr/news2011/asp/newsbody.asp?code=050&key=20160716.22011190746)から、塔身約68 m、相輪込み約85 mを基準としました。9層の軒間の高さ・曲率、瓦厚、組物、金色部材、窓は写真の解釈で、現地測量や原図複製ではありません。
- 配布と同じ `gyeongju.glb` の Copernicus DSM 実三角形2面から基壇各頂点の地面を読み、隙間を防ぐ石段は0.25 mだけ下から始めました。Git blob `936fec0a7e2bb40502693912f4f647e30812f7dd`、中心表示高222.25377 m。周囲の斜面はモデル高で現地標高ではありません。地形や衝突規則は未変更です。
- 余裕を設けた範囲から、既存の慶州タワー461 m、HICO 212 m、普門亭481 m、ソルゴ美術館675 m、慶州ワールド境界448 m、皇龍寺跡5.1 km以上離れます。市街プロキシの変更やマスクはなく、背景と二方向の照明は Blender 内だけです。

## 造形と検証

花崗岩基壇、低い石欄干、9層の接線方向に反る瓦面・棟、各層の木柱、重ねた組物、細分した垂木端、2〜9層の金帯、相輪をメッシュ化しました。Blender 原稿は層別9コレクション、基壇、相輪、レンダー環境に分けました。モバイル・ウェブでは形状と材質を保持し、Meshopt と材質別結合でキャッシュ負荷と描画数を減らしました。197→24ドローで265,842三角形を維持。ウェブは3,032,352バイト、写真・ラスター・照明は0。既存アプリの選択と近接読み込みを使います。

```sh
python scripts/derive-jungdo-tower.py jungdo.osm data/gyeongju-jungdo-tower-exterior.json
node scripts/inspect-jungdo-tower-context.ts assets data/gyeongju-jungdo-tower-context.json
python scripts/prepare-jungdo-tower-place.py src/gyeongju-jungdo-tower-exterior-place.json
blender -b -t 8 --python-exit-code 1 --python scripts/build-jungdo-tower.py -- build-jungdo --render
gltfpack -i build-jungdo/gyeongju-jungdo-tower-exterior.glb -o assets/gyeongju-jungdo-tower-exterior.glb -cc -vp 16 -vn 10 -km
node --test tests/gyeongju-jungdo-tower-exterior.test.mts
npm run build
CHROMIUM=chromium SHOT_DIR=build-jungdo node tests/browser-gyeongju-jungdo-tower-exterior.ts
```

実 Chromium の `?place=jungdo-tower` と、独立 Cycles の全景・公開写真に近い見上げ角を確認しました。Blender 再読込で編集メッシュ50点（プレビュー地形1点含む）、座標・地形・GLB の2テストに合格しました。

[第13回編集用 Blender の中道タワー](../../../models/gyeongju-night-facilities-13.blend)

| 外観全景 · Blender Cycles | 公開斜め視点 · Blender Cycles |
| --- | --- |
| ![九層の軒全体](../../renders/gyeongju-jungdo-tower-exterior-overview.jpg) | ![九層の軒と相輪を見上げる](../../renders/gyeongju-jungdo-tower-exterior-public-angle.jpg) |

[実 Chromium 画面](../../renders/gyeongju-jungdo-tower-exterior-browser.jpg)
