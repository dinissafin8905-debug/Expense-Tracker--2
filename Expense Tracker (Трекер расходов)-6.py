import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import json
import os
from datetime import datetime

class ExpenseTracker:
    def __init__(self, root):
        self.root = root
        self.root.title("Expense Tracker - Трекер расходов")
        self.root.geometry("1400x850")
        self.root.configure(bg='#1a1a2e')
        
        # Данные
        self.expenses = []
        self.categories = ["🍕 Еда", "🚗 Транспорт", "🎬 Развлечения", "💡 Коммунальные услуги", 
                          "👕 Одежда", "💊 Здоровье", "📚 Образование", "📌 Другое"]
        self.current_file = "expenses.json"
        self.filter_category = "все"
        self.filter_date_from = ""
        self.filter_date_to = ""
        
        # Загрузка данных
        self.load_data()
        
        # Создание интерфейса
        self.create_widgets()
        self.update_expenses_table()
        self.update_statistics()
    
    def create_widgets(self):
        # Заголовок
        title_frame = tk.Frame(self.root, bg='#1a1a2e')
        title_frame.pack(fill='x', padx=10, pady=10)
        
        tk.Label(title_frame, text="💰 EXPENSE TRACKER", 
                font=('Arial', 24, 'bold'), fg='#00d4ff', bg='#1a1a2e').pack()
        
        tk.Label(title_frame, text="Трекер личных расходов", 
                font=('Arial', 12), fg='#e0e0e0', bg='#1a1a2e').pack()
        
        tk.Label(title_frame, text="© Садыкова Назгуль Филюзовна, 9 класс, 2026 г.", 
                font=('Arial', 10), fg='#f39c12', bg='#1a1a2e').pack(pady=5)
        
        # Основная панель
        main_frame = tk.Frame(self.root, bg='#1a1a2e')
        main_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        # Левая панель
        left_panel = tk.Frame(main_frame, bg='#1a1a2e')
        left_panel.pack(side='left', fill='both', expand=True, padx=(0, 10))
        
        # Правая панель
        right_panel = tk.Frame(main_frame, bg='#1a1a2e')
        right_panel.pack(side='right', fill='both', expand=True, padx=(10, 0))
        
        # ===== ЛЕВАЯ ПАНЕЛЬ - ДОБАВЛЕНИЕ =====
        add_frame = tk.LabelFrame(left_panel, text=" ➕ ДОБАВИТЬ РАСХОД ", 
                                   font=('Arial', 12, 'bold'), 
                                   fg='#00d4ff', bg='#16213e')
        add_frame.pack(fill='x', pady=5, padx=5)
        
        fields_frame = tk.Frame(add_frame, bg='#16213e')
        fields_frame.pack(padx=20, pady=20)
        
        # Сумма
        tk.Label(fields_frame, text="💰 Сумма (₽):", font=('Arial', 11, 'bold'), 
                fg='white', bg='#16213e').grid(row=0, column=0, sticky='w', pady=8)
        self.amount_entry = tk.Entry(fields_frame, width=20, font=('Arial', 12), bg='white')
        self.amount_entry.grid(row=0, column=1, padx=10, pady=8)
        
        # Категория
        tk.Label(fields_frame, text="📂 Категория:", font=('Arial', 11, 'bold'), 
                fg='white', bg='#16213e').grid(row=1, column=0, sticky='w', pady=8)
        self.category_combo = ttk.Combobox(fields_frame, values=self.categories, 
                                           width=17, font=('Arial', 11))
        self.category_combo.set('🍕 Еда')
        self.category_combo.grid(row=1, column=1, padx=10, pady=8)
        
        # Дата
        tk.Label(fields_frame, text="📅 Дата (ГГГГ-ММ-ДД):", font=('Arial', 11, 'bold'), 
                fg='white', bg='#16213e').grid(row=2, column=0, sticky='w', pady=8)
        self.date_entry = tk.Entry(fields_frame, width=20, font=('Arial', 12), bg='white')
        self.date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        self.date_entry.grid(row=2, column=1, padx=10, pady=8)
        
        # Кнопка добавления
        tk.Button(fields_frame, text="➕ ДОБАВИТЬ РАСХОД", command=self.add_expense,
                 bg='#00d4ff', fg='#1a1a2e', font=('Arial', 12, 'bold'),
                 padx=15, pady=10, cursor='hand2').grid(row=3, column=0, columnspan=2, pady=20)
        
        # ===== ЛЕВАЯ ПАНЕЛЬ - СТАТИСТИКА =====
        stats_frame = tk.LabelFrame(left_panel, text=" 📊 СТАТИСТИКА ", 
                                     font=('Arial', 12, 'bold'), 
                                     fg='#00d4ff', bg='#16213e')
        stats_frame.pack(fill='both', expand=True, pady=5, padx=5)
        
        self.stats_text = tk.Text(stats_frame, height=14, width=40,
                                  bg='#16213e', fg='#00d4ff',
                                  font=('Consolas', 9), wrap='word',
                                  relief='flat', borderwidth=0)
        self.stats_text.pack(padx=10, pady=10)
        
        # ===== ПРАВАЯ ПАНЕЛЬ - ФИЛЬТРЫ =====
        filter_frame = tk.LabelFrame(right_panel, text=" 🔍 ФИЛЬТРАЦИЯ ", 
                                      font=('Arial', 12, 'bold'), 
                                      fg='#00d4ff', bg='#16213e')
        filter_frame.pack(fill='x', pady=5, padx=5)
        
        filter_inner = tk.Frame(filter_frame, bg='#16213e')
        filter_inner.pack(padx=15, pady=15)
        
        tk.Label(filter_inner, text="Категория:", font=('Arial', 10, 'bold'), 
                fg='white', bg='#16213e').grid(row=0, column=0, sticky='w', pady=5)
        
        self.filter_category_combo = ttk.Combobox(filter_inner, 
                                                  values=['все'] + self.categories, 
                                                  width=18, font=('Arial', 10))
        self.filter_category_combo.set('все')
        self.filter_category_combo.grid(row=0, column=1, padx=10, pady=5)
        
        tk.Label(filter_inner, text="Дата от (ГГГГ-ММ-ДД):", font=('Arial', 10, 'bold'), 
                fg='white', bg='#16213e').grid(row=1, column=0, sticky='w', pady=5)
        self.filter_date_from_entry = tk.Entry(filter_inner, width=15, font=('Arial', 10))
        self.filter_date_from_entry.grid(row=1, column=1, padx=10, pady=5)
        
        tk.Label(filter_inner, text="Дата до (ГГГГ-ММ-ДД):", font=('Arial', 10, 'bold'), 
                fg='white', bg='#16213e').grid(row=2, column=0, sticky='w', pady=5)
        self.filter_date_to_entry = tk.Entry(filter_inner, width=15, font=('Arial', 10))
        self.filter_date_to_entry.grid(row=2, column=1, padx=10, pady=5)
        
        btn_frame = tk.Frame(filter_inner, bg='#16213e')
        btn_frame.grid(row=3, column=0, columnspan=2, pady=15)
        
        tk.Button(btn_frame, text="🔍 ПРИМЕНИТЬ ФИЛЬТР", command=self.apply_filter,
                 bg='#0f3460', fg='white', font=('Arial', 10, 'bold'),
                 cursor='hand2', padx=15, pady=5).pack(side='left', padx=5)
        
        tk.Button(btn_frame, text="🔄 СБРОСИТЬ ФИЛЬТР", command=self.reset_filter,
                 bg='#533483', fg='white', font=('Arial', 10, 'bold'),
                 cursor='hand2', padx=15, pady=5).pack(side='left', padx=5)
        
        # ===== ПРАВАЯ ПАНЕЛЬ - ТАБЛИЦА =====
        table_frame = tk.LabelFrame(right_panel, text=" 📋 СПИСОК РАСХОДОВ ", 
                                     font=('Arial', 12, 'bold'), 
                                     fg='#00d4ff', bg='#16213e')
        table_frame.pack(fill='both', expand=True, pady=5, padx=5)
        
        table_container = tk.Frame(table_frame, bg='#16213e')
        table_container.pack(fill='both', expand=True, padx=10, pady=10)
        
        columns = ('date', 'category', 'amount')
        self.tree = ttk.Treeview(table_container, columns=columns, show='headings', height=12)
        
        self.tree.heading('date', text='📅 ДАТА')
        self.tree.heading('category', text='📂 КАТЕГОРИЯ')
        self.tree.heading('amount', text='💰 СУММА (₽)')
        
        self.tree.column('date', width=120, anchor='center')
        self.tree.column('category', width=180, anchor='center')
        self.tree.column('amount', width=120, anchor='center')
        
        scroll_y = ttk.Scrollbar(table_container, orient='vertical', command=self.tree.yview)
        scroll_x = ttk.Scrollbar(table_container, orient='horizontal', command=self.tree.xview)
        self.tree.configure(yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)
        
        self.tree.pack(side='left', fill='both', expand=True)
        scroll_y.pack(side='right', fill='y')
        scroll_x.pack(side='bottom', fill='x')
        
        # ===== ПРАВАЯ ПАНЕЛЬ - КНОПКИ JSON =====
        json_frame = tk.LabelFrame(right_panel, text=" 💾 РАБОТА С ДАННЫМИ ", 
                                    font=('Arial', 12, 'bold'), 
                                    fg='#00d4ff', bg='#16213e')
        json_frame.pack(fill='x', pady=5, padx=5)
        
        json_buttons = tk.Frame(json_frame, bg='#16213e')
        json_buttons.pack(fill='x', padx=15, pady=15)
        
        tk.Button(json_buttons, text="💾 СОХРАНИТЬ В JSON", command=self.save_json,
                 bg='#0f3460', fg='white', font=('Arial', 11, 'bold'),
                 cursor='hand2', pady=10).pack(side='left', padx=5, expand=True, fill='x')
        
        tk.Button(json_buttons, text="📂 ЗАГРУЗИТЬ ИЗ JSON", command=self.load_json,
                 bg='#0f3460', fg='white', font=('Arial', 11, 'bold'),
                 cursor='hand2', pady=10).pack(side='left', padx=5, expand=True, fill='x')
        
        tk.Button(json_buttons, text="🗑️ ОЧИСТИТЬ ВСЁ", command=self.clear_all,
                 bg='#e94560', fg='white', font=('Arial', 11, 'bold'),
                 cursor='hand2', pady=10).pack(side='left', padx=5, expand=True, fill='x')
        
        self.file_info = tk.Label(json_frame, text=f"📄 Файл: {self.current_file}", 
                                  font=('Arial', 9), fg='#95a5a6', bg='#16213e')
        self.file_info.pack(pady=10)
        
        # ===== ПОДРОБНАЯ ИНСТРУКЦИЯ =====
        self.create_detailed_instruction(right_panel)
    
    def create_detailed_instruction(self, parent):
        """Создание подробной инструкции"""
        instr_frame = tk.LabelFrame(parent, text=" 📖 ПОДРОБНАЯ ИНСТРУКЦИЯ ", 
                                    font=('Arial', 12, 'bold'), 
                                    fg='#00d4ff', bg='#16213e')
        instr_frame.pack(fill='both', expand=True, pady=5, padx=5)
        
        # Создаем текстовый виджет с прокруткой
        text_frame = tk.Frame(instr_frame, bg='#16213e')
        text_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        instr_text = tk.Text(text_frame, height=20, width=85,
                             bg='#16213e', fg='#00d4ff',
                             font=('Courier', 9), wrap='word',
                             relief='flat', borderwidth=0)
        
        scroll_instr = ttk.Scrollbar(text_frame, orient='vertical', command=instr_text.yview)
        instr_text.configure(yscrollcommand=scroll_instr.set)
        
        instruction = """
╔═══════════════════════════════════════════════════════════════════════════════════════════════════════════════╗
║                                         ПОДРОБНАЯ ИНСТРУКЦИЯ                                                 ║
╠═══════════════════════════════════════════════════════════════════════════════════════════════════════════════╣
║                                                                                                               ║
║  📌 О ПРОГРАММЕ                                                                                               ║
║  ─────────────                                                                                                ║
║  Expense Tracker - это приложение для учёта личных расходов. Оно помогает отслеживать,                        ║
║  сколько и на что вы тратите деньги, анализировать расходы по категориям и сохранять историю.                ║
║                                                                                                               ║
║  🎯 ОСНОВНЫЕ ФУНКЦИИ:                                                                                         ║
║  ─────────────────                                                                                            ║
║  • Добавление расходов (сумма, категория, дата)                                                               ║
║  • Просмотр всех расходов в виде таблицы                                                                      ║
║  • Фильтрация по категории и периоду дат                                                                      ║
║  • Подсчёт суммы расходов за выбранный период                                                                 ║
║  • Статистика по категориям                                                                                   ║
║  • Сохранение и загрузка данных в JSON                                                                        ║
║                                                                                                               ║
║  ════════════════════════════════════════════════════════════════════════════════════════════════════════════ ║
║                                                                                                               ║
║  1️⃣  КАК ДОБАВИТЬ РАСХОД                                                                                     ║
║  ───────────────────────                                                                                      ║
║                                                                                                               ║
║     ШАГ 1: Введите СУММУ расхода в поле "Сумма (₽)"                                                          ║
║            • Сумма должна быть положительным числом                                                          ║
║            • Примеры: 500, 1250.50, 99.99                                                                   ║
║            • Нельзя вводить буквы или отрицательные числа                                                    ║
║                                                                                                               ║
║     ШАГ 2: Выберите КАТЕГОРИЮ расхода из выпадающего списка                                                  ║
║            • Доступные категории:                                                                             ║
║              🍕 Еда - покупки продуктов, рестораны, кафе                                                     ║
║              🚗 Транспорт - проезд, такси, бензин, билеты                                                    ║
║              🎬 Развлечения - кино, игры, хобби, концерты                                                    ║
║              💡 Коммунальные услуги - квартплата, свет, газ, вода                                            ║
║              👕 Одежда - покупка одежды, обуви, аксессуаров                                                  ║
║              💊 Здоровье - лекарства, врачи, спортзал                                                        ║
║              📚 Образование - курсы, книги, репетиторы                                                       ║
║              📌 Другое - всё, что не подходит под другие категории                                          ║
║                                                                                                               ║
║     ШАГ 3: Введите ДАТУ расхода в формате ГГГГ-ММ-ДД                                                         ║
║            • Примеры: 2026-05-02, 2026-01-15                                                                ║
║            • По умолчанию подставляется сегодняшняя дата                                                     ║
║                                                                                                               ║
║     ШАГ 4: Нажмите кнопку "ДОБАВИТЬ РАСХОД"                                                                  ║
║            • Расход добавится в таблицу справа                                                               ║
║            • Статистика обновится автоматически                                                              ║
║            • Появится сообщение об успешном добавлении                                                       ║
║                                                                                                               ║
║  ════════════════════════════════════════════════════════════════════════════════════════════════════════════ ║
║                                                                                                               ║
║  2️⃣  КАК ИСПОЛЬЗОВАТЬ ФИЛЬТРАЦИЮ                                                                             ║
║  ─────────────────────────────                                                                                ║
║                                                                                                               ║
║     ФИЛЬТР ПО КАТЕГОРИИ:                                                                                      ║
║     • Выберите нужную категорию из списка (например, "🍕 Еда")                                               ║
║     • Нажмите кнопку "ПРИМЕНИТЬ ФИЛЬТР"                                                                      ║
║     • В таблице останутся только расходы выбранной категории                                                 ║
║     • Статистика пересчитается для отфильтрованных данных                                                    ║
║                                                                                                               ║
║     ФИЛЬТР ПО ПЕРИОДУ ДАТ:                                                                                    ║
║     • В поле "Дата от" укажите начальную дату (например, 2026-01-01)                                        ║
║     • В поле "Дата до" укажите конечную дату (например, 2026-12-31)                                         ║
║     • Нажмите "ПРИМЕНИТЬ ФИЛЬТР"                                                                             ║
║     • В таблице останутся расходы за указанный период                                                        ║
║                                                                                                               ║
║     КОМБИНИРОВАННЫЙ ФИЛЬТР:                                                                                   ║
║     • Можно фильтровать одновременно по категории и по датам                                                 ║
║     • Например: категория "🍕 Еда" + период "2026-01-01" до "2026-01-31"                                    ║
║     • Увидете все расходы на еду за январь 2026                                                              ║
║                                                                                                               ║
║     СБРОС ФИЛЬТРА:                                                                                           ║
║     • Нажмите кнопку "СБРОСИТЬ ФИЛЬТР"                                                                       ║
║     • Все фильтры отключатся                                                                                  ║
║     • В таблице покажутся все расходы                                                                         ║
║                                                                                                               ║
║  ════════════════════════════════════════════════════════════════════════════════════════════════════════════ ║
║                                                                                                               ║
║  3️⃣  ЧТО ПОКАЗЫВАЕТ СТАТИСТИКА                                                                               ║
║  ─────────────────────────────                                                                                ║
║                                                                                                               ║
║     Статистика обновляется АВТОМАТИЧЕСКИ при каждом действии и показывает:                                   ║
║                                                                                                               ║
║     • ВСЕГО ЗАПИСЕЙ - количество расходов в таблице (с учётом фильтра)                                      ║
║                                                                                                               ║
║     • ОБЩАЯ СУММА - сколько всего денег потрачено (с учётом фильтра)                                        ║
║                                                                                                               ║
║     • ПО КАТЕГОРИЯМ - сумма расходов по каждой категории                                                     ║
║       Например: 🍕 Еда: 5000 ₽, 🚗 Транспорт: 2000 ₽                                                         ║
║                                                                                                               ║
║     • СРЕДНИЙ ЧЕК - средняя сумма одной покупки                                                              ║
║                                                                                                               ║
║     • МАКСИМАЛЬНАЯ ТРАТА - самая большая покупка                                                             ║
║                                                                                                               ║
║  ════════════════════════════════════════════════════════════════════════════════════════════════════════════ ║
║                                                                                                               ║
║  4️⃣  РАБОТА С JSON ФАЙЛАМИ                                                                                  ║
║  ─────────────────────────                                                                                    ║
║                                                                                                               ║
║     СОХРАНЕНИЕ:                                                                                               ║
║     • Нажмите кнопку "СОХРАНИТЬ В JSON"                                                                      ║
║     • Все расходы сохранятся в файл expenses.json                                                            ║
║     • Файл создаётся в папке с программой                                                                    ║
║     • При следующем запуске данные загрузятся автоматически                                                  ║
║                                                                                                               ║
║     ЗАГРУЗКА:                                                                                                 ║
║     • Нажмите кнопку "ЗАГРУЗИТЬ ИЗ JSON"                                                                     ║
║     • Выберите нужный JSON файл                                                                               ║
║     • Данные загрузятся и отобразятся в таблице                                                              ║
║                                                                                                               ║
║     ОЧИСТКА:                                                                                                  ║
║     • Нажмите кнопку "ОЧИСТИТЬ ВСЁ"                                                                          ║
║     • Подтвердите действие                                                                                    ║
║     • Все расходы будут удалены                                                                               ║
║                                                                                                               ║
║  ════════════════════════════════════════════════════════════════════════════════════════════════════════════ ║
║                                                                                                               ║
║  5️⃣  ПРИМЕРЫ ИСПОЛЬЗОВАНИЯ                                                                                  ║
║  ─────────────────────────                                                                                    ║
║                                                                                                               ║
║     ПРИМЕР 1: Добавление расхода                                                                              ║
║     ─────────────────────────────────                                                                         ║
║     • Сумма: 500                                                                                             ║
║     • Категория: 🍕 Еда                                                                                      ║
║     • Дата: 2026-05-02                                                                                       ║
║     • Нажать "ДОБАВИТЬ РАСХОД"                                                                               ║
║     • Результат: В таблице появилась запись, общая сумма увеличилась на 500 ₽                               ║
║                                                                                                               ║
║     ПРИМЕР 2: Фильтрация по категории                                                                         ║
║     ───────────────────────────────────────────                                                               ║
║     • Выбрать категорию "🚗 Транспорт" в фильтре                                                              ║
║     • Нажать "ПРИМЕНИТЬ ФИЛЬТР"                                                                              ║
║     • Результат: Показаны только расходы на транспорт                                                       ║
║                                                                                                               ║
║     ПРИМЕР 3: Анализ расходов за месяц                                                                       ║
║     ──────────────────────────────────────────                                                               ║
║     • В фильтре указать: от 2026-01-01 до 2026-01-31                                                        ║
║     • Нажать "ПРИМЕНИТЬ ФИЛЬТР"                                                                              ║
║     • Результат: Статистика показывает траты за январь                                                      ║
║                                                                                                               ║
║     ПРИМЕР 4: Сохранение и загрузка                                                                          ║
║     ────────────────────────────────────────                                                                 ║
║     • Добавить несколько расходов                                                                            ║
║     • Нажать "СОХРАНИТЬ В JSON"                                                                              ║
║     • Закрыть программу                                                                                       ║
║     • Открыть программу снова                                                                                ║
║     • Нажать "ЗАГРУЗИТЬ ИЗ JSON", выбрать файл                                                              ║
║     • Результат: Все расходы восстановлены                                                                  ║
║                                                                                                               ║
║  ════════════════════════════════════════════════════════════════════════════════════════════════════════════ ║
║                                                                                                               ║
║  ⚠️  ЧАСТЫЕ ОШИБКИ И ИХ РЕШЕНИЕ                                                                              ║
║  ──────────────────────────────────                                                                           ║
║                                                                                                               ║
║     ОШИБКА: "Сумма должна быть положительным числом"                                                        ║
║     РЕШЕНИЕ: Введите число больше нуля, например: 100, 50.5                                                 ║
║                                                                                                               ║
║     ОШИБКА: "Неверный формат даты"                                                                           ║
║     РЕШЕНИЕ: Используйте формат ГГГГ-ММ-ДД, например: 2026-05-02                                            ║
║                                                                                                               ║
║     ОШИБКА: "Не удалось сохранить файл"                                                                      ║
║     РЕШЕНИЕ: Проверьте, есть ли у программы права на запись в папку                                         ║
║                                                                                                               ║
║     ОШИБКА: "Файл повреждён"                                                                                 ║
║     РЕШЕНИЕ: Файл JSON испорчен. Удалите его и сохраните данные заново                                       ║
║                                                                                                               ║
║  ════════════════════════════════════════════════════════════════════════════════════════════════════════════ ║
║                                                                                                               ║
║  💡 ПОЛЕЗНЫЕ СОВЕТЫ                                                                                          ║
║  ────────────────                                                                                             ║
║                                                                                                               ║
║  • Регулярно сохраняйте данные в JSON, чтобы не потерять их                                                  ║
║  • Используйте фильтры для анализа трат по категориям                                                       ║
║  • Следите за статистикой, чтобы контролировать бюджет                                                      ║
║  • Добавляйте расходы сразу после покупки, чтобы ничего не забыть                                           ║
║  • В конце месяца смотрите статистику, чтобы понять, на что уходят деньги                                   ║
║                                                                                                               ║
╚═══════════════════════════════════════════════════════════════════════════════════════════════════════════════╝

                                    © Садыкова Назгуль Филюзовна, 9 класс, 2026
        """
        
        instr_text.insert('1.0', instruction)
        instr_text.config(state='disabled')
        
        instr_text.pack(side='left', fill='both', expand=True)
        scroll_instr.pack(side='right', fill='y')
    
    def add_expense(self):
        """Добавление расхода"""
        amount_str = self.amount_entry.get().strip()
        category = self.category_combo.get()
        date = self.date_entry.get().strip()
        
        if not amount_str:
            messagebox.showerror("Ошибка", "❌ Введите сумму расхода!")
            return
        
        try:
            amount = float(amount_str)
            if amount <= 0:
                messagebox.showerror("Ошибка", "❌ Сумма должна быть положительным числом!")
                return
        except ValueError:
            messagebox.showerror("Ошибка", "❌ Введите корректную сумму (число)!")
            return
        
        if not date:
            messagebox.showerror("Ошибка", "❌ Введите дату!")
            return
        
        try:
            datetime.strptime(date, "%Y-%m-%d")
        except:
            messagebox.showerror("Ошибка", "❌ Неверный формат даты!\nИспользуйте ГГГГ-ММ-ДД\nПример: 2026-05-02")
            return
        
        expense = {
            "date": date,
            "category": category,
            "amount": amount
        }
        self.expenses.append(expense)
        self.expenses.sort(key=lambda x: x["date"])
        
        self.amount_entry.delete(0, tk.END)
        
        self.update_expenses_table()
        self.update_statistics()
        self.save_json()
        
        messagebox.showinfo("Успех", f"✅ Расход добавлен!\n\n💰 {amount:.2f} ₽\n📂 {category}\n📅 {date}")
    
    def update_expenses_table(self):
        """Обновление таблицы"""
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        filtered = self.get_filtered_expenses()
        
        for exp in filtered:
            self.tree.insert('', 'end', values=(
                exp['date'],
                exp['category'],
                f"{exp['amount']:.2f}"
            ))
    
    def get_filtered_expenses(self):
        """Получение отфильтрованных расходов"""
        filtered = self.expenses.copy()
        
        if self.filter_category != "все":
            filtered = [e for e in filtered if e['category'] == self.filter_category]
        
        if self.filter_date_from:
            try:
                date_from = datetime.strptime(self.filter_date_from, "%Y-%m-%d")
                filtered = [e for e in filtered if datetime.strptime(e['date'], "%Y-%m-%d") >= date_from]
            except:
                pass
        
        if self.filter_date_to:
            try:
                date_to = datetime.strptime(self.filter_date_to, "%Y-%m-%d")
                filtered = [e for e in filtered if datetime.strptime(e['date'], "%Y-%m-%d") <= date_to]
            except:
                pass
        
        return filtered
    
    def update_statistics(self):
        """Обновление статистики"""
        self.stats_text.config(state='normal')
        self.stats_text.delete('1.0', tk.END)
        
        filtered = self.get_filtered_expenses()
        
        total = sum(e['amount'] for e in filtered)
        count = len(filtered)
        avg = total / count if count > 0 else 0
        max_expense = max([e['amount'] for e in filtered]) if filtered else 0
        
        category_totals = {}
        for cat in self.categories:
            category_totals[cat] = sum(e['amount'] for e in filtered if e['category'] == cat)
        
        stats = f"""
╔════════════════════════════════════════╗
║         📊 СТАТИСТИКА                  ║
╠════════════════════════════════════════╣
║                                        ║
║  📋 ВСЕГО ЗАПИСЕЙ: {count:>4}                     ║
║                                        ║
║  💰 ОБЩАЯ СУММА:                       ║
║     {total:>12.2f} ₽                   ║
║                                        ║
║  📊 ПО КАТЕГОРИЯМ:                     ║
"""
        
        for cat, summ in category_totals.items():
            if summ > 0:
                stats += f"     {cat}: {summ:>9.2f} ₽\n"
        
        stats += f"""
║                                        ║
║  📈 СРЕДНИЙ ЧЕК:                       ║
║     {avg:>12.2f} ₽                   ║
║                                        ║
║  🔥 МАКСИМАЛЬНАЯ ТРАТА:               ║
║     {max_expense:>12.2f} ₽                   ║
║                                        ║
╚════════════════════════════════════════╝
"""
        
        self.stats_text.insert('1.0', stats)
        self.stats_text.config(state='disabled')
    
    def apply_filter(self):
        """Применение фильтра"""
        self.filter_category = self.filter_category_combo.get()
        self.filter_date_from = self.filter_date_from_entry.get().strip()
        self.filter_date_to = self.filter_date_to_entry.get().strip()
        
        if self.filter_date_from:
            try:
                datetime.strptime(self.filter_date_from, "%Y-%m-%d")
            except:
                messagebox.showerror("Ошибка", "❌ Неверный формат даты 'от'!")
                return
        
        if self.filter_date_to:
            try:
                datetime.strptime(self.filter_date_to, "%Y-%m-%d")
            except:
                messagebox.showerror("Ошибка", "❌ Неверный формат даты 'до'!")
                return
        
        self.update_expenses_table()
        self.update_statistics()
        
        filtered = self.get_filtered_expenses()
        total = sum(e['amount'] for e in filtered)
        messagebox.showinfo("Фильтр", f"🔍 Применён фильтр!\n\n📊 Найдено: {len(filtered)} записей\n💰 Сумма: {total:.2f} ₽")
    
    def reset_filter(self):
        """Сброс фильтра"""
        self.filter_category = "все"
        self.filter_category_combo.set("все")
        self.filter_date_from_entry.delete(0, tk.END)
        self.filter_date_to_entry.delete(0, tk.END)
        self.filter_date_from = ""
        self.filter_date_to = ""
        
        self.update_expenses_table()
        self.update_statistics()
        
        total = sum(e['amount'] for e in self.expenses)
        messagebox.showinfo("Фильтр", f"🔄 Фильтр сброшен!\n\n📊 Всего: {len(self.expenses)} записей\n💰 Сумма: {total:.2f} ₽")
    
    def save_json(self):
        """Сохранение в JSON"""
        try:
            with open(self.current_file, 'w', encoding='utf-8') as f:
                json.dump(self.expenses, f, ensure_ascii=False, indent=2)
            self.file_info.config(text=f"📄 Файл: {self.current_file} ✓ Сохранено")
            messagebox.showinfo("Успех", f"✅ Данные сохранены!\n\n📁 Файл: {self.current_file}\n📊 Записей: {len(self.expenses)}")
        except Exception as e:
            messagebox.showerror("Ошибка", f"❌ Не удалось сохранить!\n{str(e)}")
    
    def load_json(self):
        """Загрузка из JSON"""
        file_path = filedialog.askopenfilename(
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
            title="Выберите JSON файл для загрузки"
        )
        
        if file_path:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    loaded_data = json.load(f)
                    
                    if isinstance(loaded_data, list):
                        self.expenses = loaded_data
                        self.current_file = file_path
                        self.reset_filter()
                        self.update_expenses_table()
                        self.update_statistics()
                        self.file_info.config(text=f"📄 Файл: {self.current_file}")
                        
                        total = sum(e['amount'] for e in self.expenses)
                        messagebox.showinfo("Успех", f"✅ Загружено {len(self.expenses)} записей!\n\n📁 Файл: {file_path}\n💰 Общая сумма: {total:.2f} ₽")
                    else:
                        messagebox.showerror("Ошибка", "❌ Неверный формат файла!")
                        
            except json.JSONDecodeError:
                messagebox.showerror("Ошибка", "❌ Файл повреждён!")
            except Exception as e:
                messagebox.showerror("Ошибка", f"❌ Не удалось загрузить!\n{str(e)}")
    
    def load_data(self):
        """Загрузка данных при запуске"""
        if os.path.exists(self.current_file):
            try:
                with open(self.current_file, 'r', encoding='utf-8') as f:
                    self.expenses = json.load(f)
            except:
                self.expenses = []
    
    def clear_all(self):
        """Очистка всех данных"""
        if messagebox.askyesno("Подтверждение", "🗑️ Удалить ВСЕ расходы?\n\nЭто действие нельзя отменить!"):
            self.expenses = []
            self.reset_filter()
            self.update_expenses_table()
            self.update_statistics()
            self.save_json()
            messagebox.showinfo("Успех", "✅ Все расходы удалены!")


if __name__ == "__main__":
    root = tk.Tk()
    app = ExpenseTracker(root)
    root.mainloop()
