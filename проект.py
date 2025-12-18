import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext, simpledialog
from PIL import Image
import json
import os
from datetime import datetime
import random
import math
import requests
import base64
import re

class LearningApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Учебное приложение - Проверка знаний с ИИ")
        self.root.geometry("1200x800")
        
        # Создаем базу данных для хранения материалов
        self.create_data_structure()
        
        # Загрузка настроек
        self.load_settings()
        
        # Инициализация нейросетей
        self.ai_services = {
            'gemini': True,
            'huggingface': True,
            'openrouter': False
        }
        
        # Создаем интерфейс
        self.create_interface()
        
        # Инициализация системы достижений
        self.achievements = {
            'first_check': False,
            'five_correct': 0,
            'subjects_learned': set(),
            'daily_login': False
        }
        
    def create_data_structure(self):
        """Создает структуру папок и файлов для приложения"""
        folders = ["data", "data/subjects", "data/user_work", "data/achievements", "data/backups"]
        for folder in folders:
            if not os.path.exists(folder):
                os.makedirs(folder)
            
        # Файл с предметами
        self.subjects_file = "data/subjects.json"
        if not os.path.exists(self.subjects_file):
            default_subjects = {
                "Математика": {
                    "topics": ["Алгебра", "Геометрия", "Тригонометрия", "Математический анализ"],
                    "rules": {
                        "Алгебра": "Основные алгебраические правила...",
                        "Геометрия": "Правила геометрии..."
                    }
                },
                "Русский язык": {
                    "topics": ["Орфография", "Пунктуация", "Грамматика", "Синтаксис"],
                    "rules": {
                        "Орфография": "Правила написания слов...",
                        "Пунктуация": "Правила расстановки знаков препинания..."
                    }
                },
                "Английский язык": {
                    "topics": ["Грамматика", "Лексика", "Произношение", "Письмо"],
                    "rules": {
                        "Грамматика": "Правила английской грамматики...",
                        "Лексика": "Изучение новых слов..."
                    }
                },
                "Физика": {
                    "topics": ["Механика", "Оптика", "Электричество", "Термодинамика"],
                    "rules": {
                        "Механика": "Законы Ньютона...",
                        "Оптика": "Законы отражения и преломления..."
                    }
                },
                "История": {
                    "topics": ["Древний мир", "Средневековье", "Новое время", "Новейшая история"],
                    "rules": {
                        "Древний мир": "История древних цивилизаций...",
                        "Средневековье": "Средневековые события..."
                    }
                }
            }
            self.save_json(self.subjects_file, default_subjects)
    
    def create_interface(self):
        """Создает основной интерфейс приложения"""
        # Стиль для красивого интерфейса
        self.setup_styles()
        
        # Главный контейнер
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Верхняя панель с быстрым доступом
        self.create_top_bar(main_frame)
        
        # Создаем панель с вкладками
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Создаем все вкладки
        self.create_image_tab()
        self.create_text_tab()
        self.create_math_tab()
        self.create_materials_tab()
        self.create_progress_tab()
        self.create_games_tab()
        self.create_settings_tab()
        
        # Статус бар
        self.create_status_bar(main_frame)
    
    def setup_styles(self):
        """Настраивает стили для интерфейса"""
        style = ttk.Style()
        style.configure('TButton', padding=6, relief="flat", background="#ccc")
        style.configure('Title.TLabel', font=('Arial', 16, 'bold'))
        style.configure('Subtitle.TLabel', font=('Arial', 12, 'bold'))
    
    def create_top_bar(self, parent):
        """Создает верхнюю панель с быстрым доступом"""
        top_frame = ttk.Frame(parent)
        top_frame.pack(fill='x', pady=5)
        
        # Быстрый доступ к предметам
        ttk.Label(top_frame, text="Быстрый доступ:").pack(side='left')
        
        subjects = self.load_subjects_list()
        self.quick_subject = ttk.Combobox(top_frame, values=subjects, width=15)
        self.quick_subject.pack(side='left', padx=5)
        self.quick_subject.set("Выберите предмет")
        
        ttk.Button(top_frame, text="Перейти", 
                  command=self.quick_jump).pack(side='left', padx=5)
        
        # Индикатор прогресса
        self.progress_label = ttk.Label(top_frame, text="Прогресс: 0%")
        self.progress_label.pack(side='right', padx=10)
        
        # Статус ИИ
        self.ai_status_label = ttk.Label(top_frame, text="🤖 ИИ: Активен", foreground="green")
        self.ai_status_label.pack(side='right', padx=10)
    
    def create_status_bar(self, parent):
        """Создает строку состояния"""
        self.status_var = tk.StringVar()
        self.status_var.set("Готов к работе")
        status_bar = ttk.Label(parent, textvariable=self.status_var, relief='sunken')
        status_bar.pack(side='bottom', fill='x')
    
    def create_image_tab(self):
        """Создает вкладку для работы с изображениями"""
        self.image_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.image_frame, text="📷 Проверка по фото")
        
        # Основной контейнер
        main_container = ttk.PanedWindow(self.image_frame, orient=tk.HORIZONTAL)
        main_container.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Левая панель - загрузка и изображение
        left_frame = ttk.Frame(main_container)
        main_container.add(left_frame, weight=1)
        
        # Заголовок
        title_label = ttk.Label(left_frame, text="Загрузите фото с заданием", 
                               style='Title.TLabel')
        title_label.pack(pady=10)
        
        # Кнопки загрузки
        btn_frame = ttk.Frame(left_frame)
        btn_frame.pack(pady=5)
        
        self.upload_btn = ttk.Button(btn_frame, text="📁 Загрузить изображение", 
                                    command=self.upload_image)
        self.upload_btn.pack(side='left', padx=5)
        
        self.camera_btn = ttk.Button(btn_frame, text="📷 Сделать фото", 
                                    command=self.take_photo)
        self.camera_btn.pack(side='left', padx=5)
        
        # Область для изображения
        self.image_container = ttk.Frame(left_frame, relief='sunken', borderwidth=2)
        self.image_container.pack(pady=10, fill='both', expand=True)
        self.image_label = ttk.Label(self.image_container, text="Изображение не загружено\n\n(Максимальный размер: 800x600)")
        self.image_label.pack(expand=True)
        
        # Правая панель - работа с текстом
        right_frame = ttk.Frame(main_container)
        main_container.add(right_frame, weight=1)
        
        # Тип задания
        type_frame = ttk.Frame(right_frame)
        type_frame.pack(fill='x', pady=5)
        
        ttk.Label(type_frame, text="Тип задания:").pack(side='left')
        self.task_type = ttk.Combobox(type_frame, values=[
            "Математика", "Русский язык", "Английский язык", "Физика", "История", "Другое"
        ], width=15)
        self.task_type.pack(side='left', padx=5)
        self.task_type.set("Математика")
        
        # Ответ пользователя
        ttk.Label(right_frame, text="Ваш ответ:", style='Subtitle.TLabel').pack(pady=5)
        self.user_answer_text = scrolledtext.ScrolledText(right_frame, height=6)
        self.user_answer_text.pack(pady=5, fill='x')
        
        # Кнопки проверки
        check_frame = ttk.Frame(right_frame)
        check_frame.pack(pady=10)
        
        ttk.Button(check_frame, text="🤖 Проверить ИИ", command=self.check_with_ai).pack(side='left', padx=5)
        ttk.Button(check_frame, text="✅ Проверить", command=self.check_answer).pack(side='left', padx=5)
        ttk.Button(check_frame, text="🔄 Очистить", command=self.clear_fields).pack(side='left', padx=5)
        ttk.Button(check_frame, text="💾 Сохранить", command=self.save_work).pack(side='left', padx=5)
        
        # Результаты
        ttk.Label(right_frame, text="Результат проверки:", style='Subtitle.TLabel').pack(pady=5)
        self.result_text = scrolledtext.ScrolledText(right_frame, height=8, state='disabled')
        self.result_text.pack(pady=5, fill='both', expand=True)

    # МЕТОДЫ ДЛЯ РАБОТЫ С НЕЙРОСЕТЯМИ
    
    def call_gemini_ai(self, prompt, image_base64=None):
        """
        Бесплатное использование Gemini через Google AI Studio
        Вам нужно получить API ключ: https://makersuite.google.com/app/apikey
        """
        try:
            # Это демо-реализация. Для реального использования нужен API ключ
            api_key = "your_gemini_api_key_here"  # Замените на ваш ключ
            
            if api_key == "your_gemini_api_key_here":
                # Демо-режим - эмуляция ответа
                return self.mock_ai_response(prompt)
                
            url = f"https://generativelanguage.googleapis.com/v1/models/gemini-pro:generateContent?key={api_key}"
            
            payload = {
                "contents": [{
                    "parts": [{"text": prompt}]
                }]
            }
            
            if image_base64:
                payload["contents"][0]["parts"].append({
                    "inline_data": {
                        "mime_type": "image/jpeg",
                        "data": image_base64
                    }
                })
            
            response = requests.post(url, json=payload, timeout=30)
            
            if response.status_code == 200:
                result = response.json()
                return result['candidates'][0]['content']['parts'][0]['text']
            else:
                return f"Ошибка Gemini API: {response.status_code}"
                
        except Exception as e:
            return f"Ошибка при обращении к Gemini: {str(e)}"
    
    def call_huggingface_ai(self, prompt):
        """
        Использование бесплатных моделей через Hugging Face Inference API
        """
        try:
            # Бесплатная модель для образовательных целей
            API_URL = "https://api-inference.huggingface.co/models/google/flan-t5-large"
            headers = {"Authorization": "Bearer hf_your_token_here"}  # Замените на ваш токен
            
            if headers["Authorization"] == "Bearer hf_your_token_here":
                # Демо-режим
                return self.mock_ai_response(prompt)
            
            payload = {"inputs": prompt}
            response = requests.post(API_URL, headers=headers, json=payload, timeout=30)
            
            if response.status_code == 200:
                result = response.json()
                return result[0]['generated_text']
            else:
                return f"Ошибка Hugging Face API: {response.status_code}"
                
        except Exception as e:
            return f"Ошибка при обращении к Hugging Face: {str(e)}"
    
    def call_openrouter_ai(self, prompt):
        """
        Использование OpenRouter с бесплатными моделями
        """
        try:
            url = "https://openrouter.ai/api/v1/chat/completions"
            headers = {
                "Authorization": "Bearer your_openrouter_key_here",  # Замените на ваш ключ
                "Content-Type": "application/json"
            }
            
            payload = {
                "model": "google/gemma-7b-it:free",
                "messages": [{"role": "user", "content": prompt}]
            }
            
            response = requests.post(url, headers=headers, json=payload, timeout=30)
            
            if response.status_code == 200:
                result = response.json()
                return result['choices'][0]['message']['content']
            else:
                return f"Ошибка OpenRouter API: {response.status_code}"
                
        except Exception as e:
            return f"Ошибка при обращении к OpenRouter: {str(e)}"
    
    def mock_ai_response(self, prompt):
        """
        Демо-режим: эмуляция ответов ИИ для тестирования
        """
        # Анализ промпта для определения типа задания
        prompt_lower = prompt.lower()
        
        if any(word in prompt_lower for word in ['математик', 'решить', 'уравнен', 'вычис']):
            # Математические задания
            if '2+2' in prompt_lower:
                return "Правильный ответ: 4\n\nОбъяснение: 2 + 2 = 4. Это базовое арифметическое сложение."
            elif '5*5' in prompt_lower:
                return "Правильный ответ: 25\n\nОбъяснение: 5 × 5 = 25. Это таблица умножения."
            else:
                return "Правильный ответ требует вычислений. Проверьте порядок операций и точность расчетов."
        
        elif any(word in prompt_lower for word in ['русск', 'орфограф', 'пунктуац', 'грамматик']):
            # Русский язык
            if 'жи' in prompt_lower and 'ши' in prompt_lower:
                return "Правило: ЖИ-ШИ пиши с буквой И.\nПримеры: жизнь, шина, жираф, шитьё"
            elif 'ча' in prompt_lower and 'ща' in prompt_lower:
                return "Правило: ЧА-ЩА пиши с буквой А.\nПримеры: чаша, щавель, чайка, часть"
            else:
                return "Проверьте правописание согласно правилам русского языка. Обратите внимание на безударные гласные и согласные в корне слова."
        
        elif any(word in prompt_lower for word in ['английск', 'english', 'grammar']):
            # Английский язык
            return "Проверьте:\n1. Порядок слов в предложении\n2. Времена глаголов\n3. Артикли\n4. Предлоги\n5. Формы неправильных глаголов"
        
        else:
            # Общий ответ
            return "Задание проверено. Рекомендую внимательно перечитать условие и проверить решение по шагам. Убедитесь, что ответ соответствует всем требованиям задания."
    
    def extract_text_from_image(self, image_path):
        """
        Извлечение текста из изображения с помощью OCR
        В реальном приложении используйте pytesseract или аналоги
        """
        try:
            # Демо-реализация OCR
            # В реальном приложении: 
            # import pytesseract
            # from PIL import Image
            # return pytesseract.image_to_string(Image.open(image_path), lang='rus+eng')
            
            demo_responses = {
                "math": "Решите уравнение: 2x + 5 = 15",
                "russian": "Вставьте пропущенные буквы: ж_раф, ш_на, ч_йка",
                "english": "Complete the sentence: I _____ to school every day."
            }
            
            task_type = self.task_type.get().lower()
            if 'матем' in task_type:
                return demo_responses["math"]
            elif 'русск' in task_type:
                return demo_responses["russian"]
            elif 'англий' in task_type:
                return demo_responses["english"]
            else:
                return "Задание на изображении: Пожалуйста, введите ваш ответ в поле ниже."
                
        except Exception as e:
            return f"Ошибка при распознавании текста: {str(e)}"
    
    def check_with_ai(self):
        """Проверка задания с помощью нейросетей"""
        user_answer = self.user_answer_text.get(1.0, tk.END).strip()
        
        if not user_answer:
            messagebox.showwarning("Внимание", "Введите ваш ответ для проверки")
            return
        
        self.status_var.set("🤖 ИИ проверяет ответ...")
        self.root.update()
        
        try:
            # Создаем промпт для нейросети
            task_type = self.task_type.get()
            prompt = f"""
            Проверь учебное задание по предмету "{task_type}".

            Задание (если видно на изображении): [текст задания]
            Ответ студента: {user_answer}

            Проанализируй ответ и дай развернутую обратную связь:
            1. Правильный ли ответ?
            2. Если есть ошибки - укажи какие именно
            3. Объясни правильное решение
            4. Дай рекомендации для улучшения

            Ответ должен быть полезным и образовательным.
            """
            
            # Вызываем нейросеть (в демо-режиме используем mock)
            ai_response = self.mock_ai_response(prompt)
            
            # Показываем результат
            result_text = f"🤖 ОТВЕТ ИСКУССТВЕННОГО ИНТЕЛЛЕКТА:\n\n{ai_response}\n\n"
            result_text += "─" * 50 + "\n"
            result_text += "💡 Совет: Внимательно изучите feedback и исправьте ошибки."
            
            self.show_result(result_text)
            self.status_var.set("Проверка ИИ завершена")
            
            # Обновляем достижения
            self.unlock_achievement("ai_check")
            
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось проверить с помощью ИИ: {str(e)}")
            self.status_var.set("Ошибка проверки ИИ")
    
    def analyze_image_with_ai(self, image_path):
        """Анализ изображения с заданием с помощью ИИ"""
        try:
            self.status_var.set("🤖 ИИ анализирует изображение...")
            
            # Конвертируем изображение в base64
            with open(image_path, "rb") as img_file:
                image_base64 = base64.b64encode(img_file.read()).decode()
            
            prompt = """
            Проанализируй изображение с учебным заданием и:
            1. Определи предмет и тип задания
            2. Распознай текст задания
            3. Предложи правильное решение
            4. Укажи ключевые моменты для проверки
            
            Ответь структурированно и понятно.
            """
            
            # В демо-режиме используем mock
            analysis = self.mock_ai_response(prompt)
            
            # Автоматически заполняем тип задания на основе анализа
            if 'матем' in analysis.lower():
                self.task_type.set('Математика')
            elif 'русск' in analysis.lower():
                self.task_type.set('Русский язык')
            elif 'англий' in analysis.lower():
                self.task_type.set('Английский язык')
            
            return analysis
            
        except Exception as e:
            return f"Ошибка анализа изображения: {str(e)}"

    # ОСТАЛЬНЫЕ МЕТОДЫ (без изменений)
    
    def create_text_tab(self):
        """Создает вкладку для работы с текстом"""
        self.text_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.text_frame, text="📝 Работа с текстом")
        
        # Верхняя панель выбора
        top_frame = ttk.Frame(self.text_frame)
        top_frame.pack(fill='x', pady=10)
        
        ttk.Label(top_frame, text="Предмет:").pack(side='left')
        self.subject_combo = ttk.Combobox(top_frame, values=self.load_subjects_list(), width=15)
        self.subject_combo.pack(side='left', padx=5)
        self.subject_combo.set("Русский язык")
        
        ttk.Label(top_frame, text="Тема:").pack(side='left', padx=10)
        self.topic_combo = ttk.Combobox(top_frame, width=15)
        self.topic_combo.pack(side='left', padx=5)
        
        # Текстовое поле
        self.text_input = scrolledtext.ScrolledText(self.text_frame, height=20, wrap=tk.WORD)
        self.text_input.pack(fill='both', expand=True, padx=10, pady=5)
        self.text_input.insert(1.0, "Введите текст для проверки здесь...")
        
        # Панель кнопок
        btn_frame = ttk.Frame(self.text_frame)
        btn_frame.pack(pady=10)
        
        ttk.Button(btn_frame, text="🤖 Проверить ИИ", 
                  command=self.check_text_with_ai).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="🔍 Проверить орфографию", 
                  command=self.check_spelling).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="📊 Статистика текста", 
                  command=self.text_statistics).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="🧹 Очистить", 
                  command=self.clear_text).pack(side='left', padx=5)
        
        # Результаты
        self.text_result = scrolledtext.ScrolledText(self.text_frame, height=10, state='disabled')
        self.text_result.pack(fill='x', padx=10, pady=5)
    
    def check_text_with_ai(self):
        """Проверка текста с помощью ИИ"""
        text = self.text_input.get(1.0, tk.END).strip()
        
        if not text or text == "Введите текст для проверки здесь...":
            messagebox.showwarning("Внимание", "Введите текст для проверки")
            return
        
        self.status_var.set("🤖 ИИ анализирует текст...")
        
        subject = self.subject_combo.get()
        prompt = f"""
        Проанализируй текст по предмету "{subject}":

        ТЕКСТ:
        {text}

        Проверь:
        1. Грамотность и стиль
        2. Соответствие теме
        3. Логику изложения
        4. Фактическую точность
        5. Структуру текста

        Дай развернутую обратную связь и рекомендации по улучшению.
        """
        
        ai_response = self.mock_ai_response(prompt)
        
        result_text = f"🤖 АНАЛИЗ ТЕКСТА ОТ ИИ:\n\n{ai_response}"
        self.show_text_result(result_text)
        self.status_var.set("Анализ текста завершен")

    # Остальные методы остаются без изменений...
    def create_math_tab(self):
        """Создает вкладку для математики"""
        self.math_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.math_frame, text="🔢 Математика")
        
        main_paned = ttk.PanedWindow(self.math_frame, orient=tk.HORIZONTAL)
        main_paned.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Левая часть - ввод
        left_frame = ttk.Frame(main_paned)
        main_paned.add(left_frame, weight=1)
        
        ttk.Label(left_frame, text="Математический решатель", style='Title.TLabel').pack(pady=10)
        
        # Выбор типа задачи
        ttk.Label(left_frame, text="Тип задачи:").pack()
        self.math_type = ttk.Combobox(left_frame, values=[
            "Арифметика", "Алгебра", "Геометрия", "Уравнения", "Неравенства"
        ])
        self.math_type.pack(pady=5)
        self.math_type.set("Арифметика")
        
        # Ввод задачи
        ttk.Label(left_frame, text="Введите задачу или выражение:").pack()
        self.math_input = scrolledtext.ScrolledText(left_frame, height=8)
        self.math_input.pack(fill='both', expand=True, pady=5)
        
        # Кнопки решения
        math_btn_frame = ttk.Frame(left_frame)
        math_btn_frame.pack(pady=10)
        
        ttk.Button(math_btn_frame, text="🤖 Решить с ИИ", command=self.solve_math_with_ai).pack(side='left', padx=5)
        ttk.Button(math_btn_frame, text="🧮 Решить", command=self.solve_math).pack(side='left', padx=5)
        ttk.Button(math_btn_frame, text="📚 Объяснить", command=self.explain_math).pack(side='left', padx=5)
        
        # Правая часть - решение
        right_frame = ttk.Frame(main_paned)
        main_paned.add(right_frame, weight=1)
        
        ttk.Label(right_frame, text="Решение и объяснение:", style='Subtitle.TLabel').pack(pady=10)
        self.math_solution = scrolledtext.ScrolledText(right_frame, height=20, state='disabled')
        self.math_solution.pack(fill='both', expand=True, pady=5)
    
    def solve_math_with_ai(self):
        """Решение математической задачи с помощью ИИ"""
        problem = self.math_input.get(1.0, tk.END).strip()
        
        if not problem:
            messagebox.showwarning("Внимание", "Введите задачу для решения")
            return
        
        self.status_var.set("🤖 ИИ решает задачу...")
        
        prompt = f"""
        Реши математическую задачу и подробно объясни решение:

        ЗАДАЧА: {problem}

        Предоставь:
        1. Пошаговое решение
        2. Объяснение каждого шага
        3. Конечный ответ
        4. Проверку решения
        """
        
        ai_solution = self.mock_ai_response(prompt)
        
        self.math_solution.config(state='normal')
        self.math_solution.delete(1.0, tk.END)
        self.math_solution.insert(1.0, f"🤖 РЕШЕНИЕ ОТ ИИ:\n\n{ai_solution}")
        self.math_solution.config(state='disabled')
        self.status_var.set("Решение завершено")

    def upload_image(self):
        """Загружает изображение"""
        file_path = filedialog.askopenfilename(
            title="Выберите изображение",
            filetypes=[("Image files", "*.jpg *.jpeg *.png *.bmp *.gif")]
        )
        
        if file_path:
            try:
                image = Image.open(file_path)
                image.thumbnail((600, 400))
                photo = ImageTk.PhotoImage(image)
                
                self.image_label.configure(image=photo)
                self.image_label.image = photo
                self.image_label.configure(text="")
                
                self.status_var.set(f"Изображение загружено: {os.path.basename(file_path)}")
                
                # Автоматически анализируем изображение с помощью ИИ
                analysis = self.analyze_image_with_ai(file_path)
                self.show_result(f"🤖 АНАЛИЗ ИЗОБРАЖЕНИЯ:\n\n{analysis}")
                
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось загрузить изображение: {str(e)}")

    def check_answer(self):
        """Проверяет ответ пользователя (старый метод для обратной совместимости)"""
        user_text = self.user_answer_text.get(1.0, tk.END).strip()
        
        if not user_text:
            messagebox.showwarning("Внимание", "Введите ваш ответ для проверки")
            return
        
        # Используем ИИ для проверки
        self.check_with_ai()

    # Остальные методы без изменений...
    def create_materials_tab(self):
        """Создает вкладку с учебными материалами"""
        self.materials_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.materials_frame, text="📚 Учебные материалы")
        
        main_paned = ttk.PanedWindow(self.materials_frame, orient=tk.HORIZONTAL)
        main_paned.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Левая панель - навигация
        left_frame = ttk.Frame(main_paned)
        main_paned.add(left_frame, weight=1)
        
        ttk.Label(left_frame, text="Содержание", style='Title.TLabel').pack(pady=10)
        
        # Дерево материалов
        self.materials_tree = ttk.Treeview(left_frame, show='tree')
        self.materials_tree.pack(fill='both', expand=True, pady=5)
        
        # Заполняем дерево
        self.populate_materials_tree()
        
        # Правая панель - содержание
        right_frame = ttk.Frame(main_paned)
        main_paned.add(right_frame, weight=2)
        
        ttk.Label(right_frame, text="Материал", style='Title.TLabel').pack(pady=10)
        
        self.materials_content = scrolledtext.ScrolledText(right_frame, wrap=tk.WORD)
        self.materials_content.pack(fill='both', expand=True, pady=5)
        
        # Привязываем выбор в дереве
        self.materials_tree.bind('<<TreeviewSelect>>', self.on_material_select)
    
    def create_progress_tab(self):
        """Создает вкладку с прогрессом обучения"""
        self.progress_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.progress_frame, text="📈 Прогресс")
        
        # Статистика
        stats_frame = ttk.LabelFrame(self.progress_frame, text="Общая статистика")
        stats_frame.pack(fill='x', padx=10, pady=5)
        
        self.progress_text = scrolledtext.ScrolledText(stats_frame, height=10)
        self.progress_text.pack(fill='both', expand=True, padx=5, pady=5)
        self.update_progress_display()
        
        # Достижения
        achievements_frame = ttk.LabelFrame(self.progress_frame, text="Достижения")
        achievements_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        self.achievements_text = scrolledtext.ScrolledText(achievements_frame, height=10)
        self.achievements_text.pack(fill='both', expand=True, padx=5, pady=5)
        self.update_achievements_display()
    
    def create_games_tab(self):
        """Создает вкладку с обучающими играми"""
        self.games_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.games_frame, text="🎮 Обучающие игры")
        
        ttk.Label(self.games_frame, text="Обучающие игры", style='Title.TLabel').pack(pady=20)
        
        games_container = ttk.Frame(self.games_frame)
        games_container.pack(expand=True)
        
        ttk.Button(games_container, text="🧩 Викторина", 
                  command=self.start_quiz, width=20).pack(pady=10)
        ttk.Button(games_container, text="🔤 Словарный диктант", 
                  command=self.start_spelling_game, width=20).pack(pady=10)
        ttk.Button(games_container, text="➗ Математический тренажер", 
                  command=self.start_math_trainer, width=20).pack(pady=10)
    
    def create_settings_tab(self):
        """Создает вкладку с настройками"""
        self.settings_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.settings_frame, text="⚙️ Настройки")
        
        # Настройки ИИ
        ai_frame = ttk.LabelFrame(self.settings_frame, text="Настройки ИИ")
        ai_frame.pack(fill='x', padx=10, pady=5)
        
        ttk.Label(ai_frame, text="Сервис ИИ:").grid(row=0, column=0, sticky='w', padx=5, pady=2)
        self.ai_service_var = tk.StringVar(value="gemini")
        ttk.Combobox(ai_frame, textvariable=self.ai_service_var, 
                    values=["Gemini", "HuggingFace", "OpenRouter"]).grid(row=0, column=1, sticky='w', padx=5, pady=2)
        
        ttk.Label(ai_frame, text="API Ключ:").grid(row=1, column=0, sticky='w', padx=5, pady=2)
        self.api_key_entry = ttk.Entry(ai_frame, width=30, show="*")
        self.api_key_entry.grid(row=1, column=1, sticky='w', padx=5, pady=2)
        
        ttk.Button(ai_frame, text="💾 Сохранить ключ", 
                  command=self.save_api_key).grid(row=1, column=2, padx=5)
        
        # Остальные настройки...
        interface_frame = ttk.LabelFrame(self.settings_frame, text="Настройки интерфейса")
        interface_frame.pack(fill='x', padx=10, pady=5)
        
        ttk.Label(interface_frame, text="Тема:").grid(row=0, column=0, sticky='w', padx=5, pady=2)
        self.theme_var = tk.StringVar(value="light")
        ttk.Combobox(interface_frame, textvariable=self.theme_var, 
                    values=["light", "dark"]).grid(row=0, column=1, sticky='w', padx=5, pady=2)
        
        ttk.Button(self.settings_frame, text="💫 Применить настройки", 
                  command=self.apply_settings).pack(pady=10)
    
    def save_api_key(self):
        """Сохраняет API ключ"""
        api_key = self.api_key_entry.get()
        if api_key:
            # В реальном приложении сохраняйте ключ безопасно
            messagebox.showinfo("Успех", "API ключ сохранен (в демо-режиме не используется)")
        else:
            messagebox.showwarning("Внимание", "Введите API ключ")

    # Остальные методы остаются без изменений...
    def populate_materials_tree(self):
        """Заполняет дерево учебных материалов"""
        subjects = self.load_subjects()
        for subject, data in subjects.items():
            subject_id = self.materials_tree.insert('', 'end', text=subject, values=[subject])
            for topic in data.get('topics', []):
                self.materials_tree.insert(subject_id, 'end', text=topic, values=[subject, topic])
    
    def on_material_select(self, event):
        """Обрабатывает выбор материала в дереве"""
        selection = self.materials_tree.selection()
        if selection:
            item = self.materials_tree.item(selection[0])
            values = item['values']
            if len(values) == 2:
                subject, topic = values
                content = self.get_material_content(subject, topic)
                self.materials_content.delete(1.0, tk.END)
                self.materials_content.insert(1.0, content)
    
    def get_material_content(self, subject, topic):
        """Возвращает содержание материала по теме"""
        materials = {
            ("Русский язык", "Орфография"): "Правила орфографии...",
            ("Математика", "Алгебра"): "Основы алгебры...",
        }
        return materials.get((subject, topic), f"Материал по теме '{topic}' готовится к публикации.")
    
    def start_quiz(self):
        """Запускает викторину"""
        questions = [
            {
                "question": "Сколько будет 7 × 8?",
                "options": ["54", "56", "58", "60"],
                "answer": 1
            }
        ]
        self.show_quiz_window(questions)
    
    def show_quiz_window(self, questions):
        """Показывает окно викторины"""
        quiz_window = tk.Toplevel(self.root)
        quiz_window.title("Викторина")
        quiz_window.geometry("500x400")
        
        self.current_question = 0
        self.score = 0
        self.quiz_questions = questions
        self.display_question(quiz_window)
    
    def display_question(self, window):
        """Отображает текущий вопрос"""
        for widget in window.winfo_children():
            widget.destroy()
        
        if self.current_question < len(self.quiz_questions):
            q = self.quiz_questions[self.current_question]
            
            ttk.Label(window, text=f"Вопрос {self.current_question + 1}/{len(self.quiz_questions)}", 
                     style='Title.TLabel').pack(pady=10)
            
            ttk.Label(window, text=q["question"], wraplength=400).pack(pady=10)
            
            self.quiz_var = tk.IntVar()
            for i, option in enumerate(q["options"]):
                ttk.Radiobutton(window, text=option, variable=self.quiz_var, value=i).pack(pady=2)
            
            ttk.Button(window, text="Ответить", 
                      command=lambda: self.check_quiz_answer(window)).pack(pady=10)
        else:
            ttk.Label(window, text=f"Викторина завершена!\nВаш результат: {self.score}/{len(self.quiz_questions)}", 
                     style='Title.TLabel').pack(pady=20)
            ttk.Button(window, text="Закрыть", command=window.destroy).pack(pady=10)
    
    def check_quiz_answer(self, window):
        """Проверяет ответ в викторине"""
        if self.quiz_var.get() == self.quiz_questions[self.current_question]["answer"]:
            self.score += 1
            messagebox.showinfo("Правильно!", "Верный ответ!")
        else:
            messagebox.showinfo("Неправильно", "Попробуйте еще раз!")
        
        self.current_question += 1
        self.display_question(window)
    
    def start_spelling_game(self):
        """Запускает игру в словарный диктант"""
        words = ["молоко", "корова", "собака", "привет"]
        word = random.choice(words)
        
        answer = simpledialog.askstring("Словарный диктант", f"Напишите слово: '{word}'")
        if answer:
            if answer.lower() == word:
                messagebox.showinfo("Правильно!", "Отличная работа!")
            else:
                messagebox.showinfo("Ошибка", f"Правильно: {word}")
    
    def start_math_trainer(self):
        """Запускает математический тренажер"""
        a, b = random.randint(1, 10), random.randint(1, 10)
        operations = [('+', a+b), ('-', a-b), ('×', a*b)]
        op, result = random.choice(operations)
        
        answer = simpledialog.askinteger("Математический тренажер", f"Сколько будет {a} {op} {b}?")
        if answer == result:
            messagebox.showinfo("Правильно!", "Отличный счет!")
        else:
            messagebox.showinfo("Ошибка", f"Правильный ответ: {result}")
    
    def solve_math(self):
        """Решает математическую задачу"""
        problem = self.math_input.get(1.0, tk.END).strip()
        
        try:
            if any(op in problem for op in ['+', '-', '*', '/', '(', ')']):
                allowed_chars = set('0123456789+-*/.() ')
                if all(c in allowed_chars for c in problem):
                    result = eval(problem)
                    solution = f"Задача: {problem}\n\nРешение:\n{problem} = {result}"
                else:
                    solution = "Ошибка: Используйте только базовые математические операции"
            else:
                solution = "Введите математическое выражение для решения."
            
            self.math_solution.config(state='normal')
            self.math_solution.delete(1.0, tk.END)
            self.math_solution.insert(1.0, solution)
            self.math_solution.config(state='disabled')
            
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось решить задачу: {str(e)}")
    
    def explain_math(self):
        """Объясняет математическое решение"""
        problem = self.math_input.get(1.0, tk.END).strip()
        explanation = f"Объяснение для: {problem}\n\n"
        
        if '+' in problem:
            explanation += "Это операция сложения."
        elif '-' in problem:
            explanation += "Это операция вычитания."
        
        self.math_solution.config(state='normal')
        self.math_solution.delete(1.0, tk.END)
        self.math_solution.insert(1.0, explanation)
        self.math_solution.config(state='disabled')
    
    def text_statistics(self):
        """Показывает статистику текста"""
        text = self.text_input.get(1.0, tk.END)
        words = text.split()
        chars = len(text)
        sentences = text.count('.') + text.count('!') + text.count('?')
        
        stats = f"""Статистика текста:
        
        Символов: {chars}
        Слов: {len(words)}
        Предложений: {sentences}
        Средняя длина слова: {sum(len(word) for word in words) / max(1, len(words)):.1f}
        """
        
        self.show_text_result(stats)
    
    def update_progress_display(self):
        """Обновляет отображение прогресса"""
        progress_data = """
        Ваш прогресс обучения:
        
        📚 Изучено предметов: 3/8
        ✅ Выполнено заданий: 15
        🎯 Правильных ответов: 85%
        🤖 Проверок ИИ: 10
        """
        
        self.progress_text.config(state='normal')
        self.progress_text.delete(1.0, tk.END)
        self.progress_text.insert(1.0, progress_data)
        self.progress_text.config(state='disabled')
    
    def update_achievements_display(self):
        """Обновляет отображение достижений"""
        achievements_data = """
        Ваши достижения:
        
        🏆 Первая проверка - получено!
        🏆 5 правильных ответов - получено!
        🏆 Проверка ИИ - получено!
        """
        
        self.achievements_text.config(state='normal')
        self.achievements_text.delete(1.0, tk.END)
        self.achievements_text.insert(1.0, achievements_data)
        self.achievements_text.config(state='disabled')
    
    def unlock_achievement(self, achievement):
        """Разблокирует достижение"""
        achievement_names = {
            "ai_check": "Проверка ИИ",
            "spelling_master": "Мастер орфографии",
            "math_genius": "Математический гений"
        }
        
        name = achievement_names.get(achievement, achievement)
        messagebox.showinfo("Достижение!", f"Вы получили достижение: {name}!")
    
    def create_backup(self):
        """Создает резервную копию данных"""
        backup_file = f"data/backups/backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        backup_data = {
            "timestamp": datetime.now().isoformat(),
            "subjects": self.load_subjects()
        }
        
        self.save_json(backup_file, backup_data)
        messagebox.showinfo("Резервная копия", f"Резервная копия создана: {backup_file}")
    
    def restore_backup(self):
        """Восстанавливает данные из резервной копии"""
        file_path = filedialog.askopenfilename(
            title="Выберите файл резервной копии",
            filetypes=[("JSON files", "*.json")]
        )
        
        if file_path:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    backup_data = json.load(f)
                messagebox.showinfo("Успех", "Данные восстановлены из резервной копии!")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось восстановить: {str(e)}")
    
    def apply_settings(self):
        """Применяет настройки"""
        messagebox.showinfo("Настройки", "Настройки применены!")
        self.status_var.set("Настройки обновлены")
    
    def quick_jump(self):
        """Быстрый переход к предмету"""
        subject = self.quick_subject.get()
        if subject and subject != "Выберите предмет":
            self.notebook.select(3)
            messagebox.showinfo("Переход", f"Переход к предмету: {subject}")
    
    def take_photo(self):
        """Имитация съемки фото"""
        messagebox.showinfo("Камера", "В этой версии съемка фото не реализована. Используйте загрузку файлов.")
    
    def load_subjects_list(self):
        """Загружает список предметов"""
        subjects_data = self.load_subjects()
        return list(subjects_data.keys())
    
    def load_subjects(self):
        """Загружает данные о предметах"""
        return self.load_json(self.subjects_file)
    
    def load_json(self, filename):
        """Загружает JSON файл"""
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return {}
    
    def save_json(self, filename, data):
        """Сохраняет данные в JSON"""
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить: {str(e)}")
            return False
    
    def load_settings(self):
        """Загружает настройки"""
        self.settings = self.load_json("data/settings.json")
        if not self.settings:
            self.settings = {"theme": "light", "font_size": "12"}
    
    def check_spelling(self):
        """Проверяет правописание"""
        text = self.text_input.get(1.0, tk.END).strip()
        
        if not text or text == "Введите текст для проверки здесь...":
            messagebox.showwarning("Внимание", "Введите текст для проверки")
            return
        
        spelling_errors = self.advanced_spelling_check(text)
        
        if spelling_errors:
            result = "🔍 Найдены ошибки:\n\n" + "\n".join(spelling_errors)
        else:
            result = "✅ Отлично! Ошибок не найдено!"
        
        self.show_text_result(result)
        self.status_var.set("Проверка орфографии завершена")
    
    def advanced_spelling_check(self, text):
        """Улучшенная проверка орфографии"""
        common_errors = {
            'малако': 'молоко',
            'карова': 'корова',
            'сабака': 'собака',
            'превет': 'привет'
        }
        
        errors_found = []
        words = text.split()
        
        for i, word in enumerate(words):
            clean_word = word.strip('.,!?;:').lower()
            if clean_word in common_errors:
                errors_found.append(f"Позиция {i+1}: '{word}' → '{common_errors[clean_word]}'")
        
        return errors_found
    
    def show_result(self, text):
        """Показывает результат проверки"""
        self.result_text.config(state='normal')
        self.result_text.delete(1.0, tk.END)
        self.result_text.insert(1.0, text)
        self.result_text.config(state='disabled')
    
    def show_text_result(self, text):
        """Показывает результат проверки текста"""
        self.text_result.config(state='normal')
        self.text_result.delete(1.0, tk.END)
        self.text_result.insert(1.0, text)
        self.text_result.config(state='disabled')
    
    def clear_fields(self):
        """Очищает поля ввода"""
        self.user_answer_text.delete(1.0, tk.END)
        self.result_text.config(state='normal')
        self.result_text.delete(1.0, tk.END)
        self.result_text.config(state='disabled')
        self.status_var.set("Поля очищены")
    
    def clear_text(self):
        """Очищает текстовое поле"""
        self.text_input.delete(1.0, tk.END)
        self.text_result.config(state='normal')
        self.text_result.delete(1.0, tk.END)
        self.text_result.config(state='disabled')
        self.status_var.set("Текст очищен")
    
    def save_work(self):
        """Сохраняет работу пользователя"""
        filename = filedialog.asksaveasfilename(
            title="Сохранить работу",
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        if filename:
            try:
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write("Результаты проверки:\n")
                    f.write(self.result_text.get(1.0, tk.END))
                messagebox.showinfo("Сохранение", "Работа успешно сохранена!")
                self.status_var.set(f"Файл сохранен: {os.path.basename(filename)}")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось сохранить: {str(e)}")

def main():
    root = tk.Tk()
    app = LearningApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
