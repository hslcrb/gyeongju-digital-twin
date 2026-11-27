# 新羅大鐘の鐘閣

[原文](SILLA-GREAT-BELL.ko.md) · [English](SILLA-GREAT-BELL.en.md) · 日本語

慶州市・労働洞、太宗路767にある鐘閣の公開側外観と鐘を手作業で制作しました。鐘は公園にある現代の復元鋳造で、国立博物館の原鐘ではありません。公開写真と地図の形状を参照しましたが、画像を同梱したりテクスチャにしたりしていません。入退場管理、閉鎖施設、管理用スペース、設備システムは再現していません。

## 根拠と近似

- [慶州文化観光：新羅大鐘](https://www.gyeongju.go.kr/tour/page.do?mnu_uid=4851)で所在地、現代の再鋳造、高さ3.66 m、平均厚20.3 cm、重さ20.17 tを確認しました。中空の鐘身、浮彫、上部の吊り金具を含めたモデルの高さを確認しています。直径、質量、音響を工学的に認証した復元ではありません。
- [慶州市の観光写真資料](https://www.gyeongju.go.kr/gyeongjuimage/page.do?cmd=2&con_uid=699&mnu_uid=2835)の以前の木地の正面から、3間の開口、反り屋根、前の階段、花崗岩の欄干、名板と吊り鐘の形を確認しました。
- [慶州文化観光の新羅大鐘公園](https://search.gyeongju.go.kr/tour/page.do?mnu_uid=4629)は公開近景と反対側の外観を掲載しています。公式観光写真の木地仕上げは以前の状態であり、今回は[市SNSリポーターの2025年公開記事](https://www.welfarehello.com/community/hometownNews/b47bebd0-186b-49b3-bf28-4d6fedfd235b)で確認した後年の朱色と緑の丹青を解釈しました。
- [OSMの鐘のピン6832146586](https://www.openstreetmap.org/node/6832146586)と[建物way 712570851](https://www.openstreetmap.org/way/712570851)を参照。© OpenStreetMap contributors、ODbL、[表示条件](https://www.openstreetmap.org/copyright)。ピンと投影した建物中心は別です。モデルの中心は小さな矩形の輪郭と概略の向きに従い、測量中心ではありません。
- 四面が反ったピラミッド型の屋根、二重の軒と頂飾り、個別の丸瓦、彩色木工を持つ外周12本の柱、花崗岩の壇・欄干・向かい合う階段・床の円形意匠、中空で裾に起伏のある鐘と手作業の浮彫、吊った木製の撞木と公開部分の欄干を制作しました。浮彫、丹青、屋根の反り、床、文字の線は造形的な解釈であり、精密スキャンではありません。人物、周辺建物、音声、アニメーションはありません。

## ビルドと検証の再現

```sh
blender -b -t 12 --python scripts/build-silla-bell.py -- ./out --render
blender -b ./out/silla-great-bell.blend --python scripts/place-silla-bell-in-city.py -- /path/to/city-detail.blend ./out
gltfpack -i ./out/silla-great-bell-city-raw.glb -o ./out/silla-great-bell-city.glb -cc -kn -ke -noq
blender -b --python scripts/verify-silla-bell.py -- ./out
```

Blender 4.3以降とgltfpack 0.25を使います。ローカルにNotoSansCJK-Boldがあれば、ビルド時に立面の文字をメッシュ化するために読み込みます。実行時にはフォントが不要です。単独編集の原本はメートル単位であり、書き出さないスタジオコレクションは分けています。市街地用の原本とGLBは既存市街地のキロメートル座標に揃え、鐘閣と小さな敷地舗装のみを含みます。Meshoptの梱包では浮動小数点座標を保持しました。gltfpackの標準の全体量子化では敷地の角が数十cm動いたため採用していません。高さのパッチは解釈した形状で、基礎を載せ、中心から東西12 m・南北13 mで変更していない市街地地形へなだらかにつなぎます。外周頂点は元の格子と同じ高さに接します。座標付きアセットの読み込みが済んでから、JSONの切り抜き範囲を元の地形と建物の簡略レイヤーにだけ適用し、統合ビューアで見た目を確認してください。広域道路や地図の周辺部は切り抜きません。

## Blenderで確認した画像と原本

[メートル単位の編集原本](../../../models/silla-great-bell.blend) · [慶州座標に合わせた原本](../../../models/silla-great-bell-city.blend)。

![慶州市の資料と照合した新羅大鐘の鐘閣外観](../../renders/silla-great-bell-exterior.jpg)

![大鐘と丹青を確認したBlenderの近景](../../renders/silla-great-bell-detail.jpg)

![既存の市街地道路と同じキャンバスで見た鐘閣のモバイルレンダリング](../../renders/silla-great-bell-browser-mobile.jpg)
