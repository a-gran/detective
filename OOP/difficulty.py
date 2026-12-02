# Число вопросов и подсказок задаёт выбранная сложность.
from data import DIFFICULTY_SETTINGS
# Для учебной проверки продолжаем принимать номер с клавиатуры.
from ui_helpers import Terminal

# Консольный выбор сложности использует общий терминал.
class DifficultyMenu:
    # Консольный вывод можно подменить при локальной проверке.
    def __init__(self, terminal=None):
        # Если терминал не передали, используем стандартный ввод и вывод.
        self.terminal = Terminal() if terminal is None else terminal

    # Печатаем все уровни сложности с запасами.
    def show(self):
        # Сообщаем, что игрок выбирает уровень.
        self.terminal.title("Выбор сложности")
        # Каждый ключ станет номером одного из уровней.
        for key, settings in DIFFICULTY_SETTINGS.items():
            # Печатаем короткое название рядом с номером.
            print(f"{key}. {settings['name']}")
            # Объясняем, сколько вопросов получает игрок.
            print(f"   Вопросов: {settings['questions']}")
            # Показываем начальный запас подсказок.
            print(f"   Подсказок: {settings['hints']}")
            # Добавляем описание для сравнения уровней.
            print(f"   {settings['description']}")
            # Отделяем один уровень от следующего.
            print()
        # Под списком рисуем разделитель.
        self.terminal.line()

    # Принимаем номер уровня и выводим его название.
    def choose(self):
        # Сначала показываем уровни, которые можно выбрать.
        self.show()
        # Принимаем только ключ, который есть в списке.
        key = self.terminal.ask_menu(DIFFICULTY_SETTINGS.keys(), "Выбери сложность от 1 до 3: ")
        # Подтверждаем выбор названием уровня.
        self.terminal.title(f"Выбрана сложность: {DIFFICULTY_SETTINGS[key]['name']}")
        # Возвращаем ключ, по которому задание откроет дело.
        return key

# Создаём консольный объект для прежних имён функций.
_menu = DifficultyMenu()
# Оставляем прежнее имя show для учебных заданий.
show = _menu.show
# Оставляем прежнее имя choose для учебных заданий.
choose = _menu.choose
# Оставляем прежнее имя show_difficulties для учебных заданий.
show_difficulties = _menu.show
# Оставляем прежнее имя choose_difficulty для учебных заданий.
choose_difficulty = _menu.choose


# Отдельный запуск проверяет выбор сложности.
if __name__ == "__main__":
    # Принимаем ключ сложности от игрока.
    difficulty = _menu.choose()
    # Выводим его для учебной проверки.
    print(f"Ключ сложности: {difficulty}")
