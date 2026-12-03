"""05 연습문제 정답 - 05_연습문제.py 의 정답과 해설"""
from pathlib import Path

import pandas as pd

DATA = Path(__file__).resolve().parent.parent / "data"
shot = pd.read_csv(DATA / "13_diecasting_shot.csv", encoding="utf-8-sig")
master = pd.read_csv(DATA / "13_diecasting_master.csv", encoding="utf-8-sig")
small = pd.read_csv(DATA / "13_diecasting_small.csv", encoding="utf-8-sig")

# ---- 문제 1 ----
print(f"loc 행 수: {len(small.loc[3:8])}")
print(f"iloc 행 수: {len(small.iloc[3:8])}")
# 해설: loc 은 라벨 3~8 을 모두 포함(6행), iloc 은 위치 3~7 까지만(5행).
#       흔한 실수: 두 방식이 같다고 보고 한 행 차이를 놓치는 것.

# ---- 문제 2 ----
caution = small[small["품질등급"] == "주의"]
print(f"인덱스: {caution.index.tolist()}")
print(f"첫 행 샷: {caution.iloc[0]['샷']}")
# 해설: 걸러낸 표의 인덱스는 2부터 시작하므로 caution.loc[0] 은 KeyError.
#       '몇 번째' 행이 필요하면 iloc, 번호를 0부터 다시 매기려면 reset_index(drop=True).

# ---- 문제 3 ----
cyc = shot["사이클타임"]
print(f"25 초과: {(cyc > 25).sum()}")
print(f"25 이하: {(cyc <= 25).sum()}")
print(f"결측치: {cyc.isna().sum()}")
print(f"~(25 초과): {(~(cyc > 25)).sum()}")
# 해설: 84 + 102 = 186 으로 200 이 안 되는 건 NaN 14행이 둘 다에서 빠졌기 때문.
#       ~(>25) 는 "25 초과가 아닌 것"이라 NaN 14행까지 들어가 116 = 102 + 14.

# ---- 문제 4 ----
cast = shot["주조압력"]
print(f"정렬 후 마지막: {cast.sort_values().tail(1).tolist()}")
print(f"최댓값: {cast.max()}")
print(f"큰 값 3개: {cast.nlargest(3).tolist()}")
# 해설: 오름차순 정렬의 맨 끝은 최댓값이 아니라 NaN 14개. 최댓값은 max / nlargest 로 구한다
#       (둘 다 NaN 을 알아서 건너뜀). 정렬로 꼭 하려면 ascending=False 후 head().

# ---- 문제 5 ----
inner = small.merge(master, on="설비ID", how="inner")
left = small.merge(master, on="설비ID", how="left")
print(f"inner 행 수: {len(inner)}")
print(f"left 행 수: {len(left)}")
print(f"대장에 없는 행: {(~small['설비ID'].isin(master['설비ID'])).sum()}")
print(f"left 도입연도 dtype: {left['도입연도'].dtype}")
# 해설: 30 - 21 = 9 가 미리 센 '짝 없는 행' 수와 같아야 검산 끝. inner 는 이 9행을 조용히 지운다.
#       left 는 9행을 남기는 대신 도입연도에 NaN 이 생겨 int64 -> float64 로 바뀐다.
