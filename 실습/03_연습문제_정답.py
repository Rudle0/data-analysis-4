"""03 연습문제 정답 - 03_연습문제.py 의 정답과 해설"""
from pathlib import Path

import numpy as np

DATA = Path(__file__).resolve().parent.parent / "data"
tick, ct, cyl, inj, clamp = np.loadtxt(
    DATA / "11_diecasting_series.csv", delimiter=",", skiprows=1, encoding="utf-8-sig", unpack=True
)
cycle, oil, vib, eff, power, status = np.genfromtxt(
    DATA / "11_hydraulic_cooler.csv", delimiter=",", skip_header=1, encoding="utf-8-sig"
).T

# ---- 문제 1 ----
print(f"그냥 평균: {vib.mean()}")
print(f"빈 칸 개수: {np.isnan(vib).sum()}")
print(f"빈 칸 뺀 평균: {np.nanmean(vib):.3f}")
# 해설: NaN 이 하나만 있어도 합계가 nan 이 되어 평균도 nan. nanmean 은 빈 칸을 빼고 44개로 나눕니다.
#       흔한 실수: (vib == np.nan).sum() 으로 세기 -> NaN 은 자기 자신과도 같지 않아 항상 0 이 나옵니다.

# ---- 문제 2 ----
up = (vib >= 0.55).sum()
down = (vib < 0.55).sum()
print(f"0.55 이상: {up}")
print(f"0.55 미만: {down}")
print(f"합계: {up + down}")
# 해설: 빈 칸 6개는 양쪽 비교에서 모두 False 라 어디에도 안 들어가 50 이 아닌 44 가 됩니다.
#       비율을 낼 때 분모를 50 으로 쓰면 틀립니다. 분모는 '값이 있는 칸 수'(44)입니다.

# ---- 문제 3 ----
z = (eff - eff.mean()) / eff.std()
print(f"|Z|>2 주기: {cycle[np.abs(z) > 2].astype(int).tolist()}")
print(f"가장 작은 Z: {z.min():.2f}")
# 해설: 냉각효율은 고장 때 '떨어지므로' Z 가 음수로 나옵니다. 그래서 z > 2 가 아니라 np.abs(z) > 2 로 봐야 합니다.
#       흔한 실수: z > 2 만 쓰면 아래로 떨어진 이상치를 하나도 못 잡습니다.

# ---- 문제 4 ----
z1 = (ct - ct.mean()) / ct.std()
print(f"처음 Z>3 시점: {tick[np.abs(z1) > 3].astype(int).tolist()}")
keep = np.abs(z1) <= 2
z2 = (ct - ct[keep].mean()) / ct[keep].std()
print(f"다시 계산한 Z>3 시점: {tick[np.abs(z2) > 3].astype(int).tolist()}")
# 해설: 6170초 하나가 표준편차를 895 까지 키워서 1885초(시점 48)도 Z 가 3 을 못 넘었습니다.
#       기준을 '얌전한 값'으로 다시 잡으면 표준편차가 275 로 줄어 시점 48 이 드러납니다.

# ---- 문제 5 ----
g = np.diff(clamp)
i = g.argmax()
print(f"차분 길이: {g.size}")
print(f"가장 크게 오른 구간: {int(tick[i])} -> {int(tick[i + 1])}, 증가량: {g.max():.1f}")
# 해설: argmax 는 '위치(0부터 셈)'를 줍니다. i=45 는 tick[45]=46 에서 tick[46]=47 로 넘어간 변화입니다.
#       흔한 실수: i 를 그대로 시점 번호로 말하기(45) -> 위치와 시점 번호는 다릅니다.
