# 大陵苑・天馬塚：現代の公開入口

従来の大陵苑GLBでは、天馬塚の墳丘と周辺の散策路だけを表示していました。今回追加したのは、1973年の調査当時の姿ではなく、来訪者が目にする**現代の展示施設の石造外観**です。既存の天馬塚の墳丘、散策路、ほかの古墳、公園のアセットは変更していません。

- [韓国観光公社のバリアフリー観光案内にある最初の天馬塚写真](https://access.visitkorea.or.kr/ms/detail.do?cotId=4d4046c2-28ea-4b82-b110-0ca59fd327a9)で、平らな石の上部、両端の柱、中央の石柱、暗い開口二つ、天・馬・塚の三枚の文字板、濃い灰色の外部舗装を確認しました。[慶州市の再開館記録](https://gyeongju.go.kr/mayor/page.do?mnu_uid=1393&pageNo=295&pageOrder=0&pagePrvNxt=1&pageRef=0&parm_bod_uid=136831&parm_mnu_uid=1334&srchBgpUid=-1&srchColumn=&srchEDate=9999-12-31&srchEnable=1&srchKeyword=&srchSDate=1960-01-01&srchVoteType=-1&step=258)でも現代の入口屋根の工事を確認できます。観光公社のアクセシビリティ案内は入口にスロープがあることも裏付けています。
- [Esriの公開航空画像・ズーム19のタイル](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/19/206171/450320)で正面両端の頂点を目視し、幅約5.31 mと向きを地図上の座標に換算しました。高さ2.67 mは最初の正面写真から比率を近似した値です。解像度、撮影時期、現地寸法に不確実性があるため、実測設計や現在の施設利用案内には使えません。
- 石柱、梁、影をつくる小さな段差、短い敷居と石の床をBlenderメッシュで作成しました。三つの文字はフォントの輪郭からメッシュに変換しました。元写真はテクスチャにも成果物にも含めていません。暗い二つの開口は奥行き約1.15 mの**不透明な外部用遮蔽面**で終わります。内部、トンネル、展示、運用上の動線、床の矢印、仮設の案内設備は推定していません。
- Cyclesの前後比較では、同じDSMと既存の墳丘を置いたまま、正面のアセットだけを切り替えています。右側にある既存の散策路の高さは従来どおりです。既存の市街地標高タイルと独立したアセットを合成し、現行レンダラーを基準に位置を検査しました。圧縮GLBを直接読み、左右の奥まった遮蔽面と中央柱を区別し、正面範囲の既存散策路を鉛直方向にサンプリングして重なりが0件であることを確認しました。大きく張り出したテラスや、隣接する散策路の作り直しはしていません。

![既存の墳丘と周辺の散策路](../../renders/cheonmachong-portal-before.jpg)

![同じ視点に正面のアセットを追加したBlender Cyclesの検証画像](../../renders/cheonmachong-portal-after.jpg)

## 近花女子中学校の運動場の調査

[慶州市の防災・安全公開リスト](https://www.gyeongju.go.kr/rainfall/page.do?mnu_uid=2232)で、スンサム2ギル55に同校の運動場があることを確認しました。[公開航空タイル](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/18/103055/225172)には本館横の広い土色の面が見えますが、撮影時期、仕上げ、運動場全体の正確な位置と既存モデルの基準点との整合には別途検証が必要です。この入口のリリースでは新しい学校運動場モデルは公開していません。内部、利用経路、防犯、生徒に関する情報も対象外です。

## 再現手順

    python scripts/derive-cheonmachong-portal.py data/cheonmachong-portal.json
    node scripts/unpack-world-glbs.mts out/portal city-detail.glb daereungwon-exterior.glb
    blender -b --python-exit-code 1 -P scripts/build-cheonmachong-portal.py -- \
      data/cheonmachong-portal.json out/portal/city-detail.glb out/portal/daereungwon-exterior.glb out/portal \
      /usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc
    npx --no-install gltfpack -i out/portal/cheonmachong-portal-raw.glb \
      -o assets/cheonmachong-portal.glb -cc -vpf -vn 12 -kn -km -ke
    node --test tests/cheonmachong-portal.test.mts

### ウェブでだけ手前に重なっていた従来の墳丘

最初のブラウザー統合では、Blenderの単体レンダーと異なり、市街地の従来の墳丘表示メッシュが石柱より約0.8 m手前にあり、正面を隠していました。現地カメラの中心線に沿って実際のGLB三つをレイで比較し、原因を特定しました。新しい正面と検証済みの大陵苑の墳丘が**両方とも**ロードされた場合に限り、当初は入口前だけを切り取ろうとしましたが、ブラウザーで四角い断面が見えました。ハッシュを固定した市街地メッシュの頂点を座標で結合し、52個の連結成分を比較した結果、この近似墳丘一つ（約53.6 × 53.5 m）と重なる周辺成分はありませんでした。その連結成分の境界内だけを非表示にします。正式な墳丘メッシュ、市街地の地形、ほかの道や古墳は維持し、新しいレイヤーを読み込めない場合は従来の市街地表示を残します。
