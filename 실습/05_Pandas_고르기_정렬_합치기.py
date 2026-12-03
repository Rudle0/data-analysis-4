"""05 Pandas 고르기·정렬·합치기 - ADP 복습
- loc 은 라벨(끝 포함), iloc 은 위치(끝 제외). 필터 뒤 인덱스는 따라온다 -> 첫 행은 iloc[0]
- NaN 은 모든 비교에서 False: (x>a) + (x<=a) != n, ~(x>a) 에는 NaN 행이 들어간다
- 정렬: NaN 은 기본 맨 뒤(tail 로 최댓값 찾기 금지), 동점 순서는 kind="stable" 로 고정
- merge 뒤엔 행 수부터: how / indicator / validate, NaN 이 생기면 int64 -> float64
- 8개 함정 중 에러가 나는 건 and/괄호 하나뿐. 나머지는 조용히 행 수·값만 바뀐다
"""

from pathlib import Path

import pandas as pd

DATA = Path(__file__).resolve().parent.parent / "data"
OUT = Path(__file__).resolve().parent.parent / "outputs" / "복습_ADP"
OUT.mkdir(parents=True, exist_ok=True)

shot = pd.read_csv(DATA / "13_diecasting_shot.csv", encoding="utf-8-sig")  # 200x8, NaN 70 = 같은 14행 x 숫자 5열
master = pd.read_csv(DATA / "13_diecasting_master.csv", encoding="utf-8-sig")  # 설비 대장 5x5 (설비당 1행)
small = pd.read_csv(DATA / "13_diecasting_small.csv", encoding="utf-8-sig")  # 30x8, NaN 0
print(set(shot["설비ID"]) - set(master["설비ID"]), set(master["설비ID"]) - set(shot["설비ID"]))  # -> {'DIE-C-01'} {'DIE-D-01'}

# %% [1] loc vs iloc - 끝 포함 여부 (함정 1)
print(len(small.loc[0:5]), len(small.iloc[0:5]))  # -> 6 5
print(small.loc[10:14, ["설비ID", "형체력", "품질등급"]].equals(small.iloc[10:15, [1, 6, 7]]))  # -> True
print(small.loc[0].dtype)  # -> object  (혼합 dtype 행을 꺼내면 object Series -> .mean() 불가)
for bad_call in (lambda: small.iloc[0, "형체력"], lambda: small.loc[0, 2], lambda: small.iloc[100]):
    try:
        bad_call()
    except Exception as e:
        print(type(e).__name__)  # -> ValueError / KeyError / IndexError  (KeyError=라벨, IndexError=위치)

# %% [2] 필터 뒤 인덱스는 유지된다 (함정 2)
bad = small[small["품질등급"] == "불량"]
print(bad.index.tolist(), bad.iloc[0]["샷"], 0 in bad.index)  # -> [4, 9, 14, 19, 24, 29] 5 False  (bad.loc[0] 은 KeyError)
print(bad.reset_index().columns[0], bad.reset_index(drop=True).index[:3].tolist())  # drop 안 하면 'index' 열이 생김
byid = small.set_index("설비ID")  # 중복 라벨 허용 -> loc 이 여러 행 반환
print(byid.loc["DIE-C-01", "형체력"].agg(["size", "mean"]).round(2).tolist())  # -> [9.0, 262.89]

# %% [3] 불리언 마스크와 NaN (가장 조용한 함정)
f = shot["형체력"]
print((f > 300).sum(), (f <= 300).sum(), f.isna().sum())  # -> 80 106 14  (80+106=186 != 200)
print((~(f > 300)).sum())  # -> 120  ~ 는 NaN 14행을 반대쪽에 넣는다. "<=300" 과 "not >300" 은 다른 질문
part = shot.loc[f > 300]
part["형체력"] = 0.0  # pandas 3 Copy-on-Write: 원본 불변 + 경고 없음 (pandas 2 는 SettingWithCopyWarning)
print(shot.loc[f > 300, "형체력"].iloc[0])  # -> 363.0

# %% [4] 조건 결합 - and / 괄호 누락 (함정 3, 유일하게 에러)
cyc = shot["사이클타임"]
try:
    shot[(f > 350) and (cyc > 30)]
except ValueError as e:
    print("and ->", str(e).split(".")[0])  # The truth value of a Series is ambiguous
try:
    shot[f > 350 & cyc > 30]  # & 가 > 보다 먼저: f > (350 & cyc) > 30
except TypeError:
    print("괄호 누락 -> TypeError (메시지에 rand_)")  # float 열 기준. int 열이면 연쇄비교로 ValueError
both = (f > 350) & (cyc > 30)
print(both.sum(), cyc.between(20, 21).sum(), cyc.between(20, 21, inclusive="neither").sum())  # -> 77 70 64  between 기본은 양끝 포함
print((~shot["설비ID"].isin(master["설비ID"])).sum())  # -> 15  merge 전에 '짝 없는 행' 수를 미리 세어 둔다
print(shot["설비ID"].str.split("-").str[1].value_counts().to_dict())  # -> {'A': 111, 'B': 74, 'C': 15}
limit = 370  # query: 문자열 안은 and/or/in, 외부 변수는 @, 공백 열 이름은 백틱
print(shot.query("형체력 > 350 and 사이클타임 > 30").equals(shot[both]), len(shot.query("형체력 > @limit")))  # -> True 38
print(len(shot.rename(columns={"사이클타임": "사이클 타임"}).query("`사이클 타임` < 21")))  # -> 64  (백틱 없으면 SyntaxError)

# %% [5] 정렬 - NaN 위치, 동점 안정성, 상위 N (함정 4)
print(shot.sort_values("형체력")["형체력"].tail(1).tolist(), f.max())  # -> [nan] 384.0  최댓값은 max/nlargest 로
print(shot.sort_values("형체력", na_position="first")["샷"].head(3).tolist())  # -> [95, 96, 97]
print(shot.sort_values("품질등급")["샷"].head(4).tolist())  # -> [200, 199, 181, 183]  기본 quicksort: 동점 순서 비보장
print(shot.sort_values("품질등급", kind="stable")["샷"].head(4).tolist())  # -> [181, 182, 183, 184]  재현이 필요하면 stable
print(shot.nlargest(5, "형체력")["샷"].tolist(), len(shot.nlargest(5, "형체력", keep="all")))  # -> [172, 163, 167, 169, 170] 6
# 382.0 이 5행 동점 -> keep='all' 은 6행. 문자열 오름차순은 사전순(불량<양품<주의), 의미 순서는 ordered Categorical 로

# %% [실습 2] 불량 & 두께>15 정렬표 - 검산 후 index=False 저장
only_bad = shot[shot["품질등급"] == "불량"]
t = only_bad["비스킷두께"]
report = only_bad[t > 15].sort_values("비스킷두께", ascending=False, kind="stable")
print(len(report), (t <= 15).sum(), t.isna().sum(), (~(t > 15)).sum())  # -> 8 9 3 12  (8+9+3=20 이지만 ~ 로 세면 8+12)
report.to_csv(OUT / "05_불량_정렬표.csv", index=False, encoding="utf-8-sig")
print(pd.read_csv(OUT / "05_불량_정렬표.csv", encoding="utf-8-sig").shape)  # -> (8, 8)  index 저장 시 (8, 9) + 'Unnamed: 0'

# %% [6] merge - how 별 행 수와 dtype (함정 5, 6)
for how in ["inner", "left", "right", "outer"]:
    m = shot.merge(master, on="설비ID", how=how)
    print(how, m.shape, m["도입연도"].dtype)  # -> 185/200/186/201, left·outer 는 NaN 때문에 도입연도 int64 -> float64
chk = shot.merge(master, on="설비ID", how="outer", indicator=True)
print(chk["_merge"].value_counts().to_dict())  # -> {'both': 185, 'left_only': 15, 'right_only': 1}
print(chk["샷"].dtype, chk["도입연도"].astype("Int64").dropna().unique().tolist())  # -> float64 [2018, 2019, 2020, 2021, 2024]
# NaN 섞인 float 열을 str 로 바꾸면 '2024.0' -> nullable Int64 로 복원. merge 기본 how 는 inner(짝 없는 행이 조용히 사라짐)

# %% [7] 키 중복 -> 행 폭증, validate 로 차단 (함정 7) / 키 이름·열 이름 충돌
dup = pd.concat([master, master.iloc[[0]].assign(담당반="4반")], ignore_index=True)
print(len(shot.merge(dup, on="설비ID")))  # -> 248  (185 + DIE-A-01 63행이 한 번 더)
try:
    shot.merge(dup, on="설비ID", validate="many_to_one")
except pd.errors.MergeError as e:
    print(str(e).splitlines()[0])  # -> Merge keys are not unique in right dataset; not a many-to-one merge
spec = master.rename(columns={"설비ID": "장비코드", "정격형체력": "형체력"})
m = shot.merge(spec, left_on="설비ID", right_on="장비코드", how="left", suffixes=("_측정", "_기준"))
print(m.shape, [c for c in m.columns if "형체력" in c])  # -> (200, 13) ['형체력_측정', '형체력_기준']  키 2개 다 남음, 기본 접미사 _x/_y

# %% [8] 보이지 않는 키 불일치 - 공백·대소문자 (함정 8)
dirty = pd.DataFrame({"설비ID": ["DIE-A-01 ", "DIE-A-02", "die-b-01", "DIE-B-02"], "샷수": [12, 9, 7, 5]})
for key in (dirty["설비ID"], dirty["설비ID"].str.strip(), dirty["설비ID"].str.strip().str.upper()):
    hit = dirty.assign(설비ID=key).merge(master, on="설비ID", how="left", indicator=True)["_merge"].eq("both")
    print(hit.sum(), end=" ")  # -> 2 3 4  repr() 로 키를 보고, left_only 가 0 이 될 때까지 다시 센다
print()

# %% [9] concat - 인덱스·열 정렬
print(pd.concat([small.iloc[:3], small.iloc[-2:]]).index.tolist())  # -> [0, 1, 2, 28, 29]  월별 파일 쌓을 땐 ignore_index=True
mixed = pd.concat([small.iloc[:2], small.iloc[:2].drop(columns=["형체력", "품질등급"])], ignore_index=True)
print(mixed.shape, mixed.isna().sum().sum())  # -> (4, 8) 4  열 불일치는 조용히 NaN, shape 로는 안 보임
print(pd.concat([small.iloc[:3][["샷"]], small.iloc[-3:][["형체력"]]], axis=1).shape)  # -> (6, 2)  axis=1 은 위치가 아니라 인덱스 정렬
joined = small.head(4).join(master.set_index("설비ID"), on="설비ID")  # join 기본 how='left' (merge 는 inner)
print(joined.equals(small.head(4).merge(master, on="설비ID", how="left")))  # -> True

# %% [실습 3] 정격 초과 점검표 + 3중 검산
full = shot.merge(master, on="설비ID", how="left", indicator=True, validate="many_to_one")
check = full[full["형체력"] > full["정격형체력"]].assign(초과량=lambda d: d["형체력"] - d["정격형체력"])
ranked = check.sort_values("초과량", ascending=False, kind="stable")
print(len(check), round((full["형체력"] / full["정격형체력"]).mean() * 100, 1))  # -> 74 103.1  (평균 103.1%: 두 열 단위가 같은지는 원자료 미확인)
print(full.nlargest(5, "형체력")["샷"].tolist(), ranked["샷"].head(5).tolist())  # -> [172, 163, 167, 169, 170] [172, 163, 169, 170, 142]
# 원값 상위 != 정격 대비 초과 상위: 샷 167 은 B 라인(정격 320) -> 대장을 붙여야 보이는 차이
vc = full["담당반"].value_counts(dropna=False)
print(vc.to_dict())  # -> {'1반': 111, '2반': 74, nan: 15}  기본 dropna=True 면 합 185
assert len(full) == len(shot)
assert (full["_merge"] == "left_only").sum() == (~shot["설비ID"].isin(master["설비ID"])).sum()
assert vc.sum() == len(full)
ranked.drop(columns="_merge").to_csv(OUT / "05_설비별_점검표.csv", index=False, encoding="utf-8-sig")
print(pd.read_csv(OUT / "05_설비별_점검표.csv", encoding="utf-8-sig").shape)  # -> (74, 13)
