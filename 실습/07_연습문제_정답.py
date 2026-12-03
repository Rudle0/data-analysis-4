"""07 연습문제 정답 - 07_연습문제.py 의 정답과 해설"""
from pathlib import Path

import pandas as pd

DATA = Path(__file__).resolve().parent.parent / "data"
df = pd.read_csv(DATA / "15_사출성형_공정.csv", encoding="utf-8-sig")
LOG = DATA / "15_사출성형_로그.csv"

# ---- 문제 1 ----
na = df.isna().sum()
print(f"빈 칸이 있는 열 수: {(na > 0).sum()}")
print(f"가장 많이 빈 열: {na.idxmax()} ({na.max()}칸)")
# 해설: isna() 는 칸마다 True/False, sum() 하면 True 개수 = 빈 칸 수.
#       감압시간도 109칸으로 동률인데 idxmax() 는 처음 나온 열만 돌려줍니다(동률은 따로 확인).

# ---- 문제 2 ----
v = df["전환압력"]
print(f"mean(): {v.mean():.2f} (n={v.count()})")
print(f"sum/len: {v.sum() / len(v):.2f}")
# 해설: mean() 은 빈 칸 68개를 빼고 182개로 나눕니다. sum/len 은 빈 칸을 0처럼 취급해 엉뚱하게 작아집니다.
#       그래서 평균을 보고할 때는 옆에 n 을 같이 적습니다.

# ---- 문제 3 ----
raw = pd.read_csv(LOG, encoding="utf-8-sig")
log = pd.read_csv(LOG, encoding="utf-8-sig",
                  na_values={"배럴온도": [999], "사출압력": [0], "스크루속도": [-999]})
print(f"빈 칸 수: {raw.isna().sum().sum()} -> {log.isna().sum().sum()}")
print(f"사출압력 평균: {raw['사출압력'].mean():.2f} -> {log['사출압력'].mean():.2f}")
# 해설: 가짜 0 두 개가 평균을 끌어내렸습니다. 1.16 도 그럴듯해 보여서 제일 놓치기 쉽습니다.
#       흔한 실수: na_values=[0] 처럼 리스트로 주면 '불량여부'의 정상값 0 까지 빈 칸이 됩니다.

# ---- 문제 4 ----
kept = df.dropna(subset=["최대사출속도"])
print(f"남은 행 수: {len(kept)}")
print(f"불량률(%): {df['불량여부'].mean() * 100:.1f} -> {kept['불량여부'].mean() * 100:.1f}")
# 해설: 빈 칸이 불량/정상에 고르게 퍼져 있지 않아서, 지우고 나면 남은 표의 불량률이 달라집니다.
#       흔한 실수: df.dropna(...) 만 쓰고 결과를 변수에 받지 않으면 아무것도 안 지워집니다.

# ---- 문제 5 ----
s = df["전환압력"].copy()
print(f"채운 칸 수: {s.isna().sum()}")
filled = s.fillna(s.mean())
print(f"평균: {s.mean():.2f} -> {filled.mean():.2f}")
print(f"표준편차: {s.std():.2f} -> {filled.std():.2f}")
# 해설: 평균과 똑같은 값 68개가 들어가 평균은 그대로지만 퍼짐은 줄어듭니다(실제보다 안정적으로 보임).
#       빈 칸 수는 채우기 '전에' 세야 합니다. 채운 뒤에 세면 0 이 나옵니다.
