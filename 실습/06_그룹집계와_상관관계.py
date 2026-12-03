"""06 그룹 집계와 상관관계 - ADP 복습
- 집계값은 분모(count)·퍼짐(std)과 함께 읽는다: 평균 같음 != 분포 같음, n=3 칸의 std 는 가짜 안정
- value_counts·pd.cut·count 는 NaN 을 조용히 뺀다 -> dropna=False, 합계 대조
- 없는 조합: groupby 는 행 자체가 없고 pivot/unstack 은 NaN (0 으로 채우지 말 것)
- Pearson r 은 선형만 본다: 곡선이면 0, 숨은 범주가 있으면 부호까지 뒤집힘(심슨) -> 범주로 쪼개 다시 잰다
- pandas 3: 문자열 열 dtype 'str', groupby(observed=True) 기본, stack() 은 NaN 을 버리지 않음
"""

from pathlib import Path

import numpy as np
import pandas as pd

DATA = Path(__file__).resolve().parent.parent / "data"
OUT = Path(__file__).resolve().parent.parent / "outputs" / "복습_ADP"
OUT.mkdir(parents=True, exist_ok=True)

hyd = pd.read_csv(DATA / "14_hydraulic.csv", encoding="utf-8-sig")  # 120x8, 1행 = 60초 운전 사이클 1회
qc = pd.read_csv(DATA / "14_hydraulic_qc.csv", encoding="utf-8-sig")  # 200x11, 합격 188 / 불합격 12 (불균형)
std_tbl = pd.read_csv(DATA / "14_hydraulic_std.csv", encoding="utf-8-sig")  # 냉각기상태 기준표 4x5
S, L = "냉각기상태", "운전부하"
print(hyd.dtypes.astype(str).to_dict())  # 글자 열 -> 'str' (pandas 2 는 'object')

# %% [1] 빈도 - value_counts 의 분모
valve = hyd["밸브상태"].copy()
valve.iloc[[2, 5, 9]] = None
print(valve.value_counts().sum(), valve.value_counts(dropna=False).sum())  # -> 117 120
print(valve.value_counts(normalize=True)["정상"].round(4), valve.value_counts(normalize=True, dropna=False)["정상"].round(4))  # -> 0.4957 0.4833
# 비율만 적으면 분모가 사라진다: "불합격 12건(6%)" 처럼 개수와 같이

# %% [2] pd.cut + crosstab
band = pd.cut(hyd["온도"], bins=[30, 40, 50, 60], labels=["낮음", "보통", "높음"])  # (a, b] 오른쪽 닫힘
assert band.notna().all()  # bins 범위 밖은 경고 없이 NaN -> value_counts 에서 사라진다
print(pd.crosstab(band, hyd[S]))  # 거의 대각선: 정상=낮음 40, 저하=보통 39, 고장=높음 38
wide = pd.cut(hyd["온도"], bins=[20, 30, 40, 50, 60])  # (20, 30] 은 빈 구간
print(wide.value_counts().size, hyd.groupby(wide)["진동"].size().size)  # -> 4 3  pandas 3 groupby 는 observed=True 기본(빈 범주 제외)
print(pd.crosstab(hyd[S], hyd[L], margins=True, margins_name="합계"))  # 저하x고부하=3, 정상x저부하=0 <- [6] 에서 문제
print(pd.crosstab(hyd[S], hyd["result"], normalize="index").round(3))  # 행 기준 비율. 'columns' 면 분모와 질문이 바뀐다

# %% [3] groupby 기본 - 결과 모양, size vs count, round 차이
print(type(hyd.groupby(S)["온도"].mean()).__name__, type(hyd.groupby(S)[["온도"]].mean()).__name__)  # -> Series DataFrame
gap = hyd.copy()
gap.loc[[0, 1, 2], "온도"] = np.nan  # 세 행 모두 '고장'
print(gap.groupby(S).size()["고장"], gap.groupby(S)["온도"].count()["고장"])  # -> 40 37  평균 옆에 적을 분모는 count
m = hyd.loc[hyd[S] == "고장", "온도"].mean()  # 54.6675
print(round(float(m), 3), m.round(3))  # -> 54.667 54.668  파이썬 round 와 numpy/pandas round 는 .5 경계에서 다를 수 있다

# %% [4] agg - 평균만 보면 같은 두 그룹 (함정)
print(hyd.groupby(S)["온도"].agg(["count", "mean", "std", "min", "max"]).round(3))
# 상태 악화 -> std 0.356 / 1.465 / 3.760. 고장 min 35.6 은 정상 범위(35.3~36.4) 안: 그룹 평균으로 개별 행 판정 금지
vib = hyd.groupby(L)["진동"].agg(["count", "mean", "std", "min", "max"])
print(vib.round(4))
print((vib.loc["고부하", "std"] / vib.loc["저부하", "std"]).round(2))  # -> 2.68  평균 차 0.027 인데 퍼짐 2.68배, max 0.779 vs 0.741

# %% [5] named agg, 집계 결과 다루기
rep = hyd.groupby(S).agg(
    줄수=("온도", "count"),
    온도평균=("온도", "mean"),
    온도퍼짐=("온도", "std"),
    진동평균=("진동", "mean"),
    냉각효율평균=("냉각효율", "mean"),
).round(3)
print(hyd.groupby(S).agg({"온도": ["mean", "std"]}).columns.tolist())  # -> [('온도', 'mean'), ('온도', 'std')]  dict agg 는 MultiIndex 열
print(rep["온도평균"].idxmax(), rep["온도평균"].max())  # -> 고장 54.668  idxmax 는 값이 아니라 라벨
print(hyd.groupby("밸브상태")["온도"].agg(["count", "mean", "std"]).round(2))  # 평균 44.86~46.02: 밸브상태로는 온도가 안 갈린다

# %% [6] 두 키 집계 - 빈 조합, 마진의 구성 효과, 작은 n (함정)
print(hyd.groupby([S, L])["온도"].mean().size)  # -> 5  (3x2=6 중 정상x저부하는 행 자체가 없음)
cell = hyd.pivot_table(index=S, columns=L, values="온도", aggfunc=["count", "mean", "std"])
print(cell.round(3))  # 정상x저부하 NaN, 저하x고부하 n=3 / std 0.058 (저하 전체 1.465 대비 25배 '안정' 처럼 보임)
uns = hyd.groupby([S, L])["온도"].mean().unstack()
print(np.allclose(uns, cell["mean"], equal_nan=True))  # -> True  groupby+unstack == pivot_table
edge = hyd.pivot_table(index=S, columns=L, values="온도", margins=True, margins_name="전체").round(2)
print(edge.loc["전체"].to_dict())  # -> {'고부하': 41.85, '저부하': 48.82, '전체': 45.34}
# 전체로는 저부하가 6.97 더 뜨겁지만 고장 행은 반대(55.51 > 54.05): 저온인 정상 40행이 전부 고부하에 몰린 구성 효과
print(cell["mean"].where(cell["count"] >= 10).round(2))  # n<10 칸 가림. 10 은 임의 기준 -> 보고서에 명시

# %% [7] transform - 행 수를 유지하는 그룹 통계
grp_mean = hyd.groupby(S)["온도"].transform("mean")  # 길이 120 (agg 는 3). 고유값은 3개뿐이니 표본 수로 세지 말 것
print((hyd["온도"] - grp_mean).abs().nlargest(3).round(3).to_dict())  # -> {0: 19.068, 1: 7.168, 40: 5.735}
filled = gap["온도"].fillna(gap.groupby(S)["온도"].transform("mean"))
print(filled.iloc[0].round(3), gap["온도"].mean().round(3))  # -> 55.484 45.358  그룹 평균에 가까움 != 참값에 가까움: 지운 3행 실제값(35.6/47.5/50.7)엔 전체평균이 2/3 더 가까움

# %% [실습 1] QC - 불균형 + 완전 분리
print(qc["검사결과"].value_counts(normalize=True).mul(100).round(1).to_dict())  # -> {'합격': 94.0, '불합격': 6.0}
qband = pd.cut(qc["온도"], bins=[35, 45, 55, 60], labels=["낮음", "보통", "높음"])
print(pd.crosstab(qband, qc["검사결과"], margins=True, margins_name="합계"))
# 온도 45 에서 완전히 갈림(합격 188 전부 낮음): 판정 기준 자체가 온도였는지(누수) 먼저 의심
qrep = qc.groupby("검사결과").agg(줄수=("온도", "count"), 온도평균=("온도", "mean"), 온도퍼짐=("온도", "std")).round(3)
print(qrep, qrep.index[qrep["줄수"] < 20].tolist(), sep="\n")  # 불합격 n=12: 평균 차 19.931 은 분모·한계와 같이 보고

# %% [8] 상관계수 - 선형만 본다 (함정)
x = pd.Series(range(-3, 4))
print(x.corr(x**2), x[x >= 0].corr((x**2)[x >= 0]).round(4))  # -> 0.0 0.9583  r=0 은 '직선 관계 없음'까지만
print(hyd["온도"].corr(hyd["진동"]).round(4), hyd["온도"].corr(hyd["진동"], method="spearman").round(4))  # -> 0.9308 0.8755  Series.corr spearman 은 scipy 필요
try:
    hyd.corr()
except ValueError as e:
    print(e)  # -> could not convert string to float: '고장'  (pandas 2 부터 에러, 그 전엔 조용히 제외)
print(hyd.shape[1], hyd.corr(numeric_only=True).shape)  # -> 8 (4, 4)  numeric_only 는 범주 열 4개를 무경고로 버림

# %% [9] 강한 쌍 추출 - 상삼각 + stack (pandas 3 stack 은 NaN 유지)
qc_corr = qc.corr(numeric_only=True)
upper = qc_corr.where(np.triu(np.ones(qc_corr.shape, dtype=bool), k=1))
print(upper.stack().size)  # -> 100  pandas 3: NaN 도 남는다 (pandas 2 기본 stack 은 dropna=True 라 45)
pairs = upper.stack().dropna()
strong = pairs[pairs.abs() >= 0.9].sort_values(key=abs, ascending=False)
print(pairs.size, strong.size, (pairs.abs() < 0.2).sum())  # -> 45 21 0  센서끼리 다 같이 움직이는 데이터: 높은 r 자체는 발견이 아님
print(strong.head(5).round(4))
r = qc_corr.loc["온도", "배유온도"]
print(r.round(2), r.round(6), r == 1.0)  # -> 1.0 0.999241 False  표시 반올림에 속지 말 것 (사실상 중복 열 후보)
strong.rename("상관계수").rename_axis(["열A", "열B"]).reset_index().to_csv(OUT / "06_상관_강한쌍.csv", index=False, encoding="utf-8-sig")

# %% [10] 심슨의 역설 - 전체 r vs 그룹 내 r (함정)
whole = hyd["온도"].corr(hyd["진동"])
within = hyd.groupby(S)["온도"].corr(hyd["진동"])  # SeriesGroupBy.corr(other) 는 인덱스로 정렬해 그룹별 r
print(within.round(4).to_dict())  # -> {'고장': 0.7012, '저하': -0.3897, '정상': -0.553}  전체 +0.9308 과 두 그룹 부호 반대
gm = hyd.groupby(S)[["온도", "진동"]].mean()
print(gm["온도"].corr(gm["진동"]).round(4))  # -> 0.9968  전체 r 은 그룹 평균의 '사다리'가 만든 값: 냉각기상태 = 교란변수
tp = hyd.groupby(L)["온도"].corr(hyd["압력"])
print(hyd["온도"].corr(hyd["압력"]).round(4), tp.round(4).to_dict())  # -> 0.2843 {'고부하': 0.8958, '저부하': -0.9543}  약한 r = 강한 두 관계의 상쇄
for a, b in [("압력", "냉각출력"), ("온도", "압력")]:  # 실습 2
    print(a, b, qc[a].corr(qc[b]).round(4), qc.groupby("검사결과")[a].corr(qc[b]).round(4).to_dict())
# -> 전체 -0.8784 / 불합격 -0.9946 / 합격 +0.7195, 전체 +0.716 / +0.715 / -0.8426
# 전체 부호는 94% 인 합격이 아니라 멀리 떨어진 불합격 12행을 따라간다. r 은 다수결이 아니다 (n=12 의 r 은 불안정)

# %% [11] 통합 리포트 + 저장 - index 저장 여부는 인덱스 내용으로 결정
assert len(hyd.merge(std_tbl, on=S, how="left", validate="many_to_one")) == len(hyd)  # 기준표의 '점검중' 은 left 라 미유입


def verdict(row):  # 순서가 요점: 표본 부족을 먼저 걸러야 n 이 작은 그룹에 다른 의견이 붙어 가려지지 않는다
    if row["줄수"] < 20:
        return "표본 부족 - 해석 보류"
    if row["부호뒤집힘"]:
        return "전체 상관과 부호 반대 - 그룹별로 해석"
    if row["온도퍼짐"] >= 2.0:
        return "퍼짐 큼 - 평균만으로 판단 금지"
    return "안정 - 평균으로 요약 가능"


rep["온도진동상관"] = within.round(4)
rep["부호뒤집힘"] = rep["온도진동상관"] * whole < 0
rep["검토의견"] = rep.apply(verdict, axis=1)
full = rep.reset_index().merge(std_tbl[[S, "담당팀", "위험도", "권장점검주기"]], on=S, how="left")
print(full[[S, "줄수", "온도진동상관", "검토의견", "위험도"]].to_string(index=False))
rep.to_csv(OUT / "06_상태별_집계.csv", encoding="utf-8-sig")  # 상태가 인덱스 -> index=True 여야 보존
full.to_csv(OUT / "06_통합리포트.csv", index=False, encoding="utf-8-sig")  # 상태가 이미 열 -> index=False
back = pd.read_csv(OUT / "06_상태별_집계.csv", encoding="utf-8-sig")
print(back.columns[0], pd.read_csv(OUT / "06_통합리포트.csv", encoding="utf-8-sig").shape)  # -> 냉각기상태 (3, 12)

q = qc.groupby("검사결과").agg(줄수=("온도", "count"), 온도퍼짐=("온도", "std"))  # 실습 3: 같은 verdict 를 QC 에 재사용
q["부호뒤집힘"] = qc.groupby("검사결과")["압력"].corr(qc["냉각출력"]) * qc["압력"].corr(qc["냉각출력"]) < 0
print(q.apply(verdict, axis=1).to_dict())  # -> {'불합격': '표본 부족 - 해석 보류', '합격': '전체 상관과 부호 반대 - 그룹별로 해석'}
