import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import json
import os
from datetime import datetime

class ExpenseTracker:
    def __init__(self, root):
        self.root = root
        self.root.title("Expense Tracker - Трекер расходов")
        self.root.geometry("1300x750")  # Уменьшил размер окна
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
        title_frame.pack(fill='x', padx=10, pady=5)
        
        tk.Label(title_frame, text="💰 EXPENSE TRACKER", 
                font=('Arial', 20, 'bold'), fg='#00d4ff', bg='#1a1a2e').pack()
        
        tk.Label(title_frame, text="Трекер личных расходов", 
                font=('Arial', 10), fg='#e0e0e0', bg='#1a1a2e').pack()
        
        tk.Label(title_frame, text="© Садыкова Назгуль Филюзовна, 9 класс, 2026 г.", 
                font=('Arial', 9), fg='#f39c12', bg='#1a1a2e').pack(pady=2)
        
        # Основная панель
        main_frame = tk.Frame(self.root, bg='#1a1a2e')
        main_frame.pack(fill='both', expand=True, padx=15, pady=5)
        
        # Левая панель
        left_panel = tk.Frame(main_frame, bg='#1a1a2e')
        left_panel.pack(side='left', fill='both', expand=True, padx=(0, 10))
        
        # Правая панель
        right_panel = tk.Frame(main_frame, bg='#1a1a2e')
        right_panel.pack(side='right', fill='both', expand=True, padx=(10, 0))
        
        # ===== ЛЕВАЯ ПАНЕЛЬ - ДОБАВЛЕНИЕ =====
        add_frame = tk.LabelFrame(left_panel, text=" ➕ ДОБАВИТЬ РАСХОД ", 
                                   font=('Arial', 11, 'bold'), 
                                   fg='#00d4ff', bg='#16213e')
        add_frame.pack(fill='x', pady=5, padx=5)
        
        fields_frame = tk.Frame(add_frame, bg='#16213e')
        fields_frame.pack(padx=15, pady=15)
        
        # Сумма
        tk.Label(fields_frame, text="💰 Сумма (₽):", font=('Arial', 10, 'bold'), 
                fg='white', bg='#16213e').grid(row=0, column=0, sticky='w', pady=5)
        self.amount_entry = tk.Entry(fields_frame, width=18, font=('Arial', 11), bg='white')
        self.amount_entry.grid(row=0, column=1, padx=8, pady=5)
        
        # Категория
        tk.Label(fields_frame, text="📂 Категория:", font=('Arial', 10, 'bold'), 
                fg='white', bg='#16213e').grid(row=1, column=0, sticky='w', pady=5)
        self.category_combo = ttk.Combobox(fields_frame, values=self.categories, 
                                           width=15, font=('Arial', 10))
        self.category_combo.set('🍕 Еда')
        self.category_combo.grid(row=1, column=1, padx=8, pady=5)
        
        # Дата
        tk.Label(fields_frame, text="📅 Дата (ГГГГ-ММ-ДД):", font=('Arial', 10, 'bold'), 
                fg='white', bg='#16213e').grid(row=2, column=0, sticky='w', pady=5)
        self.date_entry = tk.Entry(fields_frame, width=18, font=('Arial', 11), bg='white')
        self.date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        self.date_entry.grid(row=2, column=1, padx=8, pady=5)
        
        # Кнопка добавления
        tk.Button(fields_frame, text="➕ ДОБАВИТЬ РАСХОД", command=self.add_expense,
                 bg='#00d4ff', fg='#1a1a2e', font=('Arial', 11, 'bold'),
                 padx=10, pady=8, cursor='hand2').grid(row=3, column=0, columnspan=2, pady=15)
        
        # ===== ЛЕВАЯ ПАНЕЛЬ - СТАТИСТИКА =====
        stats_frame = tk.LabelFrame(left_panel, text=" 📊 СТАТИСТИКА ", 
                                     font=('Arial', 11, 'bold'), 
                                     fg='#00d4ff', bg='#16213e')
        stats_frame.pack(fill='both', expand=True, pady=5, padx=5)
        
        stats_container = tk.Frame(stats_frame, bg='#16213e')
        stats_container.pack(fill='both', expand=True, padx=5, pady=5)
        
        self.stats_text = tk.Text(stats_container, height=10, width=38,
                                  bg='#16213e', fg='#00d4ff',
                                  font=('Consolas', 8), wrap='word',
                                  relief='flat', borderwidth=0)
        
        stats_scroll = ttk.Scrollbar(stats_container, orient='vertical', command=self.stats_text.yview)
        self.stats_text.configure(yscrollcommand=stats_scroll.set)
        
        self.stats_text.pack(side='left', fill='both', expand=True)
        stats_scroll.pack(side='right', fill='y')
        
        # ===== ПРАВАЯ ПАНЕЛЬ - ФИЛЬТРЫ =====
        filter_frame = tk.LabelFrame(right_panel, text=" 🔍 ФИЛЬТРАЦИЯ ", 
                                      font=('Arial', 11, 'bold'), 
                                      fg='#00d4ff', bg='#16213e')
        filter_frame.pack(fill='x', pady=5, padx=5)
        
        filter_inner = tk.Frame(filter_frame, bg='#16213e')
        filter_inner.pack(padx=10, pady=10)
        
        tk.Label(filter_inner, text="Категория:", font=('Arial', 9, 'bold'), 
                fg='white', bg='#16213e').grid(row=0, column=0, sticky='w', pady=3)
        
        self.filter_category_combo = ttk.Combobox(filter_inner, 
                                                  values=['все'] + self.categories, 
                                                  width=16, font=('Arial', 9))
        self.filter_category_combo.set('все')
        self.filter_category_combo.grid(row=0, column=1, padx=8, pady=3)
        
        tk.Label(filter_inner, text="Дата от (ГГГГ-ММ-ДД):", font=('Arial', 9, 'bold'), 
                fg='white', bg='#16213e').grid(row=1, column=0, sticky='w', pady=3)
        self.filter_date_from_entry = tk.Entry(filter_inner, width=13, font=('Arial', 9))
        self.filter_date_from_entry.grid(row=1, column=1, padx=8, pady=3)
        
        tk.Label(filter_inner, text="Дата до (ГГГГ-ММ-ДД):", font=('Arial', 9, 'bold'), 
                fg='white', bg='#16213e').grid(row=2, column=0, sticky='w', pady=3)
        self.filter_date_to_entry = tk.Entry(filter_inner, width=13, font=('Arial', 9))
        self.filter_date_to_entry.grid(row=2, column=1, padx=8, pady=3)
        
        btn_frame = tk.Frame(filter_inner, bg='#16213e')
        btn_frame.grid(row=3, column=0, columnspan=2, pady=10)
        
        tk.Button(btn_frame, text="🔍 ПРИМЕНИТЬ", command=self.apply_filter,
                 bg='#0f3460', fg='white', font=('Arial', 9, 'bold'),
                 cursor='hand2', padx=10, pady=3).pack(side='left', padx=3)
        
        tk.Button(btn_frame, text="🔄 СБРОСИТЬ", command=self.reset_filter,
                 bg='#533483', fg='white', font=('Arial', 9, 'bold'),
                 cursor='hand2', padx=10, pady=3).pack(side='left', padx=3)
        
        # ===== ПРАВАЯ ПАНЕЛЬ - ТАБЛИЦА =====
        table_frame = tk.LabelFrame(right_panel, text=" 📋 СПИСОК РАСХОДОВ ", 
                                     font=('Arial', 11, 'bold'), 
                                     fg='#00d4ff', bg='#16213e')
        table_frame.pack(fill='both', expand=True, pady=5, padx=5)
        
        table_container = tk.Frame(table_frame, bg='#16213e')
        table_container.pack(fill='both', expand=True, padx=8, pady=8)
        
        columns = ('date', 'category', 'amount')
        self.tree = ttk.Treeview(table_container, columns=columns, show='headings', height=7)
        
        self.tree.heading('date', text='📅 ДАТА')
        self.tree.heading('category', text='📂 КАТЕГОРИЯ')
        self.tree.heading('amount', text='💰 СУММА (₽)')
        
        self.tree.column('date', width=100, anchor='center')
        self.tree.column('category', width=150, anchor='center')
        self.tree.column('amount', width=100, anchor='center')
        
        scroll_y = ttk.Scrollbar(table_container, orient='vertical', command=self.tree.yview)
        scroll_x = ttk.Scrollbar(table_container, orient='horizontal', command=self.tree.xview)
        self.tree.configure(yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)
        
        self.tree.pack(side='left', fill='both', expand=True)
        scroll_y.pack(side='right', fill='y')
        scroll_x.pack(side='bottom', fill='x')
        
        # ===== ПРАВАЯ ПАНЕЛЬ - КНОПКИ JSON =====
        json_frame = tk.LabelFrame(right_panel, text=" 💾 РАБОТА С ДАННЫМИ ", 
                                    font=('Arial', 11, 'bold'), 
                                    fg='#00d4ff', bg='#16213e')
        json_frame.pack(fill='x', pady=5, padx=5)
        
        json_buttons = tk.Frame(json_frame, bg='#16213e')
        json_buttons.pack(fill='x', padx=10, pady=10)
        
        tk.Button(json_buttons, text="💾 СОХРАНИТЬ", command=self.save_json,
                 bg='#0f3460', fg='white', font=('Arial', 10, 'bold'),
                 cursor='hand2', pady=6).pack(side='left', padx=3, expand=True, fill='x')
        
        tk.Button(json_buttons, text="📂 ЗАГРУЗИТЬ", command=self.load_json,
                 bg='#0f3460', fg='white', font=('Arial', 10, 'bold'),
                 cursor='hand2', pady=6).pack(side='left', padx=3, expand=True, fill='x')
        
        tk.Button(json_buttons, text="🗑️ ОЧИСТИТЬ", command=self.clear_all,
                 bg='#e94560', fg='white', font=('Arial', 10, 'bold'),
                 cursor='hand2', pady=6).pack(side='left', padx=3, expand=True, fill='x')
        
        self.file_info = tk.Label(json_frame, text=f"📄 Файл: {self.current_file}", 
                                  font=('Arial', 8), fg='#95a5a6', bg='#16213e')
        self.file_info.pack(pady=5)
        
        # ===== КРАТКАЯ ИНСТРУКЦИЯ =====
        self.create_short_instruction(right_panel)
    
    def create_short_instruction(self, parent):
        """Создание компактной инструкции с прокруткой"""
        instr_frame = tk.LabelFrame(parent, text=" 📖 БЫСТРАЯ ИНСТРУКЦИЯ ", 
                                    font=('Arial', 11, 'bold'), 
                                    fg='#00d4ff', bg='#16213e')
        instr_frame.pack(fill='both', expand=True, pady=5, padx=5)
        
        text_frame = tk.Frame(instr_frame, bg='#16213e')
        text_frame.pack(fill='both', expand=True, padx=8, pady=8)
        
        instr_text = tk.Text(text_frame, 
                             bg='#16213e', 
                             fg='#00d4ff',
                             font=('Consolas', 8), 
                             wrap='word',
                             relief='flat', 
                             borderwidth=0,
                             height=8,
                             selectbackground='#0f3460')
        
        scroll_instr = ttk.Scrollbar(text_frame, orient='vertical', command=instr_text.yview)
        instr_text.configure(yscrollcommand=scroll_instr.set)
        
        instruction = """
╔════════════════════════════════════════════════════════════╗
║                    📖 КРАТКАЯ ИНСТРУКЦИЯ                   ║
╠════════════════════════════════════════════════════════════╣
║                                                            ║
║  📌 КАК ДОБАВИТЬ РАСХОД:                                  ║
║  1. Введите сумму (например: 500)                         ║
║  2. Выберите категорию                                    ║
║  3. Укажите дату (ГГГГ-ММ-ДД)                            ║
║  4. Нажмите "ДОБАВИТЬ РАСХОД"                            ║
║                                                            ║
║  🔍 ФИЛЬТРАЦИЯ:                                            ║
║  • Выберите категорию или укажите период дат              ║
║  • Нажмите "ПРИМЕНИТЬ"                                    ║
║  • Нажмите "СБРОСИТЬ" для отмены фильтра                  ║
║                                                            ║
║  📊 СТАТИСТИКА:                                            ║
║  • Обновляется автоматически                              ║
║  • Показывает общую сумму, средний чек,                   ║
║    распределение по категориям                            ║
║                                                            ║
║  💾 РАБОТА С JSON:                                         ║
║  • "СОХРАНИТЬ" - сохранить расходы в файл                 ║
║  • "ЗАГРУЗИТЬ" - загрузить расходы из файла               ║
║  • "ОЧИСТИТЬ" - удалить все данные                        ║
║                                                            ║
║  💡 СОВЕТЫ:                                                ║
║  • Регулярно сохраняйте данные                            ║
║  • Используйте фильтры для анализа                        ║
║  • Добавляйте расходы сразу после покупки                 ║
║                                                            ║
║  ⚠️ ВАЖНО:                                                 ║
║  • Формат даты: ГГГГ-ММ-ДД (2026-05-02)                  ║
║  • Сумма: только положительные числа                      ║
║                                                            ║
╚════════════════════════════════════════════════════════════╝

        © Садыкова Назгуль, 9 класс, 2026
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
╔════════════════════════════════════╗
║         📊 СТАТИСТИКА              ║
╠════════════════════════════════════╣
║                                    ║
║  📋 ЗАПИСЕЙ: {count:>4}                     ║
║                                    ║
║  💰 ОБЩАЯ СУММА:                   ║
║     {total:>10.2f} ₽               ║
║                                    ║
║  📊 ПО КАТЕГОРИЯМ:                 ║
"""
        
        for cat, summ in category_totals.items():
            if summ > 0:
                # Сокращаем название категории для компактности
                cat_short = cat.split(' ')[1] if len(cat.split(' ')) > 1 else cat
                stats += f"     {cat_short}: {summ:>8.2f} ₽\n"
        
        stats += f"""
║                                    ║
║  📈 СРЕДНИЙ ЧЕК:                   ║
║     {avg:>10.2f} ₽                 ║
║                                    ║
║  🔥 МАКС. ТРАТА:                   ║
║     {max_expense:>10.2f} ₽         ║
║                                    ║
╚════════════════════════════════════╝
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
