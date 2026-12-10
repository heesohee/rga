# virus-growth-advantage

**Estimate how fast a SARS-CoV-2 lineage outgrows the ones already circulating.**

시퀀싱된 검체의 날짜와 Pango lineage로부터, 새 변이가 기존 계통보다 얼마나 빨리 퍼지는지(Relative Growth Advantage, RGA)를 추정한다.
일별 변이 비율에 로지스틱 곡선을 적합하고, 성장률과 세대 시간으로 상대 성장 우위와 신뢰구간을 계산한다. 자세한 식은 [docs/method.md](docs/method.md)에 있다.

**→ [예제 보고서 보기](https://heesohee.github.io/virus-growth-advantage/)** — push할 때마다 GitHub Actions가 다시 만든다.

![예시 결과](docs/images/example_rga_HK.3.png)

*합성 예시 데이터로 만든 그림. 명령줄 도구 이름은 `rga`다.*

## 설치

Python 3.10 이상이 필요하다.

```bash
uv venv && uv pip install -e '.[dev]'     # 또는: python -m venv .venv && .venv/bin/pip install -e '.[dev]'
```

## 사용법

```bash
rga -i data/example/example_lineages.tsv -o results -v HK.3
```

```text
변이: HK.3 (South Korea)
기간: 2023-05-01 ~ 2023-10-31 (183일)
시퀀싱: 17,543건 중 HK.3 4,335건
상대 성장 우위 fd: 44.4% (95% CI 42.6% ~ 46.2%)
상대 성장 우위 fc: 36.8% (95% CI 35.5% ~ 38.0%)
로지스틱 성장률 a: 0.0707/일, 50% 도달 추정일: 2023-09-18
```

| 옵션 | 기본값 | 설명 |
|---|---|---|
| `-i`, `--input` | (필수) | 입력 파일. `date`, `lineage` 열 필수, `region` 선택. 형식은 [data/README.md](data/README.md) |
| `-o`, `--outdir` | (필수) | 결과 폴더 |
| `-v`, `--variant` | `HK.3` | 대상 계통. 하위 계통 포함 (`HK.3`은 `HK.3.1`을 포함하고 `HK.30`은 제외) |
| `-g`, `--generation-time` | `5.2` | 세대 시간(일) |
| `-r`, `--reproduction-number` | `1` | 재생산수 R (fc 계산에만 쓰임) |
| `-m`, `--months` | 전체 기간 | 변이 마지막 검출일부터 거슬러 몇 개월을 분석할지 |
| `--alpha` | `0.95` | 신뢰수준 |
| `--by-region` | 끔 | `region` 열 기준 지역별 추정을 표에 추가 |
| `--label` | `South Korea` | 그림·표에 쓸 전체 지역 이름 |
| `--forecast-days` | `0` | 적합 곡선을 마지막 날 이후 며칠 더 그릴지 |
| `--weekly-plot` | 끔 | 주별 시퀀싱 수 그림도 저장 |
| `--min-days` | `30` | 이보다 짧은 기간이면 분석하지 않음 |

### 결과 파일

| 파일 | 내용 |
|---|---|
| `rga_<변이>.csv` | 지역 × 모수(a, t0, fd, fc)별 추정값과 신뢰구간 ([예시](docs/images/example_rga_HK.3.csv)) |
| `rga_<변이>_daily.csv` | 적합에 쓴 일별 시퀀싱 수와 변이 수 |
| `rga_<변이>.png` | 일별 변이 비율과 로지스틱 적합 곡선 |
| `rga_<변이>_weekly.png` | 주별 시퀀싱 수 (`--weekly-plot`) |

### Quarto 보고서

분석 결과를 그대로 읽는 대신, 마우스를 올리면 값이 보이는 그래프와 표가 들어간 HTML 보고서 한 장으로 만든다.
적합 곡선과 신뢰구간, 주별 검체 수, 지역별 추정, 일별 집계가 모두 들어간다.

```bash
uv pip install -e '.[report]'
cd report && quarto render report.qmd -P input:../data/example/example_lineages.tsv -P variant:HK.3
```

| 파라미터 | 기본값 | 설명 |
|---|---|---|
| `input` | `../data/example/example_lineages.tsv` | 입력 파일 |
| `variant` | `HK.3` | 대상 계통 |
| `generation_time` | `5.2` | 세대 시간(일) |
| `reproduction_number` | `1.0` | 재생산수 R |
| `months` | `0` | 분석 기간(개월). `0`이면 전체 기간 |
| `alpha` | `0.95` | 신뢰수준 |
| `by_region` | `True` | 지역별 추정 포함 (`region` 열이 있을 때만) |
| `label` | `South Korea` | 전체 지역 이름 |
| `forecast_days` | `0` | 적합 곡선을 며칠 더 그릴지 |

Quarto가 보조 파일을 실행 위치 기준으로 찾기 때문에 `report/` 안에서 실행한다.
보고서는 CLI와 같은 `run_rga`를 호출하므로 숫자는 `rga` 명령 결과와 같다.

### Python에서

```python
from rga import read_lineage_table, run_rga
from rga.plot import plot_growth

result = run_rga(read_lineage_table("data/example/example_lineages.tsv"), "HK.3", months=6)
print(result.summary())
table = result.to_table()
plot_growth(result).savefig("HK.3.png")
```

### Docker

```bash
docker build -t virus-growth-advantage:2.0 .
docker run --rm -v "$PWD/data:/vol" virus-growth-advantage:2.0 -i /vol/example/example_lineages.tsv -o /vol/results -v HK.3
```

## 개발

```bash
pytest                              # 테스트
python scripts/make_example_data.py # 예시 데이터 다시 만들기 (시드 고정, 항상 같은 파일)
```

```text
src/rga/
├── io.py        입력 파일 읽기 (구분자 자동 인식, 필요한 열만 남김)
├── prep.py      변이 매칭, 분석 기간 선택, 일별 집계
├── model.py     로지스틱 적합, 델타 방법 신뢰구간
├── analysis.py  전체 흐름(run_rga)과 결과 표
├── plot.py      그림
└── cli.py       명령줄 도구

report/
└── report.qmd   Quarto 보고서 (파라미터로 입력 파일과 계통 지정)
```

## 변경 이력

**2.0.0 (2026-12)**: 전면 재작성
- Quarto 보고서(`report/report.qmd`) 추가. 적합 곡선·주별 검체 수·지역별 추정을 interactive HTML 한 장으로 묶는다
- `developer/`와 `docker/`로 갈라져 있던 코드를 `src/rga` 패키지 하나로 합침. `--months`는 선택 옵션이 됨
- 2024년 버전과 같은 기간(`--months`)이면 추정값과 신뢰구간이 같다 (실제 데이터로 확인)
- 고친 점
  - 그림에서 일별 점(0~100)과 적합 곡선(0~1)의 축 단위가 달라 곡선이 바닥에 붙던 문제 (developer 버전)
  - 그림의 적합 곡선이 실제 날짜와 하루 이상 어긋나게 그려지던 문제
  - `HK.3`이 `HK.30` 같은 다른 계통까지 매칭되던 문제
  - 전체 기간 모드에서 첫날 데이터가 빠지던 문제 (그래서 이 모드에서는 결과가 아주 조금 다를 수 있다)
  - 쉼표로 구분된 입력을 읽지 못하던 문제, 오류가 나도 종료 코드 0으로 끝나던 문제
  - 표의 추정값이 소수 둘째 자리로 잘려 저장되던 문제
- 추가: 지역별 추정(`--by-region`), 일별 집계 파일, 주별 그림, 테스트, 합성 예시 데이터
- 2024년 코드·노트북·납품 매뉴얼은 정리하고 `v0.3` 태그로 남김

**0.1 ~ 0.3 (2024-10 ~ 12)**: `docker/` 이미지 버전. `git checkout v0.3`으로 당시 코드·노트북·매뉴얼을 볼 수 있다
