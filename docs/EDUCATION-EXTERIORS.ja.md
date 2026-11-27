# 慶州の教育施設：屋外の位置表示

[原文](EDUCATION-EXTERIORS.ko.md) · [English](EDUCATION-EXTERIORS.en.md) · 日本語

今回は公開住所と地図上の地点を、既存の慶州地形に結び付けます。実際の外壁・出入口・施設配置・運用の再現モデルではありません。3か所すべて屋外表示専用で、屋内、正門・裏門、境界・保安設備、校内の動線、生徒情報は入力に含めていません。施設と無関係な検索画像、個人が写った写真、校名が似ているだけの資料は使っていません。

| 地点 | 位置の根拠 | 画面に表示するもの |
| --- | --- | --- |
| 仏国幼稚園 | [幼稚園情報公開サービス](https://e-childschoolinfo.moe.go.kr/presch/preschSumry.do?pPresch=R100005897) の公開住所と [住所に対応する地図上の地点](https://map.kakao.com/link/map/%EB%B6%88%EA%B5%AD%EC%9C%A0%EC%B9%98%EC%9B%90,35.8504380936575,129.239182939805) | オレンジ色の円形マーカーのみ。公開画面の状態表示と補足情報が一致しないため、現在の運営や移転の有無はモデルで判定していません。実際の建物形状とは見なせません。 |
| 皇城小学校 | [全国小中高校位置標準データ](https://www.data.go.kr/data/15021148/standard.do) の地点 B000006977 と学校情報公開サービスの道路名住所 | [慶尚北道議会の公開資料](https://council.gb.go.kr/standing/bill/download?acode_sch=&bill_sch=&edate=&flag=&keyword=&page=1&pcode_proposal=&sch=&sdate=&search_code=C190&uid=656C0937BA06D56747A1AE27706858B0) にある本館3階・後館2階を階の帯だけで表現。二つの形の向き・間隔・高さ・材質は模式的で、実際の配置や工事完了状態を示しません。 |
| 槿花女子中学校 | [慶州教育支援庁の学校位置図](https://www.gbe.kr/gj/cm/cntnts/cntntsView.do?cntntsId=860&mi=4920) と [公開地図上の女子中学校・高校の共用敷地](https://mapcarta.com/W480573276) | 紫の円形マーカーのみ。地図座標は両校の共用敷地を代表する点で、女子中学校の校舎や出入口の位置とは見なしません。© OpenStreetMap contributors (ODbL). |

## 再生成と統合

```sh
blender -b --factory-startup --python-exit-code 1 --python scripts/education-exteriors.py
node --test tests/education-exteriors.test.mjs
```

Blender 4.3.2 で原本を生成し、対象シーンを独立した GLB として書き出します。都市の原本シーンや元の GLB は上書きしません。元のスナップショットと同じ DEM 三角形補間、投影原点、標高倍率2倍を使います。生成した地点メタデータ `src/education-exteriors.json` は既存の地点データと単位が同じで、glTF の配置と一致します。GLB に通信や外部画像は不要で、衛星画像、略図、ロゴを複製配布していません。

テストではファイルの範囲、実際の Three.js GLTFLoader での読み込み、アンカーと地表の一致、模式的な階数の維持を確認します。実際の外壁の正確さ、ホスティングの認証、ブラウザーでの操作は判定しません。サイト統合とデプロイは別の検証です。
