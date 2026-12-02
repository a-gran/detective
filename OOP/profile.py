# Читаем и записываем профиль в формате JSON.
import json
# Проверяем, существует ли обычный файл профиля.
import os
# Находим папку профиля по расположению этого файла Python.
from pathlib import Path

# Читаем один и тот же профиль независимо от папки запуска.
PROFILE_PATH = Path(__file__).resolve().with_name("player_profile.json")
# Новый игрок начинает с нулевого рейтинга.
DEFAULT_ELO = 0
# Победа в учебном режиме приносит пятнадцать баллов.
ELO_FOR_WIN = 15
# Ошибочная версия в учебном режиме стоит пятнадцать баллов.
ELO_FOR_LOSS = 15


# Объект профиля читает и сохраняет рейтинг в одном месте.
class ProfileRepository:
    # Можно открыть стандартный или отдельно указанный профиль.
    def __init__(self, path=None):
        # Храним путь, чтобы чтение и запись обращались к одному файлу.
        self.path = Path(PROFILE_PATH if path is None else path)

    # Читаем рейтинг или возвращаем начальные данные.
    def load(self):
        # При первом запуске сохранённого рейтинга может не быть.
        if not os.path.isfile(self.path):
            # Возвращаем начальное значение без записи файла.
            return {"elo": DEFAULT_ELO}
        # Читаем существующий профиль с обработкой ошибок.
        try:
            # Открываем файл с ожидаемой кодировкой.
            with open(self.path, encoding="utf-8") as profile_file:
                # Превращаем текст профиля в данные Python.
                data = json.load(profile_file)
        # Если файл не читается или в нём испорчен текст, используем базовый рейтинг.
        except (OSError, UnicodeError, json.JSONDecodeError):
            # При ошибке чтения возвращаем стартовый рейтинг.
            return {"elo": DEFAULT_ELO}
        # Структура профиля должна содержать поля по именам.
        if not isinstance(data, dict):
            # Если формат файла другой, используем стартовые данные.
            return {"elo": DEFAULT_ELO}
        # Берём значение рейтинга или подставляем начальное.
        elo = data.get("elo", DEFAULT_ELO)
        # Текст и дробные значения не подходят для подсчёта очков.
        if not isinstance(elo, int):
            # Подставляем целое начальное значение.
            elo = DEFAULT_ELO
        # Не даём рейтингу стать отрицательным.
        return {"elo": max(0, elo)}

    # Записываем профиль игрока.
    def save(self, profile):
        # Открываем файл профиля на запись.
        with open(self.path, "w", encoding="utf-8") as profile_file:
            # Записываем рейтинг в читаемом JSON.
            json.dump(profile, profile_file, ensure_ascii=False, indent=2)

    # Достаём только рейтинг для главного меню.
    def get_elo(self):
        # Возвращаем число, которое показывает меню.
        return self.load()["elo"]

    # Обновляем рейтинг по правилам прежнего консольного задания.
    def apply_result(self, is_correct):
        # Сначала читаем последний сохранённый рейтинг.
        profile = self.load()
        # При правильном выборе прибавляем баллы.
        if is_correct:
            # Увеличиваем рейтинг на установленное число баллов.
            profile["elo"] += ELO_FOR_WIN
        else:
            # При ошибке вычитаем баллы.
            profile["elo"] -= ELO_FOR_LOSS
        # Ограничиваем минимальный рейтинг нулём.
        profile["elo"] = max(0, profile["elo"])
        # Сохраняем получившийся результат.
        self.save(profile)
        # Возвращаем новое число для вывода в консоли.
        return profile["elo"]

# Сохраняем учебный вызов load_profile для существующих модулей.
def load_profile():
    # Обращаемся к стандартному профилю игры.
    return ProfileRepository().load()

# Сохраняем учебный вызов save_profile для существующих модулей.
def save_profile(profile):
    # Обращаемся к стандартному профилю игры.
    return ProfileRepository().save(profile)

# Сохраняем учебный вызов get_elo для существующих модулей.
def get_elo():
    # Обращаемся к стандартному профилю игры.
    return ProfileRepository().get_elo()

# Сохраняем учебный вызов apply_result для существующих модулей.
def apply_result(is_correct):
    # Обращаемся к стандартному профилю игры.
    return ProfileRepository().apply_result(is_correct)
