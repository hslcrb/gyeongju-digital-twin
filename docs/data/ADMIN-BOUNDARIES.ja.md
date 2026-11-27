# 慶州市の邑・面・行政洞の境界｜データ記録

[原文](ADMIN-BOUNDARIES.ko.md) · [English](ADMIN-BOUNDARIES.en.md) · 日本語

[慶州市の現況](https://gyeongju.go.kr/open_content/ko/page.do?mnu_uid=286)は4邑・8面・10洞。[行政安全部の行政洞変更告示](https://www.mois.go.kr/frt/bbs/type001/commonSelectBoardArticle.do?bbsId=BBSMSTR_000000000052&nttId=120222)と[慶州市の発表](https://www.gyeongju.go.kr/news/page.do?mnu_uid=1336&pageNo=261&pageOrder=0&pagePrvNxt=1&pageRef=0&parm_bod_uid=301637&parm_mnu_uid=0&srchBgpUid=-1&srchColumn=&srchEDate=9999-12-31&srchEnable=1&srchSDate=1960-01-01&srchVoteType=-1&step=258)によると、2025年9月1日に中部洞が廃止され、所管区域は皇吾洞に統合された。現行レイヤーでは23区画で表示される旧境界を使わない。法定洞と行政洞は異なり、このレイヤーは行政洞を示す。

- 原資料：国家データ処の[統計地理情報サービス（SGIS）](https://sgis.mods.go.kr/view/pss/openDataIntrcn)、公共ヌリ第1類型。
- 加工配布版：[vuski/admdongkor 2026-07-01版](https://github.com/vuski/admdongkor/blob/7360288277dfd12d74e54b959c59bdd66f852e3a/ver20260701/HangJeongDong_ver20260701.geojson)、[ライセンス](https://github.com/vuski/admdongkor#license) CC BY 4.0、SHA-256 `c01ef44a0eb00978662ba7a6240ccb1da287fb52abd85104a1758969d391132f`。
- 加工内容：`sgg=47130` で抽出し、元の座標を簡略化せず保持した。市の外周線と重複のない内部境界を導出し、地図ラベル用の内部基準点も追加した。外周線は行政区画の結合結果で、独立して測量した法定の市境界ではない。

## 検証と資料の違い

- 22の邑・面・洞の境界は23個のポリゴン部分からなる。仙桃洞は元データの小さな離れた部分（約170 m²）を保持している。各境界の有効性、共有境界の位相、重複がないこと、面積の合計と結合結果をツールで確認した。仙桃洞の小区画を市域全体の飛び地と呼ぶことはできない。
- このSGIS系資料での市外周は穴のない単一のPolygonで、投影面積は約1323.47 km²。公式統計とは概念や空間解像度が異なりうる表示用の近似であり、公式面積ではない。
- 既存プロジェクトで使用した2023年のNGII系市・郡・区地形スナップショットには、陸地とは別に南東沖のごく小さなポリゴンが一つある。最新の行政洞結合データにはこの部分がない。最新レイヤーで市・郡・区地形スナップショットの外周を置き換えず、データ系列を区別する。海上管轄線を推定してつないだり、小区画に未確認の地名を付けたりしていない。
- 地図クレジット例：**国家データ処 統計地理情報サービス（SGIS）・加工 vuski/admdongkor**。慶州デジタルツインでの変更は慶州市の抽出、外周の結合、共通境界とラベルの生成である。

## 画面とBlender

左パネルの**行政境界を表示**は既定でオフ。オンにすると白の破線が市外周、水色の実線が22の邑・面・行政洞間の境界を示す。最新SGISの本土外周と既存NGIIにだけある小さな沿岸部分を区別して併記する。低い視点でも地形の高さに従い、海上の管轄線は新たに描かない。画面表示には8 mの簡略化と120 m間隔の標高補間を適用し、可読性を確保した。元の精度で抽出した慶州市のデータは圧縮GeoJSONに保持する。リンクに `?boundary=1` を付ければ直接表示できる。

[境界のBlenderメッシュ](../../models/gyeongju-admin-boundary-guides.blend)では、編集と色の確認に使うジオメトリを別途提供する。ウェブのトグル線は同じ座標を使うが、拡大率が変わっても細く見えるようにした地図記号である。道路表面のメッシュや、法定洞・地番の境界ではない。

![行政境界をオンにしたChromium画面。白い破線が市境界、水色が邑・面・洞の境界](../renders/gyeongju-administrative-boundaries.jpg)
