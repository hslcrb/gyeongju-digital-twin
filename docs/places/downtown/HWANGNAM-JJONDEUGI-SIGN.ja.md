# 鮑石路1078・皇南チョンドゥギ：右窓上の看板だけを作り直す

[原文](HWANGNAM-JJONDEUGI-SIGN.ko.md) · [English](HWANGNAM-JJONDEUGI-SIGN.en.md) · 日本語

**鮑石路1078、皇南洞283-2**の西向き正面で、右窓上の看板だけを修正しました。皇南サンド、太宗路の皇南パン、黄金十ウォンパン、大陵苑や蔚山の別店舗は対象外。韓屋、瓦、側面の丸札、窓、赤い腰部、敷居、道路、建物、他店は既存のままです。

## 写真で確認した差

- [韓国観光公社の詳細](https://korean.visitkorea.or.kr/detail/ms_detail.do?cotid=a8264a27-3b43-4d3a-9f9b-d1312b293148)の[正面写真](https://cdn.visitkorea.or.kr/img/call?cmd=VIEW&id=e1ee7f09-08cb-478d-a40e-eb4fc10f7f61)で、看板が右側にあること、幅と相対高を確認。
- [同住所の2026年2月近接写真](https://d12zq4w4guyljn.cloudfront.net/750_750_20260201071904332_photo_acaebb7723d3.webp)では白い文字面と暗い立体本体が異なり、文字全高の板でなく下部を低い溝材が受けます。[2026年6月の外観](https://gosary.tistory.com/449)で配置と暖かな軒下光を照合。左マークは撮影時期で違うためなぞらず、写真、ブランドベクター、メニュー、商品、人、内部も配布しません。
- [現行OSM way 1480931697](https://www.openstreetmap.org/way/1480931697)と[Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9)レベル19で鮑石路東側の建物と元正面を照合。© OpenStreetMap contributors、ODbL。建物外周長と看板幅は別の値で、店の位置・角度は元のパックのままです。

旧看板は幅約3.02 m、高さ約22 cmで五文字が横長でした。右窓に合わせ幅1.8～2.1 m、本体高約32 cmにし、「황남쫀드기」の各文字を黒いケースと白い前面で組版しました。溝材・仕上げの段差、金属固定点、細い黄色の帯も別メッシュ。文字サイズ、出幅、光の強さは写真近似で、実際の電気や配線ではありません。

## 元アセット全体を変更しない理由

位置キーとカメラはhwangnam-jjondeugiのまま、新GLBはhwangnam-jjondeugi-sign.glbです。既存hwangridan-streetfronts.glbは変更せず、新GLBが正常に装着されたときだけshop_hwangnam-jjondeugi下のStoreSign／SignBacking_Steel／Icon_Chiliを隠します。直接の子三つの名前、材質、点数、ローカル境界と店舗の位置・回転・倍率を照合。重複、座標・境界不一致、GLB欠落、ロード失敗では元を表示し、無効化・除去でも戻ります。赤い丸SideSignと他店の同名StoreSignは不変です。

統合時は世界合成後にsrc/jjondeugi-sign-ownership.tsのupdateJjondeugiSignOwnershipを呼び、city-detail.glb、旧店舗、新GLBのロードを確認。新地点や道路・地形のマスクは不要。参照パックSHA-256は4b5856d7d8d491efa4d19da7d1cb08867726421c2cd8afec313b501ff69bc2b8。実行時はハッシュ文字列でなく実際の形状と位置を使います。

## 検証と再現

- すべて既存舗装上の連続軒下にあり、前方に飛び出す点はありません。舗装・詳細道路と平面で接するところも元軒下で、立体では保守的に2.13 m以上離れます。道路の変更や非表示はせず、この数値は視覚交差の検査で実測や安全規格の判定ではありません。
- Nodeの5検査で実Meshoptの文字、三部品以外の表示維持、ロード失敗や寸法不一致からの復旧、舗装干渉、歩行者目線で軒に遮られないことを確認。独立Chromium 1280 × 768、390 × 844で同じGLBを合成し、切り替えで旧看板に戻ることも確認しました。
- Blender 4.3.2のヘッドレスでscripts/build-hwangnam-jjondeugi-sign.pyを実行、--fontにNotoSansCJK-Bold.ttc、--outにout/nativeを指定。node_modules/.bin/gltfpackの -c -kn -km -ke -vpf -vp 20 で圧縮します。
- JJONDEUGI_PROJECT_ASSETS=assets node --test tests/hwangnam-jjondeugi-sign.test.mjs で周辺パック込みの再検証。描画は展開した旧店舗GLBと都心DSMをscripts/render-hwangnam-jjondeugi-sign.pyの --base、--terrain に渡し、--ground-scriptにroad-ground.pyを使用。実Cycles CPU 46サンプル、1310 × 780の二視点。旧看板の三部品だけをプレビューで隠し、窓や韓屋はそのまま合成しました。

![既存正面に合成した新看板](../../renders/hwangnam-jjondeugi-sign-front.jpg)

![白文字と黒い立体本体を斜めから見る近景](../../renders/hwangnam-jjondeugi-sign-oblique.jpg)
