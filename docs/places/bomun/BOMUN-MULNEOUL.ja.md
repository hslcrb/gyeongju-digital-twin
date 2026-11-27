# 普門湖のムルノウル橋：曲線デッキと月形アーチ

[原文](BOMUN-MULNEOUL.ko.md) · [English](BOMUN-MULNEOUL.en.md) · 日本語

[慶州市の案内・橋の写真](https://www.gyeongju.go.kr/tour/page.do?area_uid=34&cmd=2&code_uid=1011&listType=&mnu_uid=4715&pageNo=4&sortKwd=&srchKwd=)、[市の昼夜の外観資料](https://www.gyeongju.go.kr/tour_bak/page.do?mnu_uid=4090)、[公開の普門湖畔散策路資料](https://gyeongju.go.kr/tour/page.do?mnu_uid=4740)を照合しました。慶州東宮園の裏手の景観歩道橋で、自動車が通る普門橋とは別です。[OSM way 441854112](https://www.openstreetmap.org/way/441854112)の8点すべてを通る曲線を作りました。地図上の折れ線は合計124.21 mで、竣工図面上の橋長とはしていません。

![白いアーチと普門の地形を描いたCycles外観](../../renders/bomun-mulneoul-overview.jpg)
![木製デッキと青いガラス欄干のCycles近景](../../renders/bomun-mulneoul-deck.jpg)

- 昼間に見える白い鋼製アーチ一つは、内部が開いたメッシュです。斜めのケーブル、青いガラス欄干、木目方向の継ぎ目、コンクリートの外観を立体で作りました。幅4.1 m、アーチ高、基部・ケーブルの位置は公開写真と画面上の比率に合わせたもので、構造計算や実測値ではありません。照明の現在の運用、点滅、メディアファサードの再生は実装していません。
- [Esri World Imagery](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer)で見える下側コンクリート露出面の一部を既存の広域地形に軽く重ねました。資料写真の画角外まで設備を復元していません。普門湖、既存堤、道路、周辺施設は削除せず、水の流れも制御していません。
- 実際のGLBを開き、経路8点と内部中心点6点を持つデッキ、独立したアーチとケーブル、透明材質2種、テクスチャなし（原写真非配布）を確認しました。Blender原本には広い眺望と欄干近景の確認カメラが2台あります。

座標・タグ © OpenStreetMap contributors、[ODbL 1.0](https://www.openstreetmap.org/copyright)。地形の起伏と高さは従来の表示基準で、橋梁土木・安全資料ではありません。

```sh
python scripts/prepare-bomun-mulneoul.py out/bomun.osm data/gyeongju-scene.json.gz data/bomun-mulneoul.odbl.json
node scripts/unpack-world-glbs.mts out/world-editable
blender -b --python-exit-code 1 -P scripts/build-bomun-mulneoul.py -- data/bomun-mulneoul.odbl.json out/mulneoul out/world-editable/gyeongju.glb
npx --no-install gltfpack -i out/mulneoul/bomun-mulneoul.raw.glb -o assets/bomun-mulneoul.glb -cc -kn -km -ke -noq
node --test tests/bomun-mulneoul.test.mts
```

Blender PythonにShapely 2.1が必要です。参考動画や元写真は配布しません。
