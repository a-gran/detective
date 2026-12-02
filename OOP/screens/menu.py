# Карточки меню используют общие кнопки и подписи Tkinter.
import tkinter as tk
# Для ошибок чтения показываем сообщения поверх текущего экрана.
from tkinter import messagebox

# Тексты меню и правил остаются в учебном файле данных.
from data import GAME_TITLE, MAIN_MENU_ITEMS, RULES_TEXT
# Общие компоненты придают всем экранам один стиль.
from screens.widgets import ACCENT, BORDER, CARD, MUTED, PAGE_PADDING, TEXT, Screen, ScrollableList, TextPanel


# Главное меню предлагает запустить дело, открыть сохранение или прочитать правила.
class MainMenuScreen(Screen):
    # Строим стартовые кнопки и показываем рейтинг.
    def render(self):
        # Показываем название игры и тип приложения.
        self.make_title(GAME_TITLE, subtitle="Интерактивный детектив")

        # Рамка отделяет рейтинг от стартовых действий.
        badge = tk.Frame(
            self,
            bg=CARD,
            highlightbackground=BORDER,
            highlightthickness=1,
        )
        # После рейтинга оставляем свободное место перед кнопками.
        badge.pack(pady=(0, 18))
        # Внутренняя рамка удерживает подпись рядом с числом.
        badge_inner = tk.Frame(badge, bg=CARD)
        # Поля отделяют текст рейтинга от границы.
        badge_inner.pack(padx=22, pady=9)
        # Подписываем, какое число увидит игрок.
        tk.Label(
            badge_inner,
            text="ЭЛО игрока",
            font=self.make_font(11),
            bg=CARD,
            fg=MUTED,
        ).pack(side="left", padx=(0, 10))
        # Выделяем сам рейтинг более крупным шрифтом.
        tk.Label(
            badge_inner,
            text=str(self.app.profiles.get_elo()),
            font=self.make_font(20, "bold"),
            bg=CARD,
            fg=ACCENT,
        ).pack(side="left")

        # Ставим новую игру и загрузку рядом по смыслу, в начале списка.
        actions = (
            # Берём название новой игры из общего меню и открываем выбор сложности.
            (MAIN_MENU_ITEMS["1"], self.action("difficulty")),
            # Открываем список сохранений, чтобы игрок сам выбрал нужное.
            ("Загрузить сохранение", self.open_saves),
            # Правила можно прочитать до начала или загрузки игры.
            (MAIN_MENU_ITEMS["2"], self.action("rules")),
            # Кнопка выхода закрывает окно игры.
            (MAIN_MENU_ITEMS["4"], self.app.exit_game),
        )
        # Запоминаем первую кнопку, чтобы Enter предлагал начать новую игру.
        for index, (text, action) in enumerate(actions):
            # Показываем действие без порядкового номера, так как это кнопка.
            button = self.make_button(text, action)
            # Устанавливаем фокус только на первую кнопку.
            if index == 0:
                # После отрисовки подсвечиваем кнопку новой игры, не запуская её.
                self.after_idle(button.focus_set)
        # Текущее дело можно продолжить даже после выхода в главное меню.
        if self.app.state is not None:
            # Открываем уже начатое расследование без чтения файла.
            self.make_button("Продолжить расследование", self.action("investigation"))


    # Готовим данные списка, пока главное меню ещё доступно.
    def open_saves(self):
        # Если папка недоступна, оставляем игроку рабочее меню.
        try:
            # Репозиторий вернёт только карточки, которые сможет открыть.
            entries = self.app.session.saves.list()
        # Причиной может быть отсутствие прав или файла вместо папки.
        except OSError:
            # Сообщаем об ошибке поверх главного меню.
            messagebox.showerror("Сохранения", "Не удалось открыть папку сохранений.", parent=self.app)
            # Другие кнопки по-прежнему доступны.
            return
        # Создаём экран только после успешного чтения списка.
        self.app.show("saves", entries=entries)


# Правила отображаются как обычный прокручиваемый текст.
class RulesScreen(Screen):
    # Превращаем исходный список правил в отчёт для игрока.
    def render(self):
        # Сохраняем нумерацию и разделяем правила пустой строкой.
        content = "\n\n".join(f"{number}. {rule}" for number, rule in enumerate(RULES_TEXT, start=1))
        # Возврат ведёт на главное меню.
        self.show_report("Правила игры", content, route="home")


# Экран сохранений рисует карточки и обрабатывает выбор файла.
class SavesScreen(Screen):
    # Отображаем уже прочитанный список сохранений.
    def render(self, entries):
        # Заголовок остаётся видимым даже у пустого списка.
        self.make_title("Мои сохранения")
        # Если записей нет, показываем краткое пояснение.
        if not entries:
            # У пустого экрана остаётся кнопка возврата.
            TextPanel(self, height=5).write("Сохранений пока нет.")
        # При наличии файлов строим прокручиваемые карточки.
        else:
            # Список растёт вместе с окном.
            cards = ScrollableList(self)
            # Для каждого файла добавляем информацию и кнопку загрузки.
            for entry in entries:
                # Карточки используют одну и ту же прокручиваемую рамку.
                self.add_card(cards.inner, entry)
            # Колёсико работает и над карточками, и над свободной частью списка.
            cards.bind_cards()
        # Можно вернуться в главное меню, не выбирая сохранение.
        self.make_button("Назад", self.action("home"))

    # Выводим сведения об одном сохранении.
    def add_card(self, parent, save):
        # Оформляем запись сохранения как отдельную карточку.
        card = tk.Frame(
            parent,
            bg=CARD,
            highlightbackground=BORDER,
            highlightthickness=1,
        )
        # Карточка занимает ширину своего списка.
        card.pack(fill="x", pady=6, padx=4)

        # Слева располагаются название и сведения о файле.
        info = tk.Frame(card, bg=CARD)
        # Рамка сведений расширяется, оставляя место для кнопки.
        info.pack(side="left", fill="x", expand=True, padx=18, pady=12)
        # Первой строкой показываем название сохранения.
        tk.Label(
            info,
            text=save["name"],
            font=self.make_font(16, "bold"),
            bg=CARD,
            fg=TEXT,
            anchor="w",
        ).pack(fill="x")
        # Собираем показатели расследования в одну строку.
        meta = (
            f"Сложность: {save['difficulty']}   ·   "
            f"Время: {save['elapsed']}   ·   "
            f"Вопросы: {save['questions_left']}   ·   "
            f"Подсказки: {save['hints_left']}"
        )
        # Под названием выводим текущие запасы и время.
        tk.Label(
            info,
            text=meta,
            font=self.make_font(12),
            bg=CARD,
            fg=MUTED,
            anchor="w",
            justify="left",
        ).pack(fill="x", pady=(5, 0))
        # Нижняя строка показывает дату записи файла.
        tk.Label(
            info,
            text=f"Сохранено: {save['saved_at']}",
            font=self.make_font(11),
            bg=CARD,
            fg=MUTED,
            anchor="w",
        ).pack(fill="x", pady=(3, 0))

        # Справа помещаем кнопку, связанную с этим путём.
        self.make_button(
            "Загрузить",
            lambda path=save["path"]: self.load_saved(path),
            parent=card,
            width=14,
            side="right",
            pady=12,
            padx=(0, 16),
        )

    # Проверяем выбранный файл и только затем заменяем дело.
    def load_saved(self, path):
        # Проверяем выбранный файл до замены текущего расследования.
        try:
            # Получаем новое состояние, сохраняя прежнее открытым до подтверждения.
            loaded_state = self.app.session.read(path)
        # Файл могли повредить или удалить после открытия списка.
        except (OSError, ValueError, OverflowError, RecursionError):
            # Показываем ошибку поверх списка, где можно выбрать другое сохранение.
            messagebox.showerror("Загрузка", "Сохранение недоступно или повреждено.", parent=self.app)
            # Текущий прогресс остаётся доступным.
            return
        # Спрашиваем, можно ли заменить имеющееся расследование.
        if not self.app.confirm_discard_progress():
            # После отмены оставляем список сохранений открытым.
            return
        # Подменяем состояние только после успешной проверки и подтверждения.
        self.app.session.state = loaded_state
        # Загруженное расследование готово к продолжению.
        self.app.show("investigation")


# Выбор сложности отдельно от главного меню и готового расследования.
class DifficultyScreen(Screen):
    # Показываем настройки, записанные в материалах дела.
    def render(self):
        # Показываем заголовок и поясняем, на что влияет выбор.
        self.make_title("Выбор сложности", subtitle="От сложности зависит число вопросов и подсказок")
        # Для каждого уровня создаём собственную карточку.
        for key, settings in self.app.case_file.difficulties.items():
            # Рамка отделяет соседние варианты.
            card = tk.Frame(
                self,
                bg=CARD,
                highlightbackground=BORDER,
                highlightthickness=1,
            )
            # Карточки сложности отделены друг от друга одинаковыми зазорами.
            card.pack(fill="x", padx=PAGE_PADDING * 2, pady=6)

            # Сначала печатаем короткое название уровня.
            tk.Label(
                card,
                text=settings["name"],
                font=self.make_font(18, "bold"),
                bg=CARD,
                fg=TEXT,
            ).pack(pady=(14, 2))
            # Затем показываем пояснение о запасе и сложности.
            tk.Label(
                card,
                text=settings["description"],
                font=self.make_font(12),
                bg=CARD,
                fg=MUTED,
                justify="center",
                wraplength=480,
            ).pack(padx=20)
            # Числа вопросов и подсказок видны до выбора.
            tk.Label(
                card,
                text=(
                    f"Вопросов: {settings['questions']}   ·   "
                    f"Подсказок: {settings['hints']}"
                ),
                font=self.make_font(12, "bold"),
                bg=CARD,
                fg=ACCENT,
            ).pack(pady=(7, 4))
            # Кнопка запоминает ключ этой карточки.
            self.make_button(
                "Выбрать",
                lambda key=key: self.begin_game(key),
                parent=card,
                width=22,
                pady=(4, 12),
            )

        # Возвращаемся в главное меню, если игрок передумал.
        self.make_button("Назад", self.action("home"), width=30)


    # Создаём дело только после подтверждения замены текущего.
    def begin_game(self, difficulty_key):
        # Несохранённое расследование остаётся доступным при отказе.
        if not self.app.confirm_discard_progress():
            # Оставляем доступным выбор сложности и кнопку возврата.
            return
        # Сессия создаёт новое состояние выбранной сложности.
        self.app.session.start(difficulty_key)
        # Первое знакомство с делом открывает отдельный экран.
        self.app.show("case", first=True)
