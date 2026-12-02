# Откладываем чтение аннотаций, чтобы они работали и в старых версиях Python.
from __future__ import annotations

# Модуль времени нужен для отсчёта длительности расследования.
import time
# Описываем состояние игры с помощью обычных полей Python.
from dataclasses import dataclass, field

# Используем данные сложности и для прежнего учебного вызова.
from data import DIFFICULTY_SETTINGS


# Этот объект хранит один допрос и соответствует записи в JSON.
@dataclass(frozen=True)
class InterviewAnswer:
    # Имя человека, который отвечал.
    suspect: str
    # Вопрос, который увидел игрок.
    question: str
    # Текст ответа подозреваемого.
    answer: str
    # Оставляем поле для учебного просмотра использованного запроса.
    prompt: str = ""

    # Превращаем запись в словарь старого формата.
    def to_dict(self):
        # Замечания и прочие поля интерфейса здесь не хранятся.
        return {"suspect": self.suspect, "question": self.question, "answer": self.answer, "prompt": self.prompt}


# Один объект соответствует ранее отправленному обвинению.
@dataclass(frozen=True)
class Accusation:
    # Имя человека, которого обвинил игрок.
    suspect: str
    # Пояснение, которое написал игрок.
    version: str
    # Счётчик информации нужен для проверки следующей попытки.
    evidence_count: int | None = None

    # Записываем обвинение теми же ключами, что и раньше.
    def to_dict(self):
        # Эти два поля были и в старых сохранениях.
        record = {"suspect": self.suspect, "version": self.version}
        # Ранние обвинения могли быть записаны до появления счётчика.
        if self.evidence_count is not None:
            # Сохраняем счётчик только там, где он есть.
            record["evidence_count"] = self.evidence_count
        # Возвращаем словарь для JSON.
        return record


# Состояние отвечает за прогресс и обновляет быстрый поиск допросов.
@dataclass
class GameState:
    # Видимое название выбранной сложности.
    difficulty: str
    # Сколько новых вопросов ещё можно задать.
    questions_left: int
    # Сколько подсказок ещё можно взять.
    hints_left: int
    # Названия открытых улик в порядке просмотра.
    viewed_clues: list[str] = field(default_factory=list)
    # Сохранённые ответы в порядке допроса.
    question_history: list[InterviewAnswer] = field(default_factory=list)
    # Номер следующей подсказки.
    hint_index: int = 0
    # Отправленные обвинения этого расследования.
    accusations: list[Accusation] = field(default_factory=list)
    # Время начала или восстановленное время после загрузки.
    start_time: float = field(default_factory=time.time)
    # Отмечаем изменения, чтобы предупредить об их потере при выходе.
    dirty: bool = False
    # Индекс хранит последний ответ для каждой пары «имя и вопрос».
    _answers: dict[tuple[str, str], str] = field(init=False, repr=False)

    # После загрузки один раз строим индекс из сохранённой истории.
    def __post_init__(self):
        # Если вопрос повторялся, более поздняя запись заменяет раннюю.
        self._answers = {(item.suspect, item.question): item.answer for item in self.question_history}

    # Создаём новое дело из выбранного уровня сложности.
    @classmethod
    def new(cls, settings):
        # Новое дело ещё не записано на диск.
        return cls(settings["name"], settings["questions"], settings["hints"], dirty=True)

    # Собираем объекты из данных, уже проверенных репозиторием.
    @classmethod
    def from_dict(cls, data):
        # Переносим счётчики и превращаем каждую запись в объект.
        return cls(
            # Читаем название сложности из прежнего формата.
            difficulty=data["difficulty"],
            # Берём сохранённые остатки вопросов и подсказок.
            questions_left=data["questions_left"],
            # Счётчик подсказок продолжает работу с сохранённого значения.
            hints_left=data["hints_left"],
            # Копируем список, чтобы модель сама управляла своими уликами.
            viewed_clues=list(data["viewed_clues"]),
            # Создаём отдельный объект на каждый сохранённый ответ.
            question_history=[
                # Обязательные поля уже проверили при чтении файла.
                InterviewAnswer(item["suspect"], item["question"], item["answer"], item.get("prompt", ""))
                # Обходим все ответы в исходном порядке.
                for item in data["question_history"]
            ],
            # Продолжаем выдавать подсказки с сохранённого номера.
            hint_index=data["hint_index"],
            # Старые версии записывали обвинения без счётчика улик.
            accusations=[
                # Восстанавливаем имя, объяснение и счётчик, если он записан.
                Accusation(item["suspect"], item["version"], item.get("evidence_count"))
                # Сохраняем последовательность отправленных попыток.
                for item in data.get("accusations", ())
            ],
            # Используем момент, восстановленный репозиторием при загрузке.
            start_time=data["start_time"],
        )

    # Собираем данные для сохранения в прежнем формате JSON.
    def to_dict(self):
        # Быстрый индекс и флаг изменений нужны только работающей игре.
        return {
            # Игрок увидит это название в списке сохранений.
            "difficulty": self.difficulty,
            # Записываем оставшийся запас вопросов.
            "questions_left": self.questions_left,
            # Записываем оставшийся запас подсказок.
            "hints_left": self.hints_left,
            # Улики сохраняются в порядке открытия.
            "viewed_clues": self.viewed_clues.copy(),
            # Записи допросов превращаем обратно в словари.
            "question_history": [item.to_dict() for item in self.question_history],
            # Подсказки продолжатся с этого номера.
            "hint_index": self.hint_index,
            # Сохраняем потраченные попытки и прогресс перед ними.
            "accusations": [item.to_dict() for item in self.accusations],
            # Формат сохраняет момент начала для прежних учебных функций.
            "start_time": self.start_time,
        }

    # Считаем, сколько времени прошло с начала расследования.
    def elapsed(self):
        # Используем тот же отсчёт времени для меню и файла сохранения.
        return time.time() - self.start_time

    # Учитываем только улики, которые игрок ещё не открывал.
    def reveal_clues(self, titles):
        # Сравниваем названия через множество, где поиск не требует обхода списка.
        known = set(self.viewed_clues)
        # Готовим дополнение в исходном порядке карточек.
        new_titles = list(dict.fromkeys(title for title in titles if title not in known))
        # Повторный просмотр улик не меняет прогресс.
        if new_titles:
            # Добавляем найденные названия в историю расследования.
            self.viewed_clues.extend(new_titles)
            # Сообщаем, что это действие ещё не сохранено.
            self.dirty = True

    # Возвращаем очередную подсказку или сообщение об оставшемся запасе.
    def take_hint(self, hints):
        # Если запас кончился, не тратим дополнительные подсказки.
        if self.hints_left <= 0:
            # Интерфейс покажет это сообщение вместо подсказки.
            return "Подсказок больше нет."
        # Проверяем, есть ли следующий текст подсказки.
        if self.hint_index >= len(hints):
            # Это возможно, например, после изменения файла с материалами дела.
            return "Подсказки закончились."
        # Сначала берём нужный текст, затем обновляем счётчики.
        hint = hints[self.hint_index]
        # При следующем обращении покажем другую подсказку.
        self.hint_index += 1
        # Уменьшаем оставшийся запас игрока.
        self.hints_left -= 1
        # Этот просмотр должен попасть в следующее сохранение.
        self.dirty = True
        # Возвращаем текст подсказки для выбранного интерфейса.
        return hint

    # Находим последний ответ без просмотра всей истории.
    def find_answer(self, suspect, question):
        # Пара «имя и вопрос» отличает вопросы к разным людям.
        return self._answers.get((suspect, question))

    # Добавляем новый ответ и один раз списываем вопрос.
    def record_answer(self, suspect, question, answer, prompt=""):
        # История нужна игроку и записывается в файл.
        self.question_history.append(InterviewAnswer(suspect, question, answer, prompt))
        # Пополняем быстрый поиск тем же ответом.
        self._answers[suspect, question] = answer
        # Новый ответ стоит один вопрос.
        self.questions_left -= 1
        # Помечаем прогресс, чтобы предупредить о выходе без сохранения.
        self.dirty = True

    # Считаем открытия, влияющие на доступность повторного обвинения.
    def count_evidence(self):
        # Повторяющийся вопрос или название улики засчитываются только один раз.
        return len(self._answers) + len(set(self.viewed_clues)) + self.hint_index

    # Записываем предъявленную версию вместе с текущими открытиями.
    def record_accusation(self, suspect, version):
        # Счётчик показывает, сколько информации было на момент попытки.
        self.accusations.append(Accusation(suspect, version, self.count_evidence()))
        # Следующее сохранение должно включить эту попытку.
        self.dirty = True


# Прежний учебный вход возвращает словарь, как в старых заданиях.
def create_game_state(difficulty):
    # Создаём модель и сразу отдаём наружу совместимый формат.
    state = GameState.new(DIFFICULTY_SETTINGS[difficulty]).to_dict()
    # В исходной заготовке список обвинений появлялся после первой попытки.
    state.pop("accusations")
    # Возвращаем словарь с прежним набором ключей.
    return state


# Прежний вызов запускает консольное меню расследования.
def show_game_menu(game_state):
    # Импортируем консоль только тогда, когда она действительно нужна.
    from console import ConsoleReports
    # Выводим меню и возвращаем выбор игрока.
    return ConsoleReports().show_game_menu(game_state)


# Прежний вызов показывает историю в консоли.
def show_history(game_state):
    # Графическому окну консольные модули для запуска не нужны.
    from console import ConsoleReports
    # Передаём старый словарь отчёту, который его понимает.
    return ConsoleReports().show_history(game_state)
