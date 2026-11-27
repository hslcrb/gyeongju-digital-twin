# 月城の慶州石氷庫｜現存する公開外観

[原文](WOLSEONG-SEOKBINGGO.ko.md) · [English](WOLSEONG-SEOKBINGGO.en.md) · 日本語

月城にある宝物第66号、慶州石氷庫の**南向きの外部石垣、外から見える格子とまぐさ石、右に低くなる石垣、芝に覆われた盛土**だけを作った。外から見える短い部分の先は暗い不透明面で塞いでいる。扉の操作、内部空間・階段・動線、失われた宮殿、東側城壁の全区間、立ち入り条件は再現しない。外の土の前庭は既存地形に合わせた装飾で、実測した歩道ではない。

![現存する石氷庫の閉じた外部正面のCyclesレンダー](../../renders/wolseong-seokbinggo-frontage.jpg)

## 確認した点と近似した点

- [国家遺産デジタルサービスの慶州石氷庫](https://digital.khs.go.kr/heri/heriDetail.do?ctptNo=1123700660000&ctptUid=13898859667359200139)、[国家遺産知識アーカイブ](https://portal.nrich.go.kr/kor/archeologyUsrView.do?idx=22047&menuIdx=567)、[慶州市文化観光の外観写真と説明](https://search.gyeongju.go.kr/tour/page.do?mnu_uid=4730)は、月城北側の城塁にある石氷庫の登録と築造史を裏付ける。内部の実測原本は読み込んでいない。
- [2025年の公開正面写真](https://www.ohmynews.com/NWS_Web/View/img_pg.aspx?CNTN_CD=IE003488141)と市の公開外観写真を参考に、大きな方形花崗岩の段積み、門の右から外へ続く低い石垣、非対称の盛土、木格子の外観、正面の題字を造形した。まぐさ石に写る正面題字のみをモデル化し、移転を記録する別の歴史碑文は複製しない。写真はテクスチャに含めない。
- © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)、[石氷庫の文化遺産地点4164260490](https://www.openstreetmap.org/node/4164260490) (35.8330832, 129.2238452) および[月城地区42437237](https://www.openstreetmap.org/way/42437237)。文化遺産ピンは正面左寄りのため門の中央座標には使わなかった。[Esri公開World Imagery](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer)のズーム19で外形を比較し、モデル中心を約9.3 m東・約2.4 m南に置き、約8.6°回転させた。画面上の推定であり測量値ではない。
- **2.04×1.74 m**の門枠と約**29 m**の盛土長はモデルの寸法で、現地実測値ではない。舗装と柵の部分も写真から簡略化した。撮影日によって木材や色の見え方が異なり、現在の現地状況、運営、立ち入りを示すものではない。

## ファイルと地形の接合

- [編集原本の月城石氷庫シーン](../../../models/gyeongju-night-facilities-07.blend)、ワールド座標の[GLB](../../../assets/wolseong-seokbinggo-exterior-city.glb)、正面と盛土の実際のBlender Cyclesレンダー。メートル単位のローカル原本にはレンダー専用の樹冠・照明・背景があるが、配布版には入っていない。
- ワールド座標の1単位は1 km。GLTFのxは東、yは高さ、−zは北。正確なモデルアンカーは[座標JSON](../../../data/wolseong-seokbinggo-placement.json)。モデル地面の高さはアプリの広域DSMによる描画値であり、現地標高ではない。
- 配布された広域 `gyeongju.glb` のDSMを抽出し、芝の盛土裾の小さな接地点と短い正面前庭を既存面に合わせた。**既存の月城地形、植栽、道、プロキシに適用する切り抜きやマスクはない。** この地点は既存の都市詳細地形の東端より外側にある。
- 再現：`node scripts/extract-wolseong-dsm.ts assets/gyeongju.glb packed-terrain.json`、`blender -b --python-exit-code 1 --python scripts/build-wolseong-seokbinggo.py -- packed-terrain.json out`、`npx --no-install gltfpack -i out/wolseong-seokbinggo-exterior-city-raw.glb -o out/wolseong-seokbinggo-exterior-city.glb -cc -kn -ke -noq`。`SEOK_FONT` で同一CJKフォントのローカルパスを指定できる。ローカルのNoto CJKを使い、外の題字輪郭をメッシュ化する。
- 検証では盛土表面、既存DSMと土の前庭との段差、正面の遮蔽断面を、Blenderと配布GLBの再読み込みで確認する。レイ検査は画面上のモデルが閉じていることの確認で、現地の立ち入り基準ではない。

![裏側の芝の盛土と低い石垣のCyclesレンダー](../../renders/wolseong-seokbinggo-mound.jpg)
