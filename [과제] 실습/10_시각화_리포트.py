"""10 시각화 리포트 (분포/범주/관계 -> 한 장) - ADP 복습용 압축본
- 결론: 이상 12건은 온도 양 끝(<855.3 9건, >866 3건)이고 전부 출력 포화 구간(>=90 9, <=10 3)
  단 역은 아님(정상 중 출력>=90 이 66행) -> 출력만으론 판정 불가. 온도로는 완전히 갈림 = 판정 기준이 온도일 수 있음(누수 의심)
- 함정 5개: bins(봉우리 1/3/7) / 평균막대가 산포 숨김(세정기 SD 3배) / corr(numeric_only) 가 범주열 조용히 제거
  / 상관은 방향 없음(피드백 루프) / tight_layout 누락 시 글자 겹침
- KDE 는 bins 문제를 밴드폭으로 옮길 뿐(seaborn kde=True 는 Scott 규칙으로 숨김), 크기 다른 집단은 density 로 겹친다
- 버전: pandas 3 df.corr() 는 문자열 열에서 ValueError, mpl 3.9+ boxplot labels= -> tick_labels=
"""
# %% [0] 준비
import warnings
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

DATA = Path(__file__).resolve().parent.parent / "data"
OUT = Path(__file__).resolve().parent.parent / "outputs" / "복습_ADP"
OUT.mkdir(parents=True, exist_ok=True)
plt.rcParams["font.family"] = "Malgun Gothic"
plt.rcParams["axes.unicode_minus"] = False

df = pd.read_csv(DATA / "18_열처리.csv", encoding="utf-8-sig")  # 297x7, 결측 0
temp, ctrl, dry = df["소입로온도"], df["제어출력"], df["건조출력"]
lines, verdicts = ["주간", "야간", "특근"], ["정상", "이상"]  # value_counts 는 빈도순 -> reindex 로 순서 고정
normal, bad = temp[df["판정"] == "정상"], temp[df["판정"] == "이상"]


def peaks(c):
    c = np.r_[-1, np.asarray(c), -1]
    m = c[1:-1]
    return int(((m > c[:-2]) & (m > c[2:]) & (m > 0)).sum())


def kde_curve(v, band):
    grid = np.linspace(v.min() - 2, v.max() + 2, 200)
    dens = np.exp(-0.5 * ((grid[:, None] - v) / band) ** 2).sum(1) / (len(v) * band * np.sqrt(2 * np.pi))
    return grid, dens


# %% [1] 핵심 사실 먼저 (그림은 이걸 보이게 만드는 일)
print(normal.min(), normal.max(), sorted(bad))  # 정상 855.3~865.4 / 이상 851.4~854.8 9개 + 866.5,868.7,869.3
print(df.loc[df["판정"] == "이상", "라인"].value_counts().reindex(lines).to_dict())  # -> {'주간': 7, '야간': 3, '특근': 2}

# %% [2] 함정1 bins + KDE 밴드폭 + density
for b in (8, 10, 24, 17):  # 17 = sqrt(297) 출발점, 절반/두 배도 같이 그려 공통 모양만 믿기
    print(b, peaks(np.histogram(temp, bins=b)[0]))  # 봉우리 8->1, 10->3, 24->7, 17->3
print(np.histogram(temp, bins=8)[0].tolist())  # -> [5, 11, 34, 189, 48, 6, 2, 2]  양 끝 12줄이 189 옆에 묻힘
dens, e = np.histogram(temp, bins=10, density=True)
print(round(float((dens * np.diff(e)).sum()), 6))  # -> 1.0  density = count/(n*폭), 높이 합이 아니라 '넓이' 합이 1
for band in (0.2, 0.5, 1.0, 2.0):
    print(band, peaks(kde_curve(temp.values, band)[1]))  # 봉우리 14/4/2/1 - 곡선이라 더 믿을 만한 게 아님

fig, axes = plt.subplots(2, 2, figsize=(13, 8))
for ax, b in zip(axes.flat, (8, 10, 24)):
    ax.hist(temp, bins=b, edgecolor="white")
    ax.set(title=f"bins={b} / 봉우리 {peaks(np.histogram(temp, bins=b)[0])}개", xlabel="소입로온도(℃)")
for x in (855.3, 866.0):
    axes[1, 0].axvline(x, color="red", ls="--")  # 점선 밖 12줄이 전부 '이상'
ax = axes[1, 1]
ax.hist(temp, bins=17, density=True, alpha=0.5, edgecolor="white", label="hist bins=17")  # KDE 와 겹치려면 density=True
for band in (0.2, 0.5, 1.0, 2.0):
    ax.plot(*kde_curve(temp.values, band), label=f"KDE h={band}")
ax.set(title="KDE: 밴드폭 = bins 의 역할", xlabel="소입로온도(℃)", ylabel="밀도")
ax.legend(fontsize=8)
fig.suptitle("같은 데이터, 선택만 다름")
fig.tight_layout()
fig.savefig(OUT / "10_bins_KDE.png", dpi=110)
plt.close(fig)

# %% [3] 박스플롯 - 수염 끝은 fence 가 아니라 fence 안의 '실제 최원값'
q1, q2, q3 = ctrl.quantile([0.25, 0.5, 0.75])
lo, hi = q1 - 1.5 * (q3 - q1), q3 + 1.5 * (q3 - q1)
inside = ctrl[ctrl.between(lo, hi)]
print(round(lo, 2), round(hi, 2), inside.min(), inside.max(), len(ctrl) - len(inside))  # -> 46.65 116.65 49.5 100.0 16
box = plt.boxplot([ctrl.values])
print([float(w.get_ydata()[1]) for w in box["whiskers"]], len(box["fliers"][0].get_ydata()))  # -> [49.5, 100.0] 16  그림 값과 대조
plt.close()
try:
    plt.boxplot([ctrl.values], labels=["제어출력"])  # 인터넷 예제 그대로
except TypeError as e:
    print("TypeError:", e)  # mpl 3.11: labels 제거 -> tick_labels= ('label' 은 다른 옵션)
plt.close()

# %% [4] 범주로 나누기 - 함정2 평균막대, 집단 크기 차이, 개수 vs 비율
wash = df.groupby("라인")["세정기"].agg(["mean", "std"]).reindex(lines)
print(wash.round(3).to_dict("list"))  # 평균 67.03/66.28/67.63(차 1.35) vs SD 1.57/0.687/2.06(3배)
print(df.groupby("라인")["소입로온도"].std().reindex(lines).round(3).tolist())  # [2.392, 1.935, 1.569] 나란히 비교 시 sharex/sharey 필수
cross = pd.crosstab(df["라인"], df["판정"]).reindex(index=lines, columns=verdicts)
ratio = cross["이상"] / cross.sum(axis=1) * 100
print(ratio.round(2).to_dict())  # -> {'주간': 7.0, '야간': 3.03, '특근': 2.04}
print(round(ratio["주간"] / ratio["특근"], 1))  # -> 3.4  반올림값 7.0/2.0=3.5 로 나누면 틀림. 7/3/2 건이라 우연 가능성 큼

fig, axes = plt.subplots(2, 2, figsize=(12, 8.5))
axes[0, 0].bar(lines, wash["mean"], yerr=wash["std"], capsize=8, ecolor="black")
axes[0, 0].set(title="세정기 평균 + 오차막대(수염=SD, 반드시 명시)", ylim=(0, 75))  # 막대는 0 기준
axes[0, 1].boxplot([df.loc[df["라인"] == n, "세정기"] for n in lines], tick_labels=lines, patch_artist=True)
iqr = [df.loc[df["라인"] == n, "세정기"].quantile([0.25, 0.75]).diff().iloc[-1] for n in lines]
axes[0, 1].set(title="같은 데이터 박스플롯: 상자 폭(IQR) " + " / ".join(f"{v:.2f}" for v in iqr))  # 주간 SD 가 큰 건 이상점 9개 몫
edges = np.histogram_bin_edges(temp, bins=17)  # 두 집단이 같은 구간 경계를 써야 막대 폭이 같음
axes[1, 0].hist(normal, bins=edges, density=True, alpha=0.6, label="정상 285")
axes[1, 0].hist(bad, bins=edges, density=True, alpha=0.6, label="이상 12")  # count 로 겹치면 77 vs 3 이라 안 보임
axes[1, 0].set(title="판정별 온도 (density 로 겹치기)", xlabel="소입로온도(℃)", ylabel="밀도")
axes[1, 0].legend()
axes[1, 1].bar(lines, ratio)
for i, v in enumerate(ratio):
    axes[1, 1].text(i, v + 0.15, f"{v:.1f}%", ha="center")
axes[1, 1].set(title="라인별 이상 '비율' (개수 쌓기로는 안 보임)", ylim=(0, 9), ylabel="%")
fig.suptitle("평균만 보면 같고, 분포를 보면 다르다")
fig.tight_layout()
plt.close(fig)

# %% [5] 상관 - 함정3 numeric_only, 히트맵 vmin/vmax, 함정4 인과/쪼개기
try:
    df.corr()
except ValueError as e:
    print("ValueError:", e)  # -> could not convert string to float: '주간'  (구버전은 경고 후 자동 제외)
cm = df.corr(numeric_only=True)
print([c for c in df.columns if c not in cm.columns])  # -> ['라인', '판정']  가장 궁금한 판정이 조용히 빠짐: 이 줄을 습관으로
cols = list(cm.columns)
pairs = sorted(((a, b, cm.loc[a, b]) for i, a in enumerate(cols) for b in cols[i + 1:]), key=lambda p: -abs(p[2]))
print(len(pairs), [(a, b, round(float(v), 3)) for a, b, v in pairs[:2]])  # 10쌍, 1위 온도-제어출력 -0.736 / 2위 -0.095 -> 쓸 짝은 하나

for name in lines:
    p = df[df["라인"] == name]
    print(name, round(p["소입로온도"].corr(p["제어출력"]), 3), round(p["제어출력"].corr(p["건조출력"]), 3))
# 온도-출력 -0.763/-0.781/-0.605 (방향 동일). 출력-건조: 전체 0.088 인데 야간 0.29 -> 섞으면 묻힘 (단 30쌍 중 최댓값을 고른 탐색 결과, 다중비교 미보정)
# corr 은 대칭(temp.corr(ctrl)==ctrl.corr(temp)) -> 원인 방향 정보 없음. 소입로는 피드백 제어라 순환으로 읽는 게 공정 지식
sx, sy = [1, 2, 3, 5, 6, 7], [10, 9, 8, 20, 19, 18]  # 심슨의 역설 설명용 손 데이터 (이 데이터엔 뒤집히는 짝 0개)
print(np.corrcoef(sx[:3], sy[:3])[0, 1], round(np.corrcoef(sx, sy)[0, 1], 3))  # -> -1.0 0.853

fig, axes = plt.subplots(1, 3, figsize=(17, 5))
for ax, kw, t in ((axes[0], {}, "vmin/vmax 없음: -0.74 가 최진색, 약한 칸도 물듦"),
                  (axes[1], {"vmin": -1, "vmax": 1}, "vmin=-1, vmax=1: 상관계수 원래 자")):
    im = ax.imshow(cm.values, cmap="coolwarm", **kw)
    ax.set_xticks(range(5), cols, rotation=30, ha="right")
    ax.set_yticks(range(5), cols)
    for i in range(5):
        for j in range(5):
            ax.text(j, i, f"{cm.iloc[i, j]:.2f}", ha="center", va="center", fontsize=8)  # text(x=열 j, y=행 i)
    fig.colorbar(im, ax=ax)
    ax.set_title(t, fontsize=10)
axes[2].scatter(sx[:3], sy[:3], s=100, label="A (r=-1)")
axes[2].scatter(sx[3:], sy[3:], s=100, label="B (r=-1)")
axes[2].plot([1, 7], [10, 18], color="gray", label="참고선(두 점 연결), 합치면 r=+0.853")
axes[2].set_title("심슨의 역설 (손 데이터)")
axes[2].legend()
fig.tight_layout()
fig.savefig(OUT / "10_상관_히트맵.png", dpi=110)
plt.close(fig)


# %% [6] 리포트 한 장 + 함정5 tight_layout (겹침을 bbox 로 계량)
def count_clash(fig):
    fig.canvas.draw()
    boxes = [(n, t.get_window_extent()) for n, ax in enumerate(fig.axes) for t in (ax.title, ax.xaxis.label)]
    return sum(a[1].overlaps(b[1]) for i, a in enumerate(boxes) for b in boxes[i + 1:] if a[0] != b[0])


fig, axes = plt.subplots(2, 2, figsize=(12, 8.5))
axes[0, 0].hist(temp, bins=17, edgecolor="white")
for x in (855.3, 866.0):
    axes[0, 0].axvline(x, color="red", ls="--", lw=1.2)
axes[0, 0].set(title="소입로온도 분포 (점선 밖 12줄 = 이상 전부)", xlabel="소입로온도(℃)", ylabel="줄 수")
axes[0, 1].bar(lines, ratio, color="tab:orange")
axes[0, 1].set(title="라인별 이상 비율 (7/3/2건)", xlabel="라인", ylabel="%", ylim=(0, 9))
axes[1, 0].boxplot([df.loc[df["라인"] == n, "제어출력"] for n in lines], tick_labels=lines, patch_artist=True)
axes[1, 0].set(title="라인별 제어출력", xlabel="라인", ylabel="제어출력(%)")
for name, c, s in (("정상", "tab:blue", 16), ("이상", "crimson", 60)):
    p = df[df["판정"] == name]
    axes[1, 1].scatter(p["소입로온도"], p["제어출력"], s=s, alpha=0.5, color=c, label=name)
axes[1, 1].set(title="온도-제어출력 (r=-0.736, 이상은 전부 포화 구간 / 역은 아님)", xlabel="소입로온도(℃)", ylabel="제어출력(%)")
axes[1, 1].legend()
fig.suptitle("열처리 설비 상태 리포트 - 297줄 / 이상 12건(4.0%)")
before = count_clash(fig)
fig.tight_layout()  # 모든 텍스트를 단 뒤, savefig/show 직전에
print(before, count_clash(fig))  # -> 2 0  (글꼴/figsize 에 따라 달라짐, 0 이 되면 OK)
fig.savefig(OUT / "10_시각화리포트.png", dpi=120)
plt.close(fig)
b = df[df["판정"] == "이상"]
print(int((b["제어출력"] >= 90).sum()), int((b["제어출력"] <= 10).sum()))  # -> 9 3  이상은 전부 포화 구간
n_ok = df[df["판정"] == "정상"]
print(int((n_ok["제어출력"] >= 90).sum()))  # -> 66  역은 성립 X: 출력>=90 으로 판정하면 정확도 9/75

# %% [7] seaborn - 짧아지지만 함정은 그대로
import seaborn as sns

sns.set_theme(style="whitegrid")
print(plt.rcParams["font.family"])  # -> ['sans-serif']  set_theme 이 한글 폰트를 초기화 -> 뒤에서 재설정 (또는 set_theme(font=...))
plt.rcParams["font.family"] = "Malgun Gothic"
plt.rcParams["axes.unicode_minus"] = False

fig, axes = plt.subplots(1, 3, figsize=(17, 4.8))
sns.histplot(data=df, x="소입로온도", bins=17, kde=True, stat="density", ax=axes[0])  # stat 기본은 count -> KDE 도 count 스케일
ky = axes[0].lines[0].get_ydata()
h = temp.std() * len(temp) ** -0.2  # seaborn(scipy gaussian_kde) 기본 = Scott 규칙
print(round(ky.max(), 4), round(kde_curve(temp.values, 0.5)[1].max(), 4), round(h, 3),
      round(kde_curve(temp.values, h)[1].max(), 4))  # -> 0.3259 0.3637 0.64 0.3259  Scott 로 직접 계산하면 seaborn 과 일치
axes[0].set_title("histplot kde=True (밴드폭이 코드에 안 보임)")
with warnings.catch_warnings():  # seaborn 0.13.2 내부가 mpl 3.11 에서 deprecated 된 vert= 사용 (mpl 3.13 에서 제거 -> 그땐 seaborn 업그레이드 필요)
    warnings.filterwarnings("ignore", message="vert: bool", category=DeprecationWarning)
    sns.boxplot(data=df, x="라인", y="세정기", order=lines, ax=axes[1])  # order 로 순서 고정
sns.heatmap(cm, annot=True, fmt=".2f", cmap="coolwarm", vmin=-1, vmax=1, ax=axes[2])  # vmin/vmax 는 여기서도 직접
axes[2].set_title(f"heatmap annot (글자 {len(axes[2].texts)}개)")
fig.tight_layout()
plt.close(fig)

g = sns.pairplot(df, vars=cols, hue="판정", diag_kind="hist", height=1.6)  # 25칸, 판정은 hue 로만 들어감
g.figure.subplots_adjust(top=0.93)  # pairplot 은 자기 figure -> suptitle 자리 먼저 확보
g.figure.suptitle("pairplot: 선형 띠는 온도-제어출력 한 쌍뿐")
plt.close("all")
# 정리: 탐색은 seaborn, 보고용 한 장은 matplotlib 으로 세부(점 크기, 기준선, 주석) 조정
