# Берём функцию, которая переносит длинный текст по границам слов.
from textwrap import fill

# Берем данные дела из файла данных.
from data import CASE_DATA
# Берем общие функции для красивого заголовка и ожидания Enter.
from ui_helpers import WIDTH, print_title, wait_for_enter


# Создайте функцию, которая показывает описание дела.
def show_case_description():
    # Покажите название дела из CASE_DATA["title"] с помощью print_title().
    print_title(CASE_DATA["title"])
    # print_title() уже печатает разделитель под заголовком.
    # Напечатайте описание дела из CASE_DATA["description"].
    print(fill(CASE_DATA["description"], width=WIDTH))
    # Вызовите wait_for_enter(), чтобы игрок успел прочитать текст.
    wait_for_enter()


# Проверяем, что файл запущен напрямую, а не подключен в другой файл через import.
if __name__ == "__main__":
    # Печатаем название проверки, чтобы ученик видел, какой файл он запустил.
    print("Проверка файла case.py")
    # Пытаемся проверить функции этого файла отдельно от запуска всей игры.
    try:
        # Запускаем показ дела отдельно, чтобы проверить текст и оформление.
        show_case_description()
    # Ловим ошибку, если ученик еще не реализовал проверяемую функцию.
    except NotImplementedError as error:
        # Показываем понятную подсказку о задании, которое нужно доделать.
        print(f"Нужно доделать задание: {error}")
