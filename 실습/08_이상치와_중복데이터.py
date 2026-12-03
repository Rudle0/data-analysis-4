"""08 이상치와 중복 - ADP 복습용 압축본
- 순서: 센티넬 확인 -> 중복 제거 -> 분포/경계 계산 -> 후보 판정 -> 라벨 대조 -> 처리 -> 기록
- quantile 은 선형보간(데이터에 없는 값 가능)·NaN 제외(n=188). 경계는 원값으로 계산, 반올림은 표시만
- IQR 경계 밖 ≠ 불량(라벨과 crosstab 로 대조). Z-score 는 극단값 하나가 std 를 키워 나머지를 가린다(masking)
- 제거는 라벨을, clip 은 분포(경계 스파이크)를, mask+fillna 는 결측 문제를 남긴다. 반복 제거는 경계를 계속 옮긴다
- duplicated: NaN 끼리는 같다고 본다, subset 은 식별자로, keep 은 명시(같은 shape·다른 표)
"""
from pathlib import Path

import pandas as pd

DATA = Path(__file__).resolve().parent.parent / "data"
OUT = Path(__file__).resolve().parent.parent / "outputs" / "복습_ADP"
OUT.mkdir(parents=True, exist_ok=True)

cast = pd.read_csv(DATA / "16_diecasting.csv", encoding="utf-8-sig")  # 202x7, 결측 70 = 14행 x 측정5열
weld = pd.read_csv(DATA / "16_welding.csv", encoding="utf-8-sig")     # 162x6, 결측 0
MEAS = ["실린더압력", "주조압력", "사이클타임", "비스킷두께", "형체력"]
WELD_MEAS = ["용접전압", "용접전류", "통전전압", "통전전류", "가압력"]
LABEL, WELD_LABEL = "상태", "판정"   # 주조 1=이상, 용접 0=불량 (0/1 의미가 반대)
cycle = cast["사이클타임"]


def bounds(s, k=1.5):
    q1, q3 = s.quantile([0.25, 0.75])
    return q1 - k * (q3 - q1), q3 + k * (q3 - q1)


# %% [1] 센티넬 먼저, 그다음 이상치
print({v: int((cast[MEAS] == v).sum().sum()) for v in (999, -999, 0)})  # -> {999: 0, -999: 0, 0: 0}
print(cycle.nlargest(3).tolist(), cycle.median())  # -> [6170.0, 652.3, 125.9] 22.6  (6170 은 '기록된 사실')
print(cast["샷"].nunique(), len(cast))             # -> 200 202  (중복 단서, [9] 에서)

# %% [2] quantile: 선형보간 + NaN 제외
x = cast["실린더압력"].dropna().sort_values().to_numpy()
print((len(x) - 1) * 0.25, x[46] + 0.75 * (x[47] - x[46]), cast["실린더압력"].quantile(0.25))  # -> 46.75 215.75 215.75
print((cast["실린더압력"] == 215.75).sum())        # -> 0  (Q1 은 데이터에 없는 값일 수 있음)
# pandas 기본 interpolation='linear'(Hyndman-Fan type 7). R 기본도 7, SAS/SPSS 는 다를 수 있다
print(cycle.count(), cycle.fillna(0).median())     # -> 188 21.35  (NaN 을 0 으로 채우면 중앙값 22.6 이 밀림)
allna = cast[MEAS].isna().all(axis=1)
print(cast.loc[allna, LABEL].value_counts().to_dict())  # -> {0: 11, 1: 3}  측정값 없는데 라벨은 있음 -> '미측정' 분리

# %% [3] IQR 경계: 반올림 시점, 배수 민감도
low, high = bounds(cycle)
q1, q3 = cycle.quantile([0.25, 0.75])
print(q3 - q1, round(high, 4), round(round(q3, 2) + 1.5 * (round(q3, 2) - round(q1, 2)), 4))
# -> 15.124999999999996 58.6125 58.6   (describe().round(2) 값으로 계산하면 경계가 바뀐다)
far = (cycle < low) | (cycle > high)               # NaN 은 비교에서 False -> 자동 제외
print({k: int(((cycle < bounds(cycle, k)[0]) | (cycle > bounds(cycle, k)[1])).sum()) for k in (1.0, 1.5, 3.0)})
# -> {1.0: 6, 1.5: 6, 3.0: 5}
print(cycle[~far].max(), sorted(cycle[far]))       # -> 37.0 [76.3, 91.2, 93.1, 125.9, 652.3, 6170.0]
# 경계 근처(37~58.6)가 비어 있어 배수에 둔감. 76.3 과 6170 을 같은 처리하면 거의 항상 틀린다
# boxplot 수염 끝 = 경계 안 최댓값(37.0) ≠ 경계값(58.6125) -> 경계는 숫자로 확인

# %% [4] 경계 밖 ≠ 불량: 라벨 대조
zone = pd.Series("경계 안", index=cast.index, name="IQR분류")
zone[cycle.isna()] = "미측정"                      # 미측정을 '경계 안' 에 섞으면 정상처럼 보인다
zone[far] = "경계 밖"
ct = pd.crosstab(zone, cast[LABEL])
print(ct.to_dict("index"))
# -> 경계 밖 {0:1, 1:5}, 경계 안 {0:170, 1:12}, 미측정 {0:11, 1:3}  (상태1 20개 중 5개만 포착)
ct.to_csv(OUT / "08_IQR분류_상태대조.csv", encoding="utf-8-sig")

wlo, whi = bounds(weld["통전전류"])
wfar = (weld["통전전류"] < wlo) | (weld["통전전류"] > whi)
print(pd.crosstab(wfar, weld[WELD_LABEL]).to_dict("index"))  # -> {False: {0: 0, 1: 138}, True: {0: 20, 1: 4}}
print(weld.groupby(WELD_LABEL)["통전전류"].agg(["min", "max"]).to_dict("index"))
# -> 불량 3800~4500 / 정상 5948~6283 : 불량이 분리된 군집이라 맞았을 뿐, 규칙이 더 좋은 게 아니다

# %% [5] Z-score masking
z = (cycle - cycle.mean()) / cycle.std()
print(round(cycle.std(), 2), int((z.abs() > 3).sum()), round(z[cycle == 652.3].iloc[0], 3))  # -> 450.13 1 1.305
rest = cycle[z.abs() <= 3]
z2 = (rest - rest.mean()) / rest.std()
print(round(rest.std(), 2), rest[z2.abs() > 3].tolist())  # -> 47.3 [652.3]  (6170 빼야 652.3 이 드러남)
# Q1/Q3/IQR/중앙값은 robust, 평균/std/Z 는 아님 -> 치우친 분포·극단값엔 IQR

# %% [6] 다열 전수: 칸 수 ≠ 행 수
rep = pd.DataFrame({c: dict(zip(["lo", "hi"], bounds(cast[c]))) for c in MEAS}).T
flags = pd.DataFrame({c: (cast[c] < rep.loc[c, "lo"]) | (cast[c] > rep.loc[c, "hi"]) for c in MEAS})
print(flags.sum().to_dict())                       # -> 실린더압력 6, 주조압력 0, 사이클타임 6, 비스킷두께 1, 형체력 0
any_far = flags.any(axis=1)
print(flags.values.sum(), any_far.sum(), (any_far & (cast[LABEL] == 1)).sum())  # -> 13 10 9  (상태1의 45%)
# 경계밖 0 = '1.5 IQR 기준 후보 없음' 이지 '이상치 없음' 이 아니다. IQR 크기는 단위가 달라 열 간 비교 불가
rep.round(4).to_csv(OUT / "08_주조_경계.csv", encoding="utf-8-sig")

# %% [7] 처리 4종 비교: 표시 / 제거 / clip / mask+대체
kept = cast[~far]
print((cast[LABEL] == 1).sum(), "->", (kept[LABEL] == 1).sum())  # -> 20 -> 15  (제거 = 이상 라벨 25% 손실)
clipped = cycle.clip(low, high)
print((cycle != clipped).sum(), ((cycle != clipped) & cycle.notna()).sum())  # -> 20 6  (NaN != NaN 이 True)
print((clipped == high).sum(), clipped.quantile([0.25, 0.75]).tolist())     # -> 6 [20.8, 35.925]  경계에 스파이크, 사분위 불변
blank = cycle.mask(far)                            # 조건 True 자리를 NaN (where 는 반대)
filled = cycle.where(~far, blank.median())         # 경계 밖만 교체. blank.fillna 면 원래 미측정 14칸까지 채워짐(41행 원칙 위반)
ways = {"원본": cycle, "제거": cycle[~far], "clip": clipped, "mask후중앙값": filled}
summary = pd.DataFrame({k: s.agg(["size", "count", "mean", "median", "std", "max"]) for k, s in ways.items()}).T
print(summary.round(2).to_string())
# 원본 mean 64.75 std 450.13 / 제거 27.28·7.15 / clip 28.28·8.95 / mask후 27.12·7.09 (n=188, 미측정 14칸은 그대로 NaN)
summary.to_csv(OUT / "08_사이클타임_처리비교.csv", encoding="utf-8-sig")
# 이 데이터 결론: 오류 확인 불가 + 경계밖에 정상라벨 섞임 -> '표시만'(IQR분류 열 추가). 원본은 cast.copy() 에만 붙인다

# %% [8] 반복 제거는 경계를 계속 옮긴다
def peel(s, rule, n=5):
    s = s.dropna()
    for i in range(n):
        lo, hi = rule(s)
        m = (s < lo) | (s > hi)
        if not m.any():
            return i, len(s)
        s = s[~m]
    return n, len(s)


zrule = lambda s: (s.mean() - 3 * s.std(), s.mean() + 3 * s.std())
print(peel(cycle, bounds), peel(cast.loc[cast[LABEL] == 1, "사이클타임"], bounds), peel(cycle, zrule))
# -> (1, 182) (2, 12) (3, 182)  =(제거 회차, 남은 n). (상태1 부분집합: 76.3·91.2·93.1 이 2회차에 새로 '이상치'). 경계는 1회 계산 후 고정·기록

# %% [9] 중복: NaN 동일 취급, subset, keep
print(cast.duplicated().sum(), cast.duplicated(keep=False).sum())  # -> 2 4  (기본 keep='first' 는 두 번째부터 True)
print(cast[cast.duplicated(keep=False)].index.tolist())           # -> [7, 88, 200, 201]  (끝에 재부착된 행)
print({k: int(cast.duplicated(subset=s).sum()) for k, s in {"전체": None, "샷": ["샷"], "측정5열": MEAS}.items()})
# -> {'전체': 2, '샷': 2, '측정5열': 18}
goes = cast.duplicated(subset=MEAS)
print((goes & allna).sum(), (goes & cast.duplicated(subset=["샷"])).sum())  # -> 13 2
# 18 = 미측정(NaN 행끼리 '같음') 13 + 진짜 중복 2 + 다른 샷인데 측정값 동일 3  -> subset 은 식별자(샷)로
first = cast.drop_duplicates(subset=MEAS, keep="first")
last = cast.drop_duplicates(subset=MEAS, keep="last")
print(first.shape == last.shape, first.equals(last), (first[LABEL] == 1).sum(), (last[LABEL] == 1).sum())
# -> True False 17 18  (같은 행 수, 다른 표: 미측정 중 샷95(0) vs 샷190(1) 이 남음)
ff, fl = cast.drop_duplicates(keep="first"), cast.drop_duplicates(keep="last")
print(ff.reset_index(drop=True).equals(fl.reset_index(drop=True)),
      ff.sort_values("샷").reset_index(drop=True).equals(fl.sort_values("샷").reset_index(drop=True)))
# -> False True  (equals 는 순서·인덱스까지 비교)
print(cycle.quantile(0.75), cast.drop_duplicates()["사이클타임"].quantile(0.75))  # -> 35.925 35.975

# %% [10] 중복 제거가 후보 수를 바꾸는 사례 (용접)
wc = weld.drop_duplicates()
for name, f in (("원본", weld), ("중복제거", wc)):
    lo, hi = bounds(f["통전전류"])
    print(name, len(f), hi, int(((f["통전전류"] < lo) | (f["통전전류"] > hi)).sum()))
# -> 원본 162 6213.0 24 / 중복제거 159 6205.5 23  -> 중복을 먼저 지워야 하는 이유
loose = WELD_MEAS[:-1]
print(weld.duplicated(subset=loose).sum(), weld.duplicated().sum())  # -> 9 3  (가압력만 다른 6행은 별개 측정)
# 식별자 없는 표는 전체 열 기준이 기본. 지운 뒤엔 행 수 + 라벨 분포를 같이 확인
print(weld[WELD_LABEL].value_counts().to_dict(), wc[WELD_LABEL].value_counts().to_dict())  # -> {1: 142, 0: 20} {1: 139, 0: 20}
