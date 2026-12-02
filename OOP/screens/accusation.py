# Форма использует стандартные поля ввода и радиокнопки Tkinter.
import tkinter as tk
# Вердикт и ошибки показываются в диалогах.
from tkinter import messagebox

# Цвета выделения совпадают с остальным интерфейсом.
from screens.widgets import ACCENT, BG, BORDER, CARD, CARD_ALT, CARD_HOVER, FOCUS, MUTED, PAGE_PADDING, SELECTED, TEXT, Screen


# Этот экран отвечает только за ввод имени и версии игрока.
class AccusationScreen(Screen):
    # Строим форму после проверки числа доступных попыток.
    def render(self, remaining):
        # В заголовке видно, сколько оценок ещё можно получить.
        self.make_title("Обвинение", subtitle=f"Осталось попыток: {remaining}")
        # Подпись объясняет первый шаг.
        self.make_label("Выбери подозреваемого", size=14, color=TEXT, bold=True)
        # Добавляем список людей и заметное подтверждение выбора.
        self.add_candidates()
        # Игрок заполняет текст версии отдельно от выбора имени.
        self.add_version()
        # Сохраняем обычные кнопки отправки и возврата.
        self.add_controls()

    # Отображаем один вариант выбора на каждого подозреваемого.
    def add_candidates(self):
        # В одной рамке собираем все варианты выбора.
        radio_card = tk.Frame(
            self,
            bg=CARD,
            highlightbackground=BORDER,
            highlightthickness=1,
        )
        # Список располагается по центру с одинаковыми полями сверху и снизу.
        radio_card.pack(padx=PAGE_PADDING, pady=(0, 14))
        # Начинаем с пустого выбора, чтобы случайно не обвинить первого в списке.
        self.accused = tk.StringVar(self, value="")
        # Готовим подпись, которая подтвердит выбор словами.
        selection_status = tk.StringVar(self, value="Подозреваемый пока не выбран")
        # Показываем каждого подозреваемого отдельной строкой.
        for suspect in self.app.case_file.suspects:
            # Строка меняет общее значение выбора при нажатии.
            option = tk.Radiobutton(
                radio_card,
                text=suspect["name"],
                variable=self.accused,
                value=suspect["name"],
                # После выбора выводим имя под списком.
                command=lambda name=suspect["name"]: selection_status.set(f"Выбран: {name}"),
                # Прячем стандартный кружок и делаем всю строку кнопкой выбора.
                indicatoron=False,
                # Пока строка не выбрана, она выглядит как обычная кнопка.
                bg=CARD_ALT,
                fg=TEXT,
                # При наведении фон становится светлее.
                activebackground=CARD_HOVER,
                # Цвет надписи остаётся читаемым при наведении.
                activeforeground=TEXT,
                # После выбора вся строка получает синий фон.
                selectcolor=SELECTED,
                # Устанавливаем ширину, чтобы имена начинались на одной линии.
                width=40,
                # Используем тот же размер шрифта, что и у обычных кнопок.
                font=self.make_font(13),
                # Рамка показывает, какой строкой можно управлять с клавиатуры.
                highlightthickness=1,
                # В обычном состоянии рамка сливается с фоном карточки.
                highlightbackground=CARD,
                # При переходе клавишей Tab рамка становится светлой.
                highlightcolor=FOCUS,
                borderwidth=0,
                anchor="w",
                padx=12,
                # Оставляем по краям строки место для удобного нажатия.
                pady=6,
                cursor="hand2",
            )
            # Между строками оставляем небольшой промежуток.
            option.pack(fill="x", padx=4, pady=2)

        # Создаём подпись под списком подозреваемых.
        status_label = self.make_label("", color=FOCUS)
        # Tkinter обновляет подпись каждый раз, когда игрок меняет выбор.
        status_label.configure(textvariable=selection_status)

    # Готовим поле для ввода версии.
    def add_version(self):
        # Подпись говорит игроку, что писать после выбора имени.
        self.make_label(
            "Опиши свою версию:",
            size=13,
            color=MUTED,
        )
        # Создаём отдельное поле для пояснения.
        self.version = tk.Entry(
            self,
            width=50,
            bg=CARD_ALT,
            fg=TEXT,
            insertbackground=TEXT,
            font=self.make_font(14),
            relief="flat",
            highlightthickness=1,
            highlightbackground=BORDER,
            highlightcolor=ACCENT,
        )
        # Размещаем поле перед кнопками отправки и возврата.
        self.version.pack(pady=(2, 14), ipady=8)

    # Собираем кнопки в одном ряду.
    def add_controls(self):
        # Ставим кнопки формы в один ряд и даём им одинаковую ширину.
        controls = tk.Frame(self, bg=BG)
        # Центрируем ряд и добавляем свободное место под ним.
        controls.pack(pady=(0, 12))
        # Эта кнопка проверяет форму и записывает обвинение.
        self.make_button("Обвинить", self.submit, controls, width=18, side="left", padx=4)
        # Эта кнопка возвращает к текущему расследованию.
        self.make_button("Назад", self.action("investigation"), controls, width=18, side="left", padx=4)

    # Передаём введённые значения правилам игры и показываем их результат.
    def submit(self):
        # Модель проверяет выбор, текст версии и доступность попытки.
        try:
            # Экран получает короткий вердикт без объяснения решения.
            verdict = self.app.accusations.submit(self.app.state, self.accused.get(), self.version.get())
        # При недостающем поле оставляем форму открытой.
        except ValueError as error:
            # Показываем игроку причину, которую вернули правила.
            messagebox.showinfo("Обвинение", str(error), parent=self.app)
            # Попытка не считается отправленной.
            return
        # После оценки игрок продолжает работать с тем же расследованием.
        self.app.show("investigation")
        # Вердикт показываем поверх меню дела.
        messagebox.showinfo("Обвинение", verdict, parent=self.app)
