# 할 일 관리 프로그램
# 할 일 목록은 todos.json 파일에 저장되어, 프로그램을 껐다 켜도 남아 있습니다.

import json  # 파이썬 기본 기능이라 따로 설치할 필요 없음
from pathlib import Path

# rich: 터미널에 표와 색깔 글자를 예쁘게 보여 주는 패키지 (uv add rich 로 설치함)
from rich.console import Console
from rich.table import Table
from rich.markup import escape

# console: rich로 화면에 출력할 때 쓰는 도구 (print 대신 console.print 사용)
console = Console()

# 저장 파일 위치: main.py와 같은 폴더의 todos.json
# (어느 폴더에서 실행하든 항상 같은 파일을 쓰도록 main.py 위치를 기준으로 정함)
TODO_FILE = Path(__file__).parent / "todos.json"


def load_todos():
    """todos.json 파일에서 할 일 목록을 불러옵니다.
    파일이 없으면 빈 목록으로 시작합니다."""
    if not TODO_FILE.exists():
        return []
    try:
        with open(TODO_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError:
        # 파일 내용이 깨져서 읽을 수 없는 경우
        print("todos.json 파일을 읽을 수 없어서 빈 목록으로 시작합니다.")
        return []


def save_todos(todos):
    """할 일 목록을 todos.json 파일에 저장합니다."""
    with open(TODO_FILE, "w", encoding="utf-8") as f:
        # ensure_ascii=False: 한글이 깨지지 않고 그대로 저장됨
        # indent=2: 사람이 열어 봐도 읽기 쉽게 줄을 맞춰 저장
        json.dump(todos, f, ensure_ascii=False, indent=2)


def show_todos(todos):
    """할 일 목록을 번호, 상태, 할 일 3칸짜리 표로 보여 줍니다."""
    if not todos:
        print("할 일이 없습니다.")
        return
    # 번호와 할 일을 짝지어서 표 그리는 함수에 넘김 (번호는 1부터)
    print_table("할 일 목록", list(enumerate(todos, start=1)))


def print_table(title, numbered_todos):
    """(번호, 할 일) 짝들의 목록을 받아 표로 그려 줍니다.
    목록 보기와 검색 결과 보기에서 함께 사용합니다."""
    # 표 만들기: 맨 위에 제목을 붙이고, 칸(열) 3개를 만듦
    table = Table(title=title)
    table.add_column("번호", justify="right")  # 숫자는 오른쪽 정렬
    table.add_column("상태", justify="center")  # 상태는 가운데 정렬
    table.add_column("할 일")

    for i, todo in numbered_todos:
        if todo["done"]:
            # [green]...[/green] 사이 글자는 초록색으로 보임
            status = "[green]완료[/green]"
        else:
            status = "미완료"
        # escape: 할 일 제목에 [ ] 기호가 들어 있어도 rich가 색깔 명령으로
        # 착각하지 않고, 적힌 글자 그대로 보여 주도록 처리
        table.add_row(str(i), status, escape(todo["title"]))

    console.print(table)  # 완성된 표를 화면에 출력


def add_todo(todos):
    """새 할 일을 추가합니다."""
    title = input("추가할 할 일: ").strip()
    if not title:
        print("제목이 비어 있어서 추가하지 않았습니다.")
        return
    # 할 일 하나는 '제목'과 '완료 여부'를 가진 딕셔너리로 저장
    todos.append({"title": title, "done": False})
    save_todos(todos)  # 바뀐 목록을 바로 파일에 저장
    print(f"'{title}'을(를) 추가했습니다.")


def choose_number(todos, message):
    """사용자에게 할 일 번호를 입력받아 목록의 위치(인덱스)를 돌려줍니다.
    잘못 입력하면 None을 돌려줍니다."""
    if not todos:
        print("할 일이 없습니다.")
        return None
    show_todos(todos)
    text = input(message).strip()
    # 숫자가 아닌 값을 입력한 경우
    if not text.isdigit():
        print("숫자를 입력해 주세요.")
        return None
    number = int(text)
    # 목록에 없는 번호를 입력한 경우
    if number < 1 or number > len(todos):
        print("없는 번호입니다.")
        return None
    # 사람이 보는 번호는 1부터, 파이썬 목록은 0부터 시작하므로 1을 뺌
    return number - 1


def complete_todo(todos):
    """선택한 할 일을 완료로 표시합니다."""
    index = choose_number(todos, "완료할 번호: ")
    if index is None:
        return
    todos[index]["done"] = True
    save_todos(todos)  # 바뀐 목록을 바로 파일에 저장
    print(f"'{todos[index]['title']}'을(를) 완료했습니다.")


def delete_todo(todos):
    """선택한 할 일을 삭제합니다."""
    index = choose_number(todos, "삭제할 번호: ")
    if index is None:
        return
    removed = todos.pop(index)  # 목록에서 꺼내면서 지움
    save_todos(todos)  # 바뀐 목록을 바로 파일에 저장
    print(f"'{removed['title']}'을(를) 삭제했습니다.")


def search_todos(todos):
    """검색어가 제목에 들어 있는 할 일만 골라서 보여 줍니다."""
    keyword = input("검색어: ").strip()
    if not keyword:
        print("검색어가 비어 있습니다.")
        return

    # 검색어가 제목에 들어 있는 할 일만 골라 담음
    # 번호는 전체 목록에서의 원래 번호를 그대로 유지해서,
    # 검색 결과를 보고 바로 완료/삭제 번호로 쓸 수 있게 함
    # lower(): 영어 대소문자를 구분하지 않고 찾기 위해 모두 소문자로 바꿔서 비교
    found = [
        (i, todo)
        for i, todo in enumerate(todos, start=1)
        if keyword.lower() in todo["title"].lower()
    ]

    if not found:
        print(f"'{keyword}'이(가) 들어간 할 일이 없습니다.")
        return
    print_table(f"'{escape(keyword)}' 검색 결과", found)


def main():
    todos = load_todos()  # 시작할 때 파일에서 할 일 목록을 불러옴

    # 5번(종료)을 고를 때까지 계속 반복
    while True:
        print()
        print("===== 할 일 관리 =====")
        print("1. 목록 보기  2. 추가  3. 완료  4. 삭제  5. 종료  6. 검색")
        choice = input("메뉴 선택: ").strip()

        if choice == "1":
            show_todos(todos)
        elif choice == "2":
            add_todo(todos)
        elif choice == "3":
            complete_todo(todos)
        elif choice == "4":
            delete_todo(todos)
        elif choice == "5":
            print("프로그램을 종료합니다.")
            break  # 반복문을 빠져나감
        elif choice == "6":
            search_todos(todos)
        else:
            print("1~6 중에서 골라 주세요.")


# 이 파일을 직접 실행했을 때만 main()을 호출
if __name__ == "__main__":
    main()
