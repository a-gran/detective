# Для консольного списка берём данные из тех же материалов дела.
from data import SUSPECTS
# Терминал проверяет, попадает ли введённый номер в список.
from ui_helpers import Terminal

# Справочник показывает досье и помогает выбрать подозреваемого.
class SuspectDirectory:
    # Консольный вывод можно подменить при локальной проверке.
    def __init__(self, terminal=None):
        # Если терминал не передали, используем стандартный ввод и вывод.
        self.terminal = Terminal() if terminal is None else terminal

    # Показываем досье в порядке номеров.
    def show(self, wait=True):
        # Сообщаем, что дальше будут досье персонажей.
        self.terminal.title("Подозреваемые")
        # Нумеруем досье с единицы для выбора в терминале.
        for number, suspect in enumerate(SUSPECTS, start=1):
            # Рядом с номером показываем полное имя.
            print(f"{number}. {suspect['name']}")
            # Указываем роль подозреваемого в деле.
            print(f"   Роль: {suspect['role']}")
            # Даём краткое описание характера.
            print(f"   Характер: {suspect['personality']}")
            # Печатаем известное алиби.
            print(f"   Алиби: {suspect['alibi']}")
            # Отделяем одну карточку от следующей.
            print()
        # Разделитель помогает читать список досье.
        self.terminal.line()
        # Отдельный просмотр может подождать Enter, а выбор — сразу принять номер.
        if wait:
            # При просмотре оставляем список на экране до подтверждения.
            self.terminal.pause()

    # Переводим человеческий номер в индекс списка.
    def get(self, number):
        # Первый человек в списке имеет индекс ноль.
        return SUSPECTS[number - 1]

    # Выбираем человека по введённому номеру.
    def choose(self):
        # Печатаем список без паузы перед вводом.
        self.show(wait=False)
        # Просим допустимый номер и повторяем приглашение при ошибке.
        number = self.terminal.ask_number(SUSPECTS, "Выбери номер подозреваемого: ")
        # Получаем персонажа по выбранному номеру.
        return self.get(number)

# Создаём консольный объект для прежних имён функций.
_directory = SuspectDirectory()
# Оставляем прежнее имя show для учебных заданий.
show = _directory.show
# Оставляем прежнее имя get для учебных заданий.
get = _directory.get
# Оставляем прежнее имя choose для учебных заданий.
choose = _directory.choose
# Оставляем прежнее имя show_suspects для учебных заданий.
show_suspects = _directory.show
# Оставляем прежнее имя get_suspect_by_number для учебных заданий.
get_suspect_by_number = _directory.get
# Оставляем прежнее имя choose_suspect для учебных заданий.
choose_suspect = _directory.choose


# При прямом запуске можно сразу увидеть все досье.
if __name__ == "__main__":
    # Печатаем список и ожидаем Enter.
    _directory.show()
