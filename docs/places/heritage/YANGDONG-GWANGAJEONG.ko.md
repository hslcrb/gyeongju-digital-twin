# 양동마을 · 관가정 외관

[UNESCO 세계유산 등재 기록](https://whc.unesco.org/en/list/1324/)이 설명하는 양동마을은 주민이 살아가는 마을이다. 전체 마을을 복제하거나 관람객의 실제 출입을 보장하는 대신, 조경 건축인 **관가정의 공개 자료에 드러난 외관, 앞마당과 접근로**만 모델링했다. [국가유산청 공개 평면도](https://digital.khs.go.kr/recommend/partRecordDetail.do?ctptNo=1123704420000&ichaccessoriesUid=13905501610568200827)에서는 지붕이 둘러싼 마당 윤곽만 참고했다. [경주시 관광의 외관 설명](https://www.gyeongju.go.kr/tour/page.do?chaNo=2216&cmd=2&mnu_uid=4797), [경상북도 국가유산 안내](https://www.gb.go.kr/Main/open_contents/section/chis/page.do?cmd=2&id=000153&mnu_uid=15676), [지역N문화의 공개 자료](https://ncms.nculture.org/pavilion/story/2272)와 [공개 외관 보도 사진](https://www.ohmynews.com/NWS_Web/View/at_pg.aspx?CNTN_CD=A0003030209)의 기와, 난간·누마루, 막돌 주초·기단과 낮은 담의 색·형태를 참고했다. 사진이나 도면을 GLB에 넣지 않았다.

## 재현 범위와 지형

- © OpenStreetMap contributors / [ODbL 1.0](https://www.openstreetmap.org/copyright). 관가정 [relation 10961795](https://www.openstreetmap.org/relation/10961795)의 바깥 링 374496164과 안마당 구멍 788202754를 적용했다. 현재 자료에서 지붕 링 면적은 약 274.4m²이며 공식 실측 면적이 아니다. 건물은 침실·시설 배치를 재현하지 않고 공개 외관만 지닌다. 마당 중앙은 하늘로 열린 공백과 흙바닥만 있고, 사당·다른 고택·현재 거주 공간은 넣지 않았다.
- OSM 보행로 374018352는 장면 영역 안에서만 따라갔다. 외곽선 789729294·789729295의 막돌층은 입체 메시로 저작했고, 두 외곽선 사이의 바깥 문간은 사진에서 보이는 기와 윤곽을 근사했다. 보행로가 지도에 있다는 사실이 현재 관람 가능 여부나 실제 통행 권한을 뜻하지는 않는다.
- [Copernicus DEM GLO-30](https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N35_00_E129_00_DEM/Copernicus_DSM_COG_10_N35_00_E129_00_DEM.tif)는 관가정의 실제 언덕을 맞추는 데 사용했다. 30m 표고는 앞마당의 세밀한 단차를 구분하지 못하므로 사진에서 확인되는 앞마당을 제한적으로 평탄하게 했고, 보행로 중심선은 바꾸지 않았다. 테두리는 기존 광역 DSM 높이와 이어진다. 원래 프로젝트의 좌표 원점과 높이 ×2를 유지했다.
- Blender에서 지형, 접근, 외곽 석담, 문간, 기둥과 누마루 난간, 처마 아래 목재, 기와 지붕과 용마루를 각각 편집할 수 있다. 조감 렌더의 산지는 실제 공개 DSM만 포함하고 주민이 사는 주변 가옥을 추정해 만들지 않았다.

## 크기와 검증

웹 절단 범위 [3.657,-18.655,3.740,-18.575]는 지역 땅 메시만 바꾸며 다른 마을이나 도로를 숨기지 않는다. 베이스가 밀리지 않도록 GLB의 위치 양자화를 끄고 Meshopt로 압축했다. 외부 이미지·별도 자산 URL이 없다. 실제 GLB에서 안마당 위로 내린 광선은 지붕에 맞지 않고 흙바닥에 맞았으며, 외부 지붕과 접근로 표본에서는 올바른 메시를 확인했다. Blender Cycles로 앞마당 전면, 누마루와 주초 근접, 언덕에서 본 지붕과 보행로의 세 뷰를 렌더했다.

```bash
curl -fL 'https://api.openstreetmap.org/api/0.6/map?bbox=129.246,35.996,129.257,36.007' -o raw/yangdong.osm
curl -fL 'https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N35_00_E129_00_DEM/Copernicus_DSM_COG_10_N35_00_E129_00_DEM.tif' -o raw/dem-35.tif
python scripts/prepare-yangdong-gwangajeong.py raw/yangdong.osm raw/dem-35.tif data/gyeongju-scene.json.gz data/yangdong-gwangajeong.odbl.json
blender -b --python-exit-code 1 -P scripts/build-yangdong-gwangajeong.py -- data/yangdong-gwangajeong.odbl.json data/gyeongju-scene.json.gz out/yangdong --render
npx --no-install gltfpack -i out/yangdong/yangdong-gwangajeong-raw.glb -o assets/yangdong-gwangajeong.glb -cc -noq -kn -km -ke
node --test tests/yangdong-gwangajeong.test.mts
```

Shapely 2.1을 Python과 Blender 내장 Python에서 사용한다. BLENDER_VENDOR 환경 변수에 패키지 디렉터리를 지정할 수 있다. 저장된 부지 데이터로 초기 형상을 재현할 수 있다.

기존 연속 세계를 별도 로컬 사본에 통합해 Chromium 데스크톱(1050×736)과 모바일 에뮬레이션(390×844)에서 실제 장소 URL의 모델과 제한된 지형 교체를 확인했다. 두 실행에서 페이지와 WebGL 셰이더 오류가 없었다.
