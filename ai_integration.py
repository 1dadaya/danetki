import google.generativeai as genai
import config
import json
import re

class AIDetective:
    def __init__(self):
        genai.configure(api_key=config.GOOGLE_AI_TOKEN)
        self.model = genai.GenerativeModel('models/gemini-2.5-flash')
    
    def generate_puzzle(self):
        """Генерируем новую загадку"""
        prompt = """
        Создай интересную загадку для игры в данетки на тему IT/программирования.
        
        Требования:
        1. Ситуация должна быть загадочной, но логичной
        2. Связана с программированием, разработкой, IT-сферой
        3. Краткое описание (1-2 предложения)
        4. Полное решение
        5. Ключевые моменты для анализа вопросов
        
        Формат ответа JSON:
        {
            "puzzle": "Краткое описание ситуации",
            "solution": "Полное объяснение",
            "category": "frontend/backend/devops/общее",
            "difficulty": "легкая/средняя/сложная",
            "key_points": ["ключевой момент 1", "ключевой момент 2"]
        }
        
        Пример:
        Программист каждый день делает коммиты в 15:30, но сегодня сделал в 9:00 утра и сразу ушел домой.
        
        Сделай загадку интересной и с IT-юмором!
        """
        
        response = self.model.generate_content(prompt)
        try:
            # Извлекаем JSON из ответа
            json_match = re.search(r'\{.*\}', response.text, re.DOTALL)
            if json_match:
                puzzle_data = json.loads(json_match.group())
                return puzzle_data
        except:
            pass
        
        # Если не удалось распарсить, создаем простую структуру
        return {
            "puzzle": "Программист написал код без единого бага с первого раза, но коллеги не поверили.",
            "solution": "Это был Hello World на курсах программирования.",
            "category": "общее",
            "difficulty": "легкая",
            "key_points": ["первый раз", "без багов", "коллеги не поверили"]
        }
    
    def analyze_question(self, puzzle_data, question):
        """Анализируем вопрос и даем ответ да/нет"""
        prompt = f"""
        Загадка: {puzzle_data['puzzle']}
        Полное решение: {puzzle_data['solution']}
        Ключевые моменты: {puzzle_data['key_points']}
        
        Вопрос игрока: {question}
        
        Ответь только "да", "нет" или "не важно" исходя из решения загадки.
        Будь логичным и справедливым. Если вопрос касается правильного направления - отвечай "да".
        """
        
        response = self.model.generate_content(prompt)
        answer = response.text.strip().lower()
        
        # Нормализуем ответ
        if 'да' in answer or 'yes' in answer:
            return "✅ Да"
        elif 'нет' in answer or 'no' in answer:
            return "❌ Нет"
        else:
            return "🤷‍♂️ Не важно"
    
    def check_solution(self, puzzle_data, user_solution):
        """Проверяем решение игрока"""
        prompt = f"""
        Загадка: {puzzle_data['puzzle']}
        Правильное решение: {puzzle_data['solution']}
        
        Решение игрока: {user_solution}
        
        Оцени правильность решения игрока от 0 до 100%.
        Если больше 70% - это победа.
        
        Ответь только числом (процент правильности).
        """
        
        response = self.model.generate_content(prompt)
        try:
            percentage = int(re.findall(r'\d+', response.text)[0])
            return percentage
        except:
            return 0
    
    def generate_hint(self, puzzle_data, hint_type):
        """Генерируем подсказку"""
        if hint_type == 'category':
            return f"💡 Подсказка: Это связано с {puzzle_data['category']}"
        
        elif hint_type == 'leading':
            prompt = f"""
            Загадка: {puzzle_data['puzzle']}
            Решение: {puzzle_data['solution']}
            
            Создай наводящий вопрос, который поможет игрокам двигаться в правильном направлении,
            но не выдаст решение сразу.
            """
            response = self.model.generate_content(prompt)
            return f"🔍 Наводящий вопрос: {response.text.strip()}"
        
        elif hint_type == 'exclusion':
            return f"❌ Это НЕ связано с: багами в коде, увольнением, проблемами с интернетом"
        
        return "🤔 Подсказка недоступна"
