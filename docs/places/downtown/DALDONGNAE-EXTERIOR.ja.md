# 思い出のタルトンネ · 普仏路の公開展示外観

[原文](DALDONGNAE-EXTERIOR.ko.md) · [English](DALDONGNAE-EXTERIOR.en.md) · 日本語

慶州市下洞・普仏路216-8、民俗工芸村隣の近現代生活史**テーマ展示施設**。実在した旧バラック街や住民を推測再現したものではない。公開案内にある中庭側の赤い切妻建物と二つの旗、甕、長寿薬局の外壁と向かいの短い石塀・電柱を作った。入場券の動線、営業時間、室内展示、各店の平面図、駐車場や工芸村は再現していない。

## 現地資料と位置

- [慶州市の仏国寺エリア案内](https://www.gyeongju.go.kr/tour/page.do?area_uid=82&cmd=2&code_uid=1015&listType=&mnu_uid=4717&pageNo=2&sortKwd=&srchKwd=)の住所と経路案内元座標 **35.8036219726°N, 129.3122600492°E** を適用。[公開航空地図](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9)で普仏路東の建物群を確認した。[同名のOSM地点](https://www.openstreetmap.org/node/312232380)は公式の経路案内点から約135 m離れ、基準に使っていない。+7°の向きと幅・長さは地図と写真の解釈で、実測ではない。
- [慶州市のバス旅行の全景](https://www.gyeongju.go.kr/design/tour2019/img/sub/bustago1-13.jpg)と[展示中庭の写真](https://www.gyeongju.go.kr/upload/content/thumb/20200626/F50D1274E39A4C8497134DF39C136D7E.jpg)で赤い三角切妻、黒瓦と軒の曲線、太極旗・緑のセマウル旗、手前の甕を確認した。車のナンバープレート、人物、ポスター原文は再現していない。
- [市の展示路地写真](https://www.gyeongju.go.kr/upload/content/thumb/20200326/75C3339F8DD64BF5B3744D69F8D01EC8.jpg)で黄土色の2階建て長寿薬局、木の格子、低いひさし、スレート色の屋根、縦書きの漢方調剤表示、電柱を確認した。[韓国観光公社の70～80年代展示案内](https://korean.visitkorea.or.kr/detail/rem_detail.do?cotid=824a2e2c-ee35-4d54-a2fe-c55ec8152a28)とも照合し、歴史的住宅地でなく体験・展示セットと確認した。両立面の正確な距離と同時期の状態を示す図面はない。中庭と路地を一望できる配置はプロジェクト上の近似である。
- 公式写真はテクスチャに貼っていない。旗の文様、瓦、屋根、甕、文字もすべてメッシュ。インストール済みNoto Sans CJKの字形を変換し、フォントファイルは書き出さない。

## メッシュと斜面の接合

瓦を三角板一枚にせず、軒が反り上がる曲面断面、勾配、棟、個別の瓦の谷を作った。太極と四卦、緑の標識の葉は別の面で、文字は壁より少し前に出して重ならないようにした。甕の口は外側と内側のリングでくぼませた。

当初は急な裏斜面の最高点に合わせたため、前庭が不自然に高い壁に遮られた。公開正面の中間地面を基準に下げ、山側は平らにしていない。中庭の砂利と傾斜路地の舗装に元のCopernicus DSMのレイを適用した。接点の重複タイルを省いて同じ高さの面が重ならないようにした。既存地形、普仏路、建物プロキシへの削除マスクはない。配置報告の約+350.29 mは**プロジェクト高度**で実測標高ではない。

## 検証とレンダー

- Meshopt GLBは168,968バイト、49メッシュ、13,333三角形、23材質。Blenderの編集原本はメートル単位で、配信レイヤーは既存市街座標系に合わせる。地点カメラが保存高度を倍にするため、メタデータには半分を保存して二つの画面幅で確認した。
- GLB座標、区間メッシュ、軽量性、写真・カメラなし、地形接合を検証。路地と中庭の垂直62サンプルは地形の約35 mm上で、南東道路と重なるものは0。
- カメラを揃えるため旧ビルドには地点マーカーだけを追加し、モデルは登録しなかった。「前」は旧地形を同じ角度で見る合成比較であり、当時のメニューを記録したスクリーンショットではない。変更後は実ViteビルドとGLB読み込みを使う。
- CyclesはBlender原本と運用地図の地形サンプルから撮影。演出用照明と単色地形は比較用で、現地写真ではない。

| 構図 | 既存地形 | 外観を追加 |
| --- | --- | --- |
| 390px | [同じ構図](../../renders/daldongnae-base-390.jpg) | [同じ構図](../../renders/daldongnae-candidate-390.jpg) |
| 1280px | [同じ構図](../../renders/daldongnae-base-1280.jpg) | [同じ構図](../../renders/daldongnae-candidate-1280.jpg) |

![公開中庭、赤い切妻と二旗のBlender画像](../../renders/daldongnae-arrival-blender.jpg)

![長寿薬局に続く坂の路地のBlender画像](../../renders/daldongnae-alley-blender.jpg)

## 再生成

    node scripts/extract-daldongnae-ground.ts assets/gyeongju.glb data/daldongnae-ground.json
    blender -b --python-exit-code 1 --python scripts/build-daldongnae-exterior.py -- build-daldongnae
    gltfpack -i build-daldongnae/daldongnae-exterior-raw.glb -o assets/daldongnae-exterior.glb -cc -kn -ke -vpf -vp 16 -vn 12
    blender -b --python-exit-code 1 --python scripts/render-daldongnae-exterior.py -- build-daldongnae/daldongnae-exterior.blend data/daldongnae-ground.json docs/renders
    node --test tests/daldongnae-exterior.test.mts
