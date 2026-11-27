# 慶州郵便局・皇吾洞庁舎の外観

[原文](GYEONGJU-POST-OFFICE-EXTERIOR.ko.md) · [English](GYEONGJU-POST-OFFICE-EXTERIOR.en.md) · 日本語

2026年11月に確認した**花郎路136（皇吾洞188）**の建物外装と、正面に直接接する狭い舗装だけを再現しました。隍城洞の新庁舎や近隣の付属拠点ではありません。赤れんがの正面と丸い両端、灰色のパネル、金属の窓格子、浅く暗いひさし、外の看板が主な特徴です。屋内、業務、小包や職員の動線、設備・警備、掲示、待機施設、車両、人はモデル化していません。窓は外から見える暗い遮蔽材の面です。

## 根拠

- [郵政事業本部の公式所在地](https://www.koreapost.go.kr/780/subIndex/3556.do)と[沿革](https://www.koreapost.go.kr/780/subIndex/4586.do)で、対象の現存庁舎を区別しました。
- [慶州新聞の2026年11月13日の公開正面写真](https://www.gjnews.com/news/view.php?idx=86089)が、確認した中で最新の外観です。灰色の石材パネル、暗い窓と上部の赤い名称帯を読み取りました。写真原本、組織のロゴ、通信設備は含めていません。施設名は独自の一般ハングルメッシュで、ロゴの複製ではありません。
- [OpenStreetMapの郵便局ノード N1780100950](https://www.openstreetmap.org/node/1780100950) v3には名前と位置がありますが、公開検索範囲で該当する建物輪郭wayは見つかりませんでした。北を上にしたz18の[Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9)で正面の丸い両端と上下の外形を照合し、近似のWGS84輪郭を作りました。タイルと報道写真そのものはGLBやBlenderに含めません。写真で断面を確認できない背面と側面は、単純な閉じた外壁です。外装高さ、背面の形、目地・階段の寸法、現地の標高は実測値ではありません。
- 中心は北緯約35.844206°、東経約129.215748°。配信と同じ広域 `gyeongju.glb`（Git blob `936fec0a7e2bb40502693912f4f647e30812f7dd`）のCopernicus DSM三角形2枚で補間しました。中心の表示地表92.80674 mに対し、近接舗装は+0.054 mです。市街地詳細でローカル確認した三角形12枚の中心は92.80166 m（約5.1 mm差）でした。仮想世界への接合高さで、現地の実測値ではありません。
- 市街地詳細の**ローカル比較**では、現存建物・舗装の輪郭と既存建物・道路三角形の重複が0件でした。従来の市街地OSMでも安全側に広げた範囲の建物候補は0件。広域モデル、中央部の道路・街路、近隣の旧慶州駅GLBも別に確認しました。元の市街地や道路は変更せず、簡略モデル用のマスクは追加していません。今後、地図や市街地GLBが変われば、`inspect-post-office-context.ts` は実際に交差する三角形のインデックス順と対象領域の候補外周を再出力します。

## アセットと再現手順

Blenderはメートル単位で編集でき、外装と看板、正面と屋根、レンダースタジオは分かれています。GLBに地盤スタジオ、写真、テクスチャはなく、非量子化Meshoptで形を保ちます。接近または直接選択したとき、既存の連続ワールド用ストリーマーが読み込みます。選択URLは `?place=gyeongju-post-office` です。

```sh
python scripts/derive-gyeongju-post-office.py post-public-map.osm data/gyeongju-post-office-exterior.json
node scripts/inspect-post-office-context.ts assets data/gyeongju-post-office-context.json
python scripts/prepare-post-office-place.py src/gyeongju-post-office-exterior-place.json
blender -b -t 8 --python-exit-code 1 --python scripts/build-gyeongju-post-office.py -- build-post-office --render
gltfpack -i build-post-office/gyeongju-post-office-exterior.glb -o assets/gyeongju-post-office-exterior.glb -cc -noq -kn -km
node --test tests/gyeongju-post-office-exterior.test.mts
npm run build
CHROMIUM=chromium SHOT_DIR=build-post-office node tests/browser-gyeongju-post-office-exterior.ts
```

ハングル表示にはNoto CJKを入れるか、Blender生成の `--font` で指定します。Blender Cyclesの全景と正面の2枚、実際のChromiumビューアの1枚を確認しました。

最終のウェブGLBは420,732バイト、25,217三角形、マテリアル別45ドロー、画像0枚です。457,435バイトの原本Blenderを再度開き、編集可能な25メッシュ（レンダリング地面1点を含む）を確認しました。本番用ビルドと、位置・接合を確認するNodeテスト2件が通過しました。
