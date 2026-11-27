# 市外バスターミナル南の江辺路：既存路面に沿う白線

[原文](TERMINAL-GANGBYEON-CROSSING.ko.md) · [English](TERMINAL-GANGBYEON-CROSSING.en.md) · 日本語

## 確認範囲

慶州市外バスターミナル正門の少し南、**江辺路の横断箇所1か所**（WGS84 35.8392691°N、129.2021248°E）の白線の一部を補強した。西川橋・太宗路交差点全体を作り直さず、高速ターミナル・市外ターミナルの既存外観も変えていない。横断箇所やアクセスを新設したり、交通方向・車線・信号・安全性を判断したりするデータではない。

| 確認資料 | 利用根拠 |
|---|---|
| [OSMの横断ノード10831436517の全履歴](https://www.openstreetmap.org/node/10831436517/history)と[横断歩行ウェイ1164614198](https://www.openstreetmap.org/way/1164614198) | 2023年に記載された現位置、横断接続、ウェイの`crossing:markings=yes`。タグだけから正確な塗装パターンは仮定しなかった。© OpenStreetMap contributors、ODbL。 |
| [Esri World Imagery z19の実画像](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/19/206169/450308)と[同位置z19の撮影情報](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/9/query?f=pjson&geometry=129.202125,35.839273&geometryType=esriGeometryPoint&inSR=4326&spatialRel=esriSpatialRelIntersects&outFields=OBJECTID,SRC_DATE,SRC_RES,SRC_ACC,SRC_DESC,NICE_DESC,MinMapLevel,MaxMapLevel&returnGeometry=false) | メタデータ5395182、元撮影2024-02-10、GE01の元解像度0.46m、明示精度5m。線の相対位置・幅・角度は航空画像判読による近似で、今日の再塗装を反映するものではない。原画像はモデルやテクスチャに含めない。 |
| [慶州市の2022年市外バスターミナル周辺公共デザイン記録](https://www.gyeongju.go.kr/mayor/page.do?mnu_uid=1413&parm_bod_uid=243716&step=258) | ターミナルと周辺歩行路の位置や整備の背景。写真だけでこの横断の線数・寸法は推定しなかった。 |
| 既存広域DSM、`city-detail.glb`、実中央道路タイル、道路ストリートスケープ、鮑石路の塗装、二つのターミナル外観 | 独立したGLBレイキャストで実際の支持面と衝突を測定した。`road-detail`生成器は**ノード自体**に横断標示タグがある場合のみ描き、このノード履歴にはない。全配信道路網では4km区画の中央タイル`-1,0`内である。 |

## ジオメトリーと例外

1. 2024年の航空画像で両端と向きを読み、白帯の候補28本を個別に記した。車両や影の下は推測で補完しなかった。実際の中央アスファルトと都心代替アスファルトの両方に完全に接する候補を選び、さらに上側を既存歩道が覆う1本を除いた。最終追加は**白帯16本、29.4716㎡**のみ。中央の元の空白は新しいアスファルトや歩行路で埋めていない。
2. 各白帯を元道路の三角形と交差分割し、継ぎ目でより高い実表面があれば除いた。座標は元アスファルトの真上10mmの描画間隔。452本の実レイで設計間隔誤差最大0.0044mm、他の既存表面を含めた間隔7.50–10.00mm。モデル再現性の確認値で、道路実測精度ではない。塗装以外の新メッシュは書き出さない。
3. 既存道路タイル5点がすべて読み込まれ、実中央GLBのバイトハッシュが`7f6e98440fdeb6695ec8efd99f39da890936935a577ddef39116c8ea410aec4c`のときだけネットワーク版を表示。既存アプリが都心代替道路を使う場合も、**実際に読んだ**`city-detail.glb`が検証ハッシュ`d845fc685b6bf06a3ec2df9a5eab2fa169f8995ec5c7f8da2d2ee12883a16486`と完全一致したときだけ代替版を表示する。両方が混在しない。不一致やバイト検証失敗時は新しい白線だけを隠す。配信ブランチのcity-detailが上記ハッシュと異なる場合、代替状態で新白線が表示されないのが正しい動作である。
4. 道の位置・舗装・断面・車線数・ターミナル・西川・車両・信号・横断動線は維持する。画像と元路面の両方で確認できなかった表示の欠けは残り、根拠なく補った横断歩道は含めていない。

## ファイルと再現

- `assets/terminal-crossing-paint.glb`：二つの代替高さの白帯だけを収めたMeshopt。`models/terminal-crossing-paint.blend`：白帯ごとの編集オブジェクトと既存表面の検証コレクション。検証用の道路・地形・建物はBlenderの文脈にのみ存在し、GLBに入れない。
- 実Cycles 1120×720は`models/terminal-crossing-{overview,surface}.jpg`、実Chromium WebGLは`models/terminal-crossing-web-{network,mobile,close,city}.jpg`。Node 3/3、TypeScript・Vite成功。Chromium 10/10には770px/390px、近景、正確な都心代替、元道路なしで非表示、既存の両ターミナル、塗装読み込み失敗、**中央／都心の各バイト変更時に白線だけ非表示**、広域復帰を含む。ローカルミラーにない遠方3タイルは検証用の有効状態を再現する空ファイルで、実中央道路は原本を使用。空タイルは納品しない。`TERMINAL_ORIGINALS`に確認済みの正確な都心原本を指定して452点のテストも再現できる。開発中に道路バイトが変われば、元道路と付随表示を先に検証し、地形は変えず成果物を再生成する。
- `data/terminal-crossing-paint.odbl.json`はOSM照合、航空画像から読んだ位置、支持された候補と除外候補を記録。生成順は`scripts/extract-terminal-surfaces.ts`（元GLB）、`scripts/select-terminal-paint.py`（実道路・都心ファイルのSHAを含む）、Blenderの`scripts/build-terminal-paint.py`、`scripts/pack-terminal-paint.mts`、`scripts/meta-terminal-paint.py`。Blender Pythonで使えるShapelyのパスを`BLENDER_VENDOR`に指定する。
