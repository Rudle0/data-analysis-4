# =====================================================================
#  파이썬 고급 20문제 -- 신입 개발자가 받을 법한 작은 일
# =====================================================================
#  푸는 법)
#   1. TODO 아래에 코드를 쓰고 저장한 뒤, python-problems 폴더에서 돌립니다.
#        맥      python3 문제/03_고급_문제.py
#        윈도우  python 문제\03_고급_문제.py
#   2. 「이렇게 나오면 맞습니다」 칸과 글자 하나까지 같으면 맞습니다.
#      칸 안의 ( ) 줄은 설명입니다. 화면에는 안 나옵니다.
#   3. 함수 이름·인자·돌려줄 값 모양은 지문이 정합니다. 다른 변수 이름은 직접 지으세요.
#   4. 막히면 「★ 막히면」 에 적힌 문제를 다시 보세요. 처음 쓰는 도구가 있는
#      문제에만 힌트가 한 줄 있습니다.
#   5. 3-11·3-12 를 푼 뒤로는 돌릴 때마다 입력을 묻습니다. 칸의 값을 넣으세요.
# =====================================================================

import os

os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data"))
# 위 두 줄은 이미 써 뒀습니다. 지우지 마세요.
# data 폴더를 작업 폴더로 잡아 줍니다.
# 그래서 「받는 것)」 의 data/members.csv 는 코드에서 "members.csv" 로 엽니다.


def read_file(path, skip_na=False, encoding="utf-8"):
    """
    파일을 읽어서 readlines의 결과값(행 리스트)을 개행문자(\n)를 없애고 반환하는 함수
    skip_na: 빈 줄(\n)을 건너뛸지 여부
    """
    with open(path, "r", encoding=encoding) as f:
        if skip_na:
            lines = [line.replace("\n", "") for line in f.readlines() if line != "\n"]
        else:
            lines = [line.replace("\n", "") for line in f.readlines()]
    return lines


# =====================================================================
# [3-1] (1/20) 앱 로그 오류 요약
# =====================================================================
#  [요청] 어젯밤 앱 로그 정리 부탁해요. 수준별 건수와 가장 많이 난 경고·오류 문구,
#         형식이 깨진 줄만 보면 됩니다.
#
#  받는 것)  data/app.log (한 줄에 「날짜 시각 | 수준 | 문구」, 수준은 INFO·WARN·ERROR)
#  할 일)
#    1. read_log(path) -> (기록 목록 [(수준, 문구), ...], 깨진 줄 목록 [(줄번호, 원본), ...])
#    2. count_levels(records) -> {수준: 건수}
#    3. top_message(records, level) -> (그 수준에서 가장 많은 문구, 건수)
#    4. 수준별 건수, 깨진 줄, WARN·ERROR 마다 가장 많은 문구를 출력
#    -> 아래 화면처럼 6줄
#  규칙)  「|」 로 잘라 3칸이 아니면 깨진 줄 · 빈 줄은 건너뜀(깨진 줄 아님)
#         수준·문구·원본은 앞뒤 공백을 뗀다 · 줄번호는 첫 줄이 1번(빈 줄도 센다)
#         가장 많은 문구가 둘 이상이면 먼저 나온 것 · 읽기는 utf-8
#
#  ★ 막히면 2-7 을 다시 보세요.
#
print("=" * 60)
print("[3-1]")


def read_log(path):
    lines = read_file(path, skip_na=True)
    records, breaked = [], []
    for idx, line in enumerate(lines, start=1):
        splited = line.split(" | ")
        if len(splited) == 3:
            _, level, phrase = splited
            level, phrase = level.strip(), phrase.strip()
            records.append((level, phrase))
        else:
            breaked.append((idx, line))
    return records, breaked


def count_levels(records):
    level_counts = {}
    for record in records:
        level_counts[record[0]] = level_counts.get(record[0], 0) + 1
    return level_counts


def top_message(records, level):
    phrase_counts = {}
    for lvl, phrase in records:
        if lvl == level:
            phrase_counts[phrase] = phrase_counts.get(phrase, 0) + 1
    max_phrase, max_count = None, 0
    for phrase in phrase_counts:
        if max_count < phrase_counts[phrase]:
            max_phrase = phrase
            max_count = phrase_counts[phrase]
    return max_phrase, max_count


records, breaked = read_log("app.log")
level_counts = count_levels(records)
print(
    f"INFO {level_counts['INFO']}건 / "
    f"WARN {level_counts['WARN']}건 / "
    f"ERROR {level_counts['ERROR']}건"
)

# 형식이깨진 줄
print(f"형식이 깨진 줄 {len(breaked)}줄")
for idx, line in breaked:
    print(f"  {idx}번 줄: {line}")

# 가장 많은 WARN
max_phrase, max_count = top_message(records, "WARN")
print(f"가장 많은 WARN: {max_phrase} ({max_count}건)")

# 가장 많은 ERROR
max_phrase, max_count = top_message(records, "ERROR")
print(f"가장 많은 ERROR: {max_phrase} ({max_count}건)")
# ---------------------------------------------------------------------
# ^^ 여기까지 치고 실행 -- 이렇게 나오면 맞습니다
#    INFO 4건 / WARN 3건 / ERROR 6건
#    형식이 깨진 줄 2줄
#      6번 줄: 서버 응답이 느립니다
#      10번 줄: 2026-11-20 09:15:00 | ERROR 로그인 토큰 만료
#    가장 많은 WARN: 디스크 사용량 80% 넘음 (2건)
#    가장 많은 ERROR: 결제 승인 실패 (3건)
# ---------------------------------------------------------------------


# =====================================================================
# [3-2] (2/20) 모임 일정 메모를 CSV로
# =====================================================================
#  [요청] 총무 메모를 일정표 CSV 로 옮겨 주세요. 못 옮긴 줄은 이유와 함께 따로 남기고,
#         달마다 회비 합계도 알려 주세요.
#
#  받는 것)  data/schedule_memo.txt (한 줄에 「날짜 / 모임 / 장소 / 회비」)
#  할 일)
#    1. is_date(text) -> True/False. 2026-12-05 처럼 숫자 4자리-2자리-2자리 모양인가
#       (달력 검사는 안 한다. 2026-13-40 도 True)
#    2. parse_memo(path) -> (일정 목록 [[날짜, 모임, 장소, 회비(정수)], ...],
#                            오류 목록 [(줄번호, 사유, 원본), ...])
#    3. write_schedule(path, rows) -> 없음. 머리줄 「날짜,모임,장소,회비」 + 일정마다 한 줄
#    4. write_errors(path, errors) -> 없음. 오류마다 「줄번호: 사유: 원본」 한 줄
#    5. schedule.csv · schedule_errors.txt 에 쓰고, 건수와 달별 회비 합을 출력
#    6. 두 파일을 다시 열어 한 줄씩 출력
#    -> 아래 화면처럼 16줄
#  규칙)  빈 줄과 「#」 으로 시작하는 줄(주석)은 건너뜀 · 칸은 「/」 로 자르고 앞뒤 공백을 뗀다
#         검사 순서 칸 수(4칸) -> 날짜 -> 회비. 처음 걸린 사유 하나만(「칸 수」「날짜」「회비」)
#         회비 「무료」 는 0 · 그 밖에 숫자가 아니면 오류 · 달 = 날짜 앞 7글자, 처음 나온 순서
#         줄번호는 첫 줄이 1번(주석·빈 줄도 센다) · 원본은 앞뒤 공백을 뗀 줄
#         읽기·쓰기 모두 utf-8
#
#  ★ 막히면 2-14 를 다시 보세요.
#  ── 힌트 ── 줄 머리는 startswith 로 봅니다. 조건을 뒤집을 땐 not 입니다.
#
print("=" * 60)
print("[3-2]")


def is_date(text):
    if len(text) != 10:
        return False
    for i in range(10):
        if i in (4, 7):
            if text[i] != "-":
                return False
        else:
            if not text[i].isdecimal():
                return False
    return True


def parse_memo(path):
    todo_list, error_list = [], []
    lines = read_file(path, skip_na=False)
    for idx, line in enumerate(lines, start=1):
        # 빈 줄과 「#」 으로 시작하는 줄(주석)은 건너뜀
        if len(line) == 0 or line.startswith("#"):
            continue

        splited = line.split(" / ")
        # 검사 순서 칸 수(4칸) -> 날짜 -> 회비
        if len(splited) != 4:
            error_list.append((idx, "칸 수", line))
        else:
            date, meeting, place, fee = splited
            if not is_date(date):
                error_list.append((idx, "날짜", line))
            else:
                try:
                    fee = 0 if fee == "무료" else int(fee)
                    todo_list.append([date, meeting, place, fee])
                except:
                    error_list.append((idx, "회비", line))
    return todo_list, error_list


def write_schedule(path, rows):
    with open(path, "w", encoding="utf-8") as f:
        f.write("날짜,모임,장소,회비\n")
        for row in rows:
            date, meeting, place, fee = row
            f.write(f"{date},{meeting},{place},{fee}\n")


def write_errors(path, errors):
    with open(path, "w", encoding="utf-8") as f:
        f.write("날짜,모임,장소,회비\n")
        for error in errors:
            idx, reason, line = error
            f.write(f"{idx}: {reason}: {line}\n")


todo_list, error_list = parse_memo("schedule_memo.txt")
print(f"일정 {len(todo_list)}건 / 오류 {len(error_list)}건")

# 월별 회비 집계
monthly_fee = {}
for todo in todo_list:
    date, meeting, place, fee = todo
    month = date[:7]
    monthly_fee[month] = monthly_fee.get(month, 0) + fee
for month in monthly_fee:
    print(f"{month} 회비 {monthly_fee[month]:,}원")

# schedule.csv 쓰고 읽기
write_schedule("schedule.csv", todo_list)
lines = read_file("schedule.csv")
for line in lines:
    print(line.replace("\n", ""))

# schedule_errors.txt 쓰고 읽기
write_errors("schedule_errors.txt", error_list)
lines = read_file("schedule_errors.txt")
for line in lines:
    print(line.replace("\n", ""))
# ---------------------------------------------------------------------
# ^^ 여기까지 치고 실행 -- 이렇게 나오면 맞습니다
#    일정 6건 / 오류 5건
#    2026-11 회비 3,000원
#    2026-12 회비 30,000원
#    2027-01 회비 15,000원
#    날짜,모임,장소,회비
#    2026-11-29,등산 모임,북한산 입구,3000
#    2026-12-05,독서 모임,동네 카페,5000
#    2026-12-12,보드게임,역 앞 보드게임방,0
#    2026-12-27,송년회,한식 뷔페,25000
#    2027-01-03,신년 등산,관악산 입구,3000
#    2027-01-17,영화 모임,시내 극장,12000
#    5: 날짜: 2026.12.19 / 송년회 / 고기집 / 30000
#    7: 칸 수: 2026-12-20 / 사진 산책 / 무료
#    11: 칸 수: 1월 10일 / 독서 모임 / 동네 카페
#    13: 날짜: 2027-1-24 / 볼링 모임 / 역 앞 볼링장 / 8000
#    14: 회비: 2027-01-31 / 독서 모임 / 동네 카페 / 미정
#  (5~11째 줄은 schedule.csv, 12~16째 줄은 schedule_errors.txt 를 다시 읽어 찍은 것입니다)
# ---------------------------------------------------------------------


# =====================================================================
# [3-3] (3/20) 회원 명단 정제
# =====================================================================
#  [요청] 회원 명단을 깨끗하게 정리한 파일로 주세요. 뺀 줄은 몇 번째 줄을 왜 뺐는지
#         같이 알려 주세요.
#
#  받는 것)  data/members.csv (머리줄 「이름,메일,도시,포인트」, BOM 있음)
#  할 일)
#    1. clean_email(text) -> 앞뒤 공백을 떼고 소문자로 바꾼 메일
#    2. read_members(path) -> (살린 목록 [[이름, 메일, 도시, 포인트(정수)], ...],
#                              버린 목록 [(줄번호, 사유, 원본), ...])
#    3. write_members(path, rows) -> 없음. 머리줄 「이름,메일,도시,포인트」 + 살린 줄마다 한 줄
#    4. members_clean.csv 에 쓰고, 두 개수와 버린 줄을 출력
#    5. 쓴 파일을 다시 열어 한 줄씩 출력
#    -> 아래 화면처럼 13줄
#  규칙)  머리줄·빈 줄은 건너뜀 · 칸마다 앞뒤 공백을 떼고, 메일은 clean_email 로
#         검사 순서 칸 수(4칸) -> 메일(@ 가 없음) -> 포인트(정수로 안 바뀜) -> 중복
#         처음 걸린 사유 하나만(「칸 수」「메일」「포인트」「중복」)
#         중복 = 메일이 앞에서 살린 줄과 같음 · 도시가 비면 「미정」
#         줄번호는 머리줄이 1번 · 원본은 앞뒤 공백을 뗀 줄 · 쓰기는 utf-8
#
#  ★ 막히면 2-15 를 다시 보세요.
#  ── 힌트 ── 바꾸다 실패할 수 있는 줄은 try 로 감싸고 except ValueError 에서 받습니다.
#
print("=" * 60)
print("[3-3]")


def clean_email(text):
    return text.strip().lower()


def parse_memo(path):
    alive_list, delete_list = [], []
    lines = read_file(path, skip_na=False)
    for idx, line in enumerate(lines, start=1):
        # 머리줄·빈 줄은 건너뜀
        if idx == 1 or len(line) == 0:
            continue

        splited = line.split(",")
        # 검사 순서 칸 수(4칸) -> 메일(@ 가 없음) -> 포인트(정수로 안 바뀜) -> 중복
        if len(splited) != 4:
            delete_list.append((idx, "칸 수", line))
        else:
            name, email, region, point = splited
            name = name.strip()
            email = clean_email(email)
            region = region.strip() if region != "" else "미정"
            if "@" not in email:
                delete_list.append((idx, "메일", line))
            else:
                try:
                    point = int(point)
                    if [name, email, region, point] not in alive_list:
                        alive_list.append([name, email, region, point])
                    else:
                        delete_list.append((idx, "중복", line))
                except:
                    delete_list.append((idx, "포인트", line))
    return alive_list, delete_list


def write_members(path, rows):
    with open(path, "w", encoding="utf-8") as f:
        f.write("이름,메일,도시,포인트\n")
        for row in rows:
            name, meeting, region, point = row
            f.write(f"{name},{meeting},{region},{point}\n")


lines = read_file("members.csv")
alive_list, delete_list = parse_memo("members.csv")
print(f"살린 회원 {len(alive_list)}명 / 버린 줄 {len(delete_list)}줄")

# 버린줄 읽기
for delete in delete_list:
    idx, reason, line = delete
    print(f"  {idx}: {reason}: {line}")

# members_clean.csv 쓰고 읽기
write_members("members_clean.csv", alive_list)
lines = read_file("members_clean.csv")
for line in lines:
    print(line)
# ---------------------------------------------------------------------
# ^^ 여기까지 치고 실행 -- 이렇게 나오면 맞습니다
#    살린 회원 6명 / 버린 줄 5줄
#      4: 포인트: 박다은,DAEUN@EXAMPLE.COM,서울,
#      6: 중복: 최민재,minjae@example.com,대구,1500
#      7: 메일: 정서연,seoyeon.example.com,서울,2100
#      8: 포인트: 한지우,jiwoo@example.com,인천,구백
#      13: 칸 수: 강태윤,taeyun@example.com,대전
#    이름,메일,도시,포인트
#    김하늘,kim.haneul@example.com,서울,1200
#    이준서,junseo@example.com,부산,840
#    최민재,minjae@example.com,대구,1500
#    오시후,sihu@example.com,부산,730
#    임채원,chaewon@example.com,미정,950
#    윤가온,gaon@example.com,서울,1100
#  (7째 줄부터는 members_clean.csv 를 다시 읽어 찍은 것입니다)
# ---------------------------------------------------------------------


# =====================================================================
# [3-4] (4/20) 전화번호 표준화
# =====================================================================
#  [요청] 연락처 전화번호를 010-1234-5678 모양으로 맞춰 주세요. 못 고치는 번호는
#         파일에서 빼고 이름만 알려 주세요.
#
#  받는 것)  data/contacts.csv (머리줄 「이름,전화,그룹」, BOM 있음)
#            samples (아래 1줄, 시험용 번호 4개)
#  할 일)
#    1. format_phone(text) -> "010-1234-5678" 모양 문자열. 못 고치면 ""
#    2. fix_contacts(src, dst) -> (저장한 사람 수, 확인 필요 목록 [(이름, 원래 번호), ...])
#    3. samples 를 하나씩 고쳐 「원래 -> 고친 것」 을 출력("" 이면 「확인 필요」)
#    4. contacts.csv 를 contacts_fixed.csv 로 고쳐 쓰고, 두 개수와 확인 필요 목록을 출력
#    5. 쓴 파일을 다시 열어 한 줄씩 출력
#    -> 아래 화면처럼 12줄
#  규칙)  번호는 숫자만 남긴다 · 82 로 시작하는 12자리(국가번호)면 앞의 82 를 0 으로
#         11자리 = 3-4-4 · 10자리 = 3-3-4 · 그 밖은 ""
#         머리줄과 칸이 3개가 아닌 줄(빈 줄 포함)은 건너뜀 · 이름·그룹은 앞뒤 공백을 뗀다
#         그룹이 비면 「미지정」 · 원래 번호는 앞뒤 공백을 뗀 것
#         파일 머리줄 「이름,전화,그룹」 · 쓰기는 utf-8
#
#  ★ 막히면 2-12 를 다시 보세요.
#
print("=" * 60)
print("[3-4]")
samples = ["031-123-4567", "+82 10-2345-6789", "(010) 3456 7890", "010-123-456"]


# ---------------------------------------------------------------------
# ^^ 여기까지 치고 실행 -- 이렇게 나오면 맞습니다
#    031-123-4567 -> 031-123-4567
#    +82 10-2345-6789 -> 010-2345-6789
#    (010) 3456 7890 -> 010-3456-7890
#    010-123-456 -> 확인 필요
#    저장 4명 / 확인 필요 2명
#      노하준: []
#      구본희: [010-9999]
#    이름,전화,그룹
#    서지호,010-1111-2222,가족
#    문아린,010-3333-4444,친구
#    배수아,010-5555-6666,미지정
#    차은우,010-7777-8888,친구
#  (8째 줄부터는 contacts_fixed.csv 를 다시 읽어 찍은 것입니다)
# ---------------------------------------------------------------------


# =====================================================================
# [3-5] (5/20) 할 일 JSON 불러와 고쳐 저장
# =====================================================================
#  [요청] 할 일 앱 데이터에 완료 표시와 새 할 일을 넣어 주세요. 원본은 그대로 두고
#         새 파일로 저장해 주세요.
#
#  받는 것)  data/todos.json (할 일 목록. 할 일 하나 = {"id": 번호, "title": 제목, "done": 끝났나})
#            done_ids · new_titles (아래 2줄)
#  할 일)
#    1. next_id(todos) -> 가장 큰 번호 + 1
#    2. mark_done(todos, ids) -> 없는 번호 목록. 있는 번호는 "done" 을 True 로
#    3. add_todos(todos, titles) -> 이미 있어 안 넣은 제목 목록.
#       새 제목은 {"id": next_id(todos), "title": 제목, "done": False} 로 맨 뒤에 붙인다
#    4. todos.json 을 json.load 로 읽어 2·3 을 하고, todos_after.json 에 이렇게 저장
#         json.dump(todos, f, ensure_ascii=False, indent=2)
#    5. 두 목록을 출력하고, todos_after.json 을 json.load 로 다시 읽어 할 일마다 출력
#    6. todos_after.json 을 그냥 열어 앞 5줄을 그대로 출력(앞 공백은 남긴다)
#    -> 아래 화면처럼 15줄
#  규칙)  제목은 앞뒤 공백을 뗀 것으로 비교·저장·반환 · 끝난 할 일도 「이미 있는 것」 · 빈 번호는 채우지 않는다
#         할 일 줄은 「[v] 번호 제목」, 안 끝났으면 「[ ] 번호 제목」
#         JSON 의 true·false 는 읽으면 True·False · 읽기·쓰기 모두 utf-8
#
#  ★ 막히면 2-16 을 다시 보세요.
#
print("=" * 60)
print("[3-5]")
done_ids = [2, 4, 7]
new_titles = ["관리비 영수증 정리", " 우유 사기 ", "세탁소 들르기"]


def next_id(todos):
    max_id = 0
    for todo in todos:
        if max_id < todo["id"]:
            max_id = todo["id"]
    return max_id + 1


def mark_done(todos, ids):
    """
    ids에 있고 todos에 있는 id는 done=True로 변환하고
    ids에 있으나 todos에 없는 id를 반환하는 함수
    """
    none_numbers = ids.copy()
    for todo in todos:
        if todo["id"] in ids:
            todo["done"] = True
            none_numbers.remove(todo["id"])
    return none_numbers


def add_todos(todos, titles):
    titles = [title.strip() for title in titles]  # titles 내 값의 공백제거
    already_titles = []
    for todo in todos:
        if todo["title"] in titles:
            already_titles.append(todo["title"])
    new_titles = [title for title in titles if title not in already_titles]
    for title in new_titles:
        todos.append({"id": next_id(todos), "title": title, "done": False})
    return already_titles


import json

input_path = "todos.json"
output_path = "todos_after.json"
# todos.json 읽기
with open(input_path, "r", encoding="utf-8") as f:
    todos = json.load(f)

# 없는 번호와 이미 있는 제목 찾기
none_numbers = mark_done(todos, done_ids)
already_titles = add_todos(todos, new_titles)
print(f"없는 번호: {none_numbers}")
print(f"이미 있는 제목: {already_titles}")

# todos_after.json 쓰기
with open(output_path, "w", encoding="utf-8") as f:
    json.dump(todos, f, ensure_ascii=False, indent=2)

# todos_after.json json으로 읽기
with open(output_path, "r", encoding="utf-8") as f:
    todos = json.load(f)
    for todo in todos:
        check = "[v]" if todo["done"] else "[ ]"
        print(f"{check} {todo['id']} {todo['title']}")

# todos_after.json readline으로 읽기
with open(output_path, "r", encoding="utf-8") as f:
    for _ in range(5):
        print(f.readline(), end="")
# ---------------------------------------------------------------------
# ^^ 여기까지 치고 실행 -- 이렇게 나오면 맞습니다
#    없는 번호: [4]
#    이미 있는 제목: ['우유 사기']
#    [v] 1 우유 사기
#    [v] 2 관리비 내기
#    [ ] 3 택배 반품 신청
#    [ ] 5 치과 예약
#    [v] 6 분리수거
#    [v] 7 엄마 생신 선물 고르기
#    [ ] 8 관리비 영수증 정리
#    [ ] 9 세탁소 들르기
#    [
#      {
#        "id": 1,
#        "title": "우유 사기",
#        "done": true
#  (3~10째 줄은 다시 읽은 할 일, 11째 줄부터는 파일 글자 그대로입니다)
# ---------------------------------------------------------------------


# =====================================================================
# [3-6] (6/20) 가게 설정 파일 로더
# =====================================================================
#  [요청] 설정 파일은 제가 직접 고쳐요. 잘못 적은 줄이 있어도 앱이 멈추지 말고,
#         그 값은 기본값으로 두고 어디가 틀렸는지 알려 주세요.
#
#  받는 것)  data/store.cfg (한 줄에 「키 = 값」, utf-8) · 아래 DEFAULTS · NUMBER_KEYS
#  할 일)
#    1. split_setting(line) -> (키, 값)  「=」 양쪽을 앞뒤 공백 떼고
#    2. load_config(path, defaults, number_keys) -> (설정 딕셔너리, 경고 목록)
#    3. 설정을 DEFAULTS 순서대로 「키 = 값」 으로, 이어서 경고 수와 경고를 출력하세요.
#    4. 영업 시간(close_hour - open_hour)과 DEFAULTS 의 open_hour 를 출력하세요.
#    -> 아래 화면처럼 12줄
#  규칙)  설정은 DEFAULTS 의 사본에서 시작합니다. DEFAULTS 는 바뀌면 안 됩니다.
#         빈 줄과 「#」 으로 시작하는 줄은 건너뜁니다. 값에는 「=」 가 없습니다.
#         「=」 가 없는 줄 -> 경고 「N번 줄: = 없음 [그 줄]」
#         NUMBER_KEYS 의 값이 숫자면 정수로 넣고, 아니면 기본값을 두고
#         경고 「N번 줄: 키 숫자 아님 [값] -> 기본값 V」. 줄번호는 파일 첫 줄이 1번.
#
#  ★ 막히면 2-13 을 다시 보세요.
#  ── 힌트 ── 기본값 딕셔너리는 copy 한 사본에 덮어씁니다.
#
print("=" * 60)
print("[3-6]")
DEFAULTS = {
    "store_name": "우리 가게",
    "open_hour": 9,
    "close_hour": 21,
    "delivery_fee": 3000,
    "free_delivery_min": 20000,
    "notice": "없음",
}
NUMBER_KEYS = ["open_hour", "close_hour", "delivery_fee", "free_delivery_min"]

# TODO: 여기에 코드를 쓰세요


# ---------------------------------------------------------------------
# ^^ 여기까지 치고 실행 -- 이렇게 나오면 맞습니다
#    store_name = 하늘 베이커리
#    open_hour = 8
#    close_hour = 21
#    delivery_fee = 2500
#    free_delivery_min = 20000
#    notice = 없음
#    경고 3건
#    4번 줄: close_hour 숫자 아님 [스물한시] -> 기본값 21
#    7번 줄: = 없음 [배달 가능 지역 강남구 서초구]
#    8번 줄: free_delivery_min 숫자 아님 [2만] -> 기본값 20000
#    영업 13시간 (8시 ~ 21시)
#    DEFAULTS 그대로: open_hour = 9
# ---------------------------------------------------------------------


# =====================================================================
# [3-7] (7/20) 일자별 파일 한 번에 합치기
# =====================================================================
#  [요청] 가게 매출이 하루 한 파일씩 daily 폴더에 쌓여요. 한 파일로 합쳐 주세요.
#         어느 날 매출인지는 알 수 있게요.
#
#  받는 것)  data/daily/ (날짜.csv 여러 개, 칸 「품목,수량,금액」, BOM 있음 · .txt 섞임)
#  할 일)
#    1. csv_names(folder) -> 이름 순서로 정렬한 .csv 파일 이름 목록
#    2. read_rows(path) -> 머리줄과 빈 줄을 뺀 줄 목록 (앞뒤 공백 뗀 원본)
#    3. merge_daily(folder, out_path) -> (파일별 줄 수 딕셔너리, 금액 합계)
#    4. "daily" 를 daily_all.csv 로 합치고, 파일별 줄 수와 합계를 출력하세요.
#    5. daily_all.csv 를 다시 열어 한 줄씩 출력하세요.
#    -> 아래 화면처럼 12줄
#  규칙)  합친 파일 = 머리줄 「날짜,품목,수량,금액」 한 번 + 줄마다 「날짜,원본」.
#         날짜는 파일 이름에서 .csv 를 뗀 것. 읽기 utf-8-sig · 쓰기 utf-8.
#
#  ★ 막히면 2-15 를 다시 보세요.
#  ── 힌트 ── 폴더 안 이름은 os.listdir 가 줍니다. 끝 글자는 endswith 로 봅니다.
#
# TODO: 여기에 코드를 쓰세요
print("=" * 60)
print("[3-7]")


def csv_names(folder):
    files = os.listdir(folder)
    csv_files = [file for file in files if file.endswith(".csv")]
    return list(sorted(csv_files))


def read_rows(path):
    lines = read_file(path, skip_na=True, encoding="utf-8")
    return lines[1:]  # 머리줄 제외


def merge_daily(folder, out_path):
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("날짜,품목,수량,금액\n")
        rows_count, total_price = {}, 0
        csv_files = csv_names(folder)
        for file in csv_files:
            rows = read_rows(os.path.join(folder, file))
            rows_count[file] = len(rows)
            for row in rows:
                f.write(f"{file[:-4]},{row}\n")
                menu, count, price = row.split(",")
                total_price += int(price)
    return rows_count, total_price


input_path = "daily"
output_path = "daily_all.csv"

# daily 폴더내의 csv 파일별 행수와 전체 행수, 전체 금액 조회
rows_count, total_price = merge_daily(input_path, output_path)
total_row_count = 0
for file_name in rows_count.keys():
    print(f"{file_name} {rows_count[file_name]}줄")
    total_row_count += rows_count[file_name]
print(f"합친 줄 {total_row_count}개 / 매출 합계 {total_price:,}원 -> {output_path}")

# daily_all.csv 읽기
lines = read_rows(output_path)
for line in lines:
    print(line)
# ---------------------------------------------------------------------
# ^^ 여기까지 치고 실행 -- 이렇게 나오면 맞습니다
#    2026-11-24.csv 3줄
#    2026-11-25.csv 0줄
#    2026-11-26.csv 4줄
#    합친 줄 7개 / 매출 합계 83,000원 -> daily_all.csv
#    날짜,품목,수량,금액
#    2026-11-24,아메리카노,3,13500
#    2026-11-24,카페라테,2,10000
#    2026-11-24,크루아상,4,14000
#    2026-11-26,아메리카노,5,22500
#    2026-11-26,유자차,1,5000
#    2026-11-26,크루아상,2,7000
#    2026-11-26,바닐라라테,2,11000
#  (다섯째 줄부터는 daily_all.csv 를 다시 읽어 찍은 것입니다)
# ---------------------------------------------------------------------


# =====================================================================
# [3-8] (8/20) 연체 보고서
# =====================================================================
#  [요청] 11월 연체 보고서 부탁해요. 회원마다 며칠 밀렸고 연체료가 얼마인지,
#         많이 밀린 분부터 연락할 수 있게요.
#
#  받는 것)  data/loans_nov.csv (「도서,회원메일,대출일수,연장횟수」, BOM 있음) · 아래 WORD_DAYS
#            대출일수 = 빌려 간 뒤 지난 날 수. 「열흘」 처럼 글자로 적힌 칸이 있습니다.
#  할 일)
#    1. to_days(text) -> 정수 일수. 숫자도 WORD_DAYS 의 글자도 아니면 -1
#    2. overdue_days(days, renewals) -> 연체일 (기한을 넘긴 날 수, 안 넘겼으면 0)
#    3. sum_overdue(path) -> (회원별 연체일 합 딕셔너리, 연체 건수, 확인 필요 줄번호 목록)
#    4. write_report(path, totals, count, unknown) -> 쓴 줄 수
#    5. overdue_report.txt 에 쓰고, 쓴 줄 수와 파일 내용을 출력하세요.
#    -> 아래 화면처럼 7줄
#  규칙)  기한 = 14 + 연장횟수 x 7 일. 연체료는 하루 100원. 연장횟수는 늘 숫자입니다.
#         빈 줄은 건너뜁니다. 칸이 4개가 아니거나 일수를 못 읽은 줄은 「확인 필요」.
#         회원별 합에는 연체된 대출만 더합니다(안 밀린 회원은 보고서에 없습니다).
#         회원은 메일(앞뒤 공백 떼고 소문자)로 묶습니다. 줄번호는 머리줄이 1번.
#         보고서는 요약 한 줄 + 연체일 합이 많은 순서로 회원 한 줄씩. utf-8 로 씁니다.
#         회원 줄의 일수는 2칸, 연체료는 5칸(쉼표) 오른쪽 맞춤입니다.
#
#  ★ 막히면 2-9 를 다시 보세요.
#
print("=" * 60)
print("[3-8]")
WORD_DAYS = {"열흘": 10, "보름": 15}


def to_days(text):
    try:
        return int(text)
    except:
        return WORD_DAYS.get(text, -1)


def overdue_days(days, renewals):
    overdues = []
    for i in range(len(days)):
        duration = 14 + 7 * renewals[i]
        overdues.append(max(days[i] - duration, 0))
    return overdues


def sum_overdue(path):
    lines = read_file(path, skip_na=False)
    emails, days, renewals = [], [], []
    unknown = []
    for idx, line in enumerate(lines, start=1):
        # 빈 줄은 건너뜁니다. 줄번호는 머리줄이 1번.
        if idx == 1 or line == "":
            continue
        splited = line.split(",")

        # 칸이 4개가 아니거나 일수를 못 읽은(to_days == -1) 줄은 「확인 필요」.
        if len(splited) != 4:
            unknown.append(idx)
        else:
            title, email_raw, day_text, count_text = splited
            email = email_raw.strip().lower()
            day = to_days(day_text)
            count = int(count_text)
            if day == -1:
                unknown.append(idx)
            else:
                emails.append(email)
                days.append(day)
                renewals.append(count)

    overdues = overdue_days(days, renewals)
    overdues_count = sum([v > 0 for v in overdues])
    overdues_totals = {}
    for i in range(len(days)):
        overdues_totals[emails[i]] = overdues_totals.get(emails[i], 0) + overdues[i]
    return overdues_totals, overdues_count, unknown


def write_report(path, totals, count, unknown):
    with open(path, "w", encoding="utf-8") as f:
        # 총 연체일이 0인 사람(email)은 제거하고 연체일을 기준으로 내림차순 정렬
        sorted_totals = dict(
            sorted(
                [(k, v) for k, v in totals.items() if v != 0],
                key=lambda x: x[1],
                reverse=True,
            )
        )
        f.write(
            f"연체 {count}건 / 회원 {len(sorted_totals)}명 / 확인 필요 줄 {unknown}\n"
        )
        for idx, (email, overdue) in enumerate(sorted_totals.items(), start=1):
            f.write(f"{idx}위 {overdue:>2}일 {100 * overdue:>5,}원  {email}\n")
        print(f"{len(sorted_totals) + 1}줄 썼습니다 -> {path}")


input_path = "loans_nov.csv"
output_path = "overdue_report.txt"

# loans_nov.csv 읽고 (회원별 연체일 합 딕셔너리, 연체 건수, 확인 필요 줄번호 목록) 반환
overdues_totals, overdues_count, unknown = sum_overdue(input_path)

# overdue_report.txt에 쓰기
write_report(output_path, overdues_totals, overdues_count, unknown)

# overdue_report.txt에 읽기
lines = read_file(output_path)
for line in lines:
    print(line)
# ---------------------------------------------------------------------
# ^^ 여기까지 치고 실행 -- 이렇게 나오면 맞습니다
#    6줄 썼습니다 -> overdue_report.txt
#    연체 7건 / 회원 5명 / 확인 필요 줄 [11, 13]
#    1위 16일 1,600원  minjae@example.com
#    2위 14일 1,400원  chaewon@example.com
#    3위 10일 1,000원  kim.haneul@example.com
#    4위  4일   400원  haru@example.com
#    5위  1일   100원  daeun@example.com
#  (둘째 줄부터는 overdue_report.txt 를 다시 읽어 찍은 것입니다)
# ---------------------------------------------------------------------


# =====================================================================
# [3-9] (9/20) 열람실 날짜별 방문 요약
# =====================================================================
#  [요청] 열람실에 날짜별로 몇 명이 와서 모두 얼마나 머물렀는지 알려 주세요.
#         출입 기록이 가끔 두 번 찍히니 그건 한 번으로 쳐 주시고요.
#
#  받는 것)  data/visits.csv (칸 「날짜,방문자메일,머문분」, BOM 있음)
#  할 일)
#    1. time_text(minutes) -> 「X시간 Y분」 글자. 60분 미만이면 「Y분」
#    2. load_visits(path) -> ([(날짜, 메일, 분), ...], 뺀 줄 수)
#    3. by_date(visits) -> (날짜별 명수 딕셔너리, 날짜별 분 합 딕셔너리, 겹친 기록 수)
#    4. 날짜마다 명수와 머문 시간, 합계, 뺀 줄 수와 겹친 기록 수를 출력하세요.
#    -> 아래 화면처럼 7줄
#  규칙)  머리줄은 건너뜁니다(뺀 줄로 세지 않습니다).
#         칸이 3개이고 머문분이 숫자인 줄만 씁니다. 나머지(빈 줄 포함)는 뺀 줄입니다.
#         메일은 앞뒤 공백 떼고 소문자로. 메일 모양(@)은 보지 않습니다.
#         같은 날 같은 메일이 또 나오면 겹친 기록입니다. 처음 줄만 셉니다.
#         날짜는 파일에 처음 나온 순서대로.
#
#  ★ 막히면 2-19 를 다시 보세요.
#
print("=" * 60)
print("[3-9]")


def time_text(minutes):
    """「X시간 Y분」 글자. 60분 미만이면 「Y분」"""
    if minutes < 60:
        return f"{minutes}분"
    else:
        return f"{minutes // 60}시간 {minutes % 60}분"


def load_visits(path):
    """([(날짜, 메일, 분), ...], 뺀 줄 수)"""
    lines = read_file(path)[1:]
    delete_count = 0
    correct_rows = []
    for line in lines:
        if line == "":
            delete_count += 1
            continue
        splited = line.split(",")
        if len(splited) != 3:
            delete_count += 1
        else:
            date, email_raw, minute_raw = splited
            try:
                email = email_raw.strip().lower()
                minute = int(minute_raw)
                correct_rows.append((date, email, minute))
            except:
                delete_count += 1

    return correct_rows, delete_count


def by_date(visits):
    """(날짜별 명수 딕셔너리, 날짜별 분 합 딕셔너리, 겹친 기록 수)"""
    date_emails = {}  # 날짜:[이메일, ...] 형식으로 중복을 제외하여 저장 후, 개수(len)로 변환
    date_minutes = {}
    duplicated_count = 0
    for visit in visits:
        date, email, minute = visit
        if date in date_emails:
            # 같은 날짜에 같은 이메일이 없을때만(중복이 아님) 갱신
            if email not in date_emails[date]:
                date_emails[date].append(email)
                date_minutes[date] += minute
            else:
                duplicated_count += 1
        else:
            date_emails[date] = [email]
            date_minutes[date] = minute
    date_emails = {k: len(v) for (k, v) in date_emails.items()}
    return date_emails, date_minutes, duplicated_count


input_path = "visits.csv"
correct_rows, delete_count = load_visits(input_path)
date_emails, date_minutes, duplicated_count = by_date(correct_rows)

total_count, total_time = 0, 0
for date in date_emails.keys():
    print(f"{date}  {date_emails[date]}명  {time_text(date_minutes[date])}")
    total_count += date_emails[date]
    total_time += date_minutes[date]
print(f"합계 {total_count}명  {time_text(total_time)}")
print(f"뺀 줄 {delete_count}줄 / 겹친 기록 {duplicated_count}줄")
# ---------------------------------------------------------------------
# ^^ 여기까지 치고 실행 -- 이렇게 나오면 맞습니다
#    2026-11-01  2명  47분
#    2026-11-02  1명  20분
#    2026-11-03  1명  45분
#    2026-11-04  2명  23분
#    2026-11-05  1명  1시간 0분
#    합계 7명  3시간 15분
#    뺀 줄 4줄 / 겹친 기록 1줄
# ---------------------------------------------------------------------


# =====================================================================
# [3-10] (10/20) 게시판 페이지 나누기
# =====================================================================
#  [요청] 게시판 글이 많아져서요. 한 쪽에 4개씩 나눠 보여 주세요.
#         공지는 쪽마다 맨 위에 고정하고, 비공개 글은 빼 주시고요.
#
#  받는 것)  data/posts.txt (한 줄에 「번호|날짜|제목|구분」, 첫 줄은 칸 이름, utf-8)
#  할 일)
#    1. load_posts(path) -> (공지 제목, 공개 글 목록)
#       공개 글 목록 = (날짜, 번호, 제목) 튜플을 최신순으로 늘어놓은 것
#    2. page_count(posts, size) -> 전체 쪽 수
#    3. show_page(notice, posts, page, size) -> 그 쪽을 화면에 찍기만 합니다
#    4. 한 쪽 4개로 1 · 3 · 4 · 0 쪽을 차례로 찍으세요.
#    -> 아래 화면처럼 12줄
#  규칙)  구분은 공지 · 공개 · 비공개 셋입니다. 칸이 4개가 아닌 줄은 건너뜁니다.
#         최신순 = 날짜가 늦은 글 먼저, 날짜가 같으면 번호가 큰 글 먼저.
#         글 줄 = 두 칸 띄고 번호(3칸 오른쪽 맞춤), 두 칸 띄고 날짜, 두 칸 띄고 제목.
#         1 보다 작거나 전체 쪽 수보다 큰 쪽은 「없는 쪽」 한 줄만 찍습니다.
#
#  ★ 막히면 2-9 를 다시 보세요.
#
print("=" * 60)
print("[3-10]")


def load_posts(path):
    """-> (공지 제목, 공개 글 목록)"""
    lines = read_file(input_path)[1:]
    notice = None  # 공지 제목
    public_posts = []  # 공개글 목록
    for line in lines:
        splited = line.split("|")
        # 칸이 4개가 아닌 줄은 건너뜁니다.
        if len(splited) != 4:
            continue

        idx, date, title, cate = splited
        if cate == "공지":
            notice = title
        elif cate == "공개":
            public_posts.append((date, int(idx), title))

    # 최신순 = 날짜가 늦은 글 먼저, 날짜가 같으면 번호가 큰 글 먼저
    public_posts = sorted(public_posts, key=lambda x: (x[0], x[1]), reverse=True)
    return public_posts, notice


def page_count(posts, size):
    """-> 전체 쪽 수"""
    return len(posts) // size if len(posts) % size == 0 else len(posts) // size + 1


def show_page(notice, posts, page, size):
    """-> 그 쪽을 화면에 찍기만 합니다"""
    pages = page_count(posts, size)
    # 1 보다 작거나 전체 쪽 수보다 큰 쪽은 「없는 쪽」 한 줄만 찍습니다.
    if page < 1 or page > pages:
        print(f"[{page}쪽] 없는 쪽입니다 (전체 {pages}쪽)")
        return

    print(f"[{page}/{pages}쪽] 글 {len(posts)}개")
    print(f"  [공지] {notice}")
    for i in range((page - 1) * size, min(page * size, len(posts))):
        date, idx, title = posts[i]
        print(f"  {idx:>3}  {date}  {title}")


input_path = "posts.txt"
posts, notice = load_posts(input_path)
for page in [1, 3, 4, 0]:
    show_page(notice, posts, page, 4)

# ---------------------------------------------------------------------
# ^^ 여기까지 치고 실행 -- 이렇게 나오면 맞습니다
#    [1/3쪽] 글 10개
#      [공지] 열람실 이용 규칙
#       14  2026-11-26  열람실 좌석 예약 시작
#       13  2026-11-24  겨울 난방 시간 조정
#       11  2026-11-20  김장 나눔 행사
#       10  2026-11-17  와이파이 연결이 안 될 때
#    [3/3쪽] 글 10개
#      [공지] 열람실 이용 규칙
#        4  2026-11-07  12월 휴관일 안내
#        2  2026-11-03  분실물 보관함 위치
#    [4쪽] 없는 쪽입니다 (전체 3쪽)
#    [0쪽] 없는 쪽입니다 (전체 3쪽)
# ---------------------------------------------------------------------


# =====================================================================
# [3-11] (11/20) 가입 입력 검증기
# =====================================================================
#  [요청] 가입 화면을 콘솔로 먼저 만들어 봅시다. 잘못 넣은 값은 맞을 때까지 다시 묻고,
#         원래 회원 명단은 건드리지 말고 새 파일에 따로 저장해 주세요.
#
#  받는 것)  data/members.csv (기존 회원 「이름,메일,도시,포인트」, BOM 있음, 빈 줄 섞임)
#            키보드 입력(차례대로): 홍길동 · gildong.example.com · " Kim.Haneul@EXAMPLE.com"
#            · Gildong@Example.com · 백 · -50 · 300 · 이영희 · gildong@example.com
#            · younghee@example.com · 0 · 엔터만      (" " 안은 앞에 공백 하나를 친 값)
#  할 일)
#    1. load_emails(path) -> 기존 메일 목록 (둘째 칸을 앞뒤 공백 떼고 소문자로)
#    2. ask_email(emails) -> 통과한 메일. 「메일: 」 로 통과할 때까지 묻습니다.
#    3. ask_point() -> 통과한 포인트(정수). 「포인트: 」 로 통과할 때까지 묻습니다.
#    4. save_members(path, rows) -> rows(「이름,메일,포인트」 글자 목록)를 파일에 씁니다.
#    5. 「이름(빈 줄이면 끝): 」 -> 메일 -> 포인트 순서로 한 사람씩 받으세요.
#       이름이 비면 멈추고 new_members.csv 에 저장합니다.
#    6. 저장한 사람 수를 찍고, 쓴 파일을 다시 읽어 찍으세요.
#    -> 아래 화면처럼 21줄 (입력: 위 12개를 차례로)
#  규칙)  입력한 이름 · 메일은 앞뒤 공백을 뗍니다. 메일은 소문자로 바꿔 검사하고 저장합니다.
#         메일 검사 순서: 「@」 가 없다 -> 기존 메일이나 이번에 받은 메일과 같다.
#         포인트: 정수로 못 바꾸면 거절, 0 보다 작으면 거절(0 은 받습니다).
#         거절하면 「  다시 입력: 사유」 를 찍고 같은 것을 다시 묻습니다.
#         new_members.csv 는 utf-8, 첫 줄은 「이름,메일,포인트」.
#
#  ★ 막히면 2-10 을 다시 보세요.
#
print("=" * 60)
print("[3-11]")


# def load_emails(path):
#     lines = read_file(path, skip_na=True)[1:]
#     emails = []
#     for line in lines:
#         email_raw = line.split(",")[1]
#         email = email_raw.strip().lower()
#         emails.append(email)
#     return emails


# def ask_email(emails):
#     """-> 통과한 메일"""
#     while True:
#         email = input("메일: ").lower()
#         # 메일 검사 순서: 「@」 가 없다 -> 기존 메일이나 이번에 받은 메일과 같다.
#         if "@" not in email:
#             print("  다시 입력: 메일 모양이 아닙니다")
#         elif email in emails:
#             print("  다시 입력: 이미 가입한 메일입니다")
#         else:
#             emails.append(email)
#             break
#     return email


# def ask_point():
#     """-> 통과한 포인트(정수)"""
#     while True:
#         point_text = input("포인트: ")
#         # 포인트: 정수로 못 바꾸면 거절, 0 보다 작으면 거절(0 은 받습니다).
#         # 거절하면 「  다시 입력: 사유」 를 찍고 같은 것을 다시 묻습니다.
#         try:
#             point = int(point_text)
#             if point < 0:
#                 print("  다시 입력: 포인트는 0 이상이어야 합니다")
#             else:
#                 break
#         except ValueError:
#             print("  다시 입력: 포인트는 숫자로 적어 주세요")
#     return point


# def save_members(path, rows):
#     with open(path, "w", encoding="utf-8") as f:
#         f.write("이름,메일,포인트\n")
#         for row in rows:
#             f.write(row + "\n")
#         print(f"새 회원 {len(rows)}명 -> {path}")


# input_path = "members.csv"
# output_path = "new_members.csv"

# emails = load_emails(input_path)
# rows = []
# while True:
#     name = input("이름(빈 줄이면 끝): ")
#     if name == "":
#         break
#     email = ask_email(emails)
#     point = ask_point()
#     rows.append(f"{name},{email},{point}")

# # new_members.csv에 새로 입력한 데이터를 기입
# save_members(output_path, rows)

# # new_members.csv 읽기
# lines = read_file(output_path)
# for line in lines:
#     print(line)
# ---------------------------------------------------------------------
# ^^ 여기까지 치고 실행 -- 이렇게 나오면 맞습니다
#    이름(빈 줄이면 끝): 홍길동
#    메일: gildong.example.com
#      다시 입력: 메일 모양이 아닙니다
#    메일:  Kim.Haneul@EXAMPLE.com
#      다시 입력: 이미 가입한 메일입니다
#    메일: Gildong@Example.com
#    포인트: 백
#      다시 입력: 포인트는 숫자로 적어 주세요
#    포인트: -50
#      다시 입력: 포인트는 0 이상이어야 합니다
#    포인트: 300
#    이름(빈 줄이면 끝): 이영희
#    메일: gildong@example.com
#      다시 입력: 이미 가입한 메일입니다
#    메일: younghee@example.com
#    포인트: 0
#    이름(빈 줄이면 끝):
#    새 회원 2명 -> new_members.csv
#    이름,메일,포인트
#    홍길동,gildong@example.com,300
#    이영희,younghee@example.com,0
#  (「이름(빈 줄이면 끝):」 「메일:」 「포인트:」 줄은 안내문과 내가 친 값입니다.
#   값이 없는 줄은 엔터만 친 것. 끝의 세 줄은 new_members.csv 를 다시 읽어 찍은 것)
# ---------------------------------------------------------------------


# =====================================================================
# [3-12] (12/20) 재고 출고 콘솔
# =====================================================================
#  [요청] 창고 출고를 콘솔로 받아 주세요. 품목과 수량을 넣으면 재고에서 빼고,
#         안전재고 밑으로 내려가면 경고를 붙여 주세요. 끝나면 새 파일로 저장해 주시고요.
#
#  받는 것)  data/stock.csv (「품목,재고,안전재고」, BOM 있음)
#            키보드 입력(차례대로): 볼펜 · 25 · 연필 · A4 용지 · 50 · A4 용지 · 30 · 포스트잇
#            · 열 · 포스트잇 · 6 · 화이트보드 마커 · 0 · " 클립" · 200 · 끝
#                                                   (" " 안은 앞에 공백 하나를 친 값)
#  할 일)
#    1. load_stock(path) -> (재고 딕셔너리, 안전재고 딕셔너리)   (둘 다 품목: 개수)
#    2. ship(stock, safety, item, text) -> 화면에 찍을 결과 한 줄(글자)
#       출고가 되면 stock 의 개수도 줄입니다.
#    3. save_stock(path, stock, safety) -> 지금 재고를 파일에 씁니다.
#    4. 「품목: 」 을 되풀이해 묻고, 「끝」 이면 멈추세요.
#       있는 품목일 때만 이어서 「수량: 」 을 묻습니다. 없는 품목이면 수량을 묻지 않습니다.
#    5. stock_after.csv 에 저장하고, 쓴 파일을 다시 읽어 찍으세요.
#    -> 아래 화면처럼 32줄 (입력: 위 16개를 차례로)
#  규칙)  품목은 앞뒤 공백을 뗍니다. 결과 줄은 두 칸 띄고 찍습니다.
#         수량 검사 순서: 1 이상의 정수가 아니다 -> 재고보다 많다. 걸리면 그 출고는 하지 않습니다.
#         출고 뒤 남은 개수가 안전재고보다 작으면 경고를 붙입니다(같으면 안 붙임).
#         stock_after.csv 는 utf-8, 첫 줄은 「품목,재고,안전재고」, 품목은 원래 순서.
#
#  ★ 막히면 2-11 을 다시 보세요.
#
# TODO: 여기에 코드를 쓰세요
print("=" * 60)
print("[3-12]")


# def load_stock(path):
#     """-> (재고 딕셔너리, 안전재고 딕셔너리)"""
#     lines = read_file(path)[1:]
#     stocks, safe_stocks = {}, {}
#     for line in lines:
#         item, stock_raw, safe_stock_raw = line.split(",")
#         stocks[item] = int(stock_raw)
#         safe_stocks[item] = int(safe_stock_raw)
#     return stocks, safe_stocks


# def ship(stock, safety, item, text):
#     try:
#         # 1 이상의 정수가 아니다
#         count = int(text)
#         if count < 1 or not text.isdigit():
#             return f"  수량은 1 이상의 정수로: {text}"

#         # 재고보다 많다
#         if count > stock[item]:
#             return f"  재고 부족: {item} 남은 {count}개"

#         stock[item] -= count
#         if stock[item] >= safety[item]:
#             return f"출고: {item} {count}개, 남은 {stock[item]}개"
#         else:
#             return f"출고: {item} {count}개, 남은 {stock[item]}개 (안전재고 {safety[item]}개 미만)"
#     except ValueError:
#         return f"  수량은 1 이상의 정수로: {text}"


# def save_stock(path, stock, safety):
#     with open(path, "w", encoding="utf-8") as f:
#         f.write("품목,재고,안전재고\n")
#         for item in stock.keys():
#             f.write(f"{item},{stock[item]},{safety[item]}\n")
#     print(f"{path} 에 저장했습니다")


# input_path = "stock.csv"
# output_path = "stock_after.csv"
# stock, safety = load_stock(input_path)


# while True:
#     item = input("품목: ")
#     if item == "끝":
#         break
#     item = item.strip()
#     if item not in stock.keys():
#         print(f"  없는 품목입니다: {item}")
#         continue
#     count = input("수량: ")
#     result = ship(stock, safety, item, count)
#     print(result)

# # stock_after.csv 쓰기
# save_stock(output_path, stock, safety)

# # stock_after.csv 읽기
# lines = read_file(output_path)
# for line in lines:
#     print(line)
# ---------------------------------------------------------------------
# ^^ 여기까지 치고 실행 -- 이렇게 나오면 맞습니다
#    품목: 볼펜
#    수량: 25
#      출고: 볼펜 25개, 남은 95개
#    품목: 연필
#      없는 품목입니다: 연필
#    품목: A4 용지
#    수량: 50
#      재고 부족: A4 용지 남은 40개
#    품목: A4 용지
#    수량: 30
#      출고: A4 용지 30개, 남은 10개
#    품목: 포스트잇
#    수량: 열
#      수량은 1 이상의 정수로: 열
#    품목: 포스트잇
#    수량: 6
#      출고: 포스트잇 6개, 남은 9개 (안전재고 10개 미만)
#    품목: 화이트보드 마커
#    수량: 0
#      수량은 1 이상의 정수로: 0
#    품목:  클립
#    수량: 200
#      출고: 클립 200개, 남은 0개 (안전재고 50개 미만)
#    품목: 끝
#    stock_after.csv 에 저장했습니다
#    품목,재고,안전재고
#    A4 용지,10,10
#    볼펜,95,30
#    포스트잇,9,10
#    스테이플러 심,6,5
#    클립,0,50
#    화이트보드 마커,8,5
#  (「품목:」 「수량:」 줄은 안내문과 내가 친 값입니다.
#   끝의 일곱 줄은 stock_after.csv 를 다시 읽어 찍은 것)
# ---------------------------------------------------------------------


# =====================================================================
# [3-13] (13/20) 사진 파일 이름 정리 계획
# =====================================================================
#  [요청] 폰 · 카톡 · 화면 캡처 사진 이름이 제각각이라 「날짜.확장자」 로 맞추려고요.
#         바로 바꾸면 위험하니까, 바꿀 계획만 파일로 먼저 뽑아 주세요.
#
#  받는 것)  data/photo_list.txt (한 줄에 파일 이름 하나, 빈 줄 섞임, utf-8)
#  할 일)
#    1. find_date(name) -> "2026-05-03" 모양 날짜
#    2. new_name(old, plan) -> 앞에서 정한 새 이름과 겹치지 않는 새 이름
#    3. make_plan(path) -> {새 이름: 옛 이름} 딕셔너리 (파일에 적힌 순서대로)
#    4. rename_plan.txt 에 「옛 이름 -> 새 이름」 을 한 줄씩 쓰세요.
#    5. 계획 건수를 찍고, 쓴 파일을 다시 읽어 찍으세요.
#    -> 아래 화면처럼 10줄
#  규칙)  날짜는 20260503 이나 2026-05-03 모양으로 들어 있고, 날짜보다 앞에는 숫자가 없습니다.
#         새 이름 = 날짜.확장자. 확장자는 마지막 「.」 뒤 글자를 소문자로.
#         이미 정한 이름과 같으면 날짜 뒤에 _2, _3 처럼 번호를 붙입니다(2026-05-03_2.jpg).
#         먼저 나온 사진이 번호 없는 이름을 가집니다. rename_plan.txt 는 utf-8.
#
#  ★ 막히면 2-12 를 다시 보세요.
#  ── 힌트 ── 리스트 맨 끝 칸은 [-1] 입니다.
#
print("=" * 60)
print("[3-13]")


def find_date(name):
    for i in range(len(name)):
        if name[i].isdigit():
            first_i = i
            break
    if name[first_i + 4] == "-":
        return name[first_i : first_i + 10]
    else:
        year = name[first_i : first_i + 4]
        month = name[first_i + 4 : first_i + 6]
        day = name[first_i + 6 : first_i + 8]
        return f"{year}-{month}-{day}"


def new_name(old, plan):
    """-> 앞에서 정한 새 이름과 겹치지 않는 새 이름"""
    filename, ext_raw = os.path.splitext(old)
    ext = ext_raw.lower()
    date = find_date(filename)
    new = date + ext
    i = 2
    while new in plan.keys():
        new = f"{date}_{i}{ext}"
        i += 1
    return new


def make_plan(path):
    """-> {새 이름: 옛 이름} 딕셔너리 (파일에 적힌 순서대로)"""
    lines = read_file(path, skip_na=True)
    plan = {}
    for line in lines:
        new = new_name(line, plan)
        plan[new] = line
    return plan


input_path = "photo_list.txt"
output_path = "rename_plan.txt"

plan = make_plan(input_path)
# rename_plan.txt 에 「옛 이름 -> 새 이름」 을 한 줄씩 쓰세요.
with open(output_path, "w", encoding="utf-8") as f:
    for new in plan.keys():
        f.write(f"{plan[new]} -> {new}\n")
    print(f"계획 {len(plan)}건 -> {output_path}")

lines = read_file(output_path)
for line in lines:
    print(line)

# ---------------------------------------------------------------------
# ^^ 여기까지 치고 실행 -- 이렇게 나오면 맞습니다
#    계획 9건 -> rename_plan.txt
#    IMG_20260503_142233.jpg -> 2026-05-03.jpg
#    IMG_20260503_150510.jpg -> 2026-05-03_2.jpg
#    2026-05-03 18.02.11.jpg -> 2026-05-03_3.jpg
#    KakaoTalk_20260504_091500.png -> 2026-05-04.png
#    Screenshot_2026-05-04-21-30-00.png -> 2026-05-04_2.png
#    IMG_20260504_080000.jpg -> 2026-05-04.jpg
#    2026-05-05 12.00.01.jpg -> 2026-05-05.jpg
#    IMG_20260505_120000.JPG -> 2026-05-05_2.jpg
#    IMG_20260505_183000.jpg -> 2026-05-05_3.jpg
#  (둘째 줄부터는 rename_plan.txt 를 다시 읽어 찍은 것입니다)
# ---------------------------------------------------------------------


# =====================================================================
# [3-14] (14/20) 반납 안내문 채우기
# =====================================================================
#  [요청] 대출 중인 분들께 반납 안내 문자를 보내요. 문구는 notice_template.txt 에
#         있으니 {이름}·{도서} 자리만 채워 주세요. 같은 분께 같은 책으로 두 번은 안 돼요.
#
#  받는 것)  data/notice_template.txt (한 줄, utf-8)
#            data/members.csv · data/loans_nov.csv (둘 다 BOM 있음)
#  할 일)
#    1. load_names(path) -> {메일: 이름} 딕셔너리 (members.csv 로)
#    2. fill(template, name, book) -> 두 자리를 채운 안내문
#    3. make_notices(template, names, path) -> (안내문 목록, 명단에 없는 메일 수, 겹친 줄 수)
#    4. 안내문을 한 줄에 하나씩 notices.txt 에 쓰고, 요약을 출력하세요.
#    5. notices.txt 를 다시 열어 한 줄씩 출력하세요.
#    -> 아래 화면처럼 11줄
#  규칙)  두 CSV 다 머리줄은 빼고 칸이 4개인 줄만 씁니다. 대출일수는 안 봅니다.
#         메일은 앞뒤 공백 떼고 소문자로, 이름·도서는 앞뒤 공백만 뗍니다.
#         명단에 없는 메일은 이름 자리에 「회원」. 같은 대출(도서와 메일이 같은 줄)이
#         또 나오면 처음 줄만 씁니다. 쓰기 utf-8.
#
#  ★ 막히면 1-6 을 다시 보세요.
#  ── 힌트 ── 파일 전체를 글자 하나로 읽을 땐 f.read() 입니다.
#
print("=" * 60)
print("[3-14]")


def load_names(path):
    """-> {메일: 이름} 딕셔너리"""
    lines = read_file(path)[1:]  # 헤더 제외
    email_name = {}
    for line in lines:
        splited = line.split(",")
        if len(splited) != 4:
            continue
        name_raw, email_raw, region, point_raw = splited
        name = name_raw.strip()
        email = email_raw.strip().lower()
        email_name[email] = name
    return email_name


def fill(template, name, book):
    return template.format(이름=name, 도서=book)


def make_notices(template, names, path):
    """-> (안내문 목록, 명단에 없는 메일 수, 겹친 줄 수)"""
    pass


output_path = "notices.txt"
template = read_file("notice_template.txt")[0]
members = read_file("members.csv")
loans_nov = read_file("loans_nov.csv")
# ---------------------------------------------------------------------
# ^^ 여기까지 치고 실행 -- 이렇게 나오면 맞습니다
#    안내문 10통 -> notices.txt (명단에 없는 메일 1통 · 겹친 줄 1줄)
#    김하늘님, 빌려 가신 「어린 왕자」 반납일을 확인해 주세요.
#    이준서님, 빌려 가신 「파이썬 입문」 반납일을 확인해 주세요.
#    박다은님, 빌려 가신 「모모」 반납일을 확인해 주세요.
#    김하늘님, 빌려 가신 「데미안」 반납일을 확인해 주세요.
#    최민재님, 빌려 가신 「토지」 반납일을 확인해 주세요.
#    최민재님, 빌려 가신 「코스모스」 반납일을 확인해 주세요.
#    회원님, 빌려 가신 「셜록 홈즈」 반납일을 확인해 주세요.
#    오시후님, 빌려 가신 「나무」 반납일을 확인해 주세요.
#    임채원님, 빌려 가신 「모모」 반납일을 확인해 주세요.
#    임채원님, 빌려 가신 「데미안」 반납일을 확인해 주세요.
#  (둘째 줄부터는 notices.txt 를 다시 읽어 찍은 것입니다)
# ---------------------------------------------------------------------


# =====================================================================
# [3-15] (15/20) 택배 묶음 배송 박스 배정
# =====================================================================
#  [요청] 같은 분께 가는 택배는 박스 하나로 묶어 보내려고요. 박스 하나에 20kg 까지라
#         넘치면 새 박스를 써 주세요. 무게가 이상한 건 따로 모아 알려 주시고요.
#
#  받는 것)  data/parcels.csv (「수령인,물건,무게kg」, BOM 있음)
#  할 일)
#    1. load_parcels(path, limit) -> (수령인별 딕셔너리, 확인 필요 목록)
#       수령인별 딕셔너리 = 수령인: [(물건, 무게), ...]   확인 필요 목록 = 글자 목록
#    2. pack(parcels, limit) -> 박스 목록 [(무게 합, "물건, 물건"), ...]
#    3. write_plan(path, groups, problems, limit) -> 박스 줄, 확인 필요 줄 순서로 씁니다.
#    4. 한도 20 으로 box_plan.txt 에 쓰고, 건수를 찍은 뒤 쓴 파일을 다시 읽어 찍으세요.
#    -> 아래 화면처럼 8줄
#  규칙)  칸이 3개가 아닌 줄은 건너뜁니다. 수령인은 처음 나온 순서, 물건은 파일 순서대로 담습니다.
#         지금 박스에 더해 한도를 넘으면 새 박스를 엽니다(한도와 같으면 담습니다).
#         새 박스를 열면 앞 박스에는 다시 담지 않습니다.
#         무게가 빈칸이거나 한도보다 무거운 물건은 박스에 넣지 않고 확인 필요로 모읍니다(파일 순서).
#         무게는 소수 첫째 자리까지. box_plan.txt 는 utf-8.
#
#  ★ 막히면 2-7 을 다시 보세요.
#
print("=" * 60)
print("[3-15]")


# ---------------------------------------------------------------------
# ^^ 여기까지 치고 실행 -- 이렇게 나오면 맞습니다
#    수령인 3명 / 확인 필요 2건 -> box_plan.txt
#    김하늘 박스 1/2 20.0kg: 쌀, 세제, 라면 한 상자
#    김하늘 박스 2/2 11.0kg: 고양이 모래, 휴지
#    이준서 박스 1/2 18.0kg: 생수 한 묶음, 전기밥솥
#    이준서 박스 2/2 4.0kg: 커피 원두, 양말
#    박다은 박스 1/1 1.5kg: 수건 세트
#    확인 필요: 박다은 접이식 책상 23.0kg (한도 넘음)
#    확인 필요: 박다은 행주 (무게 빈칸)
#  (둘째 줄부터는 box_plan.txt 를 다시 읽어 찍은 것입니다)
# ---------------------------------------------------------------------


# =====================================================================
# [3-16] (16/20) 출결 요약과 수료 판정
# =====================================================================
#  [요청] 이번 기수 출결표로 사람마다 출석률과 수료 여부를 뽑아 주세요.
#         지각은 세 번을 결석 한 번으로 칩니다.
#
#  받는 것)  data/attendance.csv (머리줄 「이름,1회,...,10회」, 한 줄에 한 사람, BOM 있음)
#  할 일)
#    1. read_attendance(path) -> [(이름, 상태 칸 목록), ...]
#    2. count_status(cells) -> ({"출석": 수, "지각": 수, "결석": 수}, 오타 칸 목록)
#    3. judge(counts) -> (출석률, 판정)   판정은 "수료" · "미수료" · "판정 불가"
#    4. 사람마다 한 줄, 오타 칸은 그 아래 한 줄씩, 끝에 판정별 인원을 출력하세요.
#    -> 아래 화면처럼 8줄
#  규칙)  머리줄은 건너뜁니다. 칸은 앞뒤 공백을 뗍니다.
#         출석·지각·결석이 아닌 칸은 오타라 계산에서 뺍니다.
#         수업일수 = 출석 + 지각 + 결석 (오타 칸은 세지 않습니다)
#         지각 3번은 결석 1번으로 칩니다. 3번이 못 되는 나머지 지각은 출석입니다.
#         출석률 = (수업일수 - 결석으로 치는 수) / 수업일수 x 100, 소수 첫째 자리까지
#         출석률 80 이상이면 수료. 수업일수가 0 이면 판정 불가(출석률은 0.0)
#
#  ★ 막히면 2-3 을 다시 보세요.
#
# TODO: 여기에 코드를 쓰세요


# ---------------------------------------------------------------------
# ^^ 여기까지 치고 실행 -- 이렇게 나오면 맞습니다
#    김하늘  출석 9 지각 1 결석 0  출석률 100.0% 수료
#    이준서  출석 6 지각 3 결석 1  출석률 80.0% 수료
#    박다은  출석 4 지각 4 결석 2  출석률 70.0% 미수료
#    최민재  출석 7 지각 0 결석 2  출석률 77.8% 미수료
#      확인 필요: '출썩' (계산에서 뺌)
#    한지우  출석 7 지각 0 결석 3  출석률 70.0% 미수료
#    윤가온  출석 0 지각 0 결석 0  판정 불가
#    수료 2명 / 미수료 3명 / 판정 불가 1명
# ---------------------------------------------------------------------


# =====================================================================
# [3-17] (17/20) 삼킨 예외에서 범인 찾기
# =====================================================================
#  [요청] 단어장 맞힌 횟수 합계가 1 이래요. 에러는 안 났는데 이상해요.
#         원인을 찾아 고치고, 버린 줄은 왜 버렸는지 보이게 해 주세요.
#
#  받는 것)  data/wordbook.csv (「영어,뜻,맞힌횟수」, BOM 있음) · 아래 주어진 코드(지우지 마세요)
#  할 일)
#    1. 주어진 코드를 그대로 돌려 「고치기 전」 줄을 보세요.
#    2. broken_total 의 except: 를 except ValueError: 로 바꿔 돌리고 에러 마지막 줄을 보세요.
#       범인을 주석으로 적고, except: 로 되돌리세요.
#    3. fixed_total(path) -> (합계, 센 줄 수, 버린 줄 [(줄번호, 사유), ...])
#    4. 「고친 뒤」 줄과 버린 줄을 출력하세요.
#    -> 아래 화면처럼 7줄
#  규칙)  줄번호는 머리줄이 1번입니다. 줄은 앞뒤 공백을 떼고 쉼표로 자릅니다.
#         칸이 3개가 아니면 버립니다. 이것은 숫자로 바꾸기 전에 봅니다.
#         맞힌횟수(셋째 칸)가 숫자로 안 바뀌면 버립니다. 사유의 값은 앞뒤 공백을 뗀 것입니다.
#         에러는 줄마다 잡습니다. 한 줄이 틀려도 다음 줄로 넘어갑니다.
#
#  ★ 막히면 3-3 을 다시 보세요.
#
def broken_total(path):
    total = 0
    counted = 0
    no = 0
    with open(path, encoding="utf-8-sig") as f:
        for line in f:
            no = no + 1
            if no == 1:
                continue
            try:
                cells = line.strip().split(",")
                total = total + int(cells[3])
                counted = counted + 1
            except:
                continue
    return total, counted


total, counted = broken_total("wordbook.csv")
print(f"고치기 전: 합계 {total}회 / 센 줄 {counted}줄")

# TODO: 여기에 코드를 쓰세요


# ---------------------------------------------------------------------
# ^^ 여기까지 치고 실행 -- 이렇게 나오면 맞습니다
#    고치기 전: 합계 1회 / 센 줄 1줄
#    고친 뒤: 합계 26회 / 센 줄 7줄 / 버린 줄 5줄
#      4번 줄: 숫자 아님 ''
#      7번 줄: 숫자 아님 '두번'
#      9번 줄: 칸 1개
#      11번 줄: 칸 1개
#      13번 줄: 칸 4개
#  (9번 줄은 빈 줄입니다)
# ---------------------------------------------------------------------


# =====================================================================
# [3-18] (18/20) 할인 이벤트 설정 검증
# =====================================================================
#  [요청] 5월 1일에 켤 할인 이벤트 설정이에요. 잘못 적힌 것은 빼고,
#         그날 쓸 수 있는 것만 valid_promos.json 으로 주세요.
#
#  받는 것)  data/promo_config.json (이벤트 딕셔너리 11개가 든 리스트, utf-8)
#  할 일)
#    1. to_date(text) -> 날짜   ("2026-04-01" -> datetime.date(2026, 4, 1))
#    2. check_promo(promo, base_day) -> 탈락 사유 글자 (통과면 "")
#    3. filter_promos(promos, base_day) -> (통과 목록, 탈락 목록 [(번호, 코드, 사유), ...])
#    4. 기준일 2026-05-01 로 걸러 탈락을 출력하고, 통과 목록을 valid_promos.json 에 쓰세요.
#    5. valid_promos.json 을 다시 읽어 이벤트마다 한 줄씩 출력하세요.
#    -> 아래 화면처럼 12줄
#  규칙)  이벤트마다 아래 순서로 보고, 처음 걸린 사유 하나만 씁니다.
#           필수 키  required 에서 빠진 키 (빠진 게 여럿이면 required 순서로 첫 키)
#           할인율  rate 가 1~50 밖 (1 과 50 은 통과)
#           기간    시작 > 끝 -> 「기간 거꾸로」, 기준일 < 시작 -> 「시작 전」,
#                   기준일 > 끝 -> 「이미 끝남」 을 이 차례로 (시작일·끝날 당일은 기간 안)
#         번호는 파일 순서로 1번부터, 코드가 없으면 「(코드 없음)」 입니다.
#         쓰기는 utf-8 · ensure_ascii=False · indent=2. 통과한 이벤트는 고치지 않고 씁니다.
#
#  ★ 막히면 2-17 을 다시 보세요.
#  ── 힌트 ── datetime.date 끼리도 < 로 비교됩니다.
#
required = ["code", "name", "rate", "start", "end"]

# TODO: 여기에 코드를 쓰세요


# ---------------------------------------------------------------------
# ^^ 여기까지 치고 실행 -- 이렇게 나오면 맞습니다
#    3번 MEGA120: 할인율 범위 밖 (120)
#    4번 NOEND5: 필수 키 없음 (end)
#    5번 XMAS20: 이미 끝남
#    6번 SUMMER20: 시작 전
#    8번 ZERO0: 할인율 범위 밖 (0)
#    9번 (코드 없음): 필수 키 없음 (code)
#    10번 BACKWARD: 기간 거꾸로
#    통과 4개 / 탈락 7개 -> valid_promos.json
#    SPRING10  10%  2026-04-01 ~ 2026-05-31  봄맞이 할인
#    WELCOME15  15%  2026-01-01 ~ 2026-12-31  첫 주문 할인
#    LASTDAY30  30%  2026-04-25 ~ 2026-05-01  봄 마감 할인
#    MAYDAY50  50%  2026-05-01 ~ 2026-05-05  5월 첫날 할인
# ---------------------------------------------------------------------


# =====================================================================
# [3-19] (19/20) 가계부와 카드 내역 대조
# =====================================================================
#  [요청] 5월 가계부랑 카드 명세서가 안 맞아요. 날짜와 가게로 짝지어 어디가 다른지 알려 주세요.
#
#  받는 것)  data/ledger.csv 「날짜,가게,금액」 · data/card_bill.csv 「이용일,가맹점,이용금액」
#            (둘 다 BOM 있음. 카드 금액은 "4,500" 처럼 따옴표 안에 쉼표가 있습니다)
#  할 일)
#    1. read_amounts(path) -> {(날짜, 가게): 금액}   금액은 정수, 두 파일에 같은 함수
#    2. compare(ledger, card) -> (결과 줄 목록, 건수 딕셔너리)
#       건수 딕셔너리의 키는 "일치" · "불일치" · "가계부에만" · "카드에만"
#    3. 결과 줄을 한 줄씩, 끝에 건수를 출력하세요.
#    -> 아래 화면처럼 9줄
#  규칙)  머리줄과 칸이 3개가 아닌 줄(빈 줄 포함)은 건너뜁니다. 날짜·가게는 앞뒤 공백을 뗍니다.
#         한 파일 안에 같은 날 같은 가게는 한 번뿐입니다.
#         가계부 순서로 일치·불일치·가계부에만을 먼저, 그 뒤 카드 순서로 카드에만을 씁니다.
#
#  ★ 막히면 2-19 를 다시 보세요.
#  ── 힌트 ── split 은 따옴표 안 쉼표까지 자릅니다. csv 모듈의 csv.reader 는 안 자릅니다.
#
# TODO: 여기에 코드를 쓰세요


# ---------------------------------------------------------------------
# ^^ 여기까지 치고 실행 -- 이렇게 나오면 맞습니다
#    일치: 2026-05-01 동네빵집 6,500원
#    일치: 2026-05-01 카페 봄 4,500원
#    불일치: 2026-05-02 편의점 가계부 3,200원 / 카드 3,700원
#    일치: 2026-05-03 화장품 가게 23,000원
#    가계부에만: 2026-05-04 김밥집 8,000원
#    일치: 2026-05-05 동네마트 54,300원
#    일치: 2026-05-06 서점 15,000원
#    카드에만: 2026-05-07 영화관 13,500원
#    일치 5건 / 불일치 1건 / 가계부에만 1건 / 카드에만 1건
# ---------------------------------------------------------------------


# =====================================================================
# [3-20] (20/20) 도서관 운영 보고서 -- 마지막 관문
# =====================================================================
#  [요청] 회원 명단·대출 기록·열람실 방문 기록을 메일로 묶어 회원마다 한 줄씩 보고서를
#         써 주세요. 명단에 없는 사람의 기록도 따로 세 주시고요.
#
#  받는 것)  data/members.csv 「이름,메일,도시,포인트」
#            data/loans.csv 「도서,회원메일,대출일수,연장횟수」
#            data/visits.csv 「날짜,방문자메일,머문분」 (셋 다 BOM 있음)
#  할 일)
#    1. read_rows(path, size) -> [[칸, 칸, ...], ...]
#       칸이 size 개인 줄만, 칸마다 앞뒤 공백을 떼고 메일(둘째 칸)은 소문자로
#    2. member_names(rows) -> {메일: 이름}
#    3. build_report(names, loans, visits) -> 보고서 줄 목록
#    4. 보고서를 library_report.txt 에 utf-8 로 쓰고 몇 줄 썼는지 출력하세요.
#    5. library_report.txt 를 다시 읽어 한 줄씩 출력하세요.
#    -> 아래 화면처럼 15줄
#  규칙)  세 파일 모두 머리줄은 건너뜁니다. 세 파일은 정리한 메일로 잇습니다.
#         회원  메일에 @ 가 없으면 뺍니다. 같은 메일이 또 나오면 처음 사람만. 명단 순서로 씁니다.
#         대출  대출일수·연장횟수는 보지 않습니다. 메일과 도서가 둘 다 같은 줄은 한 번만 셉니다.
#         방문  머문분이 숫자가 아니면(빈칸 포함) 뺍니다. 똑같은 줄이 또 나와도 줄마다 셉니다.
#         명단에 없는 메일의 대출은 도서와 메일을 한 줄씩, 방문은 건수만 씁니다.
#
#  ★ 막히면 2-20 을 다시 보세요.
#
# TODO: 여기에 코드를 쓰세요


# ---------------------------------------------------------------------
# ^^ 여기까지 치고 실행 -- 이렇게 나오면 맞습니다
#    14줄 썼습니다 -> library_report.txt
#    도서관 운영 보고서 (회원 8명)
#    김하늘: 대출 1권, 열람실 0분
#    이준서: 대출 1권, 열람실 12분
#    박다은: 대출 0권, 열람실 0분
#    최민재: 대출 1권, 열람실 0분
#    한지우: 대출 1권, 열람실 8분
#    오시후: 대출 1권, 열람실 20분
#    임채원: 대출 1권, 열람실 45분
#    윤가온: 대출 0권, 열람실 0분
#    겹친 대출 기록 1건은 한 번만 셌습니다
#    명단에 없는 대출 2건
#    - 모모 (seoyeon@example.com)
#    - 데미안 (taeyun.example.com)
#    명단에 없는 방문 4건
# ---------------------------------------------------------------------
