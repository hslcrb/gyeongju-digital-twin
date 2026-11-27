# Hwangseong Elementary School main building: review of 2025–2026 public photographs

[Source](HWANGSEONG-2025-2026-EVIDENCE.ko.md) · English · [日本語](HWANGSEONG-2025-2026-EVIDENCE.ja.md)

**Conclusion: retain the model.** The school disclosure system and national primary and secondary school location dataset identify the same Hwangseong Elementary School in Gyeongju (12 Yangjeong-ro 287beon-gil, Gyeongju, North Gyeongsang; code B000006977). Recent public records reviewed did not contain sufficiently close photographs with a verified year and subject to change window frames, brickwork, roofs or façade finishes. We did not infer completion of new construction or remodeling.

| Source reviewed | Finding |
| --- | --- |
| [National school location dataset](https://www.data.go.kr/data/15021148/standard.do) · [School disclosure system](https://www.schoolinfo.go.kr/ei/ss/Pneiss_b01_s0.do?SHL_IDF_CD=8264b788-fb7d-45d9-819a-f6e5b2b91255) | Confirm the institution and address, not the condition of the main building envelope. |
| [Official school website](https://school.gyo6.net/hwangsung/main.do?sysId=hwangsung) | Its lead image had already been checked for the existing model; the date taken and when it was last updated to reflect the façade could not be verified. |
| [Gyeongju Education Office, 2026-10-21](https://www.gbe.kr/gj/na/ntt/selectNttInfo.do?mi=5382&nttSn=1657253) | Dated outdoor photos focus on the event and its background, so they were not used to revise detailed façade features. |
| [City of Gyeongju, 2026-11-05](https://www.gyeongju.go.kr/news/page.do?mnu_uid=1334&parm_bod_uid=338651&step=258) | Near the same school, but the photos depict an event on a nearby public trail, not the façade at close range. |
| [North Gyeongsang Provincial Council Education Committee report, 2026-10-06](https://council.gb.go.kr/standing/bill/download?acode_sch=&bill_sch=&edate=&flag=&keyword=&page=1&pcode_proposal=&pcode_sch=&proc_sch=&prop_sch=&sdate=&search_code=C190&uid=B14636D413E0FD91F99EFDFAD75CFE49) | Confirms the existing main and rear buildings at the same address. It concerns a renovation plan in the 2027 initial budget request, not photos of completed work or the current façade. |
| [Gyeongju Newspaper, 2013 exterior photograph](https://www.gjnews.com/news/view.php?idx=35218) | One of the original reference photos, not used to assess the latest appearance. |

Beyond the existing exterior based on public photographs, no new façade, interior, grounds, or circulation routes were made. No people, event materials or sign images from the sources were reproduced. Since the model was unchanged, no replacement Blender or GLB files or misleading before-and-after renders were made. The existing name, school address and description as an approximation from earlier photos still apply.

All three existing tests in `node --test tests/hwangseong-exterior.test.mts` passed: world placement, Meshopt loading and exterior naming, and only hiding the old diagram when the new GLB is mounted.
