import tkinter as tk
from tkinter import ttk, messagebox
import random
import json
import os
from datetime import datetime

class TaskGenerator:
    def __init__(self, root):
        self.root = root
        self.root.title("Random Task Generator")
        self.root.geometry("600x500")
        
        # Предопределённые задачи
        self.predefined_tasks = [
            {"name": "Прочитать статью", "type": "учёба"},
            {"name": "Сделать зарядку", "type": "спорт"},
            {"name": "Завершить отчёт", "type": "работа"},
            {"name": "Выучить 10 слов", "type": "учёба"},
            {"name": "Пробежка 2 км", "type": "спорт"},
            {"name": "Позвонить клиенту", "type": "работа"},
            {"name": "Посмотреть лекцию", "type": "учёба"},
            {"name": "Отжимания 30 раз", "type": "спорт"},
            {"name": "Составить план", "type": "работа"}
        ]
        
        # Загрузка истории
        self.history_file = "tasks_data.json"
        self.history = self.load_history()
        
        # Текущая выбранная задача
        self.current_task = None
        
        self.setup_ui()
        self.update_history_display()
    
    def setup_ui(self):
        # Основная рамка
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Заголовок
        title_label = ttk.Label(main_frame, text="Генератор случайных задач", 
                                font=("Arial", 16, "bold"))
        title_label.grid(row=0, column=0, columnspan=3, pady=10)
        
        # Кнопка генерации
        self.generate_btn = ttk.Button(main_frame, text="Сгенерировать задачу", 
                                       command=self.generate_task)
        self.generate_btn.grid(row=1, column=0, columnspan=3, pady=10)
        
        # Отображение текущей задачи
        self.task_var = tk.StringVar(value="Нажмите кнопку для генерации")
        task_display = ttk.Label(main_frame, textvariable=self.task_var, 
                                 font=("Arial", 12), wraplength=500)
        task_display.grid(row=2, column=0, columnspan=3, pady=20)
        
        # Фильтр по типу
        filter_frame = ttk.LabelFrame(main_frame, text="Фильтр по типу", padding="5")
        filter_frame.grid(row=3, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10)
        
        self.filter_var = tk.StringVar(value="все")
        ttk.Radiobutton(filter_frame, text="Все", variable=self.filter_var, 
                       value="все", command=self.update_history_display).grid(row=0, column=0, padx=5)
        ttk.Radiobutton(filter_frame, text="Учёба", variable=self.filter_var, 
                       value="учёба", command=self.update_history_display).grid(row=0, column=1, padx=5)
        ttk.Radiobutton(filter_frame, text="Спорт", variable=self.filter_var, 
                       value="спорт", command=self.update_history_display).grid(row=0, column=2, padx=5)
        ttk.Radiobutton(filter_frame, text="Работа", variable=self.filter_var, 
                       value="работа", command=self.update_history_display).grid(row=0, column=3, padx=5)
        
        # История задач
        history_frame = ttk.LabelFrame(main_frame, text="История задач", padding="5")
        history_frame.grid(row=4, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=10)
        
        # Список истории
        scrollbar = ttk.Scrollbar(history_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.history_listbox = tk.Listbox(history_frame, height=12, yscrollcommand=scrollbar.set)
        self.history_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.history_listbox.yview)
        
        # Добавление новой задачи
        add_frame = ttk.LabelFrame(main_frame, text="Добавить новую задачу", padding="5")
        add_frame.grid(row=5, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10)
        
        ttk.Label(add_frame, text="Название:").grid(row=0, column=0, padx=5)
        self.new_task_entry = ttk.Entry(add_frame, width=30)
        self.new_task_entry.grid(row=0, column=1, padx=5)
        
        ttk.Label(add_frame, text="Тип:").grid(row=0, column=2, padx=5)
        self.task_type_var = tk.StringVar(value="учёба")
        type_combo = ttk.Combobox(add_frame, textvariable=self.task_type_var, 
                                  values=["учёба", "спорт", "работа"], width=10)
        type_combo.grid(row=0, column=3, padx=5)
        
        ttk.Button(add_frame, text="Добавить", command=self.add_task).grid(row=0, column=4, padx=10)
        
        # Кнопки управления
        control_frame = ttk.Frame(main_frame)
        control_frame.grid(row=6, column=0, columnspan=3, pady=10)
        
        ttk.Button(control_frame, text="Очистить историю", command=self.clear_history).pack(side=tk.LEFT, padx=5)
        ttk.Button(control_frame, text="Сохранить", command=self.save_history).pack(side=tk.LEFT, padx=5)
    
    def generate_task(self):
        """Генерация случайной задачи"""
        if self.filter_var.get() == "все":
            available_tasks = self.predefined_tasks.copy()
        else:
            available_tasks = [t for t in self.predefined_tasks if t["type"] == self.filter_var.get()]
        
        # Добавляем пользовательские задачи из истории
        custom_tasks = [{"name": item["name"], "type": item["type"]} 
                       for item in self.history if "custom" in item and item["custom"]]
        
        available_tasks.extend(custom_tasks)
        
        if not available_tasks:
            self.task_var.set("Нет задач с выбранным фильтром!")
            return
        
        self.current_task = random.choice(available_tasks)
        self.task_var.set(f"🎯 {self.current_task['name']} ({self.current_task['type']})")
        
        # Добавляем в историю
        history_entry = {
            "name": self.current_task["name"],
            "type": self.current_task["type"],
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "custom": self.current_task not in self.predefined_tasks
        }
        self.history.append(history_entry)
        self.save_history()
        self.update_history_display()
    
    def update_history_display(self):
        """Обновление отображения истории с учётом фильтра"""
        self.history_listbox.delete(0, tk.END)
        
        filter_type = self.filter_var.get()
        
        for item in reversed(self.history):  # Показываем новые сверху
            if filter_type == "все" or item["type"] == filter_type:
                display_text = f"[{item['timestamp']}] {item['name']} ({item['type']})"
                if item.get("custom", False):
                    display_text += " [пользовательская]"
                self.history_listbox.insert(tk.END, display_text)
    
    def add_task(self):
        """Добавление новой пользовательской задачи"""
        task_name = self.new_task_entry.get().strip()
        task_type = self.task_type_var.get()
        
        # Проверка на пустую строку
        if not task_name:
            messagebox.showerror("Ошибка", "Название задачи не может быть пустым!")
            return
        
        # Проверка на дубликат
        for task in self.predefined_tasks:
            if task["name"].lower() == task_name.lower() and task["type"] == task_type:
                messagebox.showerror("Ошибка", "Такая задача уже существует!")
                return
        
        # Добавляем в предопределённые задачи
        new_task = {"name": task_name, "type": task_type}
        self.predefined_tasks.append(new_task)
        
        # Очищаем поле ввода
        self.new_task_entry.delete(0, tk.END)
        messagebox.showinfo("Успех", f"Задача '{task_name}' добавлена!")
    
    def clear_history(self):
        """Очистка истории"""
        if messagebox.askyesno("Подтверждение", "Вы уверены, что хотите очистить всю историю?"):
            self.history = []
            self.save_history()
            self.update_history_display()
            messagebox.showinfo("Успех", "История очищена!")
    
    def load_history(self):
        """Загрузка истории из JSON файла"""
        if os.path.exists(self.history_file):
            try:
                with open(self.history_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return []
        return []
    
    def save_history(self):
        """Сохранение истории в JSON файл"""
        try:
            with open(self.history_file, 'w', encoding='utf-8') as f:
                json.dump(self.history, f, ensure_ascii=False, indent=2)
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить историю: {e}")

if __name__ == "__main__":
    root = tk.Tk()
    app = TaskGenerator(root)
    root.mainloop()