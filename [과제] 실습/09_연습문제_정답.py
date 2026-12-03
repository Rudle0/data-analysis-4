"""09 연습문제 정답 - 09_연습문제.py 의 정답과 해설"""
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

DATA = Path(__file__).resolve().parent.parent / "data"
OUT = Path(__file__).resolve().parent.parent / "outputs" / "복습_ADP"
OUT.mkdir(parents=True, exist_ok=True)
plt.rcParams["font.family"] = "Malgun Gothic"
plt.rcParams["axes.unicode_minus"] = False

df = pd.read_csv(DATA / "17_열처리.csv", encoding="utf-8-sig")
proc = pd.read_csv(DATA / "17_열처리_공정.csv", encoding="utf-8-sig")

# ---- 문제 1 ----
fig, ax = plt.subplots()
for name in ("로트C", "로트B"):  # 09:00 이 없는 로트C 를 먼저
    g = df[df["배치"] == name]
    ax.plot(g["측정시각"], g["온도"], marker="o", label=name)
ax.set(title="로트C 먼저 그리면 09:00 이 맨 뒤로", ylabel="온도(℃)")
ax.legend()
ax.tick_params(axis="x", rotation=45)
fig.canvas.draw()  # 그려야 눈금 글자가 채워짐
labels = [t.get_text() for t in ax.get_xticklabels()]
print("첫 눈금:", labels[0])
print("마지막 눈금:", labels[-1])
print("눈금 개수:", len(labels))
fig.tight_layout()
fig.savefig(OUT / "09_연습_1.png", dpi=110)
plt.close(fig)
# 해설: 글자(문자열) x축은 시간 순이 아니라 '처음 등장한 순서'로 놓입니다. 로트C 에 없는 09:00 은 로트B 를 그릴 때
#       처음 나와서 맨 뒤에 붙습니다. 경고도 없으니, 모든 시각을 가진 로트를 먼저 그리는 습관을 들이세요.

# ---- 문제 2 ----
cp_mean = df.groupby("배치")["CP값"].mean()
fig, ax = plt.subplots()
ax.bar(cp_mean.index, cp_mean.values)
ax.set(title="배치별 평균 CP값 (0 기준)", ylabel="CP값")
print("막대 개수:", len(ax.patches))
print("막대 높이:", [round(float(p.get_height()), 3) for p in ax.patches])
print("y축 아래 끝:", ax.get_ylim()[0])
fig.savefig(OUT / "09_연습_2.png", dpi=110)
plt.close(fig)
# 해설: 막대는 길이로 크기를 비교하므로 y축이 0 에서 시작해야 합니다(bar 기본값이 0).
#       set_ylim(0.44, ...) 처럼 자르면 아주 작은 차이가 몇 배로 부풀려 보입니다.

# ---- 문제 3 ----
fig, ax = plt.subplots()
counts, edges, _ = ax.hist(df["OP값"], bins=5, edgecolor="white")
ax.set(title="OP값 분포 (bins=5)", xlabel="OP값(%)", ylabel="개수")
print("구간별 개수:", counts.astype(int).tolist())
print("경계 개수:", len(edges))
print("경계:", edges.round(1).tolist())
fig.savefig(OUT / "09_연습_3.png", dpi=110)
plt.close(fig)
# 해설: bins=5 는 '구간 폭'이 아니라 '구간 개수'입니다. 구간 5개를 나누려면 경계(칸막이)는 양 끝 포함 6개가 필요합니다.
#       hist 는 (개수, 경계, 막대) 3개를 돌려주므로 counts, edges, _ 처럼 3개로 받아야 합니다.

# ---- 문제 4 ----
fig, ax = plt.subplots()
ax.scatter(df["온도"], df["OP값"], alpha=0.6)
ax.axhline(10, color="red", ls="--")
ax.set(title="온도-OP값 (점선: OP 10%)", xlabel="온도(℃)", ylabel="OP값(%)")
print("점 개수:", len(ax.collections[0].get_offsets()))
print("기준선(OP 10) 이하 점 수:", int((df["OP값"] <= 10).sum()))
print("상관계수:", round(df["온도"].corr(df["OP값"]), 3))
fig.savefig(OUT / "09_연습_4.png", dpi=110)
plt.close(fig)
# 해설: 그림에서 "점선 아래 점이 하나쯤?" 하고 눈으로 세지 말고 조건식 합계로 세서 그림과 맞춰 봅니다.
#       상관계수 -0.783 은 '온도가 높을수록 OP 가 낮다'는 같이 움직임일 뿐, 어느 쪽이 원인인지는 알려 주지 않습니다.

# ---- 문제 5 ----
before = proc["세정기"].dropna()
after = proc["세정기"].fillna(proc["세정기"].mean())
fig, axes = plt.subplots(1, 2, figsize=(10, 4), sharex=True, sharey=True)
for ax, s, t in ((axes[0], before, "결측 제외(dropna)"), (axes[1], after, "평균대치(fillna)")):
    cnt, _, _ = ax.hist(s, bins=10)
    ax.set(title=f"세정기 - {t}", xlabel="세정기", ylabel="개수")
    print(f"{t} 구간별 개수:", cnt.astype(int).tolist())
print("평균:", round(before.mean(), 2), round(after.mean(), 2))
print("표준편차:", round(before.std(), 2), round(after.std(), 2))
fig.tight_layout()
fig.savefig(OUT / "09_연습_5.png", dpi=110)
plt.close(fig)
# 해설: 빈 칸 5개가 모두 평균값 하나로 채워져 평균이 든 구간만 15 -> 20 으로 솟고, 평균은 그대로인데 표준편차(퍼진 정도)는 줄어듭니다.
#       전처리 뒤에는 이렇게 전/후 분포를 그려서 데이터 모양이 바뀌지 않았는지 꼭 확인하세요.
