# Future передаёт готовый результат между потоками.
from concurrent.futures import Future
# Долгий запрос отправляем отдельно от окна.
from threading import Thread

# Собираем запросы для персонажей через объект ИИ.
from ai_client import DetectiveAI


# Служба допросов получает текст и знает, когда выбрать готовую реплику.
class InterviewService:
    # Один экземпляр обслуживает допросы по текущему делу.
    def __init__(self, case_file, ai=None):
        # Название и описание дела нужны для контекста вопроса.
        self.case_file = case_file
        # Позволяем использовать подставной клиент в проверках.
        self.ai = DetectiveAI() if ai is None else ai

    # Получаем ответ и запрос для учебного просмотра.
    def answer(self, suspect, key):
        # Одинаковый текст вопроса используется клиентом и историей игры.
        question = self.case_file.questions[key]
        # При недоступной сети всё равно проводим допрос.
        try:
            # Клиент уже проверяет, что реплика содержит текст.
            return self.ai.get_character_answer(suspect, key, question, self.case_file.details)
        # За пределами сети гарантированно есть сценарная реплика.
        except Exception:
            # Пустой запрос обозначает, что ответ взят из материалов дела.
            return suspect["answers"][key], ""

    # Начинаем запрос и сразу возвращаем объект для проверки результата.
    def request(self, suspect, key):
        # Пока реплика не готова, Future остаётся незавершённым.
        result = Future()

        # Этот код работает без доступа к Tkinter.
        def fetch():
            # Сохраняем и неожиданные ошибки, чтобы экран перестал ожидать.
            try:
                # Интерфейсу нужна только реплика персонажа.
                answer, _ = self.answer(suspect, key)
            # Если испорчены и материалы дела, передаём ошибку наружу.
            except Exception as error:
                # Будущий вызов result() сообщит об этой ошибке.
                result.set_exception(error)
            # При обычном ответе выдаём полученный текст.
            else:
                # Future теперь можно прочитать в основном потоке.
                result.set_result(answer)

        # Фоновый поток не удерживает приложение при закрытии окна.
        Thread(target=fetch, daemon=True).start()
        # Экран опрашивает этот объект без блокировки.
        return result
