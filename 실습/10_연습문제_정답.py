"""10 연습문제 정답 - 10_연습문제.py 의 정답과 해설"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

DATA = Path(__file__).resolve().parent.parent / "data"
OUT = Path(__file__).resolve().parent.parent / "outputs" / "복습_ADP"
OUT.mkdir(parents=True, exist_ok=True)
plt.rcParams["font.family"] = "Malgun Gothic"
plt.rcParams["axes.unicode_minus"] = False

df = pd.read_csv(DATA / "18_열처리.csv", encoding="utf-8-sig")
lines = ["주간", "야간", "특근"]

# ---- 문제 1 ----
fig, axes = plt.subplots(1, 2, figsize=(10, 4))
c6, _, _ = axes[0].hist(df["건조출력"], bins=6, edgecolor="white")
c24, _, _ = axes[1].hist(df["건조출력"], bins=24, edgecolor="white")
axes[0].set(title="건조출력 bins=6", xlabel="건조출력", ylabel="개수")
axes[1].set(title="건조출력 bins=24", xlabel="건조출력", ylabel="개수")
print("bins=6 구간별 개수:", c6.astype(int).tolist())
print("bins=24 빈 구간 수:", int((c24 == 0).sum()))
fig.tight_layout()
fig.savefig(OUT / "10_연습_1.png", dpi=110)
plt.close(fig)
# 해설: 같은 데이터인데 bins=6 은 매끈한 산 하나, bins=24 는 빈 구간(이빨 빠진 곳)이 4개 생깁니다.
#       bins 하나만 보고 판단하지 말고, 2~3개 값으로 그려서 공통으로 보이는 모양만 믿으세요.

# ---- 문제 2 ----
high = df[df["건조출력"] >= 25]
vc = high["라인"].value_counts()
print("value_counts 순서:", vc.index.tolist())
vc = vc.reindex(lines)
fig, ax = plt.subplots()
ax.bar(vc.index, vc.values)
ax.set(title="건조출력 25 이상인 줄 수 (라인 순서 고정)", xlabel="라인", ylabel="줄 수")
print("x축 눈금:", [t.get_text() for t in ax.get_xticklabels()])
print("막대 높이:", [int(p.get_height()) for p in ax.patches])
fig.savefig(OUT / "10_연습_2.png", dpi=110)
plt.close(fig)
# 해설: value_counts 는 '많은 순'으로 줄을 세우므로 조건이 바뀔 때마다 막대 순서도 바뀝니다.
#       reindex(원하는 순서) 로 고정해야 여러 그림을 나란히 놓고 비교할 수 있습니다.

# ---- 문제 3 ----
s = df["세정기"]
q1, q3 = s.quantile([0.25, 0.75])
lo, hi = q1 - 1.5 * (q3 - q1), q3 + 1.5 * (q3 - q1)
fig, ax = plt.subplots()
box = ax.boxplot([s.values], tick_labels=["세정기"])
ax.set(title="세정기 박스플롯", ylabel="세정기")
print("울타리:", round(lo, 2), round(hi, 2))
print("수염 끝:", [float(w.get_ydata()[1]) for w in box["whiskers"]])
print("이상점 수:", len(box["fliers"][0].get_ydata()))
fig.savefig(OUT / "10_연습_3.png", dpi=110)
plt.close(fig)
# 해설: 수염 끝은 울타리(Q1-1.5IQR, Q3+1.5IQR) 값 자체가 아니라, 울타리 안쪽에 있는 '실제 데이터 중 가장 먼 값'입니다.
#       그래서 63.05 가 아니라 63.2, 70.65 가 아니라 70.5 에서 끝납니다. (mpl 3.9+ 는 labels= 대신 tick_labels=)

# ---- 문제 4 ----
normal = df.loc[df["판정"] == "정상", "제어출력"]
bad = df.loc[df["판정"] == "이상", "제어출력"]
edges = np.histogram_bin_edges(df["제어출력"], bins=10)
fig, ax = plt.subplots()
cn, _, _ = ax.hist(normal, bins=edges, density=True, alpha=0.6, label=f"정상 {len(normal)}")
cb, _, _ = ax.hist(bad, bins=edges, density=True, alpha=0.6, label=f"이상 {len(bad)}")
ax.set(title="판정별 제어출력 (density 로 겹치기)", xlabel="제어출력(%)", ylabel="밀도")
ax.legend()
print("줄 수:", len(normal), len(bad))
print("경계 개수:", len(edges))
print("넓이 합:", round(float((cn * np.diff(edges)).sum()), 6), round(float((cb * np.diff(edges)).sum()), 6))
fig.savefig(OUT / "10_연습_4.png", dpi=110)
plt.close(fig)
# 해설: 285줄과 12줄을 개수로 겹치면 이상 막대는 바닥에 붙어 안 보입니다. density=True 는 각 집단의 넓이 합을 1 로 맞춰
#       크기가 달라도 '모양'을 비교하게 해 줍니다. 두 집단이 같은 경계(edges)를 써야 막대 폭이 같습니다.

# ---- 문제 5 ----
cm = df.corr(numeric_only=True)
fig, ax = plt.subplots(figsize=(6, 5))
im = ax.imshow(cm.values, cmap="coolwarm", vmin=-1, vmax=1)
ax.set_xticks(range(len(cm.columns)), cm.columns, rotation=30, ha="right")
ax.set_yticks(range(len(cm.columns)), cm.columns)
fig.colorbar(im, ax=ax)
ax.set_title("상관 히트맵 (vmin=-1, vmax=1)")
print("빠진 열:", [c for c in df.columns if c not in cm.columns])
print("표 크기:", cm.shape)
print("색 범위:", [float(v) for v in im.get_clim()])
print("소입로온도-제어출력:", round(cm.loc["소입로온도", "제어출력"], 3))
fig.tight_layout()
fig.savefig(OUT / "10_연습_5.png", dpi=110)
plt.close(fig)
# 해설: numeric_only=True 는 글자 열(라인, 판정)을 경고 없이 빼 버립니다. 가장 궁금한 '판정'이 빠졌는지 꼭 확인하세요.
#       vmin/vmax 를 안 주면 표 안의 최솟값(-0.74)이 가장 진한 색이 되어 약한 상관도 강해 보입니다.
