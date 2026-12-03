"""03 NumPy - 센서데이터와 이상탐지 (ADP 복습)
- nan: 집계는 nan 으로 오염, 비교(==, <, >=)에서는 조용히 빠짐 -> 분모(유효 n)를 항상 확인
- 결측 평균대치 = 평균 보존 + 분산 축소 -> 대치값으로 Z 를 내면 기준이 좁아짐 (여기선 nanstd 로 피함)
- 스케일 다른 센서에 절대 임계값 금지. Min-Max 는 극단값에 눌리고 새 값이 [0,1] 밖으로 나감
- 마스킹: 극단값이 평균·SD 를 키워 자기를 숨긴다 -> 반복 제거 / IQR(로버스트)로 검산
- 이동평균은 급변을 뭉개고 길이가 줄어 정렬이 어긋남. 급변 시점은 차분으로
- 다중 센서는 '2개 이상 동시' 투표로 거짓경보 제거, status 는 마지막에 채점용으로만
"""
from pathlib import Path

import numpy as np

np.set_printoptions(precision=2, suppress=True)  # 표시만 바뀜: 0.0044 도 '0.' 으로 보인다
DATA = Path(__file__).resolve().parent.parent / "data"
OUT = Path(__file__).resolve().parent.parent / "outputs" / "복습_ADP"
DIE, COOL = DATA / "11_diecasting_series.csv", DATA / "11_hydraulic_cooler.csv"

# %% [1] 읽기 - BOM, 쌓기 방향, loadtxt vs genfromtxt
with open(COOL, encoding="utf-8") as f:
    print(repr(f.readline().split(",")[0]))  # -> '\ufeffcycle'  (utf-8-sig 면 'cycle')

tick, ct, cyl, inj, clamp = np.loadtxt(
    DIE, delimiter=",", skiprows=1, encoding="utf-8-sig", unpack=True
)
sensors = np.column_stack([ct, cyl, inj, clamp])  # (50, 4): 행=시점, 열=센서
wrong = np.vstack([ct, cyl, inj, clamp]).mean(axis=0)  # (4, 50) 에 axis=0 -> 단위 섞인 시점별 평균
print(sensors.shape, wrong[0])  # -> (50, 4) 382.425  오류 없이 무의미한 값
print(np.hstack([ct, cyl[:49]]).shape)  # -> (99,)  길이 불일치: column_stack/vstack 은 ValueError, hstack 은 통과

try:
    np.loadtxt(COOL, delimiter=",", skiprows=1, encoding="utf-8-sig")
except ValueError as e:
    print("loadtxt:", e)  # 빈 칸에서 중단 (row 는 헤더 제외 0-base, column 은 1-base)
cool = np.genfromtxt(COOL, delimiter=",", skip_header=1, encoding="utf-8-sig")  # 인자명 skip_header
cycle, oil, vib, eff, power, status = cool.T
print(np.isnan(cool).sum(axis=0))  # -> [0 0 6 0 0 0]

# %% [2] nan 함정 - 오염·비교 누락·분모·평균대치
print(vib.mean(), (vib == np.nan).sum(), np.isnan(vib).sum())  # -> nan 0 6  (nan != nan)
print((vib < 0.6).sum() + (vib >= 0.6).sum())  # -> 44  nan 은 어느 비교에서도 False
print(cycle[np.isnan(vib)].astype(int))  # -> [ 6 13 20 27 34 41]  7주기 규칙 결측 -> 우연보다 기록방식 의심
n_ok = (~np.isnan(vib)).sum()
print(f"nanmean {np.nanmean(vib):.4f} = nansum/{n_ok} | nansum/50 = {np.nansum(vib) / 50:.4f}")
# -> nanmean 0.5660 = nansum/44 | nansum/50 = 0.4981   결측이 '모름'인지 '0'인지가 분모를 정한다
filled = np.where(np.isnan(vib), np.nanmean(vib), vib)
print(f"std {np.nanstd(vib):.4f} -> {filled.std():.4f}")  # -> std 0.1173 -> 0.1101  평균 그대로, 분산만 축소

# %% [3] 스케일 - 절대 임계값, Min-Max 약점, 표준화
labels = ["oil", "vib", "eff", "power"]
cols = np.column_stack([oil, vib, eff, power])
print((np.abs(cols - np.nanmean(cols, axis=0)) > 2).sum(axis=0))  # -> [21  0 36 11]  진동은 구조적으로 0
print(f"고장 시 진동 {vib[status == 1].mean() / np.nanmean(vib[:45]):.2f}배")  # -> 1.77배 인데 위 규칙은 못 잡음

scaled = (oil - oil.min()) / np.ptp(oil)
print((scaled[:45] < 0.05).sum(), f"{(62 - oil.min()) / np.ptp(oil):.4f}")
# -> 45 1.1814   극단값 4개 때문에 앞 45개(정상 46개 중 상승 직전까지)가 0 근처로 눌림 / 새 값은 1 초과(clip 하면 초과 정도 소실)

z = (cols - np.nanmean(cols, axis=0)) / np.nanstd(cols, axis=0)  # NumPy std 는 ddof=0 (pandas 는 ddof=1)
print(z[-4:].T)  # 시점 47~50: oil +3.4, vib +3, eff -3.4, power ~1 -> '전력은 그대로인데 냉각효율 저하'
print(cycle[np.abs(z[:, 1]) > 3].astype(int), cycle[np.abs(z[:, 1]) > 2].astype(int))
# -> [48 49 50] [47 48 49 50]   진동 3σ 는 47 을 놓침. 결측 6자리는 '정상'이 아니라 '판정 불가'

# %% [4] 마스킹 - 이상치가 SD 를 키워 자기를 숨긴다 (핵심)
print(f"mean {ct.mean():.2f} / sd {ct.std():.2f} / median {np.median(ct):.2f}")
# -> mean 201.21 / sd 895.21 / median 22.60   평균≫중앙값 = 비대칭, Z 를 그대로 믿지 말 것
mask = np.ones(ct.size, dtype=bool)
for turn in range(1, 10):  # 상한은 안전장치
    m, s = ct[mask].mean(), ct[mask].std()
    far = np.abs(ct - m) / s > 3
    print(f"{turn}차 n={mask.sum()} sd={s:7.2f} ->", tick[far].astype(int))
    if np.array_equal(~far, mask):
        break
    mask = ~far
# -> sd 895.21 -> 275.40 -> 89.80 -> 11.67 -> 7.25, 잡힘 [50] -> ... -> [43 46 48 50] 에서 수렴
# 과도 반복은 SD 를 계속 줄여 정상까지 걸리게 함. 탐지는 '표시'이지 삭제가 아님

m, s = ct[mask].mean(), ct[mask].std()  # 수렴한 마스크 기준 SD
z0 = np.abs(ct - ct.mean()) / ct.std()
zf = np.abs(ct - m) / s
for t in (1.0, 1.5, 2.0, 3.0):
    print(t, (z0 > t).sum(), (zf > t).sum())
# -> 1차 SD: 1.0 까지 내려도 2개 (임계값 문제가 아니라 자가 고장) / 수정 SD: 1.5~3.0 모두 4개, 1.0 만 19개

q1, q3 = np.percentile(ct, [25, 75])
iqr = q3 - q1
far_iqr = (ct < q1 - 1.5 * iqr) | (ct > q3 + 1.5 * iqr)
print(tick[far_iqr].astype(int), np.array_equal(far_iqr, zf > 3))  # -> [43 46 48 50] True  반복 없이 같은 답

# %% [5] 이동평균 vs 차분
ma = np.convolve(oil, np.ones(5) / 5, mode="valid")
print(ma.size, (np.abs(z[:, 0]) > 3).sum(), (np.abs(ma - ma.mean()) / ma.std() > 3).sum())
# -> 46 4 2   급변이 뭉개져 절반 놓침. ma[0] 은 시점 3 의 값(1~5 평균) -> cycle 과 그대로 짝지으면 2칸 어긋남
print(np.convolve(oil, np.ones(5) / 5, mode="same")[:2])  # -> [21.22 28.3 ]  same 은 길이 50 이지만 양끝 0-패딩으로 값이 작아짐

gap, gap_eff = np.diff(oil), np.diff(eff)
print(int(cycle[gap.argmax()]), f"{gap.max():.1f} {gap_eff.min():.2f}", cycle[:-1][np.abs(gap) > 1].astype(int))
# -> 46 18.9 -28.57 [45 46]   46->47 에 온도↑ 효율↓ 동시. 차분=변화 시작점, Z=지속 구간 (둘 다 씀)
print(np.allclose(oil[0] + np.r_[0, np.cumsum(gap)], oil))  # -> True  cumsum 으로 역변환 검산
print(np.isnan(np.diff(vib)).sum())  # -> 12  결측 1개가 차분 2개를 망침 -> 결측 처리 후 차분/이동평균

# %% [6] 다중 센서 투표 + status 채점
three = np.column_stack([oil, eff, power])  # 결측 있는 진동 제외
zthree = np.abs((three - three.mean(axis=0)) / three.std(axis=0))
votes = (zthree > 2).sum(axis=1)
print((zthree > 2).sum(axis=0), cycle[votes >= 1].astype(int), (votes == 3).sum())
# -> [4 4 3] [15 30 36 47 48 49 50] 0   power 혼자 [15 30 36] = 거짓경보 (흔들리기만 하는 센서도 2σ 를 넘는다)
print(np.array_equal(cycle[votes >= 2], cycle[status == 1]),
      np.array_equal((zthree > 3).sum(axis=1) >= 2, votes >= 2))  # -> True True  임계 3 으로 올려도 동일 = 안정적
# 한계: 50행, 고장이 끝 4줄에 몰린 쉬운 데이터 / 사후 탐지이지 예측 아님

# %% [7] 실습 - 실린더압력 (아래로 떨어진 이상치도 마스킹)
z1 = np.abs(cyl - cyl.mean()) / cyl.std()
keep = z1 <= 2
z2 = np.abs(cyl - cyl[keep].mean()) / cyl[keep].std()
print((z1 > 3).sum(), f"sd {cyl.std():.2f} -> {cyl[keep].std():.2f}", tick[z2 > 3].astype(int), cyl[z2 > 3])
# -> 0 sd 44.35 -> 23.26 [43 45 47 48 50] [108. 109. 114. 113. 108.]   3σ 0개는 '이상 없음'이 아니라 '자를 의심'
g = np.diff(cyl)
print(g.max(), int(tick[g.argmax()]), g.min(), int(tick[g.argmin()]), (np.abs(g) > 20).sum())
# -> 151.0 48 -157.0 42 9   (48->49 급등, 42->43 급락: 위 5개와 겹침)

OUT.mkdir(parents=True, exist_ok=True)
np.savetxt(OUT / "03_cylinder_zscore.csv", np.column_stack([tick, cyl, z1, z2]), delimiter=",",
           header="시점,실린더압력,Z1차,Z재계산", comments="", fmt="%.3f", encoding="utf-8-sig")
with open(OUT / "03_cylinder_zscore.csv", encoding="utf-8-sig") as f:
    print(f.readline().strip())  # -> 시점,실린더압력,Z1차,Z재계산   comments="" 빼면 헤더 앞에 '# ' 가 붙음
