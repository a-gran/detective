# Модуль os даёт доступ к переменным окружения.
import os
# Находим настройки по расположению файла игры.
from pathlib import Path


# Храним расположение файла окружения и правила его чтения.
class EnvironmentSettings:
    # При желании можно выбрать другой файл настроек.
    def __init__(self, path=None):
        # По умолчанию ищем .env рядом с кодом проекта.
        self.path = Path(__file__).resolve().with_name(".env") if path is None else Path(path)

    # Дополняем переменные окружения строками из файла.
    def load(self):
        # Отсутствующий или испорченный файл не должен мешать запуску игры.
        try:
            # Читаем текст и поддерживаем UTF-8 с необязательной меткой в начале файла.
            lines = self.path.read_text(encoding="utf-8-sig").splitlines()
        # Оставляем системные настройки в силе, если чтение файла не удалось.
        except (OSError, UnicodeError):
            # Сообщаем вызывающему коду, что настройки из файла не загружены.
            return False

        # Разбираем настройки по одной строке.
        for line in lines:
            # Первое равенство отделяет имя переменной от значения.
            key, separator, value = line.partition("=")
            # Убираем пробелы по краям имени и значения.
            key, value = key.strip(), value.strip()
            # Пропускаем комментарии, пустые строки и недопустимые имена или значения.
            if separator and key.isidentifier() and value and "\0" not in value:
                # Строка из файла задаёт только переменные, отсутствующие в окружении.
                os.environ.setdefault(key, value)
        # Файл удалось открыть и разобрать.
        return True


# Прежний учебный вход делегирует работу объекту настроек.
def load_dotenv(path=None):
    # Возвращаем признак того, удалось ли прочитать файл.
    return EnvironmentSettings(path).load()
