"""06 연습문제 정답 - 06_연습문제.py 의 정답과 해설"""
from pathlib import Path

import numpy as np
import pandas as pd

DATA = Path(__file__).resolve().parent.parent / "data"
hyd = pd.read_csv(DATA / "14_hydraulic.csv", encoding="utf-8-sig")

# ---- 문제 1 ----
load = hyd["운전부하"].copy()
load.iloc[[0, 1, 2, 3]] = None
print(f"기본 합계: {load.value_counts().sum()}")
print(f"dropna=False 합계: {load.value_counts(dropna=False).sum()}")
# 해설: 기본 value_counts 는 NaN 4개를 빼고 세서 116. 합계가 전체 행 수(120)와 맞는지 꼭 대조.
#       normalize=True(비율)로 볼 때도 분모가 116 이 되어 비율이 달라진다.

# ---- 문제 2 ----
eff = hyd.groupby("냉각기상태")["냉각효율"].mean()
print(f"평균: {eff.round(1).to_dict()}")
print(f"가장 큰 상태: {eff.idxmax()}")
# 해설: idxmax 는 최댓값(47.0)이 아니라 그 라벨('정상')을 준다. 값이 필요하면 .max().
#       groupby 결과는 키 이름 순으로 정렬되어 나온다(고장 < 저하 < 정상).

# ---- 문제 3 ----
gap = hyd.copy()
gap.loc[[0, 1, 40], "진동"] = np.nan
print(f"size: {gap.groupby('냉각기상태').size().to_dict()}")
print(f"count: {gap.groupby('냉각기상태')['진동'].count().to_dict()}")
# 해설: 0, 1행은 '고장', 40행은 '저하' 라 count 가 38, 39 로 줄었다. size 는 NaN 도 세서 그대로 40.
#       흔한 실수: 평균을 보고할 때 분모로 size(40)를 적는 것.

# ---- 문제 4 ----
two = hyd.groupby(["냉각기상태", "운전부하"])["진동"].mean()
pv = hyd.pivot_table(index="냉각기상태", columns="운전부하", values="진동")
print(f"groupby 칸 수: {two.size}")
print(f"pivot_table 칸 수: {pv.size}")
print(f"NaN 칸 수: {pv.isna().sum().sum()}")
# 해설: 정상 x 저부하 행이 없어서 groupby 는 5칸, pivot_table 은 6칸 중 1칸이 NaN.
#       이 NaN 은 '측정 안 됨'이지 0 이 아니므로 fillna(0) 으로 채우면 안 된다.

# ---- 문제 5 ----
print(f"전체 r: {hyd['진동'].corr(hyd['압력']).round(4)}")
print(f"부하별 r: {hyd.groupby('운전부하')['진동'].corr(hyd['압력']).round(4).to_dict()}")
# 해설: 전체로는 +0.52 지만 저부하 안에서는 -0.78 로 부호가 반대. 두 부하의 평균 위치 차이가 전체 r 을 만든다.
#       숨은 범주(여기선 운전부하)가 있으면 나눠서 다시 재 보는 것이 기본.
