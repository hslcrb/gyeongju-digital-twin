# 慶州拝洞三陵の開発記録 · 三つの墳丘と南山の松林

[原文](SAMNEUNG-EXTERIOR.ko.md) · [English](SAMNEUNG-EXTERIOR.en.md) · 日本語

![拝洞三陵と隣接する松林の実際のBlender Cycles画像](../../renders/samneung-cycles-overview.jpg)

[松林の近接](../../renders/samneung-pines.jpg) · [実際のモバイル画面](../../renders/samneung-browser-mobile.jpg) · [遠景](../../renders/samneung-browser-far.jpg) · [Blender編集原本](../../../models/gyeongju-night-facilities-12.blend)。

慶州南山の西側に現存する円形墳丘3基、公式正面写真に見える低い花崗岩の供物台3基、隣接する松林の一部を編集可能なBlenderメッシュにした。阿達羅王、神徳王、景明王は伝承上の名で、被葬者の確定ではない。隣の景哀王陵、三陵渓の仏像、墳丘内部や石室、発掘痕、立ち入り管理、新しい道は対象外。

## 地理と出典

- [国家遺産デジタルサービスの拝洞三陵](https://digital.khs.go.kr/heri/heriDetail.do?ctptNo=1333702190000&ctptUid=13898859675637300837)の国指定解説、現存正面と全景写真。[慶州文化観光の三陵案内](https://www.gyeongju.go.kr/tour/page.do?chaNo=3300&cmd=2&mnu_uid=4798)と[慶州市の松林・渓谷写真](https://www.gyeongju.go.kr/tour_bak/page.do?mnu_uid=2551)で公開地形と森の印象を照合した。
- [韓国観光公社](https://english.visitkorea.or.kr/svc/contents/contentsView.do?vcontsId=78399)の西・中央・東の墳丘の直径／外部高さ18/5.4 m、18/5.8 m、16/4.5 mを適用した。現地測量ではないため、空撮から読んだ中心や丸み・色は視覚的な近似。
- © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)、ODbL。[拝洞三陵 793392343](https://www.openstreetmap.org/way/793392343)内に配置し、作業境界から70 m以上離れた[景哀王陵 793392344](https://www.openstreetmap.org/way/793392344)は除外した。既存の公開OSM歩道は、木と墳丘が重ならないことの確認だけに使った。新しい道は設けていない。
- [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) z18（x225158–225160/y103121–103123）と写真を照合。写真やタイルはモデルに入れていない。松林のモデル範囲は約5,475 m²、x約-245〜-97 m、北方向y -3884〜-3795 m。拝洞三陵の松林のすべてではない。

## メッシュと表示

- 既存Copernicus DSMに実際にレイを飛ばし、各墳丘の外周を地面につないだ。芝の表面をなだらかにつなぎ、底を閉じた。文書の高さは各墳丘のシーン内基壇からの相対値で、広域DSMの高さ系は従来どおり。地形を一括で削除したり、既存の遺産モデルを変えたりしていない。
- 松らしい幹と曲がった枝、実体のある立体針葉を持つ木54本、距離処理用のまとまり33個。各木の樹種・位置・高さは現地調査値ではない。遠景は同じ根元行列と枝の中心を使う、消えない軽量の樹冠であり、不透明な球や写真ビルボードに置き換えていない。
- 三陵GLBの読み込み成功時だけ、小さな松林と芝の空き地内の重複ESA植生を除外する。マスクの穴と外側の森は維持し、失敗時はマスクを適用しない。大陵苑、五陵、景哀王陵は既存の別データとして残る。
- クイック移動：「慶州拝洞三陵 · 外部の墳丘」「慶州拝洞三陵 · 松林」。

## 再現と検証

`extract-samneung.py`（地理原資料）、`extract-samneung-terrain.ts`（実プロジェクトの地域GLBをMeshoptまで復号）、`build-samneung-exterior.py`（Blender原本とCycles）、`pack-samneung-keep-instances.mts`（ウェブGLB）。配置データは `data/samneung-exterior.odbl.json`。

`SAMNEUNG_REGIONAL_GLB=assets/gyeongju.glb node --test tests/samneung-exterior.test.mjs` で実GLBの墳丘3基の外周に対する126本の接地レイ、閉じた底、植生54本の根元一致と接地、ESA範囲を検証した。ネイティブCyclesは全体、墳丘、樹冠の3枚。実際のローカルリリースビルドでは、デスクトップと390px、松林の近景・遠景、広域への復帰を確認した。本番ウェブサーバーや現地の立ち入り管理を検証したものではない。

実際の390pxで成功時と強制ブロック時の広域ESA数はいずれも38,293。この縮尺でまばらな広域サンプルはマスク内に重複がなく、画面では成功時だけマスクが有効化可能な状態になることを確認した。ESAは変更せず、過度に広い除外は行っていない。散策路に見える新しい明色面も追加せず、元の地形を保った。
