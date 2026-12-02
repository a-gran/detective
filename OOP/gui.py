# Главное окно и диалоги создаёт Tkinter.
import tkinter as tk
# Из доступных шрифтов выбираем подходящий для всей игры.
from tkinter import font as tkfont
# Запрашиваем подтверждение, если открыто изменённое дело.
from tkinter import messagebox

# Правила обвинения живут отдельно от виджетов.
from accusations import AccusationRules
# Материалы дела общие для всех экранов.
from case_model import CaseFile
# Название показываем в заголовке окна.
from data import GAME_TITLE
# Настройки Groq читаются при запуске приложения.
from dotenv import EnvironmentSettings
# Сетевой допрос обслуживает отдельный объект.
from interview_service import InterviewService
# Хранилище профиля читает рейтинг игрока.
from profile import ProfileRepository
# Хранилище сохранений отвечает за файлы расследований.
from saves import SaveRepository
# Экраны обвинения и материалов дела имеют собственные классы.
from screens.accusation import AccusationScreen
# Экраны допроса разделены на выбор человека, вопрос, ожидание и ответ.
from screens.interview import AnswerScreen, QuestionScreen, SuspectScreen, WaitingScreen
# Экраны расследования показывают меню, историю и найденные материалы.
from screens.investigation import CaseScreen, CluesScreen, DossiersScreen, HintScreen, HistoryScreen, InvestigationScreen
# Экраны запуска открывают правила, сохранения и выбор сложности.
from screens.menu import DifficultyScreen, MainMenuScreen, RulesScreen, SavesScreen
# Используем цвета и шрифты общих виджетов.
from screens.widgets import BG, FONT_CANDIDATES
# Сессия хранит текущее расследование.
from session import GameSession


# Главное окно создаёт зависимости и переключает один экран за другим.
class DetectiveApp(tk.Tk):
    # Задаём все переходы в одном месте, чтобы экраны не импортировали друг друга.
    screens = {
        # Стартовый экран, где выбирают новую игру или загрузку.
        "home": MainMenuScreen,
        # Список правил игры.
        "rules": RulesScreen,
        # Список файлов сохранений.
        "saves": SavesScreen,
        # Выбор сложности перед запуском дела.
        "difficulty": DifficultyScreen,
        # Описание дела.
        "case": CaseScreen,
        # Список доступных действий расследования.
        "investigation": InvestigationScreen,
        # Карточки подозреваемых.
        "dossiers": DossiersScreen,
        # Просмотр улик.
        "clues": CluesScreen,
        # Очередная подсказка.
        "hint": HintScreen,
        # История допросов.
        "history": HistoryScreen,
        # Выбор подозреваемого для допроса.
        "suspect": SuspectScreen,
        # Выбор вопроса.
        "questions": QuestionScreen,
        # Экран, пока ответ готовится в фоне.
        "waiting": WaitingScreen,
        # Экран полученного ответа.
        "answer": AnswerScreen,
        # Форма обвинения.
        "accusation": AccusationScreen,
    }

    # Сохраняем прежний запуск DetectiveApp() из main.py.
    def __init__(self, *, session=None, profiles=None, interviews=None):
        # Создаём корневое окно.
        super().__init__()
        # Читаем настройки только при запуске работающего приложения.
        EnvironmentSettings().load()
        # При проверках можно передать свою сессию с временными файлами.
        self.session = GameSession(CaseFile(), SaveRepository()) if session is None else session
        # Используем одни материалы дела для всех экранов и правил.
        self.case_file = self.session.case_file
        # Главное меню читает рейтинг из выбранного профиля.
        self.profiles = ProfileRepository() if profiles is None else profiles
        # Служба допросов сама работает с Groq и готовыми репликами.
        self.interviews = InterviewService(self.case_file) if interviews is None else interviews
        # Служба обвинений получает те же материалы дела.
        self.accusations = AccusationRules(self.case_file)
        # До первого перехода экран ещё не создан.
        self.screen = None
        # Настраиваем вид окна и обработку закрытия.
        self.configure_window()
        # При старте открываем главное меню.
        self.show("home")

    # Остальные экраны получают текущее дело через сессию.
    @property
    def state(self):
        # До начала или загрузки нового дела здесь может быть None.
        return self.session.state

    # Сохраняем размер и расположение исходного окна.
    def configure_window(self):
        # Название видно на панели окна.
        self.title(GAME_TITLE)
        # Фон совпадает с основным цветом интерфейса.
        self.configure(bg=BG)
        # Удерживаем минимальный размер, чтобы помещались кнопки.
        self.minsize(860, 620)
        # Считаем положение окна относительно экрана.
        x = max(0, (self.winfo_screenwidth() - 1000) // 2)
        # Вертикальная позиция оставляет место под окном.
        y = max(0, (self.winfo_screenheight() - 700) // 3)
        # Устанавливаем начальный размер и координаты.
        self.geometry(f"1000x700+{x}+{y}")
        # Используем первый подходящий шрифт из списка.
        available = set(tkfont.families(self))
        # Если подходящего шрифта нет, берём стандартный Tk.
        self.family = next((name for name in FONT_CANDIDATES if name in available), "TkDefaultFont")
        # Крестик проверяет несохранённый прогресс как кнопка «Выход».
        self.protocol("WM_DELETE_WINDOW", self.exit_game)

    # Открываем экран и освобождаем виджеты предыдущего.
    def show(self, route, **options):
        # Перед созданием экрана удаляем старый, если он ещё есть.
        if self.screen is not None:
            # При уничтожении экрана исчезают и его виджеты.
            self.screen.destroy()
        # Выбираем класс из таблицы переходов.
        self.screen = self.screens[route](self)
        # Экран занимает рабочую область главного окна.
        self.screen.pack(fill="both", expand=True)
        # Готовим содержимое уже установленного экрана.
        self.screen.render(**options)

    # Проверяем, подтверждает ли игрок потерю несохранённых изменений.
    def confirm_discard_progress(self):
        # Если изменений нет, дополнительное окно не нужно.
        if self.state is None or not self.state.dirty:
            # Разрешаем продолжить запрошенное действие.
            return True
        # Оставляем отмену действием по умолчанию.
        return messagebox.askyesno(
            # Игрок сразу видит, почему нужно подтверждение.
            "Несохранённый прогресс",
            # Вопрос относится только к текущему расследованию.
            "Продолжить без сохранения текущего расследования?",
            # Диалог появляется поверх главного окна.
            parent=self,
            # Enter без явного выбора не потеряет прогресс.
            default="no",
        )

    # Закрываем окно после проверки открытого дела.
    def exit_game(self):
        # Действие отменяется, если игрок отказался выходить.
        if self.confirm_discard_progress():
            # С закрытием корневого окна завершается Tkinter.
            self.destroy()


# Сохраняем возможность запустить GUI напрямую.
if __name__ == "__main__":
    # Создаём приложение и передаём управление циклу Tkinter.
    DetectiveApp().mainloop()
