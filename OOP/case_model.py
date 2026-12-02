# Берём готовые данные дела из учебного файла.
from data import CASE_DATA, CLUES, DIFFICULTY_SETTINGS, HINTS, INTERVIEW_QUESTIONS, SUSPECTS


# Храним материалы одного дела, общие для игры, допроса и экранов.
class CaseFile:
    # Собираем материалы один раз при открытии приложения.
    def __init__(self, details=CASE_DATA, suspects=SUSPECTS, clues=CLUES,
                 questions=INTERVIEW_QUESTIONS, hints=HINTS, difficulties=DIFFICULTY_SETTINGS):
        # Оставляем исходную карточку дела доступной для учебного клиента ИИ.
        self.details = details
        # Название показываем в заголовке дела.
        self.title = details["title"]
        # Вступление даёт игроку первые сведения.
        self.description = details["description"]
        # Имя сверяется при проверке обвинения.
        self.criminal = details["criminal"]
        # Обходим подозреваемых и улики в том порядке, в котором их записали.
        self.suspects = tuple(suspects)
        # Карточки улик содержат названия и описания.
        self.clues = tuple(clues)
        # Отдельный список названий нужен при открытии улик.
        self.clue_titles = tuple(clue["title"] for clue in self.clues)
        # Сохраняем ключи вопросов для готовых ответов.
        self.questions = dict(questions)
        # Подсказки выдаются по очереди.
        self.hints = tuple(hints)
        # Настройки сложности задают начальные запасы вопросов и подсказок.
        self.difficulties = dict(difficulties)
