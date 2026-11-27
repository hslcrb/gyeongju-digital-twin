# 共同住宅の試作：皇城現代第1次 101棟・102棟

[原文](HWANGSEONG-HYUNDAI1-HOUSING.ko.md) · [English](HWANGSEONG-HYUNDAI1-HOUSING.en.md) · 日本語

慶州市皇城洞533、龍潭路92番キル27の皇城現代第1次が対象。慶州市の全共同住宅を再現したわけではない。根拠が一致する二棟の欠けていた輪郭を既存ワールド座標に加え、資料のない細部は作らない試作である。

## 住所と二棟の照合

- [慶州市事業承認対象共同住宅一覧](https://www.gyeongju.go.kr/open_content/ko/page.do?step=258&parm_bod_uid=318046&mnu_uid=1603)の2026年1月31日時点71番は、皇城洞533ほか1筆、現代第1次、15階・2棟・240世帯、1991年12月14日竣工を記録する。団地、階数、棟数の根拠であり、建物位置、外壁図面、実測高は示さない。K-apt系登録の皇城路27番キル15も同団地関連住所だが、原点には使わなかった。
- [建築物台帳公開資料の団地集計](https://aptchu.com/apt/47130-44)では101・102棟とも15階で、店舗・管理棟は別。[大韓住宅管理士協会掲載の工事公告](https://hyundaehousing.com/board/index.php?boardDataId=2014112000H&boardId=info01&boardMode=view&boardSeq=001OR&boardThread=&cpage=60&f_search_account=&f_search_string=&f_search_type=&mode=)の棟別の南北関係から、北が102棟、南が101棟と照合した。2014年の記録なので、今の舗装ブロックや駐車線は推定しなかった。
- [OSMの101棟輪郭1237482912](https://www.openstreetmap.org/way/1237482912)は南側の非対称L字、[102棟輪郭1238729751](https://www.openstreetmap.org/way/1238729751)は北側の細長い矩形。2026-11-24のGeofabrikスナップショットでは両方がapartments、15階とタグ付けされる。[公開航空画像](https://www.google.com/maps/@35.8662400,129.2123,19z/data=!3m1!1e3)で大まかな輪郭、二棟の配置、緑の陸屋根を照合。高層屋根が斜めに写るため、屋上画素を無理に底面座標へ逆投影していない。

## 変更点

旧市街の詳細タイル外なので、精密な既存輪郭はなかった。広域都市、旧市街、中央道路、街路設備のGLBをハッシュで固定し、二棟近くの投影三角形96,529枚を照合した。検査した既存輪郭・道路面と二敷地の基準ポリゴンとの交差はゼロ。既存建物プロキシの削除や道路マスクは不要だった。詳細タイル外は既存広域DSMが受け持つ。中央道路の別の読み込み条件や市全域での確認ではない。

| 対象 | 位置と形 | 確認と仮定 |
| --- | --- | --- |
| 101棟 | 南側、L字外形 | OSM輪郭そのまま、15階。底から屋根まで40.2 mは仮定。 |
| 102棟 | 北側、長方形外形 | OSM輪郭そのまま、15階。底から屋根まで40.2 mは仮定。 |
| 屋根と外観 | 緑の陸屋根、中立色の外装 | 屋根形状と色系統は航空画像と照合。壁色と縁の厚みは中立的な表示値。 |
| 省略 | 窓、バルコニー、玄関、屋上機器、店舗・警備・管理棟、団地駐車場 | 資料不足か今回の外殻範囲外。家具、居住者情報、内部設備も含めない。 |

15階は記録値。1階2.68 mを選んで高さ40.2 mの比率とし、実測高、避難高さ、住戸番号、バルコニー形状を推測で埋めていない。Blender原本では二棟の外皮と基礎を分離し、写真資料を得た場合に外装を更新できる。

## 同じカメラで昼と夜

![昼：既存の広域地形と道路](../../renders/hwangseong-hyundai1-day-before.jpg)
![昼：二棟の外形を追加](../../renders/hwangseong-hyundai1-day-after.jpg)

![夜：既存の広域地形と道路](../../renders/hwangseong-hyundai1-night-before.jpg)
![夜：二棟の外形を追加](../../renders/hwangseong-hyundai1-night-after.jpg)

同じカメラで建物表示だけを切り替えたBlender Cyclesレンダー。夜は外形を確かめる暗い青の照明で、実際の点灯、街灯、住戸窓は再現しない。夜景比較と気象・時刻連動は別。似たカメラとレンズでも南のL字と北の長方形は明確に異なる。

## 接地と検証

- 既存の広域地形を読み、約1.25 mごとの高さに基礎を接地させた。101棟周囲は約1.85 m、102棟は約1.45 mの高低差。外皮底面は水平で、薄い基礎が斜面に沿う。既存地形・道路は調整していない。
- 最終Meshopt GLBは11,592バイト、700三角形。圧縮モデルの基礎頂点334個を読み直し、既存地表の約14 cm下で終わることを確認。屋上内部183本と外部空間456本のレイで、特にL字のくぼみが埋まっていないことを確認した。
- 近傍の仮想森林の根元50点を確認し、建物ポリゴン内は0点。森林・道路マスクなし。屋外カメラで見る外形で、探訪路、通行、衝突物理は追加していない。

## 再現手順

```sh
node scripts/unpack-world-glbs.mts /tmp/hs-housing-stage gyeongju.glb road-network-central.glb
blender -b --python-exit-code 1 -P scripts/build-hwangseong-hyundai-housing.py -- --plan data/hwangseong-hyundai1-plan.json --terrain /tmp/hs-housing-stage/gyeongju.glb --repo "$PWD" --out /tmp/hs-housing-pilot
npx --no-install gltfpack -i /tmp/hs-housing-pilot/hwangseong-hyundai1-raw.glb -o /tmp/hs-housing-pilot/hwangseong-hyundai1-exterior.glb -cc -kn -ke -vpf -vn 12
blender -b /tmp/hs-housing-pilot/hwangseong-hyundai1-pilot.blend --python-exit-code 1 -P scripts/render-hwangseong-hyundai-housing.py -- /tmp/hs-housing-stage /tmp/hs-housing-pilot
node --test tests/hwangseong-hyundai1-pilot.test.mts
```

OSM輪郭 © OpenStreetMap contributors、[ODbL 1.0](https://www.openstreetmap.org/copyright)。元写真は形状と屋根色の参考のみで、画像ファイルや投影テクスチャは含めない。[計画データ](../../../data/hwangseong-hyundai1-plan.json)に公式一覧ファイルのSHA、行番号、元のOSM wayを記録した。将来一括処理で同じ二つのwayが見つかっても重複生成しない。
