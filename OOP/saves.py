# Используем JSON, чтобы сохранения можно было прочитать прежним кодом.
import json
# Получаем список файлов и проверяем их свойства через os.
import os
# Регулярное выражение убирает из имени символы, неудобные для пути.
import re
# Модуль времени восстанавливает таймер игры.
import time
# У даты сохранения будет отдельная строка для списка файлов.
from datetime import datetime
# Эти модули помогают проверить время и найти папку рядом с игрой.
from math import isfinite
# Path строит путь одинаково на разных операционных системах.
from pathlib import Path

# После чтения данных собираем объект расследования.
from state import GameState

# Используем ту же папку сохранений при запуске игры из любого каталога.
SAVE_DIR = Path(__file__).resolve().with_name("saves")


# Превращаем число секунд в подпись для игрока.
def format_duration(seconds):
    # Округляем до целых секунд и не показываем отрицательное время.
    seconds = int(max(0, seconds))
    # Отделяем полные часы от остатка секунд.
    hours, remainder = divmod(seconds, 3600)
    # Оставшиеся секунды делим на минуты и секунды.
    minutes, secs = divmod(remainder, 60)
    # Если прошёл хотя бы час, добавляем его в подпись.
    if hours:
        # Дополняем каждый блок нулём до двух цифр.
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    # Для короткого расследования достаточно минут и секунд.
    return f"{minutes:02d}:{secs:02d}"

# Этот помощник принимает состояние из старых консольных заданий.
def get_elapsed(game_state):
    # Находим сохранённый момент начала.
    start_time = game_state.get("start_time")
    # В неполном учебном состоянии времени может не быть.
    if not start_time:
        # В таком случае считаем, что прошло ноль секунд.
        return 0
    # Вычитаем момент начала из текущего времени.
    return time.time() - start_time

# Получаем имя, пригодное для создания файла.
def build_safe_filename(name):
    # Заменяем разделители путей и другие символы на подчёркивания.
    slug = re.sub(r"[^\w\-]+", "_", name, flags=re.UNICODE).strip("_")
    # Имя может оказаться пустым после очистки.
    if not slug:
        # В таком случае даём ему понятное запасное имя.
        slug = "save"
    # Длинное имя сокращаем, чтобы путь оставался доступным.
    return slug[:40]


# Проверка формата общая для списка сохранений и загрузки игры.
class SaveDocument:
    # Проверяем обязательные текстовые поля записи.
    def has_text_fields(self, item, fields):
        # У записи должен быть словарь с текстом для каждого обязательного поля.
        return isinstance(item, dict) and all(isinstance(item.get(key), str) for key in fields)

    # Читаем и нормализуем данные прежних версий.
    def read(self, path):
        # Поддерживаем обычные JSON-файлы и файлы с меткой UTF-8 в начале.
        with open(path, encoding="utf-8-sig") as save_file:
            # Получаем данные JSON, которые ещё нужно проверить.
            data = json.load(save_file)
        # В корне должен быть словарь с состоянием игры.
        if not isinstance(data, dict) or not isinstance(data.get("game_state"), dict):
            # Прерываем чтение файла без нужного раздела.
            raise ValueError("В сохранении отсутствует состояние игры.")
        # Берём состояние для проверки обязательных полей.
        state = data["game_state"]
        # Сложность нужна для отображения меню расследования.
        if not isinstance(state.get("difficulty"), str) or not state["difficulty"].strip():
            # Сообщаем, что файл нельзя использовать как сохранение.
            raise ValueError("В сохранении отсутствует сложность.")
        # Подставляем прежние значения по умолчанию для старых сохранений.
        for field in ("questions_left", "hints_left", "hint_index"):
            # Счётчики должны содержать целые неотрицательные числа.
            count = state.setdefault(field, 0)
            # Проверяем число и исключаем логические значения.
            if type(count) is not int or count < 0:
                # Повреждённый счётчик помечает всё сохранение как недоступное.
                raise ValueError("В сохранении повреждён счётчик расследования.")
        # В старых сохранениях списков могло ещё не быть.
        for field in ("question_history", "viewed_clues", "accusations"):
            # Создаём пустой список, если его не сохранили.
            if not isinstance(state.setdefault(field, []), list):
                # Список нужен для допросов, улик и проверки попыток обвинения.
                raise ValueError("В сохранении повреждены записи расследования.")
        # Улики должны быть записаны как названия, чтобы их можно было сравнить.
        if not all(isinstance(clue, str) for clue in state["viewed_clues"]):
            # Запись другого типа нельзя показать в игровом интерфейсе.
            raise ValueError("В сохранении повреждены улики.")
        # Проверяем каждую запись о допросе.
        for item in state["question_history"]:
            # Ранние версии игры могли сохранить пустой ответ от Groq.
            if self.has_text_fields(item, ("suspect", "question")) and item.get("answer") is None:
                # Сохраняем старое расследование доступным и поясняем пустую реплику.
                item["answer"] = "Ответ не был получен."
            # Остальные записи должны содержать имя, вопрос и ответ.
            if not self.has_text_fields(item, ("suspect", "question", "answer")):
                # У такого допроса нельзя восстановить историю.
                raise ValueError("В сохранении повреждён ответ подозреваемого.")
        # Проверяем записи попыток и поддерживаем старые версии без счётчика улик.
        for item in state["accusations"]:
            # Без имени и версии запись нельзя считать обвинением.
            if not self.has_text_fields(item, ("suspect", "version")):
                # Помечаем файл как повреждённый.
                raise ValueError("В сохранении повреждено обвинение.")
            # Счётчик улик присутствует у попыток с новым ограничением.
            evidence_count = item.get("evidence_count", 0)
            # Счётчик должен подходить для сравнения с текущим прогрессом.
            if type(evidence_count) is not int or evidence_count < 0:
                # Повреждённый счётчик не должен ломать экран обвинения.
                raise ValueError("В сохранении повреждён прогресс обвинения.")
        # Старые файлы без записанного времени начинаем показывать с нуля.
        elapsed = data.get("elapsed_seconds", 0)
        # Время должно быть обычным конечным числом, пригодным для часов игры.
        if type(elapsed) not in (int, float) or not isfinite(elapsed):
            # Отказываемся открывать файл с повреждённым временем.
            raise ValueError("В сохранении повреждено время расследования.")
        # Отрицательное число могло появиться в старой версии после перевода часов.
        data["elapsed_seconds"] = max(0, elapsed)
        # Возвращаем данные, которыми можно безопасно заполнить экран.
        return data


# Репозиторий знает, в какой папке хранятся файлы расследований.
class SaveRepository:
    # Путь можно указать отдельно для проверки на временных файлах.
    def __init__(self, directory=None):
        # Если путь не задан, используем папку рядом с игрой.
        self.directory = Path(SAVE_DIR if directory is None else directory)
        # Для просмотра списка и загрузки нужен один и тот же формат.
        self.document = SaveDocument()

    # Создаём каталог при первом обращении к сохранениям.
    def ensure_directory(self):
        # Существующий каталог сохраняем и используем как есть.
        os.makedirs(self.directory, exist_ok=True)

    # Ищем свободное имя, чтобы не перезаписать предыдущую игру.
    def unique_path(self, name):
        # Сначала удостоверяемся, что место для записи существует.
        self.ensure_directory()
        # Получаем безопасную основу имени файла.
        base = build_safe_filename(name)
        # Сначала пробуем обычное имя без порядкового номера.
        path = os.path.join(self.directory, base + ".json")
        # При совпадении начинаем нумерацию со второго файла.
        counter = 2
        # Продолжаем поиск, пока имя уже занято.
        while os.path.exists(path):
            # Подбираем следующее имя на основе того же названия.
            path = os.path.join(self.directory, f"{base}_{counter}.json")
            # Перед следующей проверкой увеличиваем номер.
            counter += 1
        # Возвращаем путь, которого ещё нет в каталоге.
        return path

    # Записываем обычный словарь в совместимый JSON.
    def save_data(self, game_state, name):
        # Собираем конверт со статистикой и состоянием.
        data = {
            "name": name,
            "saved_at": datetime.now().strftime("%d.%m.%Y %H:%M"),
            # При переводе системных часов назад сохраняем как минимум ноль секунд.
            "elapsed_seconds": max(0, int(get_elapsed(game_state))),
            "game_state": game_state,
        }
        # Готовим весь JSON заранее, чтобы ошибка преобразования не оставила пустой файл.
        content = json.dumps(data, ensure_ascii=False, indent=2)
        # Повторяем выбор имени, если другой экземпляр игры занял его в этот момент.
        while True:
            # Ищем свободное имя, сохраняя привычный вид имени файла.
            path = self.unique_path(name)
            # Режим x создаёт файл только при отсутствии файла с таким именем.
            try:
                # Открываем свое новое сохранение, не перезаписывая чужое.
                save_file = open(path, "x", encoding="utf-8")
            # Если имя уже заняли, пробуем следующий номер.
            except FileExistsError:
                # Возвращаемся к выбору имени.
                continue
            # Записываем сохранение и закрываем файл перед тем, как сообщить об успехе.
            try:
                # Контекст закрывает файл и при успешной записи, и при ошибке.
                with save_file:
                    # Переносим подготовленный текст на диск.
                    save_file.write(content)
            # При ошибке удаляем только файл, который создала эта попытка.
            except (OSError, UnicodeError):
                # Если система разрешает, убираем недописанный файл.
                try:
                    # Отсутствующий файл можно считать уже убранным.
                    Path(path).unlink(missing_ok=True)
                # Если удалить файл не удалось, сохраняем исходную ошибку записи.
                except OSError:
                    # Повреждённый файл будет пропущен при чтении списка.
                    pass
                # Передаём ошибку игровому интерфейсу.
                raise
            # Сообщаем путь готового файла.
            return path

    # Собираем карточки и пропускаем испорченные файлы.
    def list(self):
        # При первом просмотре может потребоваться создать каталог.
        self.ensure_directory()
        # Здесь накапливаем проверенные карточки для сортировки.
        saves = []
        # Проверяем каждый элемент папки сохранений.
        for filename in os.listdir(self.directory):
            # Файлы других типов не являются записями игры.
            if not filename.endswith(".json"):
                # Пропускаем их и продолжаем просмотр.
                continue
            # Соединяем каталог с именем найденного файла.
            path = os.path.join(self.directory, filename)
            # Защищаем список от ошибок чтения отдельной записи.
            try:
                # Показываем только файлы, которые игра сможет загрузить.
                data = self.document.read(path)
                # Читаем дату здесь, пока можем пропустить удалённый или недоступный файл.
                modified_at = os.path.getmtime(path)
            # Один испорченный файл не должен прерывать показ остальных.
            except (OSError, ValueError, OverflowError, RecursionError):
                # После ошибки продолжаем проверять остальные файлы.
                continue
            # После проверки состояние содержит нужные поля.
            state = data["game_state"]
            # Сохраняем метаданные вместе с уже прочитанной датой для сортировки.
            saves.append((modified_at, {
                "path": path,
                "name": data.get("name", filename),
                "saved_at": data.get("saved_at", "?"),
                "elapsed": format_duration(data["elapsed_seconds"]),
                "difficulty": state["difficulty"],
                "questions_left": state["questions_left"],
                "hints_left": state["hints_left"],
            }))
        # Сначала показываем самые свежие сохранения.
        saves.sort(key=lambda item: item[0], reverse=True)
        # Возвращаем только данные для карточек списка.
        return [card for _, card in saves]

    # Читаем словарь, который используют старые учебные модули.
    def load_data(self, path):
        # Повторная проверка нужна, если файл изменился после открытия списка.
        data = self.document.read(path)
        # Получаем проверенное состояние игры.
        game_state = data["game_state"]
        # Начинаем отсчёт с сохранённого времени, учитывая момент загрузки.
        game_state["start_time"] = time.time() - data["elapsed_seconds"]
        # Возвращаем нормализованное состояние прежнего формата.
        return game_state

    # Графическая игра сохраняет состояние через его совместимое представление.
    def save(self, state, name):
        # Модель сама решает, какие поля попадают в JSON.
        return self.save_data(state.to_dict(), name)

    # Графическая игра работает с объектом состояния после загрузки.
    def load(self, path):
        # Создаём модель только из проверенных и нормализованных данных.
        return GameState.from_dict(self.load_data(path))


# Сохраняем учебный вызов ensure_save_dir для существующих модулей.
def ensure_save_dir():
    # По умолчанию работаем с общей папкой сохранений игры.
    return SaveRepository().ensure_directory()


# Сохраняем учебный вызов make_unique_path для существующих модулей.
def make_unique_path(name):
    # По умолчанию работаем с общей папкой сохранений игры.
    return SaveRepository().unique_path(name)


# Сохраняем учебный вызов save_game для существующих модулей.
def save_game(game_state, name):
    # По умолчанию работаем с общей папкой сохранений игры.
    return SaveRepository().save_data(game_state, name)


# Сохраняем учебный вызов list_saves для существующих модулей.
def list_saves():
    # По умолчанию работаем с общей папкой сохранений игры.
    return SaveRepository().list()


# Сохраняем учебный вызов load_game для существующих модулей.
def load_game(path):
    # По умолчанию работаем с общей папкой сохранений игры.
    return SaveRepository().load_data(path)
