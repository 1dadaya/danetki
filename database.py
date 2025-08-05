import sqlite3
from datetime import datetime

class Database:
    def __init__(self, db_name="detective.db"):
        self.db_name = db_name
        self.init_database()
    
    def init_database(self):
        """Создаем таблицы если их нет"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        # Таблица игроков
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS players (
                user_id INTEGER PRIMARY KEY,
                username TEXT,
                neurons INTEGER DEFAULT 0,
                total_wins INTEGER DEFAULT 0,
                total_games INTEGER DEFAULT 0,
                questions_asked INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Таблица игр
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS games (
                game_id INTEGER PRIMARY KEY AUTOINCREMENT,
                chat_id INTEGER,
                puzzle_text TEXT,
                full_solution TEXT,
                winner_id INTEGER,
                questions_count INTEGER DEFAULT 0,
                status TEXT DEFAULT 'active',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Таблица вопросов
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS questions (
                question_id INTEGER PRIMARY KEY AUTOINCREMENT,
                game_id INTEGER,
                user_id INTEGER,
                question_text TEXT,
                answer TEXT,
                asked_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (game_id) REFERENCES games (game_id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def add_player(self, user_id, username):
        """Добавляем нового игрока"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT OR IGNORE INTO players (user_id, username, neurons)
            VALUES (?, ?, 10)
        ''', (user_id, username))
        
        conn.commit()
        conn.close()
    
    def get_player_stats(self, user_id):
        """Получаем статистику игрока"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT neurons, total_wins, total_games, questions_asked
            FROM players WHERE user_id = ?
        ''', (user_id,))
        
        result = cursor.fetchone()
        conn.close()
        return result if result else (0, 0, 0, 0)
    
    def update_neurons(self, user_id, amount):
        """Обновляем количество нейронов"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE players SET neurons = neurons + ?
            WHERE user_id = ?
        ''', (amount, user_id))
        
        conn.commit()
        conn.close()
    
    def create_game(self, chat_id, puzzle, solution):
        """Создаем новую игру"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO games (chat_id, puzzle_text, full_solution)
            VALUES (?, ?, ?)
        ''', (chat_id, puzzle, solution))
        
        game_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return game_id
    
    def get_active_game(self, chat_id):
        """Получаем активную игру в чате"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT game_id, puzzle_text, full_solution, questions_count
            FROM games WHERE chat_id = ? AND status = 'active'
            ORDER BY created_at DESC LIMIT 1
        ''', (chat_id,))
        
        result = cursor.fetchone()
        conn.close()
        return result
    
    def add_question(self, game_id, user_id, question, answer):
        """Добавляем вопрос в игру"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO questions (game_id, user_id, question_text, answer)
            VALUES (?, ?, ?, ?)
        ''', (game_id, user_id, question, answer))
        
        # Обновляем счетчик вопросов в игре
        cursor.execute('''
            UPDATE games SET questions_count = questions_count + 1
            WHERE game_id = ?
        ''', (game_id,))
        
        conn.commit()
        conn.close()
    
    def finish_game(self, game_id, winner_id):
        """Завершаем игру"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE games SET status = 'finished', winner_id = ?
            WHERE game_id = ?
        ''', (winner_id, game_id))
        
        # Обновляем статистику победителя
        cursor.execute('''
            UPDATE players SET total_wins = total_wins + 1, total_games = total_games + 1
            WHERE user_id = ?
        ''', (winner_id,))
        
        conn.commit()
        conn.close()
    
    def get_leaderboard(self, limit=10):
        """Получаем топ игроков"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT username, total_wins, total_games, neurons
            FROM players 
            ORDER BY total_wins DESC, neurons DESC
            LIMIT ?
        ''', (limit,))
        
        result = cursor.fetchall()
        conn.close()
        return result
