"""02 NumPy - 배열과 묶음 계산 (10_mct_tool.csv, 40행 x 공구번호·사이클타임·온도·전류·회전수·토크)
- dtype 함정: int 배열에 2.7 대입 -> 2 (조용히 버림), astype(int) 는 0 쪽 버림, np.round 는 짝수 반올림
- reshape/슬라이싱은 view(원본 공유), flatten/불리언 인덱싱은 copy
- 불리언 마스크: & | ~ 와 괄호, and/or/not 은 ValueError. np.where 1인자=튜플, 3인자=값
- 토크 평균 10.70 vs 중앙값 2.00 (2줄의 146·147), std ddof(전류): NumPy 0(12.8947) / pandas 1(13.0589)
- axis=0 열별 5개(사이클타임 15012.02) vs axis=1 행별 40개(5161.29, 단위 섞인 무의미한 값) - 오류 없이 틀림
"""
from pathlib import Path

import numpy as np
import pandas as pd

DATA = Path(__file__).resolve().parent.parent / "data"
MCT = DATA / "10_mct_tool.csv"

# %% [1] 리스트 vs 배열 - 리스트의 * 와 + 는 '이어 붙이기'
temps = [30, 30, 31, 29]
print(temps * 2, np.array(temps) * 2)  # 리스트는 길이 8, 배열은 값 2배
try:
    temps + 5
except TypeError as e:
    print("TypeError:", e)

# %% [2] dtype - 섞으면 넓은 쪽으로 업캐스트, '대입'하면 좁은 쪽으로 조용히 깎임
print(np.array([1, 2, 3.5]).dtype, np.array([1, "a"]).dtype)  # 문자열 섞이면 전부 문자열
ints = np.array([1, 2, 3])
ints[0] = 2.7
print(ints, ints.dtype)  # -> [2 2 3] int64, 경고 없음
print((np.array([7, 8]) / 2).dtype)  # / 는 항상 float, 정수 몫은 //

# NumPy 2 (NEP 50): 파이썬 스칼라는 배열 dtype 을 못 넓힌다
print((np.float32(3) + 3.0).dtype)  # -> float32 (NumPy 1.x 는 float64)
try:
    np.array([1], dtype=np.uint8) + 300
except OverflowError as e:
    print("OverflowError:", e)  # NumPy 1.x 는 조용히 업캐스트

raw = np.array([1.7, -1.7, 2.5, 3.5])
print(raw.astype(int), np.round(raw), np.floor(raw), np.trunc(raw))
# -> astype [1 -1 2 3] / round [2 -2 2 4] (2.5->2, 3.5->4 짝수 반올림) / floor [1 -2 2 3] / trunc = astype
# 정수 반올림이 목적이면 np.round(x).astype(int). astype 은 새 배열 반환(원본 불변)

# %% [3] 생성 - arange 는 끝 제외(간격), linspace 는 끝 포함(개수)
print(np.arange(0, 12, 3), np.linspace(0, 12, 5))
print(len(np.arange(1, 1.3, 0.1)))  # -> 4 ([1. 1.1 1.2 1.3], 기대 3). 부동소수 간격이면 끝값이 끼어들 수 있음 -> linspace 사용
print(np.zeros(3).dtype, np.full(3, 7).dtype)  # zeros/ones 는 float, full 은 넣은 값 따라감

# %% [4] reshape - 값 순서는 행 우선(C order), 개수 안 맞으면 ValueError, 반환값은 view
seq = np.arange(12)
m = seq.reshape(3, 4)
print(seq.reshape(-1, 2).shape)
try:
    seq.reshape(5, 3)
except ValueError as e:
    print("ValueError:", e)
m[0, 0] = 99
print(seq[0])  # -> 99, view 라서 원본도 바뀜
f = m.flatten()
f[0] = -1
print(seq[0])  # -> 99 그대로, flatten 은 copy (ravel 은 가능하면 view)
seq[0] = 0
print(np.ones(3).shape, np.ones(3).reshape(-1, 1).shape)  # (n,) 은 행/열 방향이 없다. sklearn 입력은 (n, 1)

# %% [5] loadtxt - 전부 float64, e+07 표기는 보기 설정일 뿐
full = np.loadtxt(MCT, delimiter=",", skiprows=1, encoding="utf-8-sig")
print(full.shape, full.dtype)
print(full[0])
np.set_printoptions(suppress=True)  # 전역 설정, 이후 출력 전부에 적용
print(full[0])
print(np.unique(full[:, 0]))  # 공구번호 1종류 -> 숫자처럼 생긴 ID, 집계 대상 아님

with open(MCT, encoding="utf-8-sig") as fh:
    cols = fh.readline().strip().split(",")[1:]
mct = np.loadtxt(MCT, delimiter=",", skiprows=1, usecols=range(1, 6), encoding="utf-8-sig")
cur, rpm, tq = mct.T[2:]  # 전류·회전수·토크 (열 view)

sample = ["1,2,3", "4,,6"]
try:
    np.loadtxt(sample, delimiter=",")
except ValueError as e:
    print("ValueError:", e)
print(np.genfromtxt(sample, delimiter=","))  # 빈 칸 -> nan, 이후 mean 도 nan

# %% [6] 인덱싱 - 정수 인덱스는 범위 초과 시 IndexError, 슬라이스는 조용히 잘림
print(mct[0, 2], mct[2, 0])  # -> 15.44 15633.0, 행/열 뒤집어도 둘 다 유효한 자리 -> 숫자만 틀림
try:
    mct[40, 0]
except IndexError as e:
    print("IndexError:", e)
print(mct[38:50].shape)  # -> (2, 5). 10줄 의도였어도 2줄만, 경고 없음 -> 꺼낸 뒤 shape 확인

# %% [7] 브로드캐스팅 - 길이 같거나 한쪽이 1 일 때만
try:
    np.array([70, 72, 71]) + np.array([1, 2])
except ValueError as e:
    print("ValueError:", e)
scaled = (cur - cur.min()) / (cur.max() - cur.min())  # 괄호 빼면 나눗셈 먼저 -> 오류 없이 다른 값
z = (cur - cur.mean()) / cur.std()
print(scaled.min(), scaled.max(), np.round(z[z > 2], 2))  # -> 0.0 1.0 [3.02 2.98 3.17]

# %% [8] 불리언 인덱싱 - 마스크로 값/행 선택, sum=건수, mean=비율
print(cur[cur > 50], (cur > 50).sum(), (cur > 50).mean())
print(np.where(cur > 50)[0], np.where(cur > 50, 1, 0)[:10])  # [0] 빠뜨리면 (array([...]),) 튜플
print(((cur > 50) & (tq > 100)).sum(), ((cur > 50) | (tq > 100)).sum())  # -> 1 4
try:
    (cur > 50) and (tq > 100)
except ValueError as e:
    print("ValueError:", e)  # 메시지에 and 가 안 나와 원인 찾기 어려움

print(cols)
print(mct[tq > 100])  # 토크가 튄 순간 = 회전수↓(3632·3143) + 전류↑(64.48·46.43). 인과는 모름
usual = rpm == 4603  # 4603.0 은 정확히 표현되는 값이라 == OK. 계산된 float 은 np.isclose
print(usual.sum(), round(cur[usual].mean(), 2), round(tq[usual].mean(), 2))  # -> 30 18.21 2.37
print((~usual).sum(), round(cur[~usual].mean(), 2), round(tq[~usual].mean(), 2))  # -> 10 39.7 35.7
sub = mct[tq > 100]
sub[:] = 0
print(mct[tq > 100][0, 4])  # -> 147.0, 불리언 인덱싱 결과는 copy -> 원본 불변

# %% [9] 통계 - 평균 vs 중앙값, ddof
print(np.median(tq), hasattr(cur, "median"))  # -> 2.0 False, ndarray 에는 .median() 없음 -> np.median
for name, c in zip(cols, mct.T):
    print(f"{name:<6} mean {c.mean():>9.2f}  median {np.median(c):>9.2f}  std {c.std():>8.2f}")
print(np.sort(tq)[-5:], (tq > tq.mean()).sum())  # 평균보다 큰 줄 4 / 40 -> 평균은 '가운데'가 아님

print(round(cur.std(), 4), round(cur.std(ddof=1), 4), round(pd.Series(cur).std(), 4))  # -> 12.8947 13.0589 13.0589
# 표본으로 모집단 추정이면 ddof=1. NumPy 결과와 pandas 결과 비교 시 ddof 를 맞출 것

# %% [10] axis - 축을 '없앤다'. 정사각 배열이면 개수로도 못 알아챈다
down, across = mct.mean(axis=0), mct.mean(axis=1)
print(down.shape, across.shape, round(down[0], 2), round(across[0], 2), round(mct.mean(), 2))
# -> (5,) (40,) 15012.02 5161.29 3857.79  (축 없는 mean 은 200개 전체 평균, 2차원에선 무의미)
assert np.isclose(across[0], mct[0].sum() / 5)  # 한 줄 손 검산

# %% [11] 부동소수 합산 - Python 3.12+ 의 sum() 은 보정 합산(Neumaier)이라 NumPy·단순 루프와 끝자리가 다름
py_mean = sum(cur.tolist()) / len(cur)
print(py_mean, cur.mean(), py_mean == cur.mean(), np.isclose(py_mean, cur.mean()))
# -> 23.5825 23.582500000000003 False True  (3.11 이하면 True True) -> float 비교는 np.isclose

# %% [12] 실습 ② - 토크 스파이크를 전체로 확인
slow = rpm < 4000  # 4000 은 사람이 고른 경계(회전수 중앙값 4603, 최소 58)
print(slow.sum(), round(tq[slow].mean(), 2), (~slow).sum(), round(tq[~slow].mean(), 2))  # -> 6 51.5 34 3.5
assert slow.sum() + (~slow).sum() == len(mct) and np.isclose(tq[slow].sum() + tq[~slow].sum(), tq.sum())
# 몇 줄로 세운 가설(토크↑ ~ 회전수↓)을 전체 묶음 비교로 재확인. 고장 라벨 없음 -> 이상 탐지까지만
