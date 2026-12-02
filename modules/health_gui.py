
import tkinter as tk
from tkinter import ttk, messagebox
import json
import os

# 건강정보를 저장할 리스트
people = []

# 저장할 파일 이름
FILE_NAME = "health_data.json"


# BMI 계산 함수
def calculate_bmi(height, weight):
    bmi = weight / ((height / 100) ** 2)

    if bmi < 18.5:
        status = "저체중"
    elif bmi < 23:
        status = "정상"
    elif bmi < 25:
        status = "과체중"
    else:
        status = "비만"

    return round(bmi, 2), status


# 화면에 입력된 정보 가져오기
def get_input():
    name = name_entry.get()
    birth = birth_entry.get()
    gender = gender_box.get()

    try:
        height = float(height_entry.get())
        weight = float(weight_entry.get())

        if height <= 0 or weight <= 0:
            messagebox.showwarning("오류", "키와 몸무게는 0보다 커야 합니다.")
            return None

    except ValueError:
        messagebox.showwarning("오류", "키와 몸무게를 숫자로 입력하세요.")
        return None

    if name == "" or birth == "" or gender == "":
        messagebox.showwarning("오류", "모든 정보를 입력하세요.")
        return None

    bmi, status = calculate_bmi(height, weight)

    return {
        "id": "",
        "name": name,
        "birth": birth,
        "gender": gender,
        "height": height,
        "weight": weight,
        "bmi": bmi,
        "status": status
    }


# 입력창 비우기
def clear_input():
    for entry in entries:
        entry.delete(0, tk.END)

    gender_box.set("")

    selected_id.set("")


# 표에 정보 표시하기
def show_people():
    for item in table.get_children():
        table.delete(item)

    for person in people:
        table.insert(
            "",
            tk.END,
            values=(
                person["id"],
                person["name"],
                person["birth"],
                person["gender"],
                person["height"],
                person["weight"],
                person["bmi"],
                person["status"]
            )
        )


# 파일에 저장하기
def save_file():
    try:
        with open(FILE_NAME, "w", encoding="utf-8") as file:
            json.dump(people, file, ensure_ascii=False, indent=4)

    except Exception as error:
        messagebox.showerror("오류", str(error))


# 파일에서 불러오기
def load_file():
    global people

    if os.path.exists(FILE_NAME):
        try:
            with open(FILE_NAME, "r", encoding="utf-8") as file:
                people = json.load(file)

        except Exception:
            people = []

    show_people()


# 정보 등록하기
def add_person():
    person = get_input()

    if person is None:
        return

    person["id"] = "P" + str(len(people) + 1).zfill(4)

    people.append(person)

    show_people()
    save_file()
    clear_input()

    messagebox.showinfo("완료", "건강정보를 등록했습니다.")


# 표에서 선택한 사람 가져오기
def select_person(event):
    selected = table.selection()

    if not selected:
        return

    values = table.item(selected[0], "values")

    selected_id.set(values[0])

    name_entry.delete(0, tk.END)
    name_entry.insert(0, values[1])

    birth_entry.delete(0, tk.END)
    birth_entry.insert(0, values[2])

    gender_box.set(values[3])

    height_entry.delete(0, tk.END)
    height_entry.insert(0, values[4])

    weight_entry.delete(0, tk.END)
    weight_entry.insert(0, values[5])


# 정보 수정하기
def update_person():
    person = get_input()

    if person is None:
        return

    if selected_id.get() == "":
        messagebox.showwarning("오류", "수정할 사람을 선택하세요.")
        return

    for old_person in people:
        if old_person["id"] == selected_id.get():
            old_person.update(person)
            old_person["id"] = selected_id.get()

    show_people()
    save_file()
    clear_input()

    messagebox.showinfo("완료", "정보를 수정했습니다.")


# 정보 삭제하기
def delete_person():
    if selected_id.get() == "":
        messagebox.showwarning("오류", "삭제할 사람을 선택하세요.")
        return

    for person in people:
        if person["id"] == selected_id.get():
            people.remove(person)
            break

    show_people()
    save_file()
    clear_input()

    messagebox.showinfo("완료", "정보를 삭제했습니다.")


# 검색하기
def search_person():
    keyword = search_entry.get()

    for item in table.get_children():
        table.delete(item)

    for person in people:
        if keyword in person["name"] or keyword in person["id"]:
            table.insert(
                "",
                tk.END,
                values=(
                    person["id"],
                    person["name"],
                    person["birth"],
                    person["gender"],
                    person["height"],
                    person["weight"],
                    person["bmi"],
                    person["status"]
                )
            )


# 프로그램 화면 만들기
root = tk.Tk()
root.title("BMI 건강관리 프로그램")
root.geometry("900x600")


# 제목
title = tk.Label(
    root,
    text="BMI 건강관리 프로그램",
    font=("맑은 고딕", 20, "bold")
)
title.pack(pady=10)


# 입력 화면
form = tk.Frame(root)
form.pack(pady=10)


# 입력창 이름
labels = ["이름", "생년", "성별", "키(cm)", "몸무게(kg)"]

for i, label in enumerate(labels):
    tk.Label(form, text=label).grid(row=i, column=0, padx=5, pady=5)


# 입력창
name_entry = tk.Entry(form)
birth_entry = tk.Entry(form)

gender_box = ttk.Combobox(
    form,
    values=["남", "여"],
    state="readonly",
    width=17
)

height_entry = tk.Entry(form)
weight_entry = tk.Entry(form)

entries = [
    name_entry,
    birth_entry,
    height_entry,
    weight_entry
]

name_entry.grid(row=0, column=1)
birth_entry.grid(row=1, column=1)
gender_box.grid(row=2, column=1)
height_entry.grid(row=3, column=1)
weight_entry.grid(row=4, column=1)


# 선택한 사람의 ID
selected_id = tk.StringVar()


# 버튼
button_frame = tk.Frame(root)
button_frame.pack(pady=10)

tk.Button(
    button_frame,
    text="등록",
    command=add_person
).grid(row=0, column=0, padx=5)

tk.Button(
    button_frame,
    text="수정",
    command=update_person
).grid(row=0, column=1, padx=5)

tk.Button(
    button_frame,
    text="삭제",
    command=delete_person
).grid(row=0, column=2, padx=5)

tk.Button(
    button_frame,
    text="초기화",
    command=clear_input
).grid(row=0, column=3, padx=5)


# 검색 화면
search_frame = tk.Frame(root)
search_frame.pack(pady=10)

search_entry = tk.Entry(search_frame, width=25)
search_entry.grid(row=0, column=0, padx=5)

tk.Button(
    search_frame,
    text="검색",
    command=search_person
).grid(row=0, column=1)

tk.Button(
    search_frame,
    text="전체보기",
    command=show_people
).grid(row=0, column=2)


# 건강정보 표
columns = (
    "id", "name", "birth", "gender",
    "height", "weight", "bmi", "status"
)

table = ttk.Treeview(
    root,
    columns=columns,
    show="headings",
    height=10
)

column_names = [
    "식별번호", "이름", "생년", "성별",
    "키", "몸무게", "BMI", "상태"
]

for column, name in zip(columns, column_names):
    table.heading(column, text=name)
    table.column(column, width=90, anchor="center")

table.pack(fill="both", expand=True, padx=10, pady=10)


# 표에서 사람을 클릭하면 입력창에 정보 표시
table.bind("<<TreeviewSelect>>", select_person)


# 저장된 정보 불러오기
load_file()


# 프로그램 실행
root.mainloop()
