# 慶州・皇龍寺跡：芝生に残る遺構

[原文](HWANGNYONG-RUINS-EXTERIOR.ko.md) · [English](HWANGNYONG-RUINS-EXTERIOR.en.md) · 日本語

現代の皇龍寺歴史文化館とは別に、その南東の九黄洞で見える木塔跡と中金堂跡を追加しました。中心軸上で南にほぼ正方形の木塔跡、北に東西に長い中金堂跡があります。低い盛り土とすり減った芝・土の境目は一続きの地形メッシュ、地上に見える灰褐色の礎石と縁の一部の石は個別のメッシュです。周囲の芝は遺構近くの3区画に限りました。失われた九層木塔や金堂は再建していません。埋蔵・発掘構造、工事区間、アクセス経路は表現していません。

- [国立文化遺産研究院の国家遺産データベース](https://portal.nrich.go.kr/kor/archeologyUsrView.do?idx=11302&menuIdx=792)：二つの遺構の南北順、正方形の木塔跡と東西に長い中金堂跡を確認しました。
- [国家遺産庁の国家遺産ポータル](https://www.heritage.go.kr/heri/cul/culSelectDetail.do?ccbaCpno=1333700060000&pageNo=1_1_2_0)、[国家遺産解説](https://my.heritage.go.kr/public/commentary/culSelectDetail.do?ccbaAsno=0000060000000&ccbaCpno=1333700060000&ccbaCtcd=37&ccbaKdcd=13)、[韓国観光公社の現地写真](https://english.visitkorea.or.kr/svc/whereToGo/locIntrdn/rgnContentsView.do?menuSn=351&vcontsId=92378)で、公開外観の低い盛り土・露出石・芝の見え方を参照しました。
- [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) の z18、約0.48m/px の画面で両遺構の視覚的な輪郭を手作業で読み取りました。[OSM の遺跡](https://www.openstreetmap.org/way/477218487)と[文化館の建物](https://www.openstreetmap.org/way/1421035189)を比較し、位置が異なることを確認しました。遺跡の OSM 境界を基礎跡の図面として使っていません。© OpenStreetMap contributors。配布アセットには元の航空画像や写真を含めていません。
- 寸法・高さ・石の数と配置・表面色は概算です。精密測量、実物の金堂・木塔の復元、文化遺産の法定境界、立ち入り可否を表すものではありません。

## 座標、編集、テスト

地点キーは `hwangnyong-ruins`、フォーカスノードは `hwangnyong-ruins-focus`。中心の WGS84 は緯度35.83732011、経度129.23310578。プロジェクト原点から東1992.83m・北591.57mで、表示上の地表標高は約113.02mです。標高2倍のアプリの Places フィールドには `visualBaseM/2` を使います。レンダー上の標高は実測値ではありません。既存の歴史文化館と基礎 DSM は変更しません。

編集用原本は `out/native/hwangnyong-ruins-exterior.blend`、ビューアー用最適化メッシュは `assets/hwangnyong-ruins-exterior.glb` です。レンダーの周囲地形は既存 DSM から再サンプリングした検証用背景で、GLB に重複収録していません。`node --test tests/hwangnyong-ruins-exterior.test.mts` で Meshopt の読み込み、名前、位置、配信用の地域 DSM との中央部・端部の接地を確認します。

| 二つの遺構の配置 | 木塔跡の露出石 |
|---|---|
| ![南の木塔跡と北の中金堂跡の作業レンダー](../../renders/hwangnyong-ruins-layout.jpg) | ![木塔跡の盛り土と露出石の作業レンダー](../../renders/hwangnyong-ruins-pagoda-stones.jpg) |
