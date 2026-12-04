"""10 연습문제 - 10_시각화_리포트.py 복습 (5문제)
푸는 법: 각 문제 아래 '# 여기에 작성' 자리에 코드를 쓰고 실행하세요.
        그래프를 그린 뒤 확인용 print 출력이 '예상 출력'과 같으면 정답입니다. 정답 코드는 10_연습문제_정답.py
"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

DATA = Path(__file__).resolve().parent.parent / "data"
OUT = Path(__file__).resolve().parent / "outputs"  # 그림 저장 폴더
OUT.mkdir(parents=True, exist_ok=True)
plt.rcParams["font.family"] = "Malgun Gothic"  # 한글 글꼴
plt.rcParams["axes.unicode_minus"] = False  # 마이너스(-) 기호 깨짐 방지

df = pd.read_csv(DATA / "18_열처리.csv", encoding="utf-8-sig")
# df 열: 라인(주간/야간/특근, 글자), 소입로온도, 제어출력(%), 건조출력, 세정기, CP값, 판정(정상/이상, 글자) - 297행, 빈 칸 없음
lines = ["주간", "야간", "특근"]  # 그림에 쓸 라인 순서

# 공통: 그래프는 fig, ax = plt.subplots() 로 만들고, fig.savefig(OUT / "10_연습_문제번호.png") 로 저장한 뒤
#       plt.close(fig) 로 닫으세요. (plt.show() 는 쓰지 않습니다)

# =====================================================================
# 문제 1. bins 를 바꾸면 모양이 바뀐다  (★☆☆)
# ---------------------------------------------------------------------
# 상황: 히스토그램은 bins(구간 개수)에 따라 모양이 달라집니다. 같은 건조출력을 두 가지 bins 로 그려 봅니다.
# 할 일: ① fig, axes = plt.subplots(1, 2) 로 두 칸을 만들고, 왼쪽에 bins=6, 오른쪽에 bins=24 로
#           건조출력 히스토그램을 그리세요.
#        ② 확인용으로 bins=6 의 구간별 개수(정수 리스트)와, bins=24 에서 개수가 0 인 빈 구간 수를 출력하세요.
#        ③ OUT / "10_연습_1.png" 로 저장하세요.
# 예상 출력:
#   bins=6 구간별 개수: [5, 3, 26, 156, 95, 12]
#   bins=24 빈 구간 수: 4
# =====================================================================
print("=" * 50)
print("[문제 1]")
fig, axes = plt.subplots(1, 2)
c6, _, _ = axes[0].hist(df["건조출력"], bins=6)
c24, _, _ = axes[1].hist(df["건조출력"], bins=24)
print(f"bins=6 구간별 개수: {c6.astype(int).tolist()}")
print(f"bins=24 빈 구간 수: {(c24 == 0).sum()}")
fig.savefig(OUT / "10_연습_1.png")
plt.close(fig)



# =====================================================================
# 문제 2. value_counts 는 '많은 순' -> reindex 로 순서 고정  (★☆☆)
# ---------------------------------------------------------------------
# 상황: 건조출력이 25 이상인 줄을 라인별로 세어 막대로 그립니다. value_counts 는 많은 순으로 정렬해서
#       주간/야간/특근 순서가 뒤죽박죽이 됩니다.
# 할 일: ① 건조출력 >= 25 인 줄만 골라 라인별 개수를 세고, value_counts 결과의 순서를 출력하세요.
#        ② reindex(lines) 로 주간/야간/특근 순서로 바꾼 뒤 막대그래프를 그리세요.
#        ③ 확인용으로 x축 눈금 글자와 막대 높이(정수)를 출력하세요.
#        ④ OUT / "10_연습_2.png" 로 저장하세요.
# 예상 출력:
#   value_counts 순서: ['야간', '특근', '주간']
#   x축 눈금: ['주간', '야간', '특근']
#   막대 높이: [5, 16, 9]
# =====================================================================
print("=" * 50)
print("[문제 2]")
high = df[df["건조출력"] >= 25]
vc = high["라인"].value_counts()
print(f"value_counts 순서: {vc.index.tolist()}")
vc = vc.reindex(lines)
fig, ax = plt.subplots()
ax.bar(vc.index, vc.values)
print(f"x축 눈금: {[t.get_text() for t in ax.get_xticklabels()]}")
print(f"막대 높이: {[int(p.get_height()) for p in ax.patches]}")
fig.savefig(OUT / "10_연습_2.png")
plt.close(fig)



# =====================================================================
# 문제 3. 박스플롯 수염 끝은 '울타리 안의 실제 값'  (★★☆)
# ---------------------------------------------------------------------
# 상황: 박스플롯(상자그림)의 수염은 울타리(fence) 값까지 그어지는 게 아니라, 울타리 안쪽에 있는
#       실제 데이터 중 가장 먼 값에서 끝납니다. 울타리 = Q1 - 1.5*IQR, Q3 + 1.5*IQR (IQR = Q3 - Q1)
# 할 일: ① 세정기의 Q1(25%), Q3(75%)으로 아래/위 울타리를 계산해 소수 둘째 자리로 출력하세요.
#        ② 세정기 박스플롯을 그리세요. (눈금 이름 "세정기")
#        ③ 확인용으로 그림의 수염 끝 두 값과 이상점(울타리 밖 점) 개수를 출력하세요.
#        ④ OUT / "10_연습_3.png" 로 저장하세요.
# 예상 출력:
#   울타리: 63.05 70.65
#   수염 끝: [63.2, 70.5]
#   이상점 수: 14
# =====================================================================
print("=" * 50)
print("[문제 3]")
s = df["세정기"]
q1, q3 = s.quantile([0.25, 0.75])
iqr = q3 - q1
print(f"울타리: {q1 - 1.5 * iqr:.2f} {q3 + 1.5 * iqr:.2f}")
fig, ax = plt.subplots()
box = ax.boxplot([s.values], tick_labels=["세정기"])
print(f"수염 끝: {[float(w.get_ydata()[1]) for w in box['whiskers']]}")
print(f"이상점 수: {len(box['fliers'][0].get_ydata())}")
fig.savefig(OUT / "10_연습_3.png")
plt.close(fig)



# =====================================================================
# 문제 4. 크기가 다른 두 집단은 density 로 겹친다  (★★☆)
# ---------------------------------------------------------------------
# 상황: 판정이 정상인 줄은 285개, 이상인 줄은 12개입니다. 개수 그대로 겹치면 이상 막대는 바닥에 붙어 안 보입니다.
#       density=True(밀도: 넓이 합이 1 이 되도록 높이를 맞춤)를 쓰면 크기가 달라도 모양을 비교할 수 있습니다.
# 할 일: ① 정상/이상 각각의 제어출력을 고르고, 전체 제어출력으로 구간 경계 edges(bins=10)를 만드세요.
#        ② 두 집단 히스토그램을 같은 edges, density=True, alpha=0.6 으로 한 ax 에 겹쳐 그리고 범례를 다세요.
#        ③ 확인용으로 두 집단 줄 수, 경계 개수, 각 히스토그램의 넓이 합(높이 x 구간 폭의 합, 소수 여섯째 자리)을 출력하세요.
#        ④ OUT / "10_연습_4.png" 로 저장하세요.
# 예상 출력:
#   줄 수: 285 12
#   경계 개수: 11
#   넓이 합: 1.0 1.0
# =====================================================================
print("=" * 50)
print("[문제 4]")
normal = df.loc[df["판정"] == "정상", "제어출력"]
abnormal = df.loc[df["판정"] == "이상", "제어출력"]
edges = np.histogram_bin_edges(df["제어출력"], bins=10)
fig, ax = plt.subplots()
cn, _, _ = ax.hist(normal, bins=edges, density=True, alpha=0.6, label="정상")
ca, _, _ = ax.hist(abnormal, bins=edges, density=True, alpha=0.6, label="이상")
ax.legend()
print(f"줄 수: {len(normal)} {len(abnormal)}")
print(f"경계 개수: {len(edges)}")
print(f"넓이 합: {round(float((cn * np.diff(edges)).sum()), 6)} {round(float((ca * np.diff(edges)).sum()), 6)}")
fig.savefig(OUT / "10_연습_4.png")
plt.close(fig)



# =====================================================================
# 문제 5. 상관 히트맵 - 빠진 열 확인 + 색 범위 고정  (★★☆)
# ---------------------------------------------------------------------
# 상황: df.corr(numeric_only=True) 는 숫자 열끼리만 상관계수를 계산하고, 글자 열은 말없이 뺍니다.
#       히트맵(색으로 칠한 표)은 vmin=-1, vmax=1 로 색 범위를 고정해야 상관계수 크기를 제대로 읽을 수 있습니다.
# 할 일: ① cm = df.corr(numeric_only=True) 를 만들고, 빠진 열 이름 목록과 표 크기를 출력하세요.
#        ② ax.imshow 로 히트맵을 그리세요 (cmap="coolwarm", vmin=-1, vmax=1). x/y 눈금에 열 이름을 달고 컬러바를 붙이세요.
#        ③ 확인용으로 색 범위와 소입로온도-제어출력 상관계수(소수 셋째 자리)를 출력하세요.
#        ④ OUT / "10_연습_5.png" 로 저장하세요.
# 예상 출력:
#   빠진 열: ['라인', '판정']
#   표 크기: (5, 5)
#   색 범위: [-1.0, 1.0]
#   소입로온도-제어출력: -0.736
# =====================================================================
print("=" * 50)
print("[문제 5]")
cm = df.corr(numeric_only=True)
print(f"빠진 열: {[c for c in df.columns if c not in cm.columns]}")
print(f"표 크기: {cm.shape}")
fig, ax = plt.subplots()
im = ax.imshow(cm.values, cmap="coolwarm", vmin=-1, vmax=1)
ax.set_xticks(range(len(cm.columns)), cm.columns)
ax.set_yticks(range(len(cm.columns)), cm.columns)
fig.colorbar(im, ax=ax)
print(f"색 범위: {[float(v) for v in im.get_clim()]}")
print(f"소입로온도-제어출력: {cm.loc['소입로온도', '제어출력']:.3f}")
fig.savefig(OUT / "10_연습_5.png")
plt.close(fig)


