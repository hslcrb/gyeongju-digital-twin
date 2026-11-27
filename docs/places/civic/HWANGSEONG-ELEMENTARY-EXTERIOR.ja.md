# 慶州・皇城小学校本館の外観

[原文](HWANGSEONG-ELEMENTARY-EXTERIOR.ko.md) · [English](HWANGSEONG-ELEMENTARY-EXTERIOR.en.md) · 日本語

既存の教育施設用の簡易図形を、公開写真と地図で確認できた**本館外観**に置き換える。薄い黄土色のれんが、明るい窓枠が並ぶ各階の窓、青緑色の二つの垂直ガラス面、濃い赤の切妻屋根、ゆるく湾曲するひさしを個別のBlenderメッシュにした。ガラス裏の不透明な外殻により内部は表示しない。建物の実測モデルでも、空間再編後を予測したモデルでもない。

## 資料と解釈

- [学校情報公示の皇城小学校](https://www.schoolinfo.go.kr/ei/ss/Pneiss_b01_s0.do?SHL_IDF_CD=8264b788-fb7d-45d9-819a-f6e5b2b91255)で、慶州市内の学校の位置と公式サイトを確認した。
- [学校公式サイトの公開トップ画像](https://school.gyo6.net/hwangsung/main.do?sysId=hwangsung)の正面と、[慶州新聞が2013年に公開した外観写真](https://www.gjnews.com/news/view.php?idx=35218)を照合した。公式画像の撮影日は不明。写真そのものや人物、横断幕、校章、仮設の行事物は複製していない。一部の窓間隔、ガラス色、切妻とひさしの曲率は写真に基づく近似。
- [慶尚北道議会の空間再編検討資料](https://council.gb.go.kr/standing/bill/download?acode_sch=&bill_sch=&edate=&flag=&keyword=&page=1&pcode_proposal=&page=1&uid=656C0937BA06D56747A1AE27706858B0)では既存の本館と後館を区別している。モデル化したのは正面が確認できた本館だけで、未確認の後館外観や配置、計画事業を推測で追加していない。
- [OSMの建物輪郭 Way 1333352583](https://www.openstreetmap.org/way/1333352583)と[学校敷地 Way 471355156](https://www.openstreetmap.org/way/471355156)を、[Geofabrikの韓国PBF](https://download.geofabrik.de/asia/south-korea.html)の2026-11-24T21:21:23Z時点で検証した。[© OSM contributors、ODbL](https://www.openstreetmap.org/copyright)。本館の輪郭だけを抽出した。地図から求めた正面幅は約118.7 m。既存の慶州Copernicus地表と投影式でGLB原点を合わせた。敷地内部、通行動線、出入口や入退場管理、警備、運営情報は扱わない。

## 成果物と検証

- [編集用Blender原本](../../../models/hwangseong-elementary-exterior.blend) · [本館全体のCycles静止画](../../renders/hwangseong-elementary-exterior.jpg) · [れんがとガラスのCycles詳細](../../renders/hwangseong-elementary-exterior-detail.jpg) · [正式な入口URLから開いたブラウザー画像](../../renders/hwangseong-elementary-browser.jpg)。
- `assets/hwangseong-elementary-exterior.glb`：軽量なウェブ形式（357,796 B）。未圧縮の1,064,128 BからMeshoptで圧縮し、座標の再量子化やポリゴンの簡略化はしていない。原本のBlenderは閲覧・編集用のメートル座標、GLBはウェブ統合用のワールド座標。
- 実際のChromiumで `?place=hwangseong-elementary` を開き、専用GLBが一度読み込まれ、地図上に外観が表示されることを確認した。新モデルの読み込みに成功したときだけ旧図形を隠す。他校のカードや形状は変更していない。

```sh
python scripts/extract-hwangseong-georef.py --pbf /path/to/south-korea-snapshot.osm.pbf
blender -b --python-exit-code 1 --python scripts/hwangseong-elementary-exterior.py -- /tmp/hwangseong --render
node_modules/.bin/gltfpack -i /tmp/hwangseong/hwangseong-elementary-exterior.glb -o assets/hwangseong-elementary-exterior.glb -c -noq -kn -km
node --test tests/hwangseong-exterior.test.mts
npm run build
CHROMIUM=/path/to/chromium SHOT_DIR=/tmp/hwangseong node tests/browser-hwangseong.ts
```
