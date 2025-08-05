import logging
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
)
import config                          # наши настройки
from game_logic import GameManager
from database import Database

# ──────────────────── Логирование ────────────────────
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)

# ──────────────────── Инициализация ────────────────────
game_manager = GameManager()
db = Database()

# ──────────────────── Команды ────────────────────
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """/start – приветствие и список команд"""
    welcome_text = f"""
🕵️‍♂️ **Добро пожаловать в AI Detective!**

**Команды**  
🧩 `/{config.COMMANDS['new_puzzle']}` – новая загадка  
❓ `/{config.COMMANDS['ask_question']} [вопрос]` – задать вопрос  
💡 `/{config.COMMANDS['solve_puzzle']} [решение]` – предложить решение  
🛒 `/{config.COMMANDS['shop']}` – магазин подсказок  
📊 `/{config.COMMANDS['stats']}` – твоя статистика  
🏆 `/{config.COMMANDS['leaderboard']}` – рейтинг детективов  

Зарабатывай **нейроны** 🧠 и трать их на подсказки.  
Удачи, детектив! 🔍
"""
    await update.message.reply_text(welcome_text, parse_mode="Markdown")

# ──────────────────── Новая загадка ────────────────────
async def new_puzzle(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    try:
        puzzle = game_manager.start_new_game(chat_id)
        text = (
            "🧩 **Новая загадка!**\n\n"
            f"**Ситуация:** {puzzle['puzzle']}\n\n"
            f"📊 Категория: {puzzle['category']}\n"
            f"⭐ Сложность: {puzzle['difficulty']}\n\n"
            f"❓ Вопросы: `/{config.COMMANDS['ask_question']} твой вопрос`\n"
            f"💡 Решение: `/{config.COMMANDS['solve_puzzle']} твое решение`\n"
            f"🛒 Подсказки: `/{config.COMMANDS['shop']}`\n"
        )
        await update.message.reply_text(text, parse_mode="Markdown")
    except Exception as err:
        await update.message.reply_text(f"❌ Ошибка: {err}")

# ──────────────────── Вопрос ────────────────────
async def ask_question(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    user_id = update.effective_user.id
    username = update.effective_user.username or "Анонимный_детектив"

    if not context.args:
        await update.message.reply_text(
            f"❓ Пример: `/{config.COMMANDS['ask_question']} это связано с багом?`",
            parse_mode="Markdown",
        )
        return

    question = " ".join(context.args)
    try:
        answer = game_manager.ask_question(chat_id, user_id, username, question)
        await update.message.reply_text(answer, parse_mode="Markdown")
    except Exception as err:
        await update.message.reply_text(f"❌ Ошибка: {err}")

# ──────────────────── Решение ────────────────────
async def solve_puzzle(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    user_id = update.effective_user.id
    username = update.effective_user.username or "Анонимный_детектив"

    if not context.args:
        await update.message.reply_text(
            f"💡 Пример: `/{config.COMMANDS['solve_puzzle']} это был hello world`",
            parse_mode="Markdown",
        )
        return

    solution = " ".join(context.args)
    try:
        result = game_manager.solve_puzzle(chat_id, user_id, username, solution)
        await update.message.reply_text(result, parse_mode="Markdown")
    except Exception as err:
        await update.message.reply_text(f"❌ Ошибка: {err}")

# ──────────────────── Магазин ────────────────────
async def shop(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    neurons, *_ = db.get_player_stats(user_id)

    txt = (
        f"🛒 **Магазин подсказок**\n\n"
        f"💰 Ваши нейроны: **{neurons}** 🧠\n\n"
        f"🏷️ Категория – {config.HINT_PRICES['category']} 🧠  → "
        f"`/{config.COMMANDS['buy_hint']} category`\n"
        f"🔍 Наводящий вопрос – {config.HINT_PRICES['leading']} 🧠  → "
        f"`/{config.COMMANDS['buy_hint']} leading`\n"
        f"❌ Исключение – {config.HINT_PRICES['exclusion']} 🧠  → "
        f"`/{config.COMMANDS['buy_hint']} exclusion`\n"
    )
    await update.message.reply_text(txt, parse_mode="Markdown")

# ──────────────────── Купить подсказку ────────────────────
async def buy_hint(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    user_id = update.effective_user.id

    if not context.args:
        await update.message.reply_text(
            "🛒 Пример: `/insight leading`", parse_mode="Markdown"
        )
        return

    hint_type = context.args[0].lower()
    try:
        result = game_manager.buy_hint(chat_id, user_id, hint_type)
        await update.message.reply_text(result, parse_mode="Markdown")
    except Exception as err:
        await update.message.reply_text(f"❌ Ошибка: {err}")

# ──────────────────── Статистика ────────────────────
async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    username = update.effective_user.username or "Анонимный_детектив"
    db.add_player(user_id, username)

    neurons, wins, games, questions = db.get_player_stats(user_id)
    win_rate = (wins / games * 100) if games else 0

    txt = (
        f"📊 **Статистика {username}**\n\n"
        f"💰 Нейроны: {neurons} 🧠\n"
        f"🏆 Побед: {wins}\n"
        f"🎮 Игр: {games}\n"
        f"❓ Вопросов: {questions}\n"
        f"📈 Win-rate: {win_rate:.1f}%"
    )
    await update.message.reply_text(txt, parse_mode="Markdown")

# ──────────────────── Лидеры ────────────────────
async def leaderboard(update: Update, context: ContextTypes.DEFAULT_TYPE):
    leaders = db.get_leaderboard()
    if not leaders:
        await update.message.reply_text("🏆 Рейтинг пока пуст!")
        return

    medals = ["🥇", "🥈", "🥉"] + ["🏅"] * 7
    text = "🏆 **Зал славы**\n\n"
    for i, (name, wins, games, neurons) in enumerate(leaders):
        medal = medals[i] if i < len(medals) else "🔹"
        win_rate = (wins / games * 100) if games else 0
        text += f"{medal} {name} — {wins}🏆 | {win_rate:.1f}% | {neurons}🧠\n"
    await update.message.reply_text(text, parse_mode="Markdown")

# ──────────────────── Статус игры ────────────────────
async def game_status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    status = game_manager.get_game_status(chat_id)
    await update.message.reply_text(status, parse_mode="Markdown")

# ──────────────────── MAIN ────────────────────
def main():
    app = Application.builder().token(config.TELEGRAM_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler(config.COMMANDS["new_puzzle"], new_puzzle))
    app.add_handler(CommandHandler(config.COMMANDS["ask_question"], ask_question))
    app.add_handler(CommandHandler(config.COMMANDS["solve_puzzle"], solve_puzzle))
    app.add_handler(CommandHandler(config.COMMANDS["shop"], shop))
    app.add_handler(CommandHandler(config.COMMANDS["buy_hint"], buy_hint))
    app.add_handler(CommandHandler(config.COMMANDS["stats"], stats))
    app.add_handler(CommandHandler(config.COMMANDS["leaderboard"], leaderboard))
    app.add_handler(CommandHandler("status", game_status))

    print("🤖 Detective AI Bot запущен!")
    app.run_polling()

if __name__ == "__main__":
    main()