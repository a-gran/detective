# Компоненты Tkinter переиспользуются всеми экранами.
import tkinter as tk

# Палитра в стиле детективного агентства: тёмный фон и золотые акценты.
BG = "#0c111b"
# Основной фон карточки чуть светлее фона окна.
CARD = "#141c2b"
# Этот цвет используется для обычной кнопки.
CARD_ALT = "#1e2a40"
# Фон наведения делает кнопку заметнее.
CARD_HOVER = "#2a3a57"
# Тонкая граница отделяет карточку или кнопку.
BORDER = "#2b3a54"
# Светлым цветом показываем основной текст.
TEXT = "#f3f0e9"
# Приглушённый цвет подходит для пояснений.
MUTED = "#a3adc0"
# Золотой акцент выделяет заголовки и числа.
ACCENT = "#e3b341"
# Для текста на золотой подсветке нужен тёмный цвет.
ACCENT_TEXT = "#1b1405"
# Создаём синий фон, по которому видно выбранного подозреваемого.
SELECTED = "#365381"
# Используем светло-синюю рамку вокруг элемента, выбранного с клавиатуры.
FOCUS = "#91b5ea"
# Держим одинаковый боковой отступ у заголовков, карточек и текста.
PAGE_PADDING = 48
# Шрифты проверяются в этом порядке при запуске окна.
FONT_CANDIDATES = ("Segoe UI", "Arial", "Helvetica", "DejaVu Sans", "FreeSans")


# Экран — это отдельная рамка, которую приложение заменяет при переходе.
class Screen(tk.Frame):
    # Передаём экрану главное окно для переходов и общих настроек.
    def __init__(self, app):
        # Рамка содержит только свои виджеты и уничтожается вместе с ними.
        super().__init__(app, bg=BG)
        # Через приложение доступны сессия и другие экраны.
        self.app = app

    # Берём выбранный для игры шрифт и задаём параметры текста.
    def make_font(self, size, weight="normal"):
        # Один шрифт связывает все экраны оформления.
        return (self.app.family, size, weight)

    # Готовим команду кнопки, которая откроет нужный экран.
    def action(self, route, **options):
        # Переход произойдёт при щелчке, а не при создании кнопки.
        return lambda: self.app.show(route, **options)

    # Добавляем заголовок и, если нужно, поясняющий подзаголовок.
    def make_title(self, text, subtitle=None, color=TEXT):
        # Создаём отдельную область для заголовка.
        frame = tk.Frame(self, bg=BG)
        # Даём заголовку такие же боковые поля, как основному содержимому.
        frame.pack(fill="x", padx=PAGE_PADDING, pady=(24, 16))
        # Верхняя подпись служит названием этого экрана.
        tk.Label(
            frame,
            text=text,
            font=self.make_font(26, "bold"),
            bg=BG,
            fg=color,
            justify="center",
            wraplength=820,
        ).pack()
        # Цветная линия отделяет заголовок от остального содержимого.
        tk.Frame(frame, bg=ACCENT, height=3, width=76).pack(pady=(10, 0))
        # Добавляем вторую строку только там, где есть пояснение.
        if subtitle:
            # Пояснение рисуем меньшим шрифтом под названием.
            tk.Label(
                frame,
                text=subtitle,
                font=self.make_font(12),
                bg=BG,
                fg=MUTED,
                justify="center",
            ).pack(pady=(8, 0))


    # Добавляем короткую поясняющую подпись.
    def make_label(self, text, size=13, color=MUTED, bold=False, bg=BG):
        # Создаём многострочную подпись с переносом по ширине.
        label = tk.Label(
            self,
            text=text,
            font=self.make_font(size, "bold" if bold else "normal"),
            bg=bg,
            fg=color,
            justify="center",
            anchor="center",
            wraplength=820,
        )
        # Оставляем место под подписью перед следующим элементом.
        label.pack(pady=(0, 8))
        # Возвращаем подпись, чтобы экран мог позже изменить её текст.
        return label


    # Создаём кнопку с общим оформлением и клавиатурным фокусом.
    def make_button(
        self,
        text,
        command,
        parent=None,
        # Кнопки в одном столбце получают одинаковую ширину.
        width=42,
        side="top",
        # Между соседними кнопками оставляем небольшой одинаковый зазор.
        pady=4,
        padx=0,
    ):
        # Без указанной рамки кнопка будет дочерним элементом экрана.
        parent = parent or self

        # Создаём кнопку с цветами проекта и командой на щелчок.
        button = tk.Button(
            parent,
            text=text,
            command=command,
            # Используем общий цвет фона для всех кнопок.
            bg=CARD_ALT,
            # Светлый текст читается на тёмном фоне.
            fg=TEXT,
            # При нажатии фон становится чуть светлее.
            activebackground=CARD_HOVER,
            # При нажатии сохраняем обычный цвет надписи.
            activeforeground=TEXT,
            # Один шрифт придаёт всем кнопкам одинаковый визуальный вес.
            font=self.make_font(13),
            width=width,
            relief="flat",
            borderwidth=0,
            # Оставляем место под тонкую рамку вокруг кнопки.
            highlightthickness=1,
            # Показываем спокойную рамку в обычном состоянии.
            highlightbackground=BORDER,
            # Светлая рамка показывает, на какой кнопке находится клавиатурный фокус.
            highlightcolor=FOCUS,
            anchor="center",
            cursor="hand2",
            padx=10,
            # Компактная высота позволяет уместить всё меню расследования.
            pady=6,
            takefocus=True,
        )
        # Размещаем кнопку с нужной стороны и внешними полями.
        button.pack(side=side, pady=pady, padx=padx)
        # Когда курсор попадает на кнопку, подсвечиваем её фон.
        button.bind("<Enter>", lambda event: button.configure(bg=CARD_HOVER))
        # Когда курсор уходит, возвращаем обычный фон.
        button.bind("<Leave>", lambda event: button.configure(bg=CARD_ALT))
        # Enter запускает то же действие, что и щелчок по выбранной кнопке.
        button.bind("<Return>", lambda event: button.invoke())
        # Возвращаем кнопку, чтобы главное меню могло поставить на неё фокус.
        return button


    # Показываем обычный текстовый отчёт с кнопкой возврата.
    def show_report(self, title, content, button="Назад", route="investigation"):
        # Заголовок объясняет, что сейчас читает игрок.
        self.make_title(title)
        # Текстовая карточка сама добавляет прокрутку.
        TextPanel(self).write(content)
        # Кнопка возвращает к предыдущему этапу.
        self.make_button(button, self.action(route))


# Панель содержит прокручиваемый текст и отвечает за его оформление.
class TextPanel(tk.Frame):
    # Создаём одну текстовую карточку на переданном экране.
    def __init__(self, screen, height=12):
        # Фон рамки совпадает с фоном окружающего экрана.
        super().__init__(screen, bg=BG)
        # Оставляем одинаковые внешние поля.
        self.pack(fill="both", expand=True, padx=PAGE_PADDING, pady=(0, 12))
        # Внутренняя карточка отделяет текст от фона окна.
        card = tk.Frame(
            self,
            bg=CARD,
            highlightbackground=BORDER,
            highlightthickness=1,
        )
        # Карточка занимает всю отведённую ей область.
        card.pack(fill="both", expand=True)

        # Добавляем полосу для просмотра длинного текста.
        scrollbar = tk.Scrollbar(
            card,
            orient="vertical",
            bg=CARD_ALT,
            troughcolor=CARD,
            activebackground=ACCENT,
            highlightbackground=CARD,
            bd=0,
            relief="flat",
            width=12,
        )
        # Полоса прокрутки закреплена с правого края.
        scrollbar.pack(side="right", fill="y", padx=(0, 6), pady=6)

        # Создаём поле, которое переносит слова и поддерживает выделение.
        text = tk.Text(
            card,
            wrap="word",
            height=height,
            yscrollcommand=scrollbar.set,
            bg=CARD,
            fg=TEXT,
            insertbackground=TEXT,
            font=screen.make_font(15),
            relief="flat",
            borderwidth=0,
            highlightthickness=0,
            # Добавляем внутреннее поле, чтобы строки не касались края карточки.
            padx=18,
            # Оставляем немного свободного места над первой и под последней строкой.
            pady=12,
            spacing1=4,
            spacing3=4,
            selectbackground=ACCENT,
            selectforeground=ACCENT_TEXT,
            cursor="arrow",
        )
        # Растягиваем текст в карточке, используя внутренние поля самого текста.
        text.pack(side="left", fill="both", expand=True)
        # Движение ползунка прокручивает отображаемый текст.
        scrollbar.config(command=text.yview)
        # Общий тег задаёт выравнивание и интервалы между строками.
        text.tag_configure("center", justify="center", spacing1=6, spacing3=6)
        # Сразу делаем готовое поле доступным только для чтения.
        text.config(state="disabled")
        # Храним текстовый виджет, чтобы его можно было заполнить позже.
        self.text = text


    # Заполняем карточку, затем возвращаем режим только для чтения.
    def write(self, content):
        # Tkinter разрешает изменять содержимое только во включённом поле.
        self.text.config(state="normal")
        # Удаляем предыдущий текст, если карточку используют повторно.
        self.text.delete("1.0", "end")
        # Тег выравнивает новый текст по центру.
        self.text.insert("1.0", content, "center")
        # Игрок может читать и копировать текст.
        self.text.config(state="disabled")


# Список сам обслуживает прокрутку своих карточек.
class ScrollableList(tk.Frame):
    # Добавляем область списка на переданный экран.
    def __init__(self, screen, padx=PAGE_PADDING, pady=(0, 12)):
        # Рамка списка растёт вместе с окном.
        super().__init__(screen, bg=BG)
        # Оставляем поля для заголовка и кнопки возврата.
        self.pack(fill="both", expand=True, padx=padx, pady=pady)
        # Холст содержит рамку списка и позволяет её прокручивать.
        canvas = tk.Canvas(
            self,
            bg=BG,
            highlightthickness=0,
            borderwidth=0,
        )
        # Показываем полосу для длинного списка карточек.
        scrollbar = tk.Scrollbar(
            self,
            orient="vertical",
            command=canvas.yview,
            bg=CARD_ALT,
            troughcolor=BG,
            activebackground=ACCENT,
            highlightbackground=BG,
            bd=0,
            relief="flat",
            width=12,
        )
        # Полоса растягивается справа на всю высоту списка.
        scrollbar.pack(side="right", fill="y")
        # Холст занимает оставшееся пространство.
        canvas.pack(side="left", fill="both", expand=True)
        # Изменение видимой области автоматически двигает ползунок.
        canvas.configure(yscrollcommand=scrollbar.set)

        # Помещаем обычные виджеты в рамку внутри холста.
        inner = tk.Frame(canvas, bg=BG)
        # Закрепляем рамку в верхнем левом углу холста.
        window_id = canvas.create_window((0, 0), window=inner, anchor="nw")

        # После добавления карточек пересчитываем область прокрутки.
        inner.bind(
            "<Configure>",
            lambda event: canvas.configure(scrollregion=canvas.bbox("all")),
        )
        # При изменении ширины окна растягиваем и внутреннюю рамку.
        canvas.bind(
            "<Configure>",
            lambda event: canvas.itemconfigure(window_id, width=event.width),
        )
        # Карточки добавляются в общую прокручиваемую рамку.
        self.inner = inner
        # Холст выполняет прокрутку, а рамка хранит карточки.
        self.canvas = canvas


    # Подключаем прокрутку колёсиком после создания всех карточек.
    def bind_cards(self):
        # Переводим события колёсика в команды холста.
        def scroll(event):
            # В Linux кнопка 4 означает прокрутку вверх.
            if getattr(event, "num", None) == 4:
                # Прокручиваем на одну позицию вверх.
                self.canvas.yview_scroll(-1, "units")
            # Кнопка 5 означает прокрутку вниз.
            elif getattr(event, "num", None) == 5:
                # Прокручиваем на одну позицию вниз.
                self.canvas.yview_scroll(1, "units")
            else:
                # Для события MouseWheel направление дано знаком числа.
                step = -1 if event.delta > 0 else 1
                # Передаём вычисленное направление холсту.
                self.canvas.yview_scroll(step, "units")
            # Сигнализируем Tkinter, что это событие уже обработано.
            return "break"

        # Регистрируем события на холсте и всех его потомках.
        def walk(item):
            # Поддерживаем общее событие колёсика Tkinter.
            item.bind("<MouseWheel>", scroll)
            # Поддерживаем прокрутку вверх через кнопку мыши в Linux.
            item.bind("<Button-4>", scroll)
            # Поддерживаем прокрутку вниз через кнопку мыши в Linux.
            item.bind("<Button-5>", scroll)
            # Дочерние кнопки и подписи тоже могут находиться под курсором.
            for child in item.winfo_children():
                # Назначаем дочернему элементу те же события.
                walk(child)

        # Начинаем обход со всего холста списка.
        walk(self.canvas)


# Карточка показателей рисует один столбец на каждый счётчик.
class StatsPanel(tk.Frame):
    # Вставляем панель на экран и заполняем его показателями.
    def __init__(self, screen, stats):
        # У панели есть собственная рамка.
        super().__init__(screen, bg=CARD, highlightbackground=BORDER, highlightthickness=1)
        # Совмещаем края панели показателей с другими широкими карточками.
        self.pack(fill="x", padx=PAGE_PADDING, pady=(0, 12))
        # У каждого показателя есть свой столбец.
        for column, (caption, value) in enumerate(stats):
            # Настраиваем растяжение столбца при увеличении ширины окна.
            self.grid_columnconfigure(column, weight=1)
            # Отдельная рамка удерживает число рядом с подписью.
            cell = tk.Frame(self, bg=CARD)
            # Отступы отделяют ячейку от соседних показателей.
            cell.grid(row=0, column=column, padx=10, pady=10, sticky="nsew")
            # Печатаем значение крупным акцентным шрифтом.
            tk.Label(
                cell,
                text=str(value),
                font=screen.make_font(18, "bold"),
                bg=CARD,
                fg=ACCENT,
            ).pack()
            # Мелкая подпись объясняет смысл числа.
            tk.Label(
                cell,
                text=caption,
                font=screen.make_font(10),
                bg=CARD,
                fg=MUTED,
            ).pack(pady=(2, 0))
