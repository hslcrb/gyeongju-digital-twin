# Guide to the issue forms

[Open the issue chooser](https://github.com/hslcrb/gyeongju-digital-twin/issues/new/choose) · [Contribution guide](../../CONTRIBUTING.en.md) · [한국어](ISSUE-FORMS.ko.md) · [日本語](ISSUE-FORMS.ja.md)

Choose one of these three forms. The guide translates their labels. We accept external reports through GitHub Issues only and do not accept external pull requests.

## Request a place or facility (장소·시설 구현 요청)

Use this form to suggest a real place, structure, road, or natural feature in Gyeongju. Requests have no closing date; filing one does not commit the maintainers to accepting or scheduling it. Do not post personal contact details, nonpublic interiors or access information, or original photos that you are not authorized to publish.

| Field in the form | What to enter |
| --- | --- |
| 장소와 위치 · Place and location **(required)** | The facility name and a public map link or street address. Example: the public plaza north of Gyeongju Tower, with a map link. |
| 구현을 원하는 범위 · Requested scope **(required)** | The exterior, vehicle road, footpath, trees, day/night treatment, or other elements you would like covered. |
| 검증에 도움이 될 공개 출처 · Public sources for verification | Links to public maps, institutional material, or published photos. Include the date taken or checked when known. |
| 비교 기준 · Comparison criteria | A useful camera direction or what you would expect to see. |

The form prefixes the title with **[구현 요청]** (“Implementation request”).

## Report a problem or share feedback (오류·화면·사용 의견)

Use this form for a scene that looks wrong, interaction problems, graphics quality, or feedback on documentation. Location, viewpoint, and device information help reproduce the same scene. Do not include links containing access tokens or someone else’s personal information.

| Field in the form | What to enter |
| --- | --- |
| 의견 분류 · Category **(required)** | Location/exterior/night view; terrain/roads/collision; controls/performance/rendering; documentation/sources; or other. |
| 현재 보이는 것과 기대한 것 · What you see and what you expected **(required)** | Describe the current scene, what is different from the real place, or why a change would help. |
| 재현 방법 · Steps to reproduce | If possible, include the place, approach direction, day or night, screen width, and browser. |
| 참고 자료 · References | Include links to your sources and only references you are allowed to share. |

The form prefixes the title with **[의견]** (“Feedback”).

## Performance report (성능 측정)

Use this form for slow loading, first 3D scene, frame rate, or input delay. Choose a form rather than opening a blank issue. Numbers are optional; you can report steps alone.

| Field in the form | What to enter |
| --- | --- |
| 측정값 / Measurements | TTFB, LCP, first 3D scene, FPS, or input latency, with units. Include the measurement tool, number of runs, and comparison conditions where known. LCP is not the time to the first 3D scene. |
| 상황과 재현 방법 / Context and steps **(required)** | Public place name, device, browser, viewport, network, first or repeat visit, and what you did during the measurement. If you have no numbers, describe where it felt slow. |

The form prefixes the title with **[성능]** (“Performance”). Example: “Android Chrome, Wi-Fi, first visit. On the Gyeongju overview, I dragged the map for five seconds. It stalled in two of three attempts.”

## Screenshots and public visibility

Issues are public. Screenshots are optional. Review the image, address bar, tabs and profile area, and remove share tokens, personal details and private URLs before **manually attaching** a screenshot. If you do not have permission to re-upload a photo, link to a useful public source instead. Review measurement text from any tool before posting it.
