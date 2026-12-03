"""04 연습문제 정답 - 04_연습문제.py 의 정답과 해설"""
from pathlib import Path

import pandas as pd

DATA = Path(__file__).resolve().parent.parent / "data"
COMP = DATA / "12_metro_compressor.csv"
SEMI = DATA / "12_metro_compressor_semicolon.csv"
SMALL = DATA / "12_metro_small.csv"
small = pd.read_csv(SMALL, encoding="utf-8-sig")

# ---- 문제 1 ----
df = pd.read_csv(COMP, encoding="utf-8-sig")
print(f"모양: {df.shape}")
print(f"열 이름: {list(df.columns)}")
# 해설: shape 는 (행 수, 열 수) 튜플입니다. 열 이름은 df.columns 만 찍으면 Index([...]) 로 길게 나와서 list() 로 감쌉니다.
#       encoding 을 빼면 첫 열 이름 앞에 '﻿'(BOM)가 붙어 df["측정시각"] 이 KeyError 가 날 수 있습니다.

# ---- 문제 2 ----
print(f"그냥 읽기: {pd.read_csv(SEMI, encoding='utf-8-sig').shape}")
print(f"sep 지정: {pd.read_csv(SEMI, encoding='utf-8-sig', sep=';').shape}")
# 해설: 쉼표가 없으니 한 줄 전체가 한 칸이 되어 열이 1개입니다. 오류는 안 납니다.
#       열 이름이 KeyError 로 안 찾아지면 오타보다 먼저 '열 수가 1개인지'를 확인하세요.

# ---- 문제 3 ----
s = pd.read_csv(SMALL, encoding="utf-8-sig", dtype={"오일온도": "str"})["오일온도"]
print(f"글자로 더하기: {s.head(3).sum()}")
print(f"숫자로 더하기: {small['오일온도'].head(3).sum():.1f}")
# 해설: 글자에서 + 는 '이어 붙이기'라 "51.3" + "56.8" + "55.7" = "51.356.855.7" 이 됩니다(오류 없음).
#       dtype=str 은 설비번호 '007' 처럼 계산하지 않는 코드값에만 씁니다.

# ---- 문제 4 ----
amp = small["모터전류"]
run = small[small["가동상태"] == "가동"]
print(f"전체 평균: {amp.mean():.2f}, 중앙값: {amp.median():.2f}")
print(f"가동 행 수: {len(run)}, 가동 중 평균: {run['모터전류'].mean():.2f}")
# 해설: 30행 중 21행이 정지(전류 0.04 근처)라 중앙값은 0.04, 평균 1.38 은 실제로 나온 적 없는 값입니다.
#       '가동 중 평균 4.52A (9행 기준)'처럼 조건과 행 수를 같이 말해야 의미가 있습니다.

# ---- 문제 5 ----
t = pd.read_csv(SMALL, encoding="utf-8-sig", parse_dates=["측정시각"])["측정시각"]
print(f"시작: {t.min()}")
print(f"끝: {t.max()}")
print(f"기간: {t.max() - t.min()}")
# 해설: parse_dates 없이 읽으면 측정시각은 글자라서 t.max() - t.min() 이 TypeError 가 납니다.
#       날짜로 읽고 나면 빼기 결과가 '1 days 00:38:58' 같은 시간 간격(Timedelta)이 됩니다.
