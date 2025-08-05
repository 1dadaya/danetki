from dotenv import load_dotenv
import os

load_dotenv()

# Токены и настройки
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
GOOGLE_AI_TOKEN = os.getenv("GOOGLE_AI_TOKEN")

# Команды бота (уникальные названия)
COMMANDS = {
    'new_puzzle': 'brain_storm',      # Новая загадка
    'ask_question': 'deduce',         # Задать вопрос
    'solve_puzzle': 'eureka',         # Предложить решение
    'buy_hint': 'insight',            # Купить подсказку
    'stats': 'detective_rank',        # Статистика
    'shop': 'brain_market',           # Магазин подсказок
    'leaderboard': 'hall_of_fame'     # Рейтинг
}

# Цены в магазине (в "нейронах")
HINT_PRICES = {
    'category': 5,      # Подсказка категории
    'leading': 10,      # Наводящий вопрос
    'exclusion': 15     # Исключить неверную версию
}

# Награды
REWARDS = {
    'question': 1,      # За каждый вопрос
    'win': 20,          # За победу
    'participation': 5  # За участие
}
