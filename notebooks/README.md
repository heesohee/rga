# notebooks

`legacy/`는 2024년 10~12월 분석 기록(질의 대응, 파라미터 검토)이다.
옛 `developer/`·`docker/modules` API와 로컬 절대 경로를 쓰기 때문에 지금 코드로는 그대로 실행되지 않는다. 기록용으로만 보관한다.

새로 분석할 때는 패키지를 import해서 쓴다.

```python
from rga import read_lineage_table, run_rga
from rga.plot import plot_growth

df = read_lineage_table("../data/example/example_lineages.tsv")
result = run_rga(df, "HK.3", months=6)
print(result.summary())
result.to_table()
plot_growth(result)
```
