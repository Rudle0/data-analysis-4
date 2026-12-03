"""01 연습문제 정답 - 01_연습문제.py 의 정답과 해설"""
from pathlib import Path

import pandas as pd

DATA = Path(__file__).resolve().parent.parent / "data"
df = pd.read_csv(DATA / "17_열처리.csv", encoding="utf-8-sig")
proc = pd.read_csv(DATA / "17_열처리_공정.csv", encoding="utf-8-sig")

# ---- 문제 1 ----
t2 = proc["소입로온도2존"]
print(f"값 있는 칸: {t2.count()}")
print(f"빈칸 제외 평균: {t2.mean():.2f}")
print(f"0으로 채운 평균: {t2.fillna(0).mean():.2f}")
# 해설: .mean() 은 빈 칸을 빼고 112개로 나누지만, 0으로 채우면 0이 8개 끼어 120개로 나누니 57도 넘게 떨어집니다.
#       빈 칸은 '0도'가 아니라 '모름'입니다. 에러 없이 숫자만 틀리니 fillna(0) 은 의미를 따져 보고 쓰세요.

# ---- 문제 2 ----
print(f"로트b 행 수: {len(df[df['배치'] == '로트b'])}")
print(f"로트B 행 수: {len(df[df['배치'] == '로트B'])}")
# 해설: 없는 값으로 고르면 에러가 아니라 0행이 나옵니다. 결과가 0이면 먼저 df["배치"].unique() 로 실제 값을 확인하세요.
#       f-string 안에서는 바깥 따옴표(")와 다른 따옴표(')를 써야 합니다.

# ---- 문제 3 ----
g = df.groupby("배치")["OP값"]
print(f"평균: {g.mean().round(1).to_dict()}")
print(f"범위: {(g.max() - g.min()).round(1).to_dict()}")
# 해설: 평균은 69.6~81.9 로 비슷해 보여도 범위는 57.1~86.9 로 크게 다릅니다. 평균 하나로 결론 내리지 마세요.
#       g.max() - g.min() 은 괄호로 묶고 나서 .round(1) 해야 합니다(안 묶으면 g.min() 만 반올림).

# ---- 문제 4 ----
counts = df.groupby("배치").size()
print(f"배치별 행 수: {counts.to_dict()}")
print(f"기대 행 수: {df['측정시각'].nunique() * df['배치'].nunique()}, 실제 행 수: {len(df)}")
print(f"합계 검산: {counts.sum() == len(df)}")
# 해설: 45 vs 44 -> 한 칸(로트C 09:00)이 빠졌습니다. 아무 에러도 안 나니 '몇 개여야 하는지'를 먼저 계산해 비교하는 습관이 필요합니다.

# ---- 문제 5 ----
s = df["CP값"]
mad = (s - s.mean()).abs().mean()
score = (s - s.mean()).abs() / mad
print(f"튀는 값 개수: {(score > 3).sum()}")
print(f"튀는 행: {df.loc[score > 3, ['배치', '측정시각', 'CP값']].values.tolist()}")
# 해설: 조건(score > 3)은 True/False 묶음이라 .sum() 하면 True 개수 = 건수가 됩니다.
#       기준 3은 사람이 정한 값이고, 튀는 값이 곧 '불량'인지는 데이터만으로 모릅니다. 두 행 모두 상태 라벨은 '정상'입니다.
