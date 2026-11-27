# 大陵苑の開発記録：南西の石塀と屋根瓦

## なぜ墳丘だけでは足りなかったのか

最初の外部モデルは[墳丘・散策路・池](DAEREUNGWON-EXTERIOR.ko.md)を同じ地図に置きました。遠くから区域はわかりますが、皇理団キル側から大陵苑をのぞくと、道と墳丘を結びつける特徴的な石塀がありませんでした。墳丘を大きくしたり散策路を作り直したりせず、公園の外から石塀に沿って歩き、墳丘を眺める体験を補いました。

![石塀追加前、同じ視点から見た既存道路と墳丘](../../renders/daereungwon-stonewall-before.jpg)
![同じカメラで石塀と瓦を追加した後](../../renders/daereungwon-stonewall-after.jpg)

慶州市の[大陵苑石塀通り公式案内](https://search.gyeongju.go.kr/tour/page.do?cmd=2&con_uid=349&mnu_uid=4715)は、裏門付近から正門まで約550 mの景観と、瓦を載せた石塀越しに見える墳丘を紹介しています。[慶州市の皇理団キル写真](https://xn--wk0bx2gp2g1p7a.kr/article/view.nm?article_id=385&bbsId=6)と[韓国観光公社の石塀通り祭りのページ](https://korean.visitkorea.or.kr/kfes/detail/fstvlDetail.do?fstvlCntntsId=82795fb1-3ab3-47f8-81d3-09251001b3e1)で、灰褐色の石、淡い目地、たわむ面と盛り上がる列の瓦の並びを照合しました。[OSM way 42435919](https://www.openstreetmap.org/way/42435919)は `barrier=wall` と記録された大陵苑の境界で、南西の三区間を結ぶ四点を選びました。元写真や地図はテクスチャに転用していません。

## 実装した範囲

- 367.85 mをモデル化しました。案内コース全体にずっと塀が続くとは仮定していません。門や通路の位置を確認できなかった両端は各12 mを残し、中間の二つの折れ点は安全な位置関係を確認した短い接続部で結びました。
- 公園境界から園内側へ1.35 m後退させました。幅約0.82 m、高さ1.57～1.67 mとこの後退量は、写真の比率を保ちつつ既存の市街地メッシュに重ならないように選んだ作業値です。現地の実測高や個々の石の考古学的情報ではありません。
- 土台の石、薄い灰色のモルタル、幅と高さが少しずつ異なる四段の石、瓦の下地、緩くたわむ屋根面と盛り上がる瓦を分離しました。見付けの石5,801個と瓦の反復単位984個はBlenderメッシュです。繰り返す材質は色系統別にまとめ、目地の凹みと瓦の傾斜は形状として残しました。
- 門、街路樹一本ずつの樹種や位置、遺物、見学制限、古墳内部は推定していません。既存の墳丘16基、散策路17区間、池、道路、市街地の地形は変更していません。新GLBに含むのは石塀の外部だけで、比較レンダーの背景は既存のメッシュです。

![石塀の近くから見た石と瓦の継ぎ目、その奥の既存墳丘](../../renders/daereungwon-stonewall-context.jpg)

## 地面に接合し、道路は変えない

水平な板の上に塀を作って一括で下げると、石塀通りの緩やかな起伏が消えたり、地形によっては一部が浮いたりします。そこで配布中の `city-detail.glb` の地形三角形を読み、土台と塀の左右端・角を個別に投影しました。土台の下部は既存地面に約13 cm入り、上面はその勾配に従います。新しい地形マスク、車線、通路をふさぐメッシュは追加していません。

大陵苑、市街地、中央道路網、街路施設のアセットから投影三角形221,369枚を確認しました。塀の最大幅に31 cmを加えた検査用範囲は既存の道路、墳丘、散策路、池と重なりませんでした。最終圧縮GLBの最外点も検査範囲内です。地図メッシュ上での比較結果であり、現地の安全な離隔距離や現在の歩行環境を保証しません。四つの入力アセットのGit blobとOSMスナップショットのSHAは[計画データ](../../../data/daereungwon-stonewall-plan.json)に固定し、入力が変われば再検査なしでは通りません。

## レンダーと最適化の記録

同じ既存地形、墳丘、道路、照明、レンズ、カメラで、石塀だけを切り替えた前後のレンダーを保存しました。最初に選んだ人の目線のカメラは市街地の構造物に遮られ、真っ黒になりました。元の背景を削除せず、Blenderのレイで塀が実際に見える高さと方向を選び直して描画しました。三枚目は、石の継ぎ目や瓦の反復が立体的に配置されているかを見るための、さらに低い視点です。

16ビットの位置量子化では、このモデルの圧縮容量は減りませんでした。境界を固定する簡略化で三角形1,528枚を減らしても約5 KBしか削減できなかったため、小さな石面と目地を残しました。最終Meshopt GLBは1,947,056バイトです。ウェブ全体のFPSを測った比較ではありません。石塀の独立アセットは市街地背景と分離し、Blender原本に外部ライブラリのリンクや写真ファイルはありません。

検査では実際の圧縮モデルを開き、頂点11,704個が登録範囲にあること、瓦上面327地点の既存地面からの高さが1.564～1.666 mであることを確認します。原本の位置と地形を変えず、立体の高さと形が保たれることを確認する検査です。

## 再生成

```sh
node scripts/unpack-world-glbs.mjs /tmp/daereungwon-wall-input city-detail.glb daereungwon-exterior.glb road-network-central.glb
node scripts/derive-daereungwon-wall-spans.ts "$PWD/assets" data/daereungwon-stonewall-plan.json /tmp/daereungwon-wall-plan.json
blender -b --python-exit-code 1 -P scripts/build-daereungwon-stonewall.py -- --plan /tmp/daereungwon-wall-plan.json --terrain /tmp/daereungwon-wall-input/city-detail.glb --repo "$PWD" --out /tmp/daereungwon-wall-output
npx --no-install gltfpack -i /tmp/daereungwon-wall-output/daereungwon-stonewall-raw.glb -o /tmp/daereungwon-wall-output/daereungwon-stonewall-city.glb -cc -kn -ke -vpf -vn 12
blender -b /tmp/daereungwon-wall-output/daereungwon-stonewall.blend --python-exit-code 1 -P scripts/render-daereungwon-stonewall.py -- /tmp/daereungwon-wall-input /tmp/daereungwon-wall-output
node --test tests/daereungwon-stonewall.test.mts
```

位置と輪郭 © OpenStreetMap contributors、[ODbL 1.0](https://www.openstreetmap.org/copyright)。写真は形と材質の確認資料であり、成果物には複製していません。
