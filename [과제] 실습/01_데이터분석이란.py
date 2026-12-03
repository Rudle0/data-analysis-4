"""01 데이터 분석이란 - 순수 파이썬 분석의 한계와 '오류 없이 틀리는' 지점 (pandas 로 압축)
- BOM: csv 모듈 + encoding="utf-8" 이면 첫 열 이름이 '\\ufeff측정시각' -> utf-8-sig
- 문제 정의는 정답 칸(label) 모양으로: 범주=분류 / 연속=회귀 / 라벨 없음=이상탐지
- 로트별 평균은 2도 차이뿐인데 범위·흩어짐은 2배 차이 -> 평균 하나로 결론 금지 (단 A 의 흩어짐은 승온 2건 몫)
- 오타 필터(0행)·측정 누락(45 vs 44)·결측을 0으로 채우기 -> 전부 에러 없이 숫자만 틀림. 합계 검산 습관
- 결측 건너뛰기 74.96 vs 0 채우기 71.21: pandas .mean() 은 skipna=True 가 기본
"""
import csv
import math
from pathlib import Path

import pandas as pd

DATA = Path(__file__).resolve().parent.parent / "data"
LOT = DATA / "17_열처리.csv"  # 44행 6열
PROC = DATA / "17_열처리_공정.csv"  # 120행 8열, 빈 칸 25개
WIDE = DATA / "20_cmapss_fd001_sample.csv"  # 26열

# %% [1] BOM - csv 모듈은 안 떼 준다, pandas 는 떼 준다
with open(LOT, encoding="utf-8") as f:
    print(repr(next(csv.reader(f))[0]))  # -> '\ufeff측정시각' (이름으로 찾으면 KeyError)
with open(LOT, encoding="utf-8-sig") as f:
    header, *rows = list(csv.reader(f))
print(header[0] == "측정시각", type(rows[0][2]).__name__)  # CSV 값은 전부 str -> float() 필요
print(pd.read_csv(LOT, encoding="utf-8").columns[0] == "측정시각")  # pandas 는 utf-8 로도 BOM 제거

df = pd.read_csv(LOT, encoding="utf-8-sig")
print(df.shape, df.dtypes.astype(str).to_dict())  # pandas 3: 문자열 열 dtype 이 object 가 아니라 str

# %% [2] 문제 정의 - 정답 칸의 고유값 수로 판단 (정해진 컷오프 없음, 값을 직접 볼 것)
print(df.nunique().to_dict())
print(df.loc[df["상태"] != "정상", ["측정시각", "배치", "온도", "상태"]].to_string(index=False))
# 승온 2줄은 온도가 852.1·854.3 으로 나머지(857.1~865.6)보다 이미 낮음 = 라벨 전에 숫자가 먼저 움직임

# %% [3] 측정 누락 검산 - 측정시각 15 x 배치 3 = 45 여야 하는데 44
grid = pd.MultiIndex.from_product([df["측정시각"].unique(), df["배치"].unique()])
missing = grid.difference(df.set_index(["측정시각", "배치"]).index)
print(len(grid), len(df), missing.tolist())  # -> 45 44 [('09:00', '로트C')]

# %% [4] 나누고 재고 비교 - 평균만 보면 '다 비슷'
mad = lambda s: (s - s.mean()).abs().mean()  # 평균절대편차. pandas 2.0 에서 Series.mad() 제거됨 -> 직접 구현
g = (
    df.groupby("배치")["온도"]
    .agg(n="count", mean="mean", rng=lambda s: s.max() - s.min(), mad=mad)
    .round(2)
)
print(g)
# 평균 차이 최대 2.0도 vs 범위 9.8/5.3/8.5, 흩어짐 1.82/0.87/1.27
# 그런데 A 의 큰 흩어짐은 승온 2줄 몫 - 정상만 보면 C 가 가장 흔들림. 로트당 n=15 라 '2배 불안정' 단정 금지
print(df[df["상태"] == "정상"].groupby("배치")["온도"].agg(mad).round(2).to_dict())

# 함정: 범주 오타는 에러가 아니라 빈 결과
print(len(df[df["배치"] == "로트c"]))  # -> 0 (경고 없음)
assert g["n"].sum() == len(df), "그룹 행 수 합 != 전체"  # 나눠 센 합 = 전체 검산

# %% [5] 라벨 없이 이상 탐지 - |x - mean| > k * MAD (k 는 사람이 정한다)
t = df["온도"]
score = (t - t.mean()).abs() / mad(t)
for k in (2, 3):
    print(k, (score > k).sum(), df.loc[score > k, ["배치", "측정시각", "온도", "상태"]].values.tolist())
print(pd.crosstab(score > 3, df["상태"]))  # -> True 행: 승온 2 / 정상 1
# 3배 기준 3건 중 2건 = 실제 '승온'. 나머지 1건(로트C 09:30, 865.6)은 라벨 '정상'
#   -> 오탐 / 라벨 누락 / 라벨 정의 차이 중 무엇인지 데이터만으로는 판단 불가. 모르면 모른다고 적는다
# std 기반 z-score 와 같은 발상. 여기 MAD 는 '평균'절대편차(로버스트한 '중앙값'절대편차 아님)

# %% [6] 두 열의 관계 - 온도 상/하위 5줄의 OP값
hot, cold = df.nlargest(5, "온도"), df.nsmallest(5, "온도")
print(round(hot["OP값"].mean(), 1), round(cold["OP값"].mean(), 1))  # -> 40.2 97.3
print(round(df["온도"].corr(df["OP값"]), 3))  # -> -0.783
# 반대로 움직임은 확인, OP 의 뜻·인과는 데이터로 모름 (열 정의 문서 없음)

# %% [7] 열이 늘면 - 열 번호 하드코딩은 순서가 밀려도 에러 없이 다른 열을 집계
wide_cols = pd.read_csv(WIDE, nrows=0).columns
print(len(wide_cols), wide_cols[:3].tolist(), math.comb(21, 2))  # 26열 - (unit_nr·time_cycles·setting 3개) = 센서 21개, 쌍 210 -> df.corr() 한 줄

# %% [8] 결측 - float('') 는 ValueError, pandas 는 NaN 으로 읽고 집계에서 건너뜀
with open(PROC, encoding="utf-8-sig") as f:
    _, *dirty = list(csv.reader(f))
try:
    [float(r[4]) for r in dirty]
except ValueError as e:
    print("ValueError:", e)

proc = pd.read_csv(PROC, encoding="utf-8-sig")
na = proc.isna().sum()
print(na[na > 0].to_dict(), na.sum())  # -> 2존 8, CP 6, OP 6, 세정기 5 / 합 25

op = proc["OP값"]
skip, zero = op.mean(), op.fillna(0).mean()  # 빈 칸은 '0' 이 아니라 '모름'
print(op.count(), round(skip, 2), len(op), round(zero, 2), round(skip - zero, 2))  # -> 114 74.96 120 71.21 3.75
print(round(skip * op.isna().sum() / len(op), 2))  # -> 3.75. 차이 = 평균 x 결측수 / 전체 (분모만 커지므로)

# 건너뛰기(skipna)는 MCAR 일 때만 안전. 관측변수(result)와의 관계로 MCAR vs MAR 정도만 점검 가능 (MNAR 는 데이터로 검정 불가)
print(pd.crosstab(op.isna(), proc["result"]))  # -> 결측 6건 전부 정상. 단 '이상' 기대건수 0.55 라 이 표로는 판단 불가
