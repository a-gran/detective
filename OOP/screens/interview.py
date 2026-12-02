# Диалог сообщает об ошибках и о закончившихся вопросах.
from tkinter import messagebox

# Ответы и экран ожидания используют те же виджеты, что и остальные отчёты.
from screens.widgets import ACCENT, TEXT, Screen, TextPanel


# Выбор человека показывает только имена подозреваемых.
class SuspectScreen(Screen):
    # Создаём кнопку на каждого человека из материалов дела.
    def render(self):
        # Сообщаем, что сейчас начинается допрос.
        self.make_title("Допрос")
        # Подсказываем, какое действие требуется.
        self.make_label("Выбери подозреваемого", size=14, color=TEXT, bold=True)
        # Сохраняем исходный порядок подозреваемых.
        for suspect in self.app.case_file.suspects:
            # Передаём выбранного человека на экран вопросов.
            self.make_button(suspect["name"], self.action("questions", suspect=suspect))
        # Возврат открывает меню расследования.
        self.make_button("Назад", self.action("investigation"))


# Этот экран показывает вопросы для одного выбранного человека.
class QuestionScreen(Screen):
    # Сопоставляем вопросы с командами, которые их открывают.
    def render(self, suspect):
        # Имя напоминает, с кем разговаривает игрок.
        self.make_title(f"Вопросы для {suspect['name']}")
        # Остаток виден до того, как будет потрачен следующий вопрос.
        self.make_label(f"Осталось вопросов: {self.app.state.questions_left}")
        # Используем ключ для поиска готовой реплики, а на кнопке показываем сам вопрос.
        for key, question in self.app.case_file.questions.items():
            # Значения по умолчанию сохраняют правильного человека и ключ для каждой кнопки.
            self.make_button(question, lambda key=key: self.ask(suspect, key), width=58)
        # Смена человека не требует выходить из раздела допроса.
        self.make_button("К списку подозреваемых", self.action("suspect"), width=58)

    # Перечитываем известный ответ или начинаем получение нового.
    def ask(self, suspect, key):
        # Этот же текст найдётся и в истории старого сохранения.
        question = self.app.case_file.questions[key]
        # Модель ищет ответ по имени человека и тексту вопроса.
        cached = self.app.state.find_answer(suspect["name"], question)
        # Пустой ранее сохранённый ответ всё равно считается известным.
        if cached is not None:
            # Перечитывание не меняет счётчики и историю.
            self.app.show("answer", suspect=suspect, question=question, answer=cached)
            # Повторный запрос в сеть не нужен.
            return
        # Проверяем запас перед отправкой ещё одного запроса.
        if self.app.state.questions_left <= 0:
            # Это сообщение оставляет игроку возможность читать историю.
            messagebox.showinfo("Допрос", "Вопросы закончились.", parent=self.app)
            # Возвращаемся к меню с полным набором действий.
            self.app.show("investigation")
            # При нулевом запасе не запускаем ожидание.
            return
        # Ответ подготовится параллельно с работой окна.
        self.app.show("waiting", suspect=suspect, key=key)


# Экран ожидания только проверяет готовность результата и обновляет виджеты.
class WaitingScreen(Screen):
    # Начинаем один запрос и через короткий интервал проверяем его состояние.
    def render(self, suspect, key):
        # Храним человека и конкретный вопрос для экрана результата.
        self.suspect = suspect
        # Полученный ответ будет записан под привычным игроку текстом.
        self.question = self.app.case_file.questions[key]
        # Запоминаем дело, к которому относится этот запрос.
        self.state = self.app.state
        # Фоновая работа начинается независимо от Tkinter.
        self.result = self.app.interviews.request(suspect, key)
        # Заголовок задаёт смысл экрана.
        self.make_title("Ответ подозреваемого")
        # Пока нет результата, отображаем подсказку ожидания.
        self.make_label("Подозреваемый думает...", size=14, color=ACCENT, bold=True)
        # Tkinter обработает другие события до проверки сети.
        self.poll_id = self.after(50, self.poll)

    # Проверяем ответ только в главном потоке окна.
    def poll(self):
        # Запущенный таймер уже отработал и больше не требует отмены.
        self.poll_id = None
        # Незавершённый запрос оставляет окно отзывчивым.
        if not self.result.done():
            # Проверим готовность ещё раз позже.
            self.poll_id = self.after(50, self.poll)
            # Пока вопрос не тратится.
            return
        # Если были недоступны даже сценарные данные, игра покажет ошибку.
        try:
            # Завершившийся результат читается без ожидания.
            answer = self.result.result()
        # Неожиданная ошибка данных не должна оставлять игрока на экране ожидания.
        except Exception:
            # Сообщаем, что ответ получить не удалось.
            messagebox.showerror("Допрос", "Не удалось получить ответ подозреваемого.", parent=self.app)
            # Возвращаем предыдущий список без списания вопроса.
            self.app.show("questions", suspect=self.suspect)
            # Записывать отсутствующий ответ нельзя.
            return
        # В истории будет одна запись, подготовленная для открытого дела.
        self.state.record_answer(self.suspect["name"], self.question, answer)
        # Результат сразу становится доступен игроку.
        self.app.show("answer", suspect=self.suspect, question=self.question, answer=answer)

    # При уходе с экрана отменяем таймер, который обращается к его виджетам.
    def destroy(self):
        # До первого запуска или после завершения таймер может отсутствовать.
        if getattr(self, "poll_id", None) is not None:
            # Фоновая работа не удерживает окно и не меняет историю сама.
            self.after_cancel(self.poll_id)
        # Уничтожаем рамку обычным способом.
        super().destroy()


# Экран ответа показывает текст и следующие действия допроса.
class AnswerScreen(Screen):
    # Показываем новый или перечитанный ответ одинаково.
    def render(self, suspect, question, answer):
        # Игрок видит оставшийся запас после получения ответа.
        remaining = self.app.state.questions_left
        # Заголовок сообщает, что реплика уже готова.
        self.make_title("Ответ подозреваемого")
        # В отчёте оставляем имя, полный вопрос и текст ответа.
        content = (
            # Имя и вопрос занимают отдельные строки.
            f"{suspect['name']}\n\nВопрос: {question}\n\n"
            # Текст реплики выделяется своей подписью.
            f"Ответ: {answer}\n\n"
            # Показываем доступное число будущих вопросов.
            f"Осталось вопросов: {remaining}"
        )
        # Длинный ответ можно читать с прокруткой.
        TextPanel(self).write(content)
        # После последнего вопроса лишние действия не появляются.
        if remaining > 0:
            # Открываем вопросы для того же собеседника.
            self.make_button("Задать ещё вопрос", self.action("questions", suspect=suspect))
            # Либо возвращаемся к списку людей.
            self.make_button("Сменить подозреваемого", self.action("suspect"))
        # Можно закончить допрос и вернуться к остальным материалам.
        self.make_button("К расследованию", self.action("investigation"))
