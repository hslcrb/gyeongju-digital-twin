# 月精橋の外観

[原文](WOLJEONGGYO.ko.md) · [English](WOLJEONGGYO.en.md) · 日本語

慶州市校洞の南川に現在見える**2008〜2018年復元の月精橋**を対象とする。統一新羅当時の建築の実測原本として説明するものではない。

| 根拠 | 反映内容 |
|---|---|
| [慶州市の門楼復元最終段階の現場資料](https://www.gyeongju.go.kr/news/page.do?mnu_uid=1340&pageNo=446&pageOrder=0&pagePrvNxt=1&pageRef=0&parm_bod_uid=127370&parm_mnu_uid=0&srchBgpUid=-1&srchColumn=&srchEDate=9999-12-31&srchEnable=1&srchKeyword=&srchSDate=1960-01-01&srchVoteType=-1&step=258) | 橋部分66.15m、両端の門楼は正面5間・側面3間、構造の外形17.7m×9.6m、最高高さ15.67mを基準とした。 |
| [慶州市の上棟式記録](https://www.gyeongju.go.kr/news/page.do?mnu_uid=1336&parm_bod_uid=88632&step=258) · [韓国民族文化大百科事典](https://encykorea.aks.ac.kr/Article/E0067041) | 上棟式記録の幅9mを木造橋の床版表現の基準とした。百科事典の13mとは測り方が異なる可能性があるので、同じ部位の実測値として混用しなかった。軒は床版より広く制作した。 |
| [慶州文化観光の月精橋案内](https://www.gyeongju.go.kr/tour/page.do?area_uid=49&cmd=2&code_uid=1012&mnu_uid=4716) · [公開側面写真](https://img.trippose.com/thum/1094021/800/533) | 水上に見える四つの石造橋脚、長い木造の屋根付き橋、赤い柱、緑の丹青、瓦の線、両端の門楼と河岸の階段を照合した。元写真はテクスチャにしていない。 |
| [国家遺産デジタルサービス](https://digital.khs.go.kr/heri/heriDetail.do?ctptNo=1333704570000&ctptUid=13898859678292301065) · [OSMの位置外形](https://www.openstreetmap.org/way/712570832) | 現在の復元範囲、既存地図の中心と南北軸を確認した。OSM © OpenStreetMap contributors。 |

四つの石造橋脚は段ごとの目地・明暗と、尖った水切りの向きを個別にモデル化した。歩行用の屋根付き橋には側面が透ける反復柱・手すり・組物、床板、個別の瓦の谷と軒先を設けた。両側の門楼の入口は閉じた箱にせず、左右の柱の間が見えるようにした。丹青は写真の色帯と間隔を参考に簡略化した。文様、扁額の書体、細かな石の配置と両岸の測量形状は再現していない。展示室と内部の見学動線も対象外。

編集可能なBlender原本はm単位、ウェブGLBは既存の慶州座標系のkm単位。水と河岸は直近の景観に限った近似である。従来の地名の投影点に合わせたが、写真由来の外観によって内水面・高低差・幅の精度を保証するものではない。

```sh
blender -b -t 8 --factory-startup --python-exit-code 1 --python scripts/woljeonggyo.py -- out-woljeonggyo --render
npx --no-install gltfpack -i out-woljeonggyo/woljeonggyo-raw.glb -o assets/woljeonggyo.glb -cc -vpf -vn 12 -kn -km
node --test tests/woljeonggyo-exterior.test.mjs
```

![南川の対岸から見た復元月精橋の外観のBlenderレンダー](../../renders/woljeonggyo-exterior.jpg)
