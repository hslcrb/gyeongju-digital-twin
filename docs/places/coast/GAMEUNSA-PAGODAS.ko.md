# 감은사지 동·서 삼층석탑과 공개 보행선

[국가유산청 국보 안내](https://www.heritage.go.kr/heri/cul/culSelectDetail.do?VdkVgwKey=11%2C01120000%2C37&pageNo=1_1_1_0), [국사편찬위원회 우리역사넷의 전경](https://contents.history.go.kr/mobile/kc/view.do?code=kc_age_10&levelId=kc_r100040), [한국관광공사의 외관 자료](https://english.visitkorea.or.kr/svc/whereToGo/locIntrdn/rgnContentsView.do?vcontsId=109484)에서 두 석탑과 석재 기단, 외부 보호 난간을 확인했다. [석탑 표면 균열에 관한 서탑 연구](https://data.kigam.re.kr/ieg/cmmn/downloadFile.do?fileName=G170405.PDF)의 높이 13.4m를 서탑에 적용했다. 동탑도 시각적 비교를 위한 같은 높이 근사로 두었으며 각각의 실측 재현을 주장하지 않는다. 사진은 다시 배포하지 않는다.

![감은사지 두 탑과 지형에 맞춘 보행선의 Blender Cycles 렌더](../../renders/gameunsa-pagodas.jpg)

- [동탑 6218931187](https://www.openstreetmap.org/node/6218931187), [서탑 7396521298](https://www.openstreetmap.org/node/7396521298)과 [감은사지 경계 137066472](https://www.openstreetmap.org/way/137066472)의 지도를 고정했다. 두 점 사이 도면상의 간격은 약 37.9m. 낮은 이중기단, 몸돌 줄눈, 층별 처마와 다섯 받침 사례, 상륜부의 금속 찰주 실루엣은 물리 메시다. 줄눈·너비·난간 모양은 사진 근사로, 부재 전수 조사에 근거하지 않는다.
- 넓은 지역 DSM 그대로 놓으면 바닥이 탑 하부를 삼키므로 두 탑 주변의 135×135m만 30m DEM으로 다시 만들었다. 3m 셀은 메시 간격일 뿐 원자료가 3m급은 아니다. 30m 테두리에서 기존 높이에 접합하고, 각 기단 아래 약 7m 반경에 보이는 단을 두어 모서리가 뜨지 않게 했다. 이 작은 단은 그래픽 합성 보정이며 현재 현장 단차의 실측이 아니다. 직사각형 지면 색 차이도 가장자리에서 섞었다.
- 경계 주변의 네 OSM 보행 Way 가운데 패치 안의 부분만 지면에 얹었다. 기존 일반 도로를 지우지 않았다. 사진이나 지도에 없는 금당·강당 건물이나 매장 시설·지하 공간은 재현하지 않았다. 운영·출입 안내가 아니다.

© OpenStreetMap contributors, [ODbL](https://www.openstreetmap.org/copyright). [Copernicus DEM GLO-30](https://registry.opendata.aws/copernicus-dem/)의 공개 N35E129 타일을 샘플링했고, 입력 두 파일 SHA를 데이터에 기록했다.

```sh
python scripts/prepare-gameunsa-pagodas.py out/gameunsa.osm out/dem-N35E129.tif data/gyeongju-scene.json.gz data/gameunsa-pagodas.odbl.json
blender -b --python-exit-code 1 -P scripts/build-gameunsa-pagodas.py -- data/gameunsa-pagodas.odbl.json out/gameunsa
npx --no-install gltfpack -i out/gameunsa/gameunsa-pagodas.raw.glb -o assets/gameunsa-pagodas.glb -cc -kn -km -ke -noq
node --test tests/gameunsa-pagodas.test.mts
```
