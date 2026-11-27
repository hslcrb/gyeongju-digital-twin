# 慶州デジタルツインはどのようなデータを使っているか

この文書は、**どの形状がデータに由来し、どの部分が表示用の近似か**を見分けるための案内である。慶州市全域の基本道路・水域・建物には公開地図と標高モデルを使用した。一部の地点では現地写真と各機関の資料を照合し、Blenderで個別に外観を制作した。**このスナップショットには、韓国国土交通部による慶州市全棟の建物SHP、個別棟の公式建築物台帳の原レコード、施工図面は含まれない。** 慶州市が公開した共同住宅一覧の一部を別途整理したものは、国の建築物台帳の原本や建物外郭とは異なる。

## 資料ごとに分かること

| 資料 | プロジェクトでの使い方 | この資料だけでは分からないこと |
| --- | --- | --- |
| [OpenStreetMap](https://www.openstreetmap.org/copyright)と[Geofabrikの韓国抽出データ](https://download.geofabrik.de/asia/south-korea.html) | 道路・鉄道・水域の輪郭、建物の平面外形、一部の高さ・階数タグを抽出し、対象範囲を切り出した。基礎シーンの2026-11-23 21:21:17 UTC・番号**4502**と、全域の道路・建物の照合の2026-11-24 21:21:23 UTC・番号**4503**を[元データ](SOURCES.ko.md)・[道路](../transport/ROADS.ko.md)・[建物](GYEONGJU-BUILDINGS-COVERAGE.ko.md)の文書で区別する。局地の詳細は項目ごとにOSMの取得時点を確認する。© OpenStreetMap contributors、[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/)。 | タグがないからといって実際の道路や建物がないわけではない。位置点は外郭ではなく、建物の輪郭が一致しても高さ・窓・内部は分からない。 |
| [Copernicus DEM GLO-30](https://doi.org/10.5270/ESA-c5d3d65) · [公開配布](https://registry.opendata.aws/copernicus-dem/) | 地形の高低の基礎。約30mの元データを広域では250mの表示用標本に間引き、一部の局地詳細には別の密度を用いた。広域モデルは表示上の高さを2倍に強調した。[海岸](../places/coast/GAMPO-NATURE.ko.md)と[可視化の元データ](SOURCES.ko.md)を参照。 | DSMには木や屋根が含まれることがある。地表のみの測量値、歩道の勾配、橋梁の下部や水深をそのまま示すものではない。250mの表示用標本の段差を現地の段差と解釈しないこと。 |
| [Esri World Imagery](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer)と日付を確認できる公開写真 | 航空・地図画像は外形・向き・道路や水との接線を、外観写真は見える面の窓・素材・階数の候補を照合するために使用。タイル・撮影日・提供元は資料ごとに異なり、確認できた場合のみ項目別の開発記録に記載した。例：[槿花女子中学校運動場の北側](../places/civic/GEUNHWA-EARTH-FIELD.ko.md)、[松臺末（ソンデマル）](../places/coast/SONGDAEMAL-INTERTIDAL.ko.md)。 | 写真の画角外や屋根の下は見えない。航空画像は地表色や法的な地籍境界を保証しない。この一覧は一括して画像の権利を付与するものではない。例示した写真・元タイルは制作の参考であり、配布用テクスチャではない。 |
| [慶州市の観光案内](https://www.gyeongju.go.kr/tour/) · [国家遺産ポータル](https://www.heritage.go.kr/) · [慶州ワールド公式マップ](https://www.gjw.co.kr/images/contents/guidemap.pdf) | 公共の場所の名称・住所・公開外観と時代・構成を照合した。市庁舎周辺、遺跡の外観、遊園地について異なる機関の地図と写真を併用するときも、資料を区別した。[市庁舎キャンパス](../places/civic/GYEONGJU-CITYHALL-CAMPUS.ko.md) · [天馬塚](../places/downtown/CHEONMACHONG-PORTAL.ko.md) · [慶州ワールドの資料](GYEONGJU-WORLD-SOURCES.ko.md)。 | 案内図のピンは現地の立面の頂点でも図面でもない。案内図に載る現行の営業・入場情報も、この非リアルタイムモデルの主張ではない。 |
| 2系統の行政境界 | 広域の基礎境界は[2023年の市・郡・区加工版](https://github.com/KnellBalm/kr-admin-geojson)から慶州市47130を選択。境界の切り替え表示には[SGIS](https://sgis.mods.go.kr/view/pss/openDataIntrcn)に基づく[admdongkor 2026-07-01加工版](https://github.com/vuski/admdongkor/blob/7360288277dfd12d74e54b959c59bdd66f852e3a/ver20260701/HangJeongDong_ver20260701.geojson)から該当の**22邑・面・行政洞**を抽出した。[出典と加工範囲](ADMIN-BOUNDARIES.ko.md)。 | 行政洞・法定洞・筆界はそれぞれ異なる。海岸の小さな部分が違っても、一方のデータの誤りとはみなさない。海上管轄線は追加していない。 |
| [慶州市の共同住宅現況](https://www.data.go.kr/data/15052317/fileData.do) | 市庁から得た**2026-01-31時点**のXLSXの番号付き246行を照合に使用。比較DBに必要なフィールドのみ整理した。詳細は[建物外形の照合](GYEONGJU-BUILDINGS-COVERAGE.ko.md)。 | 246は元一覧の**行数**であり、246団地、246棟、市内のアパート総数、地上階数の実測値のいずれでもない。市の公開ファイルと国土交通部の公式な個別建築物台帳は異なる。 |

produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.

## 公式建築物台帳はどこまで確認したか

2026-11-27に公開カタログの製品・提供機関・資料の種類のみ再確認した。閲覧申請、認証キーの発行、大量ダウンロード、個別謄本の発行は行っていない。

| 公式の出典 | 資料の概要 | 今回の確認結果 |
| --- | --- | --- |
| [国土交通部のGIS建物統合情報](https://www.data.go.kr/data/15083092/fileData.do) · [VWorld配布ページ](https://www.vworld.kr/dtmk/dtmk_ntads_s002.do?svcCde=NA&dsId=18) | 建物空間情報と台帳属性を結合した**SHP**。カタログ上の利用条件は公共ヌリ第1類型。 | カタログの説明のみ確認。[構築記録](../engineering/WORLD-ARCHITECTURE-AND-REVIEW.ko.md)にある2026-11-27の範囲指定読み取りは503で、新たな大量再試行はしなかった。慶州市の公式建物SHPのバイト、レコード、描画への反映はいずれも確認できていない。 |
| [国土交通部の建築物台帳・表題部ファイル](https://www.data.go.kr/data/15044720/fileData.do) | 住所・棟名、主／付属の区分、構造・用途・高さ・階数・使用承認日など行政属性のファイル案内。 | 公式カタログのみ確認。リポジトリに元ファイルや個別棟の公式原レコードがある証拠はない。 |
| [建築HUBの建築物台帳情報API](https://www.data.go.kr/data/15134735/openapi.do) · [建築HUBのデータ案内](https://www.hub.go.kr/portal/psg/idx-arch-data-sub.do) | 基本概要、表題部、総括表題部、階別概要などは別の照会機能。表題部APIにはサービスキーと市・郡・区および法定洞コードが必要。 | 認証キーや個人アカウントなしで文書だけを確認。慶州市の公式の登録属性とリアルタイム照合していない。 |
| [政府24の建築物台帳発行・閲覧案内](https://www.gov.kr/mw/AA020InfoCappView.do?CappBizCD=15000000098) | 特定住所の証明書が必要なときに参照する公式サービス。 | 申請・閲覧は別手続き。本書は証明書の代わりにならない。 |

サイト上で検索できる公開住所の要約を参照した例がある。[プレミアムダンス学院の外観](../places/civic/PREMIUM-DANCE-BUILDING.ko.md)と[皇理団通りの店舗外観](../places/downtown/HWANGRIDAN-STREETFRONTS.ko.md)で使うこの種の資料は**第三者が再公開した要約**である。高さ・階数を公式原本で検証したものとは区別し、住所に付随する建物管理番号を建築物台帳の主キーとは解釈していない。

公式データを入手できるようになったら、(1) 配布日・ハッシュ・座標系・利用条件を記録、(2) 慶州市コードと対象棟に範囲を限定、(3) 住所、法定洞・地番だけでなく主／付属、棟名、建物表題部IDも確認、(4) 外形・航空画像・公開写真を相互照合、(5) 不一致・欠測・高さ0は未確認のままとする。一つの住所の複数棟や一つの建物の複数表題部を一律に結合してはいけない。公式行政属性の入手後も外壁・窓・高さが実際に画面でどう見えるかは別途検証する。個人情報・専有部分・屋内情報を含まない公開外観資料だけをモデルに反映する。

## 全データファイルの探し方

[固定ファイル一覧JSON](gyeongju-data-provenance-7184082.json)は[mainコミット 7184082](https://github.com/hslcrb/gyeongju-digital-twin/commit/71840825d32bc6441cb9d66c2fe86e755f869ff3)の**Git追跡対象の`data/`ファイル253点、8,181,517バイト**を、パス、Git blob SHA、SHA-256、データの役割とともに列挙する。253点すべての内容が一致すると確認した。開発用コピーの`.wire`、ダウンロード元のPBF・TIF・個別写真、`assets/`のGLB、`models/`のBlenderファイル、`docs/`のレンダーは対象外。一覧の漏れがないという意味であって、各建物の実測が済んだという意味ではない。

JSONで見る項目：

- **`sourceKeys`**は確認した出典の系統。`osm-geofabrik-4502/4503`、`copernicus-dem`、`sgis-admdong`、`city-apartment-workbook`は上表の系統。`ngii-derived-sig`は既存の市・郡・区加工版。`city-public-reference`、`heritage-public-reference`、`park-public-reference`は公開の施設案内、`orthophoto-reference`は画像／航空写真による外観参照。`third-party-register-summary`は公式元データではない再公開属性、`project-transform`は独自の加工・制作・検証を表す。
- **`sourceStatus`**は出典系統と注意点を個別に整理した**41点**、名前が実際に記載された文書・コードがある**120点**、名前にODbLの表示があるが詳しい範囲の確認が別途必要な**37点**、測定値・証跡・検証一覧など独自の**成果物55点**を区別する。ファイル名に`.odbl`があっても追加の参考写真までODbLであるとか、算出した統計自体が観測値であるという意味ではない。
- **`references`**にはファイル名がそのまま現れることを確認した代表的な開発記録・コードを収録する。該当コミットで参照を確認できたのは**220点**。前後の文脈を読むためのリンクであり、ある文にファイル名が出るだけで中の全データの出典とみなすわけではない。`evidence`にはリンク済みの全体案内と直接照合した地点別文書を区別して記録した。

全域の建物の例：[元外形の派生データ](../../data/gyeongju-buildings-20261124.odbl.json.gz)はOSMの**7,814外形**、[照合要約](../../data/gyeongju-building-coverage-summary.json)の**3,756件**は広域・都心・甘浦の三つの作業ベースで対応が見つからなかった数にすぎない。別に制作済みのGLB、最新の現況かどうか、階数・外観の精度まで示すものではない。

## 同じ一覧を再作成する

Node 22.18以上とローカルGitが必要。該当コミットのGitオブジェクトから抽出するため、作業中のファイルやフォルダーのバックアップは読まない。スクリプトはSHAとバイト数を再計算し、外部サイトにはアクセスしない。

```sh
node scripts/build-data-provenance.mts \
  --ref 71840825d32bc6441cb9d66c2fe86e755f869ff3 \
  --out /tmp/gyeongju-data-provenance.json
cmp docs/data/gyeongju-data-provenance-7184082.json /tmp/gyeongju-data-provenance.json
node --test tests/data-provenance-manifest.test.mts
```

Gitオブジェクトのない検証フォルダーでは、確認済みの`パス<TAB>blob SHA<TAB>バイト数`の一覧と該当コミットの正確なファイルを`--tree-tsv <一覧> --files <検証フォルダー>`で指定できる。サイズまたは内容が違えば出力しない。参照一覧は固定コミット用の[別インデックス](../../scripts/data-provenance-evidence.json)であり、新しいコミットへ移るときにファイル名が同じという理由だけで既存の根拠を流用しない。

## 出典と利用条件を照合する

[ライセンスと再利用の案内](../../LICENSE.ja.md)は、自作部分に一括の再利用許諾を新設せず、OSM、Copernicus DEM、WorldCover、Poly Haven、同梱トランスコーダー、恒星データを区別しています。[ファイル別の検証資料](gyeongju-data-provenance-7184082.json)は基準時点の253ファイルの内容を固定しています。追加のWebGL静止画には[個別の撮影記録](../../data/photo-essay-provenance.json)があります。慶州の公式建築物台帳原票は引き続き未取得です。
