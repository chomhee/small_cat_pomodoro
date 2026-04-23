# Google Drive Empty File Check

확인 일시: 2026-04-14

## 기준

- `완전 빈 파일`: `fetch` 결과의 `content`가 빈 문자열(`""`)인 경우
- `사실상 빈 파일`: 본문 텍스트는 없고 공백 문단(`&nbsp;`)만 있는 경우
- 참고: 이번 목록은 드라이브에서 확인된 기본 제목/의심 후보 파일을 실제 본문 조회로 검증한 결과다.

## 완전 빈 파일

| 제목 | 파일 ID | 생성 시각 | 수정 시각 | URL |
| --- | --- | --- | --- | --- |
| 새 문서 | `1Vih2meJXDj8stPajsWi24TTLoE3lsPRF` | 2026-04-03T04:53:24.230Z | 2026-04-03T04:53:24.230Z | https://drive.google.com/file/d/1Vih2meJXDj8stPajsWi24TTLoE3lsPRF |
| 새 문서 | `1kO2qdrgx3CWd2Gz9KwMMe8V0bZn0oA7V` | 2026-04-03T04:51:36.091Z | 2026-04-03T04:51:36.091Z | https://drive.google.com/file/d/1kO2qdrgx3CWd2Gz9KwMMe8V0bZn0oA7V |
| 새 문서 | `1Kvcot6s9QjuhxJBZQsgv8f5h2RKMSQw_` | 2026-03-24T10:48:33.094Z | 2026-03-24T10:48:33.094Z | https://drive.google.com/file/d/1Kvcot6s9QjuhxJBZQsgv8f5h2RKMSQw_ |
| 새 문서 | `1kd6NNMSwlabhutSq_8VuAIW7BeDXcVz5` | 2026-03-22T05:04:04.757Z | 2026-03-22T05:04:04.757Z | https://drive.google.com/file/d/1kd6NNMSwlabhutSq_8VuAIW7BeDXcVz5 |
| 새 문서 | `1ywU-V5SU5Drvc1Ywmwsuzm5WPxovNVU4` | 2025-06-30T14:10:07.985Z | 2025-10-29T11:30:32.256Z | https://drive.google.com/file/d/1ywU-V5SU5Drvc1Ywmwsuzm5WPxovNVU4 |
| 새 문서 | `1T-FGZbubLW-8OGqQiRdJ1OxOFC7v0thA` | 2025-10-15T09:14:42.047Z | 2025-10-15T09:14:42.047Z | https://drive.google.com/file/d/1T-FGZbubLW-8OGqQiRdJ1OxOFC7v0thA |

## 사실상 빈 파일

| 제목 | 파일 ID | 상태 | URL |
| --- | --- | --- | --- |
| 새 문서 | `18sgr4s0sT75K8h1SH5_UT8S-pG_3ujmg` | 공백 문단만 존재 | https://drive.google.com/file/d/18sgr4s0sT75K8h1SH5_UT8S-pG_3ujmg |

## 확인했지만 빈 파일이 아니었던 예시

- `1BdKMnPvwZj9Vu1lhZC91RQgHWR-oMc3Q` (`ㅇ`)
- `1Fp21tjEV5ufy02UgT0LQezCZFMfIN6Vq` (`돗`)
- `1BX4ceMRql8lCnKuMF0LOwXmK8PT3gLfb` (`새 문서`)
- `12LVUmKo_agyGP_gOdgyFXWT4OrN674KA` (`새 문서`)
- `1mcTFBzEs9P4kwMjxwLMnpfIre82blbFK` (`1`)

## 메모

- `fetch` 응답의 `is_empty` 값은 이번 조회에서 신뢰하기 어려웠다. `content`가 빈 문자열이어도 `is_empty: false`로 반환된 사례가 있어, 실제 분류는 `content` 값 기준으로 했다.
