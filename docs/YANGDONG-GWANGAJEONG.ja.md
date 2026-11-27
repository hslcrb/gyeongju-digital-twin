# 良洞村・観稼亭の外観

[原文](YANGDONG-GWANGAJEONG.ko.md) · [English](YANGDONG-GWANGAJEONG.en.md) · 日本語

[UNESCO世界遺産登録記録](https://whc.unesco.org/en/list/1324/)が説明するとおり、良洞村は住民が暮らす村である。村全体を複製したり、実際の見学者の出入りを保証したりするのではなく、**観稼亭の公開資料に見える外観、前庭、進入路**だけをモデル化した。[国家遺産庁の公開平面図](https://digital.khs.go.kr/recommend/partRecordDetail.do?ctptNo=1123704420000&ichaccessoriesUid=13905501610568200827)は、屋根が囲む庭の輪郭だけを参照した。[慶州市観光の外観説明](https://www.gyeongju.go.kr/tour/page.do?chaNo=2216&cmd=2&mnu_uid=4797)、[慶尚北道の国家遺産案内](https://www.gb.go.kr/Main/open_contents/section/chis/page.do?cmd=2&id=000153&mnu_uid=15676)、[地域N文化の公開資料](https://ncms.nculture.org/pavilion/story/2272)、[公開の外観報道写真](https://www.ohmynews.com/NWS_Web/View/at_pg.aspx?CNTN_CD=A0003030209)の瓦、手すり・高床の縁側、野面石の礎石・基壇、低い塀の色・形を参考にした。写真や図面はGLBに入れていない。

## 再現範囲と地形

- © OpenStreetMap contributors / [ODbL 1.0](https://www.openstreetmap.org/copyright)。観稼亭の[リレーション10961795](https://www.openstreetmap.org/relation/10961795)の外側リング374496164と中庭の穴788202754を使用した。現資料の屋根リング面積は約274.4m²で、公式実測面積ではない。建物は公開外観のみで、寝室や施設の配置は再現していない。庭の中央には空に開いた空間と土の床のみを置き、祠堂・他の古宅・現在の居住空間は含めなかった。
- OSM歩行路374018352はシーン内だけで踏襲した。外形789729294と789729295の野面石の段は立体メッシュで制作し、両外形の間の外門は写真に見える瓦の輪郭を近似した。地図に歩行路があっても、現在の見学可否や実際の通行権を示すものではない。
- [Copernicus DEM GLO-30](https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N35_00_E129_00_DEM/Copernicus_DSM_COG_10_N35_00_E129_00_DEM.tif)で観稼亭を実際の丘に合わせた。30m標高では前庭の細かい段差は分からないため、写真で確認できる前庭だけを限定的に平らにし、歩行路中心線は変えていない。外縁は既存の広域DSM高と接続する。従来の座標原点と標高×2は維持した。
- Blenderでは地形、進入路、外周石塀、門、柱と高床縁側の手すり、軒下木部、瓦屋根と棟をそれぞれ編集できる。俯瞰レンダーの山地は実際の公開DSMのみで、周囲の居住中の家屋は推定して作らなかった。

## サイズと検証

ウェブの切り取り範囲[3.657,-18.655,3.740,-18.575]は局地の地面メッシュだけを変え、別の村や道路は隠さない。基礎の位置がずれないようGLBの位置量子化を無効にし、Meshoptで圧縮した。外部画像や別アセットのURLはない。実GLBで中庭の上から下ろしたレイは屋根に当たらず土の床に当たり、外部屋根と進入路の標本も正しいメッシュを確認した。Blender Cyclesで前庭正面、縁側と礎石の近景、丘から見た屋根と歩行路の三つをレンダーした。

```bash
curl -fL 'https://api.openstreetmap.org/api/0.6/map?bbox=129.246,35.996,129.257,36.007' -o raw/yangdong.osm
curl -fL 'https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N35_00_E129_00_DEM/Copernicus_DSM_COG_10_N35_00_E129_00_DEM.tif' -o raw/dem-35.tif
python scripts/prepare-yangdong-gwangajeong.py raw/yangdong.osm raw/dem-35.tif data/gyeongju-scene.json.gz data/yangdong-gwangajeong.odbl.json
blender -b --python-exit-code 1 -P scripts/build-yangdong-gwangajeong.py -- data/yangdong-gwangajeong.odbl.json data/gyeongju-scene.json.gz out/yangdong --render
npx --no-install gltfpack -i out/yangdong/yangdong-gwangajeong-raw.glb -o assets/yangdong-gwangajeong.glb -cc -noq -kn -km -ke
node --test tests/yangdong-gwangajeong.test.mts
```

PythonとBlender内蔵PythonでShapely 2.1を使う。BLENDER_VENDOR環境変数にパッケージディレクトリーを設定できる。保存された敷地データで初期形状を再現できる。

既存の連続ワールドの別ローカルコピーに統合し、Chromiumのデスクトップ（1050×736）とモバイルエミュレーション（390×844）で、実際の地点URLでのモデルと限定的な地形置換を確認した。双方でページとWebGLシェーダーのエラーはなかった。
