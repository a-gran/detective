# Берём материалы дела для старых консольных заданий.
from case_model import CaseFile
# Настройки подхватывают Groq при отдельном запуске.
from dotenv import EnvironmentSettings
# Сетевой клиент и запасные реплики одинаковы для двух интерфейсов.
from interview_service import InterviewService
# Выбор человека в консоли идёт по номеру.
from suspects import SuspectDirectory
# Терминал отвечает за заголовки, ввод и ожидание Enter.
from ui_helpers import Terminal


# Консольный допрос продолжает работать со старыми словарями состояния.
class ConsoleInterview:
    # Собираем зависимости учебного допроса.
    def __init__(self):
        # Терминал читает выбранный номер вопроса.
        self.terminal = Terminal()
        # Этот справочник показывает список людей в том же терминале.
        self.suspects = SuspectDirectory(self.terminal)
        # Берём один набор материалов и для кнопок, и для ответа.
        self.case_file = CaseFile()
        # Служба одинаково обрабатывает сетевой и сценарный ответы.
        self.interviews = InterviewService(self.case_file)

    # Выбираем подозреваемого по номеру.
    def choose_suspect(self):
        # Справочник проверяет выбранный номер.
        return self.suspects.choose()

    # Отображаем доступные вопросы для консольного выбора.
    def show_interview_questions(self):
        # Заголовок отделяет этот список от досье.
        self.terminal.title("Доступные вопросы")
        # Выводим вопросы по номерам.
        for key, question in self.case_file.questions.items():
            # Номер помогает выбрать вопрос через терминал.
            print(f"{key}. {question}")
        # Оставляем строку перед приглашением к вводу.
        print()

    # Это имя нужно заданиям, которые отдельно проверяют текст вопроса.
    def get_question_text(self, question_key):
        # Сохраняем прежний ответ для неизвестного ключа.
        return self.case_file.questions.get(question_key, "Вопрос не найден")

    # Проводим один допрос в консоли и дополняем учебное состояние.
    def interview_suspect(self, game_state):
        # При пустом запасе вопросы больше не принимаются.
        if game_state["questions_left"] <= 0:
            # Даём понять, почему сразу возвращаемся.
            self.terminal.title("Вопросы закончились.")
            # Оставляем время прочитать сообщение.
            self.terminal.pause()
            # Пропускаем выбор человека и запрос.
            return
        # Начинаем выбор собеседника.
        self.terminal.title("Допрос")
        # Просим ввести номер человека из списка.
        suspect = self.choose_suspect()
        # Оставляем существующую проверку для учебных расширений.
        if not suspect:
            # Не начинаем допрос без выбранного человека.
            self.terminal.title("Подозреваемый не выбран.")
            # Игрок успевает прочитать сообщение.
            self.terminal.pause()
            # К следующему шагу не переходим.
            return
        # Подтверждаем выбор перед показом вопросов.
        print(f"Подозреваемый: {suspect['name']}")
        # Печатаем доступные номера и тексты.
        self.show_interview_questions()
        # Терминал попросит ввод ещё раз при неверном номере.
        key = self.terminal.ask_menu(self.case_file.questions, "Выбери номер вопроса: ")
        # Текст вопроса должен попасть в историю.
        question = self.get_question_text(key)
        # Консоль может дождаться ответа прямо в этом вызове.
        answer, prompt = self.interviews.answer(suspect, key)
        # Уменьшаем остаток вопросов один раз после получения ответа.
        game_state["questions_left"] -= 1
        # Совместимая запись позволяет посмотреть вопрос и исходный запрос.
        game_state["question_history"].append({
            # Храним имя человека, который отвечал.
            "suspect": suspect["name"],
            # Игрок увидит вопрос при просмотре истории.
            "question": question,
            # Ответ используется в истории и учебном разборе.
            "answer": answer,
            # Для готовой реплики это поле остаётся пустым.
            "prompt": prompt,
        })
        # Отдельный заголовок делает ответ заметным после вопроса.
        self.terminal.title("Ответ подозреваемого")
        # Показываем полученную реплику.
        print(answer)
        # Выводим остаток после этого допроса.
        print(f"Осталось вопросов: {game_state['questions_left']}")
        # Отделяем приглашение продолжить от ответа.
        print()
        # Возвращаем управление заданию после Enter.
        self.terminal.pause()


# Сохраняем знакомые учебные функции в виде методов одного объекта.
_interview = ConsoleInterview()
# Оставляем прежнее имя choose_suspect для учебных заданий.
choose_suspect = _interview.choose_suspect
# Оставляем прежнее имя show_interview_questions для учебных заданий.
show_interview_questions = _interview.show_interview_questions
# Оставляем прежнее имя get_question_text для учебных заданий.
get_question_text = _interview.get_question_text
# Оставляем прежнее имя interview_suspect для учебных заданий.
interview_suspect = _interview.interview_suspect


# При прямом запуске можно провести один учебный допрос.
if __name__ == "__main__":
    # Предупреждаем, какая проверка открылась.
    print("Проверка файла interview.py")
    # Загружаем настройки API, если они есть.
    EnvironmentSettings().load()
    # Сохраняем прежний простой формат начального состояния.
    test_state = {"questions_left": 2, "question_history": []}
    # Запускаем интерактивный выбор человека и вопроса.
    _interview.interview_suspect(test_state)
    # Печатаем результат учебного упражнения.
    print(test_state)
