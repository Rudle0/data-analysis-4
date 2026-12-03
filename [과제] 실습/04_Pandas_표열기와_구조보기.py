"""04 Pandas - 표 열기와 구조 보기 (ADP 복습)
- read_csv 는 구분자·헤더가 틀려도 오류 없이 '틀린 표'를 준다 -> 읽자마자 shape, list(columns)
- info() 의 Non-Null 이 실제 분모. describe() 는 str 열을 조용히 뺀다
- 숫자 열을 str 로 읽으면 mean 은 TypeError, sum 은 문자열 이어붙이기(조용한 오답)
- 평균≫중앙값이면 혼합분포 의심 -> 상태(가동/정지)로 쪼개 조건·분모와 함께 보고
- 0/1 열은 mean(=비율)만 의미, 사분위수·std 무의미. 날짜는 기본 str -> parse_dates. to_csv 는 index=False
- pandas 3 기준: 문자열 dtype 이 'str'(pandas 2 는 object), datetime 은 [us](pandas 2 는 [ns])
"""
from functools import partial
from pathlib import Path

import numpy as np
import pandas as pd

DATA = Path(__file__).resolve().parent.parent / "data"
OUT = Path(__file__).resolve().parent.parent / "outputs" / "복습_ADP"
COMP, SMALL, DIGI, SEMI = (DATA / f"12_metro_{n}.csv" for n in ("compressor", "small", "digital", "compressor_semicolon"))
rd = partial(pd.read_csv, encoding="utf-8-sig")

# %% [1] NumPy 로 열면 vs read_csv / 대괄호 한 겹·두 겹
grid = np.genfromtxt(COMP, delimiter=",", skip_header=1, encoding="utf-8-sig")
print(np.isnan(grid).sum(axis=0))  # -> [200   0   0   0   1   0 200]  str 열 400칸이 가짜 nan, 진짜 결측 1개와 구별 불가
df = rd(COMP)
print(df.shape, df.dtypes.astype(str).value_counts().to_dict())  # -> (200, 7) {'float64': 5, 'str': 2}
print(type(df["오일온도"]).__name__, df["오일온도"].shape, df[["오일온도"]].shape)  # -> Series (200,) (200, 1)

# %% [2] read_csv 가 조용히 틀리는 경우 - sep / header / names / index_col
semi = rd(SEMI)
print(semi.shape, repr(semi.columns[0][:14]))  # -> (200, 1) '측정시각;압축압력;배출압력'  줄 전체가 한 칸
try:
    semi["압축압력"]
except KeyError as e:
    print("KeyError:", e)  # 오타 찾기 전에 구분자부터 의심 (원인은 몇 줄 위의 read_csv)
print(rd(SEMI, sep=";").equals(df), rd(COMP, sep=";").shape)  # -> True (200, 1)  반대로 줘도 오류 없음

names = ["시각", "압축", "배출", "저장", "온도", "전류", "상태"]
raw = rd(SMALL, header=None)
print(raw.shape, set(raw.dtypes.astype(str)))  # -> (31, 7) {'str'}  헤더줄이 값으로 -> 전 열 str
print(rd(SMALL, names=names).shape, rd(SMALL, header=0, names=names).shape)  # -> (31, 7) (30, 7)  names 단독이면 헤더줄이 데이터로
sub = rd(COMP, usecols=["측정시각", "오일온도", "가동상태"], index_col="측정시각")
print(sub.shape, type(sub.index).__name__)  # -> (200, 2) Index  3열 골랐는데 2열: index_col 로 보낸 열은 열 수에서 빠짐 (열 수가 줄었다고 다 구분자 사고는 아님)

# %% [3] na_values / dtype - 읽는 순간 정하는 것
print(rd(SMALL).isna().sum().sum(), rd(SMALL, na_values={"가동상태": ["정지"]}).isna().sum().sum())
# -> 1 22   na_values 는 -999 같은 센티널용. '정지'는 사실값이라 오용 예시
s = rd(SMALL, dtype={"압축압력": "str"})["압축압력"]
try:
    s.mean()
except TypeError as e:
    print("mean:", e)  # -> Cannot perform reduction 'mean' with string dtype
print(repr(s.head(2).sum()), round(rd(SMALL)["압축압력"].head(2).sum(), 2))  # -> '9.38.55' 17.85  sum 은 이어붙이기로 '성공'
# dtype=str 의 정상 용도: 설비번호 '007' 처럼 계산 안 하는 코드값(앞자리 0 보존). 기준 = 더해서 의미가 있나

# %% [4] info() = 분모, head() 로 결측 세지 않기
df.info()  # 오일온도 199 non-null. print(df.info()) 는 끝에 None 이 붙음
print(df.head(3).isna().sum().sum(), df.head(4).isna().sum().sum(), df.isna().sum().sum())  # -> 0 1 1  결측이 4번째 줄이라 우연히 보임
# 엑셀 '합계' 꼬리줄이 섞이면 평균이 조용히 2배 -> tail() 확인, read_csv(skipfooter=1, engine="python")

# %% [5] describe() - 조용히 빠지는 열, ddof, include='all'
print(df.describe().round(2).to_string())
print(df.columns.difference(df.describe().columns).tolist())  # -> ['가동상태', '측정시각']  str 열은 경고 없이 제외
oil = df["오일온도"]
print(f"{oil.std():.4f} {oil.std(ddof=0):.4f} {np.nanstd(oil.to_numpy()):.4f}")  # -> 6.2498 6.2341 6.2341  pandas ddof=1, NumPy ddof=0
print(f"mean-median {oil.mean() - oil.median():.2f}")  # -> 0.28  대칭에 가까움 (아래 [6] 과 대비)
print(df.describe(include="all").loc[["unique", "top", "freq"], ["측정시각", "가동상태"]])
# include='all' 의 NaN 은 결측이 아니라 '해당 없음'. top/freq 는 1등만 -> 범주열은 value_counts
print(df["압축압력"].equals(df["저장압력"]), (df["압축압력"] != df["저장압력"]).sum())  # -> False 32  describe 가 거의 같아도 다른 열

# %% [6] 혼합분포 - 평균이 중앙값의 51배 (핵심)
amp = df["모터전류"]
print(f"mean {amp.mean():.4f} / median {amp.median():.2f} / x{amp.mean() / amp.median():.1f} / q75 {amp.quantile(0.75):.4f}")
# -> mean 2.0608 / median 0.04 / x51.5 / q75 3.8125   50%->75% 에서 점프 = 두 덩어리
print(df.groupby("가동상태")["모터전류"].agg(n="size", mean="mean").round(4))  # -> 가동 96 4.2504 / 정지 104 0.0397
# 2.06A 로 돈 적은 없음. 압축기는 on/off 장비(도메인 지식) -> '가동 중 전류 평균'을 물어야. 중앙값 0.04 를 센서고장으로 오판 금지
small = rd(SMALL)
ratio = lambda d: (d["가동상태"].eq("정지").mean() * 100, d["모터전류"].mean() / d["모터전류"].median())
print("30행 정지%% %.1f 배수 %.1f | 200행 정지%% %.1f 배수 %.1f" % (*ratio(small), *ratio(df)))
# -> 30행 정지% 70.0 배수 34.6 | 200행 정지% 52.0 배수 51.5   배수는 섞인 비율 따라 변함 -> 보고할 숫자 아님

# %% [7] 0/1 열 - describe 가 무의미해지는 곳
digi = rd(DIGI)
print(digi.describe().round(3).to_string())  # 압축기: min 0 인데 25%=1 -> 이진열 사분위수 무의미
print(digi.drop(columns="측정시각").agg(["mean", "std", "nunique"]).round(3))
# mean = 1 의 비율(압축기 0.908). 저압스위치 std 0, nunique 1 = 상수열 -> 상관계수 NaN, '이 120줄 안에서는 전부 0'까지만 주장

# %% [8] 날짜는 기본 str
t = df["측정시각"]
print(t.dtype, t.min(), t.nunique())  # -> str 2020-02-27 06:38:47 200  zero-pad 라 사전순=시간순(우연). nunique==len -> 식별열
try:
    t.max() - t.min()
except TypeError as e:
    print("TypeError:", e)
tt = rd(COMP, parse_dates=["측정시각"])["측정시각"]
print(tt.dtype, tt.max() - tt.min())  # -> datetime64[us] 8 days 11:42:26  (pandas 2 는 [ns])
print(sorted(["2020-2-27", "2020-10-01", "2020-3-05"]))  # -> ['2020-10-01', '2020-2-27', '2020-3-05']  패딩 없으면 깨짐
# parse_dates 는 05/02/2020 같은 월/일 모호 포맷을 오독 가능 -> 읽은 뒤 min/max 로 기간 확인

# %% [9] 구조 요약표 + 저장 함정 (index=False)
scan = pd.DataFrame({"dtype": df.dtypes.astype(str), "값있는칸": df.count(),
                     "빈칸": df.isna().sum(), "종류수": df.nunique()})
print(scan.to_string())  # 종류수: =행수 식별열 / 2~10 범주열 / 배출압력은 200줄에 5가지(describe 로는 안 보임)

OUT.mkdir(parents=True, exist_ok=True)
small.to_csv(OUT / "04_작은표_그냥저장.csv", encoding="utf-8-sig")
small.to_csv(OUT / "04_작은표_index없이.csv", encoding="utf-8-sig", index=False)
back = rd(OUT / "04_작은표_그냥저장.csv")
print(back.shape, back.columns[0], back.equals(small), rd(OUT / "04_작은표_index없이.csv").equals(small))
# -> (30, 8) Unnamed: 0 False True   재저장·재로드마다 Unnamed 열 누적, describe 에 뜻없는 평균 14.5 가 섞임
scan.to_csv(OUT / "04_구조요약.csv", encoding="utf-8-sig", index_label="열이름")  # 인덱스가 데이터면 버리지 말고 이름 붙여 저장
print(rd(OUT / "04_구조요약.csv").columns.tolist())  # -> ['열이름', 'dtype', '값있는칸', '빈칸', '종류수']
