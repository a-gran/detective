# Правила обвинения можно проверять без запуска графического окна.
class AccusationRules:
    # Привязываем проверку к материалам конкретного дела.
    def __init__(self, case_file, max_attempts=2):
        # Материалы содержат ответ и доступные источники информации.
        self.case_file = case_file
        # Лимит относится к одному расследованию.
        self.max_attempts = max_attempts

    # Возвращаем количество попыток и причину, если обвинить пока нельзя.
    def status(self, state):
        # Вместе с текущими учитываем и попытки из старых сохранений.
        remaining = max(0, self.max_attempts - len(state.accusations))
        # При нулевом остатке остаются доступны другие действия игры.
        if remaining == 0:
            # Название виновного в этом сообщении не используется.
            return remaining, "Попытки обвинения закончились. Расследование можно продолжить."
        # У самых старых записей могло не быть отметки о прогрессе.
        previous = state.accusations[-1].evidence_count if state.accusations else None
        # Откладываем повторную попытку, пока можно найти что-то новое.
        if previous is not None and state.count_evidence() <= previous and self.can_collect_evidence(state):
            # Игрок сможет открыть улики, задать новый вопрос или взять подсказку.
            return remaining, "Перед второй попыткой изучи новую улику, задай новый вопрос или возьми подсказку."
        # Пустая причина разрешает открыть форму.
        return remaining, ""

    # Проверяем, осталось ли хоть одно доступное открытие.
    def can_collect_evidence(self, state):
        # Для подсказки нужны и запас, и следующий текст.
        if state.hints_left > 0 and state.hint_index < len(self.case_file.hints):
            # Одной новой подсказки достаточно для продолжения.
            return True
        # Сравниваем материалы дела с тем, что уже открывал игрок.
        if set(self.case_file.clue_titles).difference(state.viewed_clues):
            # Есть хотя бы одна ещё не открытая улика.
            return True
        # При наличии вопросов ищем пару, которой нет в истории.
        return state.questions_left > 0 and any(
            # Проверка использует готовый индекс ответов.
            state.find_answer(suspect["name"], question) is None
            # Перебираем доступных людей.
            for suspect in self.case_file.suspects
            # Проверяем вопросы, которые можно задать каждому.
            for question in self.case_file.questions.values()
        )

    # Проверяем форму и возвращаем только краткий вердикт.
    def submit(self, state, suspect, version):
        # Проверяем лимит даже при прямом вызове отправки формы.
        _, message = self.status(state)
        # Если правила пока не разрешают ответ, передаём причину экрану.
        if message:
            # Попытка при ошибке не записывается.
            raise ValueError(message)
        # Игрок должен явно выбрать человека из списка.
        if not any(item["name"] == suspect for item in self.case_file.suspects):
            # Экран оставит форму открытой и покажет подсказку.
            raise ValueError("Выбери подозреваемого.")
        # Убираем пробелы по краям пояснения.
        version = version.strip()
        # Не принимаем пустую версию игрока.
        if not version:
            # Игрок может заполнить поле и попробовать снова.
            raise ValueError("Опиши свою версию.")
        # Фиксируем попытку в истории текущего расследования.
        state.record_accusation(suspect, version)
        # Сверяем имя независимо от регистра букв.
        is_correct = suspect.casefold() == self.case_file.criminal.casefold()
        # Окно увидит вердикт, а разгадка останется в материалах дела.
        return "Обвинение верное." if is_correct else "Обвинение неверное."
