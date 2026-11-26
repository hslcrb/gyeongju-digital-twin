# 보문·엑스포 Blender 전체 편집 원본

위치별 물너울교·동궁원·수상공연장·경주타워·보문정 다섯 장면이다. 보문정의 가을 잎 변형과 전체 저작용 검수 맥락을 포함한다. GitHub에 바로 열 수 있는 봄 기반 경량판은 [한 Blender 파일](../gyeongju-night-facilities-06.blend)에 별도로 있다. 브라우저용 GLB와 렌더는 경량판을 만들기 위해 변경하지 않았다.

전체 원본은 업로드 크기 제한에 맞춰 두 부분을 담았다. 저장소를 내려받은 뒤 루트에서 실행하면 크기·SHA-256을 확인해 하나의 파일을 만든다. 기존 출력 파일은 덮어쓰지 않는다.

```sh
python scripts/restore-night-blend.py models/night06-full/manifest.json
```

결과: `out/gyeongju-night-facilities-06-full.blend`. 복원 파일을 Blender 4.3.2에서 재개봉해 다섯 장면과 가을 오브젝트 존재를 검증했다. 압축률만 바꾸기 전후의 내부 Blender 파일 바이트도 동일하다.
