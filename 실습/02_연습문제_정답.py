"""02 연습문제 정답 - 02_연습문제.py 의 정답과 해설"""
from pathlib import Path

import numpy as np
import pandas as pd

DATA = Path(__file__).resolve().parent.parent / "data"
mct = np.loadtxt(
    DATA / "10_mct_tool.csv", delimiter=",", skiprows=1, usecols=range(1, 6), encoding="utf-8-sig"
)
cols = ["사이클타임", "온도", "전류", "회전수", "토크"]
cycle, temp, cur, rpm, tq = mct.T

# ---- 문제 1 ----
currents = [15, 18, 62]
print(f"리스트 * 2: {currents * 2}")
print(f"배열 * 2: {np.array(currents) * 2}")
# 해설: 리스트의 * 2 는 같은 리스트를 한 번 더 이어 붙여 길이 6이 됩니다. 값 하나하나를 계산하려면 배열로 바꿔야 합니다.
#       (리스트 + 5 는 아예 TypeError)

# ---- 문제 2 ----
vals = np.array([0.5, 1.5, 2.5, 2.7])
print(f"astype(int): {vals.astype(int)}")
print(f"round 후 int: {np.round(vals).astype(int)}")
# 해설: astype(int) 는 2.7 도 2 로 버립니다. 반올림하려면 np.round 를 먼저 하고 int 로 바꿉니다.
#       2.5 -> 2 인 건 버그가 아니라 '짝수 반올림'(은행가 반올림) 규칙입니다.

# ---- 문제 3 ----
print(f"둘 다 만족: {((cur > 30) & (rpm < 4603)).sum()}건")
print(f"하나라도 만족: {((cur > 30) | (rpm < 4603)).sum()}건")
# 해설: & 는 < > 보다 먼저 계산돼서 괄호를 빼면 30 & rpm 부터 계산하다 TypeError 가 납니다. 조건마다 괄호!
#       and/or 는 배열 전체를 True/False 하나로 바꾸려다 ValueError 를 냅니다.

# ---- 문제 4 ----
print(f"NumPy 기본: {rpm.std():.2f}")
print(f"NumPy ddof=1: {rpm.std(ddof=1):.2f}")
print(f"pandas: {pd.Series(rpm).std():.2f}")
# 해설: 같은 데이터인데 도구마다 기본값(ddof)이 달라 숫자가 다릅니다. 둘을 비교할 땐 ddof 를 맞추세요.
#       표본으로 전체를 추정할 때는 보통 ddof=1 을 씁니다.

# ---- 문제 5 ----
print(f"열별 평균: {dict(zip(cols, mct.mean(axis=0).round(2).tolist()))}")
print(f"axis=1 결과 모양: {mct.mean(axis=1).shape}")
# 해설: axis 는 '없앨 축'입니다. axis=0 은 행 40개를 눌러 열 5개 평균, axis=1 은 열 5개를 눌러 행 40개 평균(사이클타임+온도+... 처럼 단위가 섞여 의미 없음).
#       .tolist() 를 빼면 딕셔너리에 np.float64(15012.02) 처럼 찍힙니다.
