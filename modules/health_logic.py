import math
import os
from health_db import HealthRecord, HealthManager


# ------------------------------------------------------------
# 통계 계산용 함수 (평균, 표준편차)
# ------------------------------------------------------------
def average(numbers):
    """숫자 리스트의 평균을 반환한다."""
    return sum(numbers) / len(numbers)


def std_dev(numbers):
    """숫자 리스트의 표준편차(모표준편차)를 반환한다."""
    avg = average(numbers)
    total = 0
    for n in numbers:
        total += (n - avg) ** 2
    return math.sqrt(total / len(numbers))


# ------------------------------------------------------------
# 모듈2 : HealthManager 에 CRUD / 검색 / 통계 기능을 추가한 클래스
# (GUI 없이 메모리의 데이터만 관리한다. 출력은 하지 않고 값만 반환한다.)
# ------------------------------------------------------------
class HealthLogic(HealthManager):

    # ---------- 중복 체크 ----------
    def is_duplicate(self, name, birth_year, gender):
        """이름 + 생년 + 성별이 모두 같으면 중복으로 본다."""
        for r in self.records:
            if r.name == name and r.birth_year == birth_year and r.gender == gender:
                return True
        return False

    # ---------- 1. 등록 (Create) ----------
    def add_person(self, name, birth_year, gender, height, weight):
        """건강정보 1명을 등록한다. (성공 여부, 메시지)를 반환한다."""
        name = name.strip()
        if name == "":
            return False, "이름을 입력하세요."

        try:
            birth_year = int(birth_year)
            height = float(height)
            weight = float(weight)
        except ValueError:
            return False, "생년, 키, 몸무게는 숫자로 입력하세요."

        if gender != "남" and gender != "여":
            return False, "성별은 '남' 또는 '여'로 입력하세요."
        if height <= 0 or weight <= 0:
            return False, "키와 몸무게는 0보다 커야 합니다."
        if self.is_duplicate(name, birth_year, gender):
            return False, "이미 등록된 사람입니다."

        new_id = self.create_id()
        record = HealthRecord(new_id, name, birth_year, gender, height, weight)
        self.records.append(record)
        return True, f"등록 완료 (식별번호: {new_id})"

    def add_from_csv(self, path):
        """CSV 파일의 여러 사람을 한꺼번에 등록한다. (성공 수, 실패 수)를 반환한다."""
        import csv
        success = 0
        fail = 0
        try:
            with open(path, "r", encoding="utf-8-sig") as f:
                for row in csv.DictReader(f):
                    ok, msg = self.add_person(
                        row["name"], row["birth_year"], row["gender"],
                        row["height"], row["weight"]
                    )
                    if ok:
                        success += 1
                    else:
                        fail += 1
        except (OSError, KeyError):
            return 0, 0
        return success, fail

    # ---------- 2. 조회 / 검색 (Retrieve) ----------
    def get_all(self):
        """전체 목록을 딕셔너리 리스트로 반환한다."""
        return [r.to_dict() for r in self.records]

    def find_by_id(self, id):
        """식별번호로 레코드 1개를 찾는다. 없으면 None."""
        for r in self.records:
            if r.id == id:
                return r
        return None

    def search(self, keyword):
        """이름 또는 식별번호에 keyword가 들어간 사람들을 리스트로 반환한다."""
        result = []
        for r in self.records:
            if keyword in r.name or keyword in r.id:
                result.append(r.to_dict())
        return result

    def search_by_status(self, status):
        """비만도 상태(저체중/정상/과체중/비만)로 검색한다."""
        result = []
        for r in self.records:
            if r.status == status:
                result.append(r.to_dict())
        return result

    # ---------- 3. 수정 (Update) ----------
    def update_record(self, id, height=None, weight=None):
        """키/몸무게를 수정하고 BMI와 비만도를 다시 계산한다.
        height, weight 가 None 이면 기존 값을 그대로 쓴다."""
        old = self.find_by_id(id)
        if old is None:
            return False, "해당 식별번호가 없습니다."

        try:
            if height is None:
                height = old.height
            if weight is None:
                weight = old.weight
            height = float(height)
            weight = float(weight)
        except ValueError:
            return False, "키와 몸무게는 숫자로 입력하세요."

        if height <= 0 or weight <= 0:
            return False, "키와 몸무게는 0보다 커야 합니다."

        # 새 HealthRecord 를 만들면 BMI, 비만도가 자동으로 다시 계산된다.
        new = HealthRecord(old.id, old.name, old.birth_year, old.gender, height, weight)
        index = self.records.index(old)
        self.records[index] = new
        return True, f"수정 완료 (BMI: {new.bmi}, 상태: {new.status})"

    # ---------- 4. 삭제 (Delete) ----------
    def delete_record(self, id):
        """식별번호로 레코드를 삭제한다."""
        record = self.find_by_id(id)
        if record is None:
            return False, "해당 식별번호가 없습니다."
        self.records.remove(record)
        return True, "삭제 완료"

    # ---------- 5. 통계 ----------
    def get_statistics(self):
        """인원수, 평균, 표준편차, 상태별 인원을 딕셔너리로 반환한다. 데이터가 없으면 None."""
        if len(self.records) == 0:
            return None

        heights = []
        weights = []
        bmis = []
        status_count = {"저체중": 0, "정상": 0, "과체중": 0, "비만": 0}
        for r in self.records:
            heights.append(r.height)
            weights.append(r.weight)
            bmis.append(r.bmi)
            status_count[r.status] += 1

        return {
            "count": len(self.records),
            "avg_height": round(average(heights), 2),
            "avg_weight": round(average(weights), 2),
            "avg_bmi": round(average(bmis), 2),
            "std_height": round(std_dev(heights), 2),
            "std_weight": round(std_dev(weights), 2),
            "std_bmi": round(std_dev(bmis), 2),
            "status_count": status_count,
        }

    # ---------- 6, 7. 파일 가져오기 / 저장 (모듈1 연결) ----------
    def load_from_file(self, kind):
        """kind: json / csv / txt / pickle. 파일을 읽어 self.records 에 넣는다."""
        if kind == "json":
            data = self.load_json()
        elif kind == "csv":
            data = self.load_csv()
        elif kind == "txt":
            data = self.load_txt()
        elif kind == "pickle":
            data = self.load_pickle()
        else:
            return False, "지원하지 않는 형식입니다."

        if len(data) == 0:
            return False, "읽어온 데이터가 없습니다."

        records = []
        try:
            for d in data:
                # CSV 는 값이 전부 문자열이라 int, float 로 바꿔 준다.
                records.append(HealthRecord(
                    d["id"], d["name"], int(d["birth_year"]), d["gender"],
                    float(d["height"]), float(d["weight"])
                ))
        except (KeyError, ValueError):
            return False, "파일 내용이 올바르지 않습니다."

        self.records = records

        # 다음 식별번호가 기존 번호와 겹치지 않도록 번호를 이어서 부여한다.
        biggest = 0
        for r in self.records:
            n = int(r.id[-4:])
            if n > biggest:
                biggest = n
        self.number = biggest + 1
        return True, f"{len(self.records)}명 불러오기 완료"

    def save_to_file(self, kind):
        """kind 형식으로 현재 목록을 저장한다."""
        if len(self.records) == 0:
            return False, "저장할 데이터가 없습니다."
        try:
            os.makedirs("data", exist_ok=True)   # data 폴더가 없으면 만든다
            if kind == "json":
                self.save_json()
            elif kind == "csv":
                self.save_csv()
            elif kind == "txt":
                self.save_txt()
            elif kind == "pickle":
                self.save_pickle()
            else:
                return False, "지원하지 않는 형식입니다."
        except OSError:
            return False, "파일 저장에 실패했습니다."
        return True, f"{kind} 저장 완료"


# ------------------------------------------------------------
# 출력 함수 (HealthLogic 은 출력하지 않고, 여기서만 print 한다)
# ------------------------------------------------------------
def print_record(d):
    print(f"{d['id']} | {d['name']} | {d['birth_year']}년생 | {d['gender']} | "
          f"키 {d['height']}cm | 몸무게 {d['weight']}kg | BMI {d['bmi']} | {d['status']}")


def print_list(records):
    if len(records) == 0:
        print("데이터가 없습니다.")
        return
    for d in records:
        print_record(d)
    print(f"(총 {len(records)}명)")


def print_statistics(s):
    if s is None:
        print("통계를 낼 데이터가 없습니다.")
        return
    print(f"인원수      : {s['count']}명")
    print(f"평균 키     : {s['avg_height']}cm  (표준편차 {s['std_height']})")
    print(f"평균 몸무게 : {s['avg_weight']}kg  (표준편차 {s['std_weight']})")
    print(f"평균 BMI    : {s['avg_bmi']}  (표준편차 {s['std_bmi']})")
    for status, cnt in s["status_count"].items():
        print(f"  {status}: {cnt}명")


def ask_file_kind():
    """저장/불러오기 형식을 입력받는다."""
    print("1.json  2.csv  3.txt  4.pickle")
    choice = input("형식 선택: ")
    kinds = {"1": "json", "2": "csv", "3": "txt", "4": "pickle"}
    return kinds.get(choice)


# ------------------------------------------------------------
# main : 콘솔(TUI) 응용 프로그램
# ------------------------------------------------------------
def main():
    manager = HealthLogic()

    # 모듈1로 저장된 파일이 있으면 시작할 때 읽어서 넘겨준다.
    ok, msg = manager.load_from_file("json")
    print(msg if ok else "저장된 JSON 파일이 없어 빈 상태로 시작합니다.")

    while True:
        print("\n------------- 건강정보 관리 시스템 ------")
        print("1. 추가")
        print("2. 목록 조회")
        print("3. 검색 및 상세조회")
        print("4. 수정 및 삭제")
        print("5. 통계조회")
        print("6. 파일에서 가져오기 (모듈1)")
        print("7. 파일로 저장 (모듈1)")
        print("0. 종료")
        menu = input("메뉴 선택: ")

        if menu == "1":
            name = input("이름: ")
            birth_year = input("생년: ")
            gender = input("성별(남/여): ")
            height = input("키(cm): ")
            weight = input("몸무게(kg): ")
            ok, msg = manager.add_person(name, birth_year, gender, height, weight)
            print(msg)

        elif menu == "2":
            print_list(manager.get_all())

        elif menu == "3":
            print("1. 이름/식별번호 검색   2. 비만도 상태로 검색")
            sub = input("선택: ")
            if sub == "1":
                keyword = input("검색어: ")
                print_list(manager.search(keyword))
            elif sub == "2":
                status = input("상태(저체중/정상/과체중/비만): ")
                print_list(manager.search_by_status(status))
            else:
                print("잘못된 선택입니다.")

        elif menu == "4":
            id = input("대상 식별번호(예: P2026-0001): ")
            record = manager.find_by_id(id)
            if record is None:
                print("해당 식별번호가 없습니다.")
            else:
                print_record(record.to_dict())
                sub = input("1. 수정  2. 삭제 : ")
                if sub == "1":
                    # 그냥 엔터를 치면 기존 값을 유지한다.
                    h = input("새 키(엔터=유지): ")
                    w = input("새 몸무게(엔터=유지): ")
                    if h == "":
                        h = None
                    if w == "":
                        w = None
                    ok, msg = manager.update_record(id, h, w)
                    print(msg)
                elif sub == "2":
                    sure = input("정말 삭제할까요? (y/n): ")
                    if sure == "y":
                        ok, msg = manager.delete_record(id)
                        print(msg)
                else:
                    print("잘못된 선택입니다.")

        elif menu == "5":
            print_statistics(manager.get_statistics())

        elif menu == "6":
            kind = ask_file_kind()
            if kind is None:
                print("잘못된 선택입니다.")
            else:
                ok, msg = manager.load_from_file(kind)
                print(msg)

        elif menu == "7":
            kind = ask_file_kind()
            if kind is None:
                print("잘못된 선택입니다.")
            else:
                ok, msg = manager.save_to_file(kind)
                print(msg)

        elif menu == "0":
            print("프로그램을 종료합니다.")
            break

        else:
            print("0~7 중에서 선택하세요.")


if __name__ == "__main__":
    main()