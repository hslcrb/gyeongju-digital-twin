# 慶州玉山書院・亦楽門と無辺楼の公開外観

[原文](GYEONGJU-OKSAN-SEOWON-EXTERIOR.ko.md) · [English](GYEONGJU-OKSAN-SEOWON-EXTERIOR.en.md) · 日本語

安康邑玉山書院キル216-27の**亦楽門（亦樂門）**と**無辺楼（無邊樓）**を一つのワールドGLBで追加した。玉山書院全体や独楽堂・良洞村の観稼亭・仏国寺の復元ではない。塀、ほかの斎室と住居、求仁堂と祠堂、内部と出入り、儀礼と人、周辺の橋・道・庭・谷は対象外。開いた部分を内部への動線にはせず、外側から見える板戸と両側の手すりだけを作った。

## 資料と精度

- [国家遺産ポータルの宝物・無辺楼](https://www.heritage.go.kr/heri/cul/culSelectDetail.do?ccbaAsno=21720000&ccbaCpno=1123721720000&ccbaCtcd=37&ccbaKdcd=12&pageNo=1_1_1_0)の正面と、[国家遺産デジタルサービスの公開写真](https://digital.khs.go.kr/buis/buisDetail.do?bizUid=13983502643880499112&ctptNo=1123721720000&ctptUid=13921654500105000017&nation=&stakeholdersSes=)の正面近景・右側面・外側背面から、古い赤茶の柱、青灰の板戸、切妻と二つの低い差し掛け屋根の高さの差を照合した。
- [慶州市公式の玉山書院写真](https://www.gyeongju.go.kr/tour/page.do?chaNo=3273&cmd=2&mnu_uid=2517)は2017年の両正面を名称付きで示す。[国家遺産デジタルサービスの亦楽門外観](https://digital.khs.go.kr/heri/imageViewObjectStorageFile.do?ctptNo=1333701540000&type=O&sn=3)と[Lafentの公開正面写真](https://www.lafent.com/mbweb/magazine/view.html?gbn=02&news_id=5913&wrter=%EA%B9%80%EC%98%81%EB%AF%BC)の瓦、赤茶の柱、石材を照合した。扉の開閉や石段前面の別階段は再現していない。元の彩色文様ではなく新規形状で、扁額は公開名称を汎用フォントで輪郭化した。写真・フォント原本は収録しない。
- [UNESCO推薦書の公開付属資料](https://whc.unesco.org/document/168614) PDF70ページ（印刷068）の10・11番で両棟の位置を区別した。PDF72ページ（印刷070）の公開立面と73ページ（071）の断面から、無辺楼の屋根高の比率、両側の差し掛け屋根、石基壇のおおよそを読んだ。部屋と儀礼空間の内部は移していない。目測した外形を現地実測値として扱わない。
- [亦楽門 W791068676 v1](https://www.openstreetmap.org/way/791068676)の6点と[無辺楼 W791068675 v1](https://www.openstreetmap.org/way/791068675)の4点を基壇にそのまま使った。南北の本体幅は約8.08 mと13.80 mで、無辺楼の見える小屋根二つを含む全幅は約18.4 m。中心間は約11.4 m。枝、木、塀は追加していない。© OpenStreetMap contributors / ODbL 1.0。
- 配信と同じ地域GLBのCopernicus DSM実三角形を補間した。Git blobは `936fec0a7e2bb40502693912f4f647e30812f7dd`。表示高は194.406494 mと196.927510 m（差2.521016 m）。250 mベースの広域地表に基壇下を約18 cm埋め、両端柱の個別の足も同面に載せた。粗い表示地形のため露出石の高さは現地写真と異なり得る。新しい地面や道路の切り取りはない。
- 市街外装の候補ownerは0、保守的な外装境界と地域、道路、市街、観稼亭、慶州タワーのローカルGLBの交差は0。既存GLB・道路・樹木は不変で、プロキシ非表示もない。背景地形と光はBlender検証レンダー専用。

## 構成・性能・検証

瓦や石は材質だけでなく、反復する瓦の隆起、丸い軒丸瓦、見える石基壇、柱、木板、浅浮彫の外部手すりを造形した。編集用Blenderは二棟のコレクション、プレビュー地形、カメラを含む。ウェブは画像・プレビュー地面・光源を持たない単一ワールド座標のMeshopt GLBで540,724 B、材質ドロー77→32、46,688三角形。圧縮で退化した重複面2個のみを除いた。

```sh
python scripts/derive-oksan-seowon.py oksan-public.osm data/gyeongju-oksan-seowon-exterior.json
node scripts/inspect-oksan-seowon-context.ts assets data/gyeongju-oksan-seowon-context.json
python scripts/prepare-oksan-seowon-places.py src/gyeongju-oksan-seowon-exterior-places.json
blender -b -t 8 --python-exit-code 1 --python scripts/build-oksan-seowon.py -- build-oksan --render
gltfpack -i build-oksan/gyeongju-oksan-seowon-exterior.glb -o assets/gyeongju-oksan-seowon-exterior.glb -cc -vp 16 -vn 10 -km
node --test tests/gyeongju-oksan-seowon-exterior.test.mjs
npm run build
CHROMIUM=chromium SHOT_DIR=build-oksan node tests/browser-gyeongju-oksan-seowon-exterior.ts
```

必要ならBlender生成の `--font` でNoto Serif CJKを指定する。独立Cycles画像2枚、位置・二基壇・両端屋根・3マーカーのNode検査、編集可能33メッシュの.blend再オープン、`?place=oksan-gate` と `?place=oksan-mubyeonru` の実Chromium地図を検証した。

[第15回Blender原本の二つの外観](../../../models/gyeongju-night-facilities-15.blend) · [亦楽門の実Chromium](../../renders/gyeongju-oksan-seowon-exterior-oksan-gate-browser.jpg) · [無辺楼の実Chromium](../../renders/gyeongju-oksan-seowon-exterior-oksan-mubyeonru-browser.jpg)。
