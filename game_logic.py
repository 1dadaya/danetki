from database import Database
from ai_integration import AIDetective
from config import REWARDS, HINT_PRICES
import json

class GameManager:
    def __init__(self):
        self.db = Database()
        self.ai = AIDetective()
        self.active_games = {}  # Храним данные активных игр в памяти
    
    def start_new_game(self, chat_id):
        """Начинаем новую игру"""
        # Завершаем предыдущую игру если есть
        if chat_id in self.active_games:
            del self.active_games[chat_id]
        
        # Генерируем новую загадку
        puzzle_data = self.ai.generate_puzzle()
        
        # Сохраняем в БД
        game_id = self.db.create_game(
            chat_id, 
            puzzle_data['puzzle'], 
            json.dumps(puzzle_data)
        )
        
        # Сохраняем в памяти для быстрого доступа
        self.active_games[chat_id] = {
            'game_id': game_id,
            'puzzle_data': puzzle_data,
            'questions_count': 0
        }
        
        return puzzle_data
    
    def ask_question(self, chat_id, user_id, username, question):
        """Обрабатываем вопрос игрока"""
        if chat_id not in self.active_games:
            return "❌ Нет активной игры! Используй /brain_storm для начала"
        
        # Добавляем игрока в БД если его нет
        self.db.add_player(user_id, username)
        
        game = self.active_games[chat_id]
        puzzle_data = game['puzzle_data']
        
        # Получаем ответ от AI
        answer = self.ai.analyze_question(puzzle_data, question)
        
        # Сохраняем вопрос в БД
        self.db.add_question(game['game_id'], user_id, question, answer)
        
        # Даем нейроны за вопрос
        self.db.update_neurons(user_id, REWARDS['question'])
        
        # Обновляем счетчик
        game['questions_count'] += 1
        
        return f"❓ **Вопрос**: {question}\n{answer}\n\n💰 +{REWARDS['question']} нейрон за вопрос!"
    
    def solve_puzzle(self, chat_id, user_id, username, solution):
        """Проверяем решение игрока"""
        if chat_id not in self.active_games:
            return "❌ Нет активной игры!"
        
        self.db.add_player(user_id, username)
        
        game = self.active_games[chat_id]
        puzzle_data = game['puzzle_data']
        
        # Проверяем решение через AI
        accuracy = self.ai.check_solution(puzzle_data, solution)
        
        if accuracy >= 70:
            # Победа!
            self.db.finish_game(game['game_id'], user_id)
            self.db.update_neurons(user_id, REWARDS['win'])
            
            result = f"🎉 **ПОБЕДА!** {username}\n\n"
            result += f"**Ваше решение**: {solution}\n\n"
            result += f"**Правильное решение**: {puzzle_data['solution']}\n\n"
            result += f"**Точность**: {accuracy}%\n"
            result += f"**Вопросов задано**: {game['questions_count']}\n"
            result += f"💰 +{REWARDS['win']} нейронов за победу!"
            
            # Удаляем игру
            del self.active_games[chat_id]
            
            return result
        else:
            result = f"❌ Не совсем правильно, {username}\n"
            result += f"**Точность**: {accuracy}%\n"
            result += "Попробуй еще или задай уточняющие вопросы!"
            
            # Даем нейроны за участие
            self.db.update_neurons(user_id, REWARDS['participation'])
            result += f"\n💰 +{REWARDS['participation']} нейронов за попытку!"
            
            return result
    
    def buy_hint(self, chat_id, user_id, hint_type):
        """Покупаем подсказку"""
        if chat_id not in self.active_games:
            return "❌ Нет активной игры!"
        
        if hint_type not in HINT_PRICES:
            return "❌ Неизвестный тип подсказки!"
        
        price = HINT_PRICES[hint_type]
        neurons, _, _, _ = self.db.get_player_stats(user_id)
        
        if neurons < price:
            return f"❌ Недостаточно нейронов! Нужно: {price}, у вас: {neurons}"
        
        # Списываем нейроны
        self.db.update_neurons(user_id, -price)
        
        # Генерируем подсказку
        game = self.active_games[chat_id]
        hint = self.ai.generate_hint(game['puzzle_data'], hint_type)
        
        return f"{hint}\n\n💸 -{price} нейронов"
    
    def get_game_status(self, chat_id):
        """Получаем статус текущей игры"""
        if chat_id not in self.active_games:
            return "🔍 Нет активной игры\nНачни новую: /brain_storm"
        
        game = self.active_games[chat_id]
        puzzle_data = game['puzzle_data']
        
        status = f"🧩 **Текущая загадка**:\n{puzzle_data['puzzle']}\n\n"
        status += f"📊 Категория: {puzzle_data['category']}\n"
        status += f"⭐ Сложность: {puzzle_data['difficulty']}\n"
        status += f"❓ Задано вопросов: {game['questions_count']}\n\n"
        status += "**Команды**:\n"
        status += "• /deduce [вопрос] - задать вопрос\n"
        status += "• /eureka [решение] - предложить решение\n"
        status += "• /brain_market - магазин подсказок"
        
        return status
