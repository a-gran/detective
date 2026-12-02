# Консольный отчёт использует единое оформление учебных заданий.
from console import ConsoleReports


# Сохраняем прежний импорт для учебных модулей.
show_case_description = ConsoleReports().show_case_description


# При отдельном запуске показываем прежний учебный отчёт.
if __name__ == "__main__":
    # Открываем описание дела в консоли.
    show_case_description()
