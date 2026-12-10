# data

| 경로 | git 추적 | 설명 |
|---|---|---|
| `example/example_lineages.tsv` | O | 합성 예시 데이터 (`scripts/make_example_data.py`로 생성). 실제 검체·환자 정보 없음 |
| 그 밖의 모든 파일 | X | 실제 입력 데이터는 이 폴더에 두되 `.gitignore`로 커밋되지 않게 한다 |

## 입력 형식

검체 1건이 1행. 헤더가 필요하고, 구분자(탭·쉼표·공백)는 자동으로 인식한다.

| 열 | 필수 | 예 |
|---|---|---|
| `date` | O | `2023-07-04` (검체 채취일 또는 보고일) |
| `lineage` | O | `HK.3.1` (Pango lineage) |
| `region` | `--by-region`일 때 | `Seoul` |

다른 열(검체 번호, 성별, 나이 등)이 있어도 읽자마자 버리고 분석에 쓰지 않는다.
