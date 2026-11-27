# Берем список подсказок из файла данных.
from data import HINTS
# Подключаем общие функции оформления и ожидания клавиши ввода.
from ui_helpers import print_field, print_text, print_title, wait_for_enter

# Создайте функцию, которая показывает подсказку.
def show_hint(game_state):
    # Показываем подсказку в отдельном блоке с теми же границами, что и у меню.
    print_title("Подсказка")
    # Нужно проверить, остались ли подсказки в game_state["hints_left"].
    if game_state["hints_left"] <= 0:
        # Если подсказок нет, нужно показать сообщение и завершить функцию.
        print("Подсказок больше нет!")
        # Ждём, пока игрок прочитает сообщение.
        wait_for_enter()
        # Возвращаемся в меню без расхода подсказки.
        return
    # Нужно вычислить номер следующей подсказки.
    hint_index = len(HINTS) - game_state["hints_left"]
    if hint_index >= len(HINTS):
        hint_index = len(HINTS) - 1
    current_hint = HINTS[hint_index]
    # Нужно уменьшить game_state["hints_left"] на 1.
    game_state["hints_left"] -= 1
    # Переносим текст подсказки на несколько строк, если она длинная.
    print_text(current_hint)
    # Отделяем текст подсказки от счётчика.
    print()
    # Нужно вывести количество оставшихся подсказок.
    print_field("Осталось подсказок", game_state["hints_left"])
    # Нужно вызвать wait_for_enter().
    wait_for_enter()


# Проверяем, что файл запущен напрямую.
if __name__ == "__main__":
    # Печатаем название проверки для ученика.
    print("Проверка файла hints.py")
    # Создаем тестовое состояние игры.
    test_state = {"hints_left": 2}
    # Пытаемся показать подсказку отдельно.
    try:
        # Запускаем функцию показа подсказки.
        show_hint(test_state)
        # Печатаем состояние после подсказки.
        print(test_state)
    # Ловим ошибку, если функция еще не реализована.
    except NotImplementedError as error:
        # Печатаем понятное сообщение для ученика.
        print(f"Нужно доделать задание: {error}")
