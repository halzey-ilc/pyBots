# import telebot
# from telebot import types

# TOKEN = '8339527165:AAHrvJRuntghKvzXssJqLKowpG0o5pBBf-o'
# bot = telebot.TeleBot(TOKEN)

# # ------------------------
# #  Хранение данных (в памяти)
# # ------------------------
# users = {}  
# # структура:
# # users[user_id] = {"coins": 0, "items": [], "name": "Имя"}

# ADMINS = [123456789]  # ID админов тут

# # ------------------------
# #  Помощь / старт
# # ------------------------
# @bot.message_handler(commands=['start'])
# def start(message):
#     user_id = message.from_user.id
#     if user_id not in users:
#         users[user_id] = {"coins": 10, "items": [], "name": message.from_user.first_name}

#     markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
#     markup.row("🧍 Профиль", "🎮 Игры")
#     markup.row("🛒 Магазин", "🎁 Квесты")
#     markup.row("ℹ Информация")

#     bot.send_message(message.chat.id,
#                      f"👋 Привет, {users[user_id]['name']}!\nДобро пожаловать в мульти-бот.",
#                      reply_markup=markup)

# # ------------------------
# #  Профиль
# # ------------------------
# def show_profile(chat_id, user_id):
#     data = users[user_id]
#     text = f"""
# 🧍 Твой профиль
# Имя: {data['name']}
# Монеты: {data['coins']}
# Предметы: {", ".join(data['items']) if data['items'] else "нет"}
#     """
#     bot.send_message(chat_id, text)

# # ------------------------
# #  Магазин
# # ------------------------
# def shop(message):
#     markup = types.InlineKeyboardMarkup()
#     markup.add(
#         types.InlineKeyboardButton("🗡 Меч — 5", callback_data="buy_sword"),
#         types.InlineKeyboardButton("🛡 Щит — 7", callback_data="buy_shield")
#     )
#     markup.add(types.InlineKeyboardButton("💎 Магический камень — 15", callback_data="buy_gem"))
#     bot.send_message(message.chat.id, "🛒 Магазин предметов:", reply_markup=markup)

# # ------------------------
# #  Квесты
# # ------------------------
# def quests(message):
#     markup = types.InlineKeyboardMarkup()
#     markup.add(types.InlineKeyboardButton("🌲 Сходить в лес (+5 монет)", callback_data="quest_forest"))
#     markup.add(types.InlineKeyboardButton("⛰ Покорить гору (+10 монет)", callback_data="quest_mountain"))
#     bot.send_message(message.chat.id, "🎁 Выбери квест:", reply_markup=markup)

# # ------------------------
# #  Игра «Камень, ножницы, бумага»
# # ------------------------
# def game_rps(message):
#     markup = types.InlineKeyboardMarkup()
#     markup.add(
#         types.InlineKeyboardButton("✊ Камень", callback_data="rps_rock"),
#         types.InlineKeyboardButton("✌ Ножницы", callback_data="rps_scissors"),
#         types.InlineKeyboardButton("✋ Бумага", callback_data="rps_paper")
#     )
#     bot.send_message(message.chat.id, "🎮 Выбери жест:", reply_markup=markup)


# # ------------------------
# #  Inline обработчик
# # ------------------------
# import random

# @bot.callback_query_handler(func=lambda call: True)
# def callback(call):
#     user = users[call.from_user.id]
#     data = call.data

#     # ---------- Магазин ----------
#     if data.startswith("buy_"):
#         items_prices = {
#             "sword": 5,
#             "shield": 7,
#             "gem": 15
#         }
#         item = data.split("_")[1]
#         price = items_prices[item]

#         if user["coins"] >= price:
#             user["coins"] -= price
#             user["items"].append(item)
#             bot.answer_callback_query(call.id, f"Куплено: {item}")
#         else:
#             bot.answer_callback_query(call.id, "Недостаточно монет!")

#     # ---------- Квесты ----------
#     if data == "quest_forest":
#         user["coins"] += 5
#         bot.answer_callback_query(call.id, "Ты сходил в лес и нашёл 5 монет!")

#     if data == "quest_mountain":
#         user["coins"] += 10
#         bot.answer_callback_query(call.id, "Ты покорил гору! +10 монет!")

#     # ---------- Игра ----------
#     if data.startswith("rps_"):
#         player = data.split("_")[1]
#         choices = ["rock", "paper", "scissors"]
#         bot_choice = random.choice(choices)

#         result = check_rps(player, bot_choice)

#         bot.send_message(call.message.chat.id,
#             f"Ты: {player}\nБот: {bot_choice}\n\n{result}")

# # ------------------------
# #  Логика игры
# # ------------------------
# def check_rps(p, b):
#     if p == b:
#         return "Ничья!"

#     win = {
#         "rock": "scissors",
#         "scissors": "paper",
#         "paper": "rock"
#     }
#     if win[p] == b:
#         return "🎉 Ты выиграл!"
#     else:
#         return "😢 Ты проиграл…"


# # ------------------------
# #  Админ-панель
# # ------------------------
# @bot.message_handler(commands=['admin'])
# def admin_panel(message):
#     if message.from_user.id not in ADMINS:
#         bot.send_message(message.chat.id, "❌ Нет доступа")
#         return

#     markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
#     markup.row("📣 Рассылка", "📊 Статистика")
#     markup.row("⬅ Назад")

#     bot.send_message(message.chat.id, "🔐 Админ-панель", reply_markup=markup)

# # ------------------------
# #  Рассылка
# # ------------------------
# waiting_broadcast = False
# last_admin_id = None

# def run_broadcast(text):
#     for uid in users:
#         try:
#             bot.send_message(uid, f"📣 Сообщение от админа:\n{text}")
#         except:
#             pass

# @bot.message_handler(func=lambda m: True)
# def messages(message):
#     global waiting_broadcast, last_admin_id

#     user_id = message.from_user.id
#     text = message.text

#     # Админ вводит текст рассылки
#     if waiting_broadcast and user_id == last_admin_id:
#         waiting_broadcast = False
#         bot.send_message(user_id, "📨 Начинаю рассылку...")
#         run_broadcast(text)
#         bot.send_message(user_id, "✔ Готово!")
#         return

#     # -------------------------------------- Меню --------------------------------------
#     if text == "🧍 Профиль":
#         show_profile(message.chat.id, user_id)

#     elif text == "🎮 Игры":
#         game_rps(message)

#     elif text == "🛒 Магазин":
#         shop(message)

#     elif text == "🎁 Квесты":
#         quests(message)

#     elif text == "ℹ Информация":
#         bot.send_message(message.chat.id, "Это простой многофункциональный бот!")

#     # ---------------- Админ ----------------
#     elif text == "📣 Рассылка" and user_id in ADMINS:
#         waiting_broadcast = True
#         last_admin_id = user_id
#         bot.send_message(user_id, "Введите текст рассылки:")

#     elif text == "📊 Статистика" and user_id in ADMINS:
#         bot.send_message(user_id, f"Пользователей: {len(users)}")

#     elif text == "⬅ Назад":
#         start(message)

# # ------------------------
# #  Запуск
# # ------------------------
# bot.infinity_polling()
