# Заголовок, правила и кнопки задаёт файл материалов игры.
from data import GAME_TITLE, MAIN_MENU_ITEMS, RULES_TEXT
# Читаем рейтинг из той же папки, что и графическая игра.
from profile import ProfileRepository
# Терминал отвечает за ввод и разделители.
from ui_helpers import Terminal

# Консольное меню показывает стартовые действия и правила.
class ConsoleMenu:
    # Консольный вывод можно подменить при локальной проверке.
    def __init__(self, terminal=None):
        # Если терминал не передали, используем стандартный ввод и вывод.
        self.terminal = Terminal() if terminal is None else terminal

    # Показываем ЭЛО и просим номер действия.
    def main_menu(self):
        # Показываем название игры над пунктами меню.
        self.terminal.title(GAME_TITLE)
        # Читаем рейтинг из профиля перед показом действий.
        print(f"ЭЛО игрока: {ProfileRepository().get_elo()}")
        # Разделяем рейтинг и список.
        print()
        # Пункты печатаются в порядке, заданном в данных.
        for key, item in MAIN_MENU_ITEMS.items():
            # У каждого пункта видно число, которое нужно ввести.
            print(f"{key}. {item}")
        # Перед вводом оставляем свободную строку.
        print()
        # Принимаем только ключ из списка.
        return self.terminal.ask_menu(MAIN_MENU_ITEMS.keys())

    # Печатаем правила в заданном порядке.
    def rules(self):
        # Открываем отдельное представление правил.
        self.terminal.title("Правила игры")
        # Добавляем к правилам порядковые номера, начиная с единицы.
        for number, rule in enumerate(RULES_TEXT, start=1):
            # Печатаем номер рядом с текстом правила.
            print(f"{number}. {rule}")
        # Отделяем список правил от нижней строки.
        print()
        # Рисуем привычный разделитель терминала.
        self.terminal.line()
        # Ожидаем, пока игрок прочитает правила.
        self.terminal.pause()

# Создаём консольный объект для прежних имён функций.
_menu = ConsoleMenu()
# Оставляем прежнее имя main_menu для учебных заданий.
main_menu = _menu.main_menu
# Оставляем прежнее имя rules для учебных заданий.
rules = _menu.rules
# Оставляем прежнее имя show_main_menu для учебных заданий.
show_main_menu = _menu.main_menu
# Оставляем прежнее имя show_rules для учебных заданий.
show_rules = _menu.rules


# При прямом запуске оставляем прежнюю демонстрацию выбора.
if __name__ == "__main__":
    # Принимаем действие из меню.
    choice = _menu.main_menu()
    # Показываем выбранный номер.
    print(f"Выбран пункт: {choice}")
