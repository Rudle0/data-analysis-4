"""09 시각화 (matplotlib 기본 4종) - ADP 복습용 압축본
- 평균이 같아도(858.4/859.8/860.4) 경로가 다르다: 로트A 골짜기 2개(승온), 로트C 봉우리 1개(OP 7.7)
- 조용히 틀리는 것: 문자열 x축 = 등장 순서, Series 는 index 가 x, hist(범주열), 색 리스트 순환, figure/savefig 순서
- 막대는 0 기준(0.23% 차이가 ylim 으로 6배로 보임), 온도처럼 0 이 의미 없으면 자르되 명시
- 평균대치는 평균 유지 + 분산 축소 + 평균 구간만 솟음 -> 전처리 후 분포를 그려서 검증
"""
# %% [0] 준비
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

DATA = Path(__file__).resolve().parent.parent / "data"
OUT = Path(__file__).resolve().parent.parent / "outputs" / "복습_ADP"
OUT.mkdir(parents=True, exist_ok=True)
plt.rcParams["font.family"] = "Malgun Gothic"
plt.rcParams["axes.unicode_minus"] = False

df = pd.read_csv(DATA / "17_열처리.csv", encoding="utf-8-sig")  # 44x6, 측정시각은 str('09:00')
proc = pd.read_csv(DATA / "17_열처리_공정.csv", encoding="utf-8-sig")  # 120x8, 결측 25, 측정시각은 int(1~120)
lot = {k: g for k, g in df.groupby("배치")}  # 로트A 15 / 로트B 15 / 로트C 14 (C 는 09:00 없음)

# %% [1] 평균표의 한계 -> 그림에서 찾고 숫자로 확인
print(df.groupby("배치")["온도"].agg(["min", "max", "mean"]).round(2))
print(df.loc[df["상태"] == "승온", ["측정시각", "배치", "온도", "OP값"]])  # 로트A 10:10 852.1/OP 92, 11:00 854.3/OP 100
print(lot["로트C"].index.min())  # -> 30  Series 를 y 만 넘기면 x 가 0 이 아니라 index(30~43)

# %% [2] 선 그래프 함정 - 문자열 x축, 단위가 다른 센서
fig, axes = plt.subplots(2, 2, figsize=(13, 8))
ax = axes[0, 0]
for name in ("로트C", "로트A"):  # 09:00 이 없는 로트C 를 먼저 그리면
    ax.plot(lot[name]["측정시각"], lot[name]["온도"], marker="o", label=name)
fig.canvas.draw()
print([t.get_text() for t in ax.get_xticklabels()][-1])  # -> 09:00  범주 축은 '등장 순서', 정렬 안 해 주고 경고도 없음
ax.set(title="함정: 로트C 먼저 -> 09:00 이 맨 뒤", ylabel="온도(℃)")
ax.legend()
ax.tick_params(axis="x", rotation=45)

ax = axes[0, 1]  # 해결: 전체 시각을 가진 계열 먼저(또는 pd.to_datetime)
for name, c in (("로트A", "tab:blue"), ("로트B", "tab:green"), ("로트C", "tab:red")):
    ax.plot(lot[name]["측정시각"], lot[name]["온도"], marker="o", color=c, label=name)
ax.set(title="로트A 먼저 -> 정상 순서", ylabel="온도(℃)")
ax.legend(loc="lower left")
ax.grid(alpha=0.3)
ax.tick_params(axis="x", rotation=45)

c = lot["로트C"]
ax = axes[1, 0]
for col in ("온도", "OP값", "CP값"):
    ax.plot(c["측정시각"], c[col], marker=".", label=col)
ax.set(title="보정 전: 축은 최대값(860대) 기준 -> CP(0.45) 가 바닥에 눌림")
ax.legend()
ax.tick_params(axis="x", rotation=45)

ax = axes[1, 1]
ax.plot(c["측정시각"], c["온도"] - 800, marker="o", label="온도-800")
ax.plot(c["측정시각"], c["OP값"], marker="s", label="OP값(%)")
ax.plot(c["측정시각"], c["CP값"] * 100, marker="^", label="CP값x100")
ax.set(title="보정 후 (보정 사실을 범례/축에 반드시 표기)", ylabel="보정값(원 단위 아님)")
ax.legend()
ax.tick_params(axis="x", rotation=45)
fig.tight_layout()
fig.savefig(OUT / "09_선그래프_함정.png", dpi=110)
print(round(c["온도"].corr(c["OP값"]), 3))  # -> -0.911  09:30 온도 865.6 일 때 OP 7.7 (X 자 교차)

# %% [3] pyplot 상태 함정 - figure 순서, show 뒤 savefig (pyplot 전역 상태라 일부러 plt.* 사용)
plt.close("all")
plt.plot([1, 2, 3], [855, 860, 862])
plt.figure(figsize=(10, 4))  # plot 뒤에 figure -> 크기 바뀌는 게 아니라 새 빈 도화지
print(plt.get_fignums(), len(plt.gca().get_lines()))  # -> [1, 2] 0  선은 1번, figsize 는 빈 2번
plt.close("all")

plt.plot(c["측정시각"], c["온도"])
plt.savefig(OUT / "09_정상저장.png")
plt.close()  # show() 창을 닫은 것과 같은 상태
plt.savefig(OUT / "09_빈그림.png")  # 오류/경고 없이 백지 저장 -> savefig 는 show 앞
print((OUT / "09_빈그림.png").stat().st_size < (OUT / "09_정상저장.png").stat().st_size)  # -> True
plt.close("all")
(OUT / "09_정상저장.png").unlink()
(OUT / "09_빈그림.png").unlink()

for bad in (lambda: plt.plot([1, 2, 3, 4, 5], [1, 2, 3]),  # x/y 길이 불일치
            lambda: plt.xticks([1, 2, 3, 4, 5], ["a", "b", "c"]),  # tick 위치/라벨 수 불일치
            lambda: plt.subplot(2, 2, 0)):  # subplot 칸 번호는 1부터
    try:
        bad()
    except ValueError as e:
        print("ValueError:", str(e)[:60])
plt.close("all")

# %% [4] 막대 - 축 자르기, 정렬, barh, 색 리스트 순환
temp_mean = df.groupby("배치")["온도"].mean()
op_mean = df.groupby("배치")["OP값"].mean()
print(round((temp_mean.max() / temp_mean.min() - 1) * 100, 2))  # -> 0.23 (%) 차이인데
print((temp_mean - 858).round(2).tolist())  # -> [0.42, 1.81, 2.42]  ylim(858,) 이면 로트C 가 A 의 약 6배로 보임
print(op_mean.round(2).to_dict())  # -> {'로트A': 81.91, '로트B': 75.84, '로트C': 69.62} 온도와 순서 반대

fig, axes = plt.subplots(1, 3, figsize=(14, 4))
axes[0].bar(temp_mean.index, temp_mean.values, color=["tab:blue", "tab:red"])  # 색 2개/막대 3개 -> 오류 없이 순환
for x, v in temp_mean.items():
    axes[0].text(x, v, f"{v:.1f}", ha="center", va="bottom")
axes[0].set(title="0 기준 (색 리스트 순환: 파-빨-파)", ylabel="온도(℃)")
axes[1].bar(temp_mean.index, temp_mean.values)
axes[1].set_ylim(858, 861)
axes[1].set(title="ylim 858~861: 0.23% 가 6배로", ylabel="온도(℃, 858 부터)")
s = op_mean.sort_values()
axes[2].barh(s.index, s.values)  # barh 는 첫 항목이 맨 아래, 값 단위는 xlabel
axes[2].set(title="평균 OP값 (barh, 정렬)", xlabel="OP값(%)")
fig.tight_layout()

for bad in (lambda: plt.bar(["A", "B", "C"], [1, 2]), lambda: plt.bar(df["온도"])):
    try:
        bad()
    except (ValueError, TypeError) as e:
        print(type(e).__name__, str(e)[:60])  # shape mismatch / missing 'height' (plot 과 달리 bar 는 x 필수)
plt.close("all")

# %% [5] 히스토그램 - 반환값, bins, 범주열 함정, mean±2σ
counts, edges, _ = plt.hist(df["온도"])
plt.close()
print(counts.astype(int).tolist(), len(edges))  # -> [1, 1, 0, 3, 7, 19, 9, 2, 1, 1] 11  bins 는 '개수'(폭 아님), 경계=bins+1
for b in (3, 8, 20, 50):
    cnt, _, _ = plt.hist(df["온도"], bins=b)
    print(b, int((cnt == 0).sum()), int(cnt.max()))  # 빈 칸 0/0/8/29, 최고 35/21/15/9 -> 여러 bins 에서 공통인 특징만 믿기
    plt.close()
cnt, _, _ = plt.hist(df["배치"])
plt.close()
print(cnt.astype(int).tolist())  # -> [15, 0, 0, 0, 0, 15, 0, 0, 0, 14]  범주열도 오류 없이 0/1/2 로 쪼갬 -> value_counts+bar

m, sd = df["온도"].mean(), df["온도"].std()
outside = df[(df["온도"] - m).abs() >= 2 * sd]
print(outside[["측정시각", "배치", "온도", "OP값", "상태"]].to_string(index=False))
# 3줄: 승온 2줄(OP 92/100, 설명됨) vs 정상인데 865.6/OP 7.7(가장 먼저 볼 줄) -> 한 열만 보면 구분 불가

# %% [6] 산점도 - 상관, 기준선, map 누락, plot 오용
print(round(df["온도"].corr(df["OP값"]), 3), round(df["온도"].corr(df["CP값"]), 3))  # -> -0.783 0.022
print(round(proc["측정시각"].corr(proc["세정기"]), 3))  # -> 0.82  proc 의 측정시각은 숫자(회차) - 열 이름 같아도 dtype 확인
print(int((df["OP값"] >= 90).sum()))  # -> 10  기준선 위 점 수를 코드로 세서 그림과 대조 (전부 온도 859.9 이하)

fig, axes = plt.subplots(1, 3, figsize=(15, 4.3))
color = df["상태"].map({"정상": "tab:blue", "승온": "red"})
axes[0].scatter(df["온도"], df["OP값"], c=color, alpha=0.6)
axes[0].axhline(90, color="red", ls="--")  # 기준값은 규격서에서 (여기선 연습용)
axes[0].set(title="온도-OP (빨강=승온, r=-0.78)", xlabel="온도(℃)", ylabel="OP값(%)")
axes[1].scatter(df["온도"], df["CP값"], alpha=0.6)
axes[1].set(title="온도-CP: 관계 없음(r=0.02), CP 0.607 이상점", xlabel="온도(℃)", ylabel="CP값")
axes[2].plot(df["온도"], df["OP값"])
axes[2].set(title="scatter 대신 plot: 행 순서대로 이어져 엉킴", xlabel="온도(℃)")
fig.tight_layout()
fig.savefig(OUT / "09_산점도.png", dpi=110)
try:  # map 에 없는 키 -> NaN 색 -> ValueError (색 만들기 전 value_counts 로 값 종류 확인)
    plt.scatter(df["온도"], df["OP값"], color=df["상태"].map({"정상": "blue"}))
except ValueError as e:
    print("ValueError:", str(e)[:50])
plt.close("all")
# 상관 != 인과: 승온 중 OP 상승(92/100), 최고온 때 OP 최저(7.7) -> OP 가 온도를 '따라' 움직인 피드백으로 읽힘

# %% [7] 전처리 검증 - 평균대치 전/후 분포
before = proc["OP값"].dropna()
after = proc["OP값"].fillna(proc["OP값"].mean())
print(len(before), len(after), round(before.mean(), 2), round(after.mean(), 2))  # -> 114 120 74.96 74.96
print(round(before.std(), 2), round(after.std(), 2))  # -> 23.54 22.94  분산 과소추정
fig, axes = plt.subplots(1, 2, figsize=(11, 4), sharex=True, sharey=True)
for ax, s, t in ((axes[0], before, "dropna"), (axes[1], after, "평균대치")):
    cnt, _, _ = ax.hist(s, bins=10)
    ax.set(title=f"OP값 - {t}", xlabel="OP값(%)", ylabel="개수")
    print(cnt.astype(int).tolist())  # 평균 구간만 25 -> 31 (대치 6개가 한 칸에 몰림)
fig.tight_layout()
plt.close("all")

# %% [8] 실습 리포트 - proc 2x2 + 결론
pf = proc.fillna(proc.mean(numeric_only=True))  # 문자열 열(라인/result)은 결측 0 이라 numeric_only 로 충분
fig, axes = plt.subplots(2, 2, figsize=(12, 8))
axes[0, 0].hist(pf["소입로온도1존"], bins=11)  # bins ~ sqrt(120)
axes[0, 0].set(title="소입로온도1존 분포", xlabel="온도(℃)", ylabel="개수")
lc = pf["라인"].value_counts()
axes[0, 1].bar(lc.index, lc.values)
axes[0, 1].set(title="라인별 건수 (60:60 -> 이상 건수 직접 비교 가능)", ylabel="건수")
axes[1, 0].scatter(pf["소입로온도1존"], pf["OP값"], alpha=0.5)
axes[1, 0].set(title="온도1존-OP (r=-0.76, 평균대치 포함)", xlabel="온도(℃)", ylabel="OP값(%)")
rc = pf["result"].value_counts()
axes[1, 1].bar(rc.index, rc.values, color=rc.index.map({"정상": "tab:blue", "이상": "red"}))  # 빈도순에 기대지 않기
axes[1, 1].set(title="판정", ylabel="건수")
fig.suptitle("열처리 공정 시각화 리포트")
fig.tight_layout()
fig.savefig(OUT / "09_공정리포트.png", dpi=110)  # savefig -> (show) 순서
plt.close("all")

ab = pf[pf["result"] == "이상"]
print(round(pf["소입로온도1존"].corr(pf["OP값"]), 3), len(ab), ab["라인"].value_counts().to_dict())  # -> -0.764 11 {'야간': 8, '주간': 3}
print(int((ab["소입로온도1존"] < 856).sum()), int((ab["소입로온도1존"] > 865).sum()))  # -> 9 2  중간 온도엔 이상 0건
# 결론: 이상 11건은 온도 양 끝(851~855 에서 OP 94.9~100 / 870대에서 OP 0~1.2), 전부 출력 포화 구간.
#   역은 아님 - 정상인데 OP>=94.9 인 행도 있음(아래 출력). 출력만으로 판정 규칙을 만들면 안 됨
print(int(((pf["result"] == "정상") & (pf["OP값"] >= 94.9)).sum()))
# 야간 8건 중 7건이 저온 구간 -> 다음 할 일: 야간 저온 구간 작업기록 확인
