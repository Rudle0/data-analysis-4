"""07 결측치 - ADP 복습용 압축본
- isna 는 NaN/None/NA/NaT 만 잡는다. 0·공백·센티넬(999)은 사람이 na_values(열별 dict)로 알려 줘야 한다
- 집계(mean/sum)는 skipna=True 로 분모를 조용히 바꾼다 -> 평균 옆에 n 을 적는다
- 결측률은 분모(열/셀/입력열/행)에 따라 8.6%~69.6% 로 달라진다. 결측 동시발생은 & | 로 위치까지 센다
- dropna 는 결측 0 대신 표본 구성(불량률)을 바꾸고, 대표값 대체는 분산·상관을 줄이고 이상치 경계까지 옮긴다
- 시계열 ffill 은 그룹 안 + 실제 시간 간격 조건, 대체 기준값은 train 에서만 (누수 방지)
"""
import warnings
from pathlib import Path

import pandas as pd

DATA = Path(__file__).resolve().parent.parent / "data"
OUT = Path(__file__).resolve().parent.parent / "outputs" / "복습_ADP"
OUT.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(DATA / "15_사출성형_공정.csv", encoding="utf-8-sig")   # 250x22, 결측 475
TARGET, META = "불량여부", ["측정시각", "사출기", "불량여부"]
FEATURES = [c for c in df.columns if c not in META]                       # 19열
RULES = {"배럴온도": [999], "사출압력": [0], "스크루속도": [-999]}

# %% [1] NaN 비교 함정 / 결측 표기 4종
s = pd.Series([10, None, 20])
print((s == float("nan")).sum(), s.isna().sum())        # -> 0 1  (== 로 찾으면 0건, 에러 없음)
print(pd.NA == pd.NA, pd.isna(pd.NA))                   # -> <NA> True  (if 에 넣으면 TypeError)
print(s.dtype, pd.Series([1, None, 3], dtype="Int64").tolist())  # -> float64 [1, <NA>, 3]
# 소문자 int64 + None 은 TypeError. NaN 때문에 int->float 업캐스팅되지만, float 라고 결측이 있는 건 아니다
print(df["사이클시간"].dtype, df["사이클시간"].isna().sum())       # -> float64 0
# pandas 3: 문자열 열 dtype 이 object 가 아니라 str(StringDtype, na_value=nan), 날짜는 datetime64[us]
print(df["사출기"].dtype)                                           # -> str

# %% [2] 집계는 분모를 조용히 바꾼다
print(s.mean(), s.sum() / len(s), s.mean(skipna=False))  # -> 15.0 10.0 nan
v = df["최대사출속도"]
print(f"{v.mean():.2f} (n={v.count()}) vs sum/len {v.sum() / len(v):.2f}, 범위 {v.min()}~{v.max()}")
# -> 78.12 (n=141) vs sum/len 44.06, 범위 77.95~78.33   (44 는 존재할 수 없는 값)

# %% [3] 숨은 결측: 공백 문자열, 센티넬, na_values 함정
t = pd.Series(["1호기", "   ", "", None], dtype="string")
print(t.isna().sum(), t.str.strip().replace("", pd.NA).isna().sum())  # -> 1 3  (strip 먼저, 순서 바꾸면 2)

raw = pd.read_csv(DATA / "15_사출성형_로그.csv", encoding="utf-8-sig")
log = pd.read_csv(DATA / "15_사출성형_로그.csv", encoding="utf-8-sig",
                  na_values=RULES, parse_dates=["측정시각"])
print(raw.isna().sum().sum(), "->", log.isna().sum().sum())          # -> 5 -> 10
print({c: f"{raw[c].mean():.2f}->{log[c].mean():.2f}" for c in RULES})
# -> 배럴온도 257.90->200.89, 사출압력 1.16->1.34(그럴듯해서 제일 위험), 스크루속도 -94.55->44.60
wrong = pd.read_csv(DATA / "15_사출성형_로그.csv", encoding="utf-8-sig", na_values=[0])  # list = 전 열 적용
print(wrong[TARGET].isna().sum())                                     # -> 13  (정상 라벨 0 이 증발)
typo = pd.read_csv(DATA / "15_사출성형_로그.csv", encoding="utf-8-sig", na_values={"배럴 온도": [999]})
print(typo.isna().sum().sum())                                        # -> 5  (없는 열 이름도 무경고)
assert log[TARGET].equals(raw[TARGET])  # 규칙 적용 후 검산 2종: 라벨 불변 + 결측 수 변화

# %% [4] 결측률은 분모를 같이 말한다
na = df.isna()
print(f"열 {na['감압시간'].mean():.1%} | 셀 {na.values.mean():.2%} | 입력셀 {na[FEATURES].values.mean():.1%}"
      f" | 행(any) {na.any(axis=1).mean():.1%}")
# -> 열 43.6% | 셀 8.64% | 입력셀 10.0% | 행(any) 69.6%
per_row = na.sum(axis=1)
assert per_row.sum() == na.sum().sum() == 475                         # 행/열 합계 교차검산
rate = na[FEATURES].mean()
print(rate.sort_values(ascending=False, kind="stable").head(2).index.tolist())  # -> ['최대사출속도', '감압시간']
# 동률(43.6% 2개)은 기본 정렬에서 순서 보장 X -> kind="stable" 로 재현성 확보
# 판단용 값은 반올림하지 않는다 (4.96% 가 5.0 으로 보여도 '<5' 기준에선 다른 구간)

# %% [5] 동시 결측 위치 & 결측 메커니즘 단서
a, b = df["최대사출압"].isna(), df["전환압력"].isna()
print(a.sum(), b.sum(), (a & b).sum(), (a ^ b).sum(), (a | b).sum())   # -> 60 68 13 102 115  (개수 비슷≠같은 행)
both = df["최대사출속도"].isna() & df["감압시간"].isna()
print(both.sum(), (df["최대사출속도"].isna() | df["감압시간"].isna()).sum())  # -> 109 109  (완전 동시결측)
print(df.groupby(both)[TARGET].mean().mul(100).round(1).to_dict())     # -> {False: 22.0, True: 15.6}
print(df["최대사출속도"].isna().iloc[:125].sum(), df["최대사출속도"].isna().iloc[125:].sum())  # -> 39 70
# MCAR 아님의 단서(불량률·시간대 차이)일 뿐 원인 증거는 아니다 -> "원인 미확인" 으로 기록

# %% [6] dropna 손잡이와 대가
print(df.dropna().shape, df.dropna(axis=1).shape, df.dropna(how="all").shape)  # -> (76, 22) (250, 10) (250, 22)
print(df.dropna(thresh=20).shape, (per_row <= 2).sum())   # -> (162, 22) 162  thresh = '비결측 최소 개수'
print(df.dropna(thresh=2).shape)                          # -> (250, 22)  결측 수로 오해하면 아무것도 안 지워짐
# how 와 thresh 동시 지정은 TypeError. dropna/fillna 는 새 객체 반환 -> 받아 적지 않으면 무효
gone = per_row > 0
print(gone.sum() * df.shape[1] - 475)                     # -> 3353  (결측 475개 지우려고 버린 정상값)
print(round(df[TARGET].mean() * 100, 1), "->", round(df.dropna()[TARGET].mean() * 100, 1))  # -> 19.2 -> 25.0
# 불량 행이 더 '깨끗해서'(빈칸0 비율 39.6% vs 28.2%) 살아남음 -> listwise deletion 은 무작위 표본이 아니다

drop_cols = rate[rate >= 0.40].index.tolist()             # rate 는 0~1, 40 으로 쓰면 아무것도 안 걸림
base = df.drop(columns=drop_cols)
for q in (0.40, 0.25):                                    # 기준 하나로 결과가 달라짐
    b_ = df.drop(columns=rate[rate >= q].index).dropna()
    print(q, len(b_), round(b_[TARGET].mean() * 100, 1))  # -> 0.4 110 21.8 / 0.25 160 19.4

# %% [7] 대표값 대체의 부작용: 분산 축소·이상치 경계 이동·상관 희석
p = df["최대사출압"]
mask = p.isna()                                           # 대체 '전'에 위치 저장
pm = p.fillna(p.mean())
print(f"std {p.std():.2f} -> {pm.std():.2f}, 평균 {p.mean():.2f} -> {pm.mean():.2f}")  # -> std 8.51 -> 7.42, 평균 불변
out = lambda x: ((x - x.mean()).abs() > 2 * x.std()).sum()
print(out(p), "->", out(pm))                              # -> 17 -> 21  (정상 관측 4개가 새로 '이상치')
print(pd.cut(pm, range(1230, 1251, 5)).value_counts().sort_index().iloc[2])  # -> 87  (27+60 한 구간에 스파이크)
link = df[["최대사출압", "전환압력"]]
print(f"{link.corr().iloc[0, 1]:.3f} -> {link.fillna(link.mean()).corr().iloc[0, 1]:.3f}")  # -> -0.194 -> -0.165
print(pd.Series(["A", "B", None]).mode().tolist())        # -> ['A', 'B']  최빈값 동률: .iloc[0] 은 근거 없는 선택
# 식별열(사출기)·라벨은 최빈값/평균으로 채우지 않는다 -> 별도 '확인 대상' 으로 분리

# %% [8] 시계열 ffill: 그룹 경계 + limit 은 '행 수' 지 시간이 아니다
pair = pd.DataFrame({"설비": list("AABB"), "온도": [100.0, 101.0, None, 200.0]})
print(pair["온도"].ffill().tolist(), pair.groupby("설비")["온도"].ffill().tolist())
# -> [100.0, 101.0, 101.0, 200.0] [100.0, 101.0, nan, 200.0]  (그룹 없이 하면 A 값이 B 로 샌다)
known = log[log["사출기"].notna()].sort_values(["사출기", "측정시각"]).copy()  # 센티넬 변환 '후' ffill
cand = known.groupby("사출기")["배럴온도"].ffill(limit=1)
last_seen = known["측정시각"].where(known["배럴온도"].notna()).groupby(known["사출기"]).ffill()
gap = known["측정시각"] - last_seen
ok = known["배럴온도"].isna() & cand.notna() & gap.le(pd.Timedelta("2min"))
known.loc[ok, "배럴온도"] = cand[ok]
print(ok.sum(), gap[ok].dt.total_seconds().tolist())      # -> 3 [60.0, 120.0, 60.0]  (중간 행 빠져 1칸=2분)
# bfill 은 미래값 사용 -> 예측 문제에선 누수

# %% [9] 그룹별 대체: 그룹 간 차이 > 그룹 내 산포일 때만 의미
g = df.groupby("사출기")["스크루속도"]
print(g.mean().round(2).to_dict(), round(df["스크루속도"].std(), 2))
# -> {'1호기': 38.86, '2호기': 38.86, '3호기': 37.88} 9.9  (그룹차 0.98 << std 9.9 -> 전체 평균과 사실상 동일)
print(round(p.fillna(df.groupby("사출기")["최대사출압"].transform("mean")).std(), 3))  # -> 7.419 (전체평균 7.415)

# %% [10] pandas 3 Copy-on-Write: 체인 inplace 는 원본을 못 바꾼다
with warnings.catch_warnings(record=True) as w:
    warnings.simplefilter("always")
    df["최대사출압"].fillna(0, inplace=True)
print(w[0].category.__name__, df["최대사출압"].isna().sum())  # -> ChainedAssignmentError 60
# pandas 2 에선 경우에 따라 원본이 바뀌었지만 3 에선 항상 무효. df = df.assign(...) / df.loc[...] = 로 쓴다

# %% [11] 최종: 열 제거 + 중앙값 대체 + 기록 저장, 모델용은 train 기준
inputs = [c for c in base.select_dtypes("number").columns if c not in META]  # 숫자형에 라벨(0/1) 섞임 주의
hole = base[inputs].isna()
med = base[inputs].median()
filled = base.assign(**base[inputs].fillna(med))
assert filled[TARGET].equals(base[TARGET]) and filled.isna().sum().sum() == 0
print(df[drop_cols].isna().sum().sum(), hole.sum().sum())  # -> 218 257  (475 = 열제거 218 + 대체 257)
filled.to_csv(OUT / "07_처리예시.csv", index=False, encoding="utf-8-sig")
hole.to_csv(OUT / "07_대체위치.csv", index_label="원본행번호", encoding="utf-8-sig")  # 대체 위치 기록이 핵심 산출물
med.rename("대체값_중앙값").to_csv(OUT / "07_대체값.csv", index_label="열", encoding="utf-8-sig")  # 무엇으로 채웠나도 기록

order = df.sort_values("측정시각")
train, test = order.iloc[:200], order.iloc[200:]
tr_med = train[FEATURES].median()                         # fit 은 train 에서만, test 에는 transform 만
test_x = test[FEATURES].fillna(tr_med)
print(f"{tr_med['최대사출압']:.2f} vs 전체 {df['최대사출압'].median():.2f}")  # -> 1238.15 vs 전체 1238.40
print(pd.Series([None, None], dtype="float64").median())  # -> nan  (전부 결측 열은 대표값 없음, 0 으로 덮지 말 것)
