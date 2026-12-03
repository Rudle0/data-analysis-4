"""08 연습문제 정답 - 08_연습문제.py 의 정답과 해설"""
from pathlib import Path

import pandas as pd

DATA = Path(__file__).resolve().parent.parent / "data"
cast = pd.read_csv(DATA / "16_diecasting.csv", encoding="utf-8-sig")
weld = pd.read_csv(DATA / "16_welding.csv", encoding="utf-8-sig")

# ---- 문제 1 ----
s = cast["실린더압력"]
q1 = s.quantile(0.25)
print(f"Q1: {q1}")
print(f"Q1 과 같은 값 개수: {(s == q1).sum()}")
print(f"계산에 쓰인 값 개수: {s.count()}")
# 해설: 값 188개를 정렬해 46.75번째 위치를 계산하므로 215 와 216 사이 값 215.75 가 나옵니다.
#       흔한 실수: 빈 칸을 0 으로 채운 뒤 사분위수를 구하면 값이 아래로 밀립니다.

# ---- 문제 2 ----
print(f"중복 행 수(기본): {weld.duplicated().sum()}")
print(f"겹치는 행 전부: {weld.duplicated(keep=False).sum()}")
print(f"중복 제거 후 행 수: {len(weld.drop_duplicates())}")
# 해설: 같은 행이 2개씩 3쌍 -> 기본은 두 번째 것만 3개, keep=False 는 원본까지 6개.
#       지울 때는 3개만 빠져 162 -> 159 행이 됩니다.

# ---- 문제 3 ----
s = cast["비스킷두께"]
q1, q3 = s.quantile([0.25, 0.75])
iqr = q3 - q1
low, high = q1 - 1.5 * iqr, q3 + 1.5 * iqr
print(f"IQR: {iqr}")
print(f"경계: {low} ~ {high}")
print(f"경계 밖 값: {s[(s < low) | (s > high)].tolist()}")
# 해설: 11~17 이 가운데 50% 이므로 IQR 6, 경계 2~26. 빈 칸(NaN)은 비교하면 False 라 자동으로 빠집니다.
#       흔한 실수: describe().round() 로 반올림한 Q1/Q3 로 경계를 계산하면 경계가 달라질 수 있습니다.

# ---- 문제 4 ----
s = cast["실린더압력"]
q1, q3 = s.quantile([0.25, 0.75])
far = (s < q1 - 1.5 * (q3 - q1)) | (s > q3 + 1.5 * (q3 - q1))
bad = cast["상태"] == 1
print(f"경계 밖 행 수: {far.sum()}")
print(f"경계 밖 중 상태1: {(far & bad).sum()}")
print(f"상태1 전체: {bad.sum()}")
print(f"못 잡은 상태1: {(~far & bad).sum()}")
# 해설: 경계 밖 6개는 모두 이상이었지만, 이상 20개 중 14개는 경계 안(또는 빈 칸)에 있습니다.
#       '경계 밖 = 불량', '경계 안 = 정상' 둘 다 틀릴 수 있으니 항상 라벨과 대조합니다.

# ---- 문제 5 ----
s = cast["실린더압력"].copy()
q1, q3 = s.quantile([0.25, 0.75])
low, high = q1 - 1.5 * (q3 - q1), q3 + 1.5 * (q3 - q1)
c = s.clip(low, high)
print(f"!= 로 센 칸: {(s != c).sum()}")
print(f"진짜 바뀐 칸: {((s != c) & s.notna()).sum()}")
print(f"아래 경계값이 된 칸: {(c == low).sum()}")
# 해설: 빈 칸 14개는 clip 후에도 NaN 인데, NaN != NaN 이 True 라 20 으로 부풀려집니다.
#       clip 은 값을 지우지 않는 대신 경계값(141.875)에 6개가 몰려 분포에 '뾰족한 기둥'을 만듭니다.
