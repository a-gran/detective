# Это самостоятельное консольное упражнение использует свои тексты результата.
from data import CASE_DATA, RESULT_TEXTS
# В консольном упражнении результат по-прежнему учитывается в рейтинге.
from profile import ProfileRepository
# При наличии состояния показываем длительность расследования.
from saves import format_duration, get_elapsed
# Подозреваемых выбирают по номеру.
from suspects import SuspectDirectory
# Пояснение игрок набирает в терминале.
from ui_helpers import Terminal


# Консольный финал сохраняет сценарий старого учебного упражнения.
class ConsoleAccusation:
    # Собираем объекты, которые используются при выборе и оценке.
    def __init__(self):
        # Терминал печатает результат и читает версию игрока.
        self.terminal = Terminal()
        # Справочник использует тот же терминал для списка.
        self.suspects = SuspectDirectory(self.terminal)
        # Репозиторий отвечает за чтение и запись рейтинга.
        self.profiles = ProfileRepository()

    # Оцениваем выбор в самостоятельном консольном упражнении.
    def make_accusation(self, game_state=None):
        # Заголовок обозначает финал отдельного консольного упражнения.
        self.terminal.title("Финальное обвинение")
        # Получаем подозреваемого из пронумерованного списка.
        suspect = self.suspects.choose()
        # Читаем непустую версию игрока.
        version = self.terminal.ask_text("Опиши свою версию: ")
        # Сравниваем имена без учёта регистра.
        is_correct = suspect["name"].lower() == CASE_DATA["criminal"].lower()
        # Сохраняем изменение рейтинга по правилам этого упражнения.
        elo = self.profiles.apply_result(is_correct)
        # Выбираем текст результата по правильности имени.
        self.terminal.title(RESULT_TEXTS["correct"] if is_correct else RESULT_TEXTS["wrong"])
        # Повторяем имя и собственную версию игрока.
        print(f"{RESULT_TEXTS['player_version_label']}: {suspect['name']}. {version}")
        # Отделяем версию от учебного объяснения.
        print()
        # Для консольного упражнения сохраняем отдельный показ ответа.
        print(f"{RESULT_TEXTS['solution_label']}: {CASE_DATA['solution']}")
        # Отделяем решение от статистики.
        print()
        # Показываем новый рейтинг.
        print(f"ЭЛО игрока: {elo}")
        # Оставляем место перед следующими показателями.
        print()
        # Время доступно, когда передали состояние игры.
        if game_state is not None:
            # Вычисляем длительность в привычном формате.
            print(
                "Время расследования: "
                f"{format_duration(get_elapsed(game_state))}"
            )
            # Оставляем пустую строку перед предложением продолжить.
            print()
        # Ожидаем Enter, чтобы игрок успел прочитать итог.
        self.terminal.pause()
        # Возвращаем прежний признак завершённой попытки.
        return True

# Сохраняем привычный вход в консольное упражнение.
make_accusation = ConsoleAccusation().make_accusation
