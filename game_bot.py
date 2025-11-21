import json
import random
import time
from pathlib import Path
import telebot
from telebot import types

# ---------------- CONFIG ----------------
TOKEN = '8339527165:AAHrvJRuntghKvzXssJqLKowpG0o5pBBf-o'  
ADMINS = [123456789]        # сюда id админов, например [11111111]
DATA_FILE = Path("data.json")
# ----------------------------------------

bot = telebot.TeleBot(TOKEN)

# ----------------- state -----------------
# structure: users[user_id] = {
#   "name": str,
#   "coins": int,
#   "items": {"potion":2, "sword":1},
#   "xp": int,
#   "level": int,
#   "hp": int,         # текущие хп для боёв (восстанавливаются на вход)
#   "max_hp": int
# }
data = {"users": {}, "broadcast_waiting": {}}  # broadcast_waiting[admin_id]=True

# ------------- persistence ---------------
def load_data():
    global data
    if DATA_FILE.exists():
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
        except Exception:
            print("Не удалось загрузить data.json — создаём новый.")
            data = {"users": {}, "broadcast_waiting": {}}
    else:
        data = {"users": {}, "broadcast_waiting": {}}

def save_data():
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print("Ошибка сохранения:", e)

# -------------- helpers ------------------
def get_user(uid, tg_user=None):
    users = data.setdefault("users", {})
    if str(uid) not in users:
        # инициализируем профиль
        users[str(uid)] = {
            "name": (tg_user.first_name if tg_user else "Player"),
            "coins": 10,
            "items": {"potion": 1},  # стартовый набор
            "xp": 0,
            "level": 1,
            "max_hp": 30,
            "hp": 30,
            "wins": 0,
            "losses": 0
        }
        save_data()
    return users[str(uid)]

def level_for_xp(xp):
    # простая шкала: каждый 100 xp — уровень
    return xp // 100 + 1

def maybe_level_up(user):
    new_level = level_for_xp(user["xp"])
    if new_level > user["level"]:
        gained = new_level - user["level"]
        user["level"] = new_level
        bonus = 5 * gained  # монет бонус
        user["coins"] += bonus
        return True, gained, bonus
    return False, 0, 0

# --------------- клава ---------------
def main_menu_kb():
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
    kb.row("🧍 Профиль", "🎮 Бои")
    kb.row("🛒 Магазин", "🎁 Квесты")
    kb.row("ℹ Инфо")
    return kb

def shop_inline():
    kb = types.InlineKeyboardMarkup()
    kb.add(types.InlineKeyboardButton("🗡 Меч (+atk) — 7", callback_data="buy_sword"))
    kb.add(types.InlineKeyboardButton("🧪 Зелье лечения (+hp) — 5", callback_data="buy_potion"))
    kb.add(types.InlineKeyboardButton("💊 Большое зелье (+hp 30) — 12", callback_data="buy_big_potion"))
    return kb

def quests_inline():
    kb = types.InlineKeyboardMarkup()
    kb.add(types.InlineKeyboardButton("🌲 Прогулка в лес (+5 coins, +10 xp)", callback_data="quest_forest"))
    kb.add(types.InlineKeyboardButton("🗺 Охота (+10 coins, +25 xp)", callback_data="quest_hunt"))
    return kb

def battle_action_kb():
    kb = types.InlineKeyboardMarkup()
    kb.add(types.InlineKeyboardButton("⚔️ Атаковать", callback_data="battle_attack"))
    kb.add(types.InlineKeyboardButton("🛡 Защититься", callback_data="battle_defend"))
    kb.add(types.InlineKeyboardButton("💖 Использовать зелье", callback_data="battle_potion"))
    return kb

def admin_kb():
    kb = types.InlineKeyboardMarkup()
    kb.add(types.InlineKeyboardButton("📣 Рассилка", callback_data="admin_broadcast"))
    kb.add(types.InlineKeyboardButton("📊 Статистика", callback_data="admin_stats"))
    return kb

# --------------- battles storage ----------
# хранение текущих боёв: battles[str(user_id)] = {...}
battles = {}

def start_battle_for(uid):
    user = get_user(uid)
    # сброс хп входа в бой: если hp <=0, восстановим до max
    if user["hp"] <= 0:
        user["hp"] = user["max_hp"]
    # создаём противника
    enemy = {
        "name": "Гоблин",
        "hp": 20 + user["level"] * 2,
        "atk": 4 + user["level"] // 2
    }
    battles[str(uid)] = {
        "player_hp": user["hp"],
        "player_max": user["max_hp"],
        "enemy": enemy,
        "player_defending": False
    }
    save_data()
    return battles[str(uid)]

# --------------- message handlers -----------
@bot.message_handler(commands=['start', 'help'])
def cmd_start(message):
    uid = message.from_user.id
    get_user(uid, message.from_user)
    bot.send_message(uid,
                     f"Привет, {message.from_user.first_name}! Это упрощённый многофункциональный бот.\nВыбери действие:",
                     reply_markup=main_menu_kb())

@bot.message_handler(func=lambda m: True)
def text_handler(message):
    uid = message.from_user.id
    txt = message.text.strip()
    user = get_user(uid, message.from_user)

    # Админ: если в режиме ожидания рассылки
    if data.get("broadcast_waiting", {}).get(str(uid)):
        # следующее сообщение - текст рассылки
        text_to_send = txt
        sent, failed = 0, 0
        for suid in list(data.get("users", {}).keys()):
            try:
                bot.send_message(int(suid), f"📣 Сообщение от админа:\n\n{text_to_send}")
                sent += 1
            except:
                failed += 1
        bot.send_message(uid, f"Рассылка завершена. Отправлено: {sent}, Не доставлено: {failed}")
        data["broadcast_waiting"].pop(str(uid), None)
        save_data()
        return

    # Меню
    if txt == "🧍 Профиль":
        text = (f"🧍 Профиль: {user['name']}\n"
                f"Уровень: {user['level']} (XP: {user['xp']})\n"
                f"Монеты: {user['coins']}\n"
                f"HP: {user['hp']}/{user['max_hp']}\n"
                f"Предметы: {', '.join([f'{k}x{v}' for k,v in user['items'].items()])}")
        bot.send_message(uid, text)

    elif txt == "🛒 Магазин":
        bot.send_message(uid, "🛒 Магазин — выбери предмет:", reply_markup=shop_inline())

    elif txt == "🎁 Квесты":
        bot.send_message(uid, "🎁 Квесты — выбери:", reply_markup=quests_inline())

    elif txt == "🎮 Бои":
        # старт боя
        b = start_battle_for(uid)
        bot.send_message(uid,
                         f"⚔️ Начинается бой с {b['enemy']['name']}!\n"
                         f"Твои HP: {b['player_hp']}/{b['player_max']}\n"
                         f"Противник HP: {b['enemy']['hp']}\n"
                         f"Выбери действие:",
                         reply_markup=battle_action_kb())

    elif txt == "ℹ Инфо":
        bot.send_message(uid, "Это упрощённый бот: профили, магазин, квесты, мини-бои, уровни и сохранение в файл.")

    # Админ-кнопки (в reply меню админа)
    elif txt == "📣 Рассылка" and uid in ADMINS:
        data.setdefault("broadcast_waiting", {})[str(uid)] = True
        save_data()
        bot.send_message(uid, "Отправь текст для рассылки — следующее сообщение будет отправлено всем пользователям.")

    elif txt == "📊 Статистика" and uid in ADMINS:
        count = len(data.get("users", {}))
        bot.send_message(uid, f"Всего пользователей: {count}")

    else:
        # fallback
        bot.send_message(uid, "Не понимаю команду. Выбери из меню.", reply_markup=main_menu_kb())

# -------------- инлайн колбеки ----------------
@bot.callback_query_handler(func=lambda call: True)
def cb_handler(call):
    uid = call.from_user.id
    user = get_user(uid, call.from_user)
    data_call = call.data

    # ---- магазин покупки ----
    if data_call == "buy_sword":
        price = 7
        if user["coins"] >= price:
            user["coins"] -= price
            user["items"]["sword"] = user["items"].get("sword", 0) + 1
            save_data()
            bot.answer_callback_query(call.id, "Куплено: меч")
        else:
            bot.answer_callback_query(call.id, "Недостаточно монет")
        return

    if data_call == "buy_potion":
        price = 5
        if user["coins"] >= price:
            user["coins"] -= price
            user["items"]["potion"] = user["items"].get("potion", 0) + 1
            save_data()
            bot.answer_callback_query(call.id, "Куплено: зелье лечения")
        else:
            bot.answer_callback_query(call.id, "Недостаточно монет")
        return

    if data_call == "buy_big_potion":
        price = 12
        if user["coins"] >= price:
            user["coins"] -= price
            user["items"]["big_potion"] = user["items"].get("big_potion", 0) + 1
            save_data()
            bot.answer_callback_query(call.id, "Куплено: большое зелье")
        else:
            bot.answer_callback_query(call.id, "Недостаточно монет")
        return

    # ---- квесты ----
    if data_call == "quest_forest":
        user["coins"] += 5
        user["xp"] += 10
        leveled, gained, bonus = maybe_level_up(user)
        save_data()
        msg = "🌲 Ты прогулялся по лесу и нашёл 5 монет и 10 XP!"
        if leveled:
            msg += f"\n🔥 Поздравляем! Ты поднялся на {gained} уровень(я) и получил {bonus} монет бонусом!"
        bot.answer_callback_query(call.id, msg)
        return

    if data_call == "quest_hunt":
        user["coins"] += 10
        user["xp"] += 25
        leveled, gained, bonus = maybe_level_up(user)
        save_data()
        msg = "🗺 Ты успешно охотился: +10 монет, +25 XP!"
        if leveled:
            msg += f"\n🔥 Уровень +{gained}! Бонус: {bonus} монет."
        bot.answer_callback_query(call.id, msg)
        return

    # ---- админ inline ----
    if data_call == "admin_broadcast":
        if uid not in ADMINS:
            bot.answer_callback_query(call.id, "Доступ запрещён")
            return
        data.setdefault("broadcast_waiting", {})[str(uid)] = True
        save_data()
        bot.answer_callback_query(call.id, "Пришлите текст — он будет отправлен всем пользователям.")
        return

    if data_call == "admin_stats":
        if uid not in ADMINS:
            bot.answer_callback_query(call.id, "Доступ запрещён")
            return
        count = len(data.get("users", {}))
        bot.answer_callback_query(call.id, f"Пользователей: {count}")
        return

    # ---- кнопки действии ----
    if data_call.startswith("battle_"):
        key = str(uid)
        if key not in battles:
            bot.answer_callback_query(call.id, "Нет активного боя. Нажми 'Бои' чтобы начать.")
            return
        b = battles[key]
        action = data_call.split("_", 1)[1]

        # игроки stats
        p_atk = 5 + user.get("items", {}).get("sword", 0) * 2  # меч даёт урон
        if action == "attack":
            damage = random.randint(p_atk-2, p_atk+2)
            # enemy может защищаться? упростим
            b["enemy"]["hp"] -= damage
            res = f"Ты атаковал и нанёс {damage} урона!"
        elif action == "defend":
            b["player_defending"] = True
            res = "Ты встал в защиту — следующий урон уменьшится."
        elif action == "potion":
            if user["items"].get("potion", 0) > 0:
                heal = 12
                user["items"]["potion"] -= 1
                b["player_hp"] = min(b["player_hp"] + heal, b["player_max"])
                save_data()
                res = f"Ты выпил зелье и восстановил {heal} HP."
            elif user["items"].get("big_potion", 0) > 0:
                heal = 30
                user["items"]["big_potion"] -= 1
                b["player_hp"] = min(b["player_hp"] + heal, b["player_max"])
                save_data()
                res = f"Ты выпил большое зелье и восстановил {heal} HP."
            else:
                res = "У тебя нет зелий!"
                bot.answer_callback_query(call.id, res)
                return
        else:
            res = "Неизвестное действие."
        # проверка победы врага
        if b["enemy"]["hp"] <= 0:
            xp_gain = 20 + user["level"] * 5
            coin_gain = 8 + user["level"] * 2
            user["xp"] += xp_gain
            user["coins"] += coin_gain
            user["wins"] = user.get("wins", 0) + 1
            # обновим hp пользователя текущим
            user["hp"] = b["player_hp"]
            leveled, gained, bonus = maybe_level_up(user)
            save_data()
            del battles[key]
            msg = (f"{res}\n🎉 Вы победили! Награда: +{coin_gain} монет, +{xp_gain} XP.")
            if leveled:
                msg += f"\n🔥 Уровень +{gained}! Бонус: {bonus} монет."
            bot.send_message(uid, msg)
            return

        # ход врага
        enemy = b["enemy"]
        # враг атакует
        e_atk = enemy["atk"]
        # если игрок защищался, уменьшить урон
        if b.get("player_defending"):
            damage_taken = max(1, random.randint(e_atk-2, e_atk+1) // 2)
            b["player_defending"] = False
        else:
            damage_taken = random.randint(e_atk-2, e_atk+1)
        b["player_hp"] -= damage_taken

        # сохранить текущее хп игрока в профиль, чтобы не терялось при выходе
        user["hp"] = b["player_hp"]

        # проверить проигрыш
        if b["player_hp"] <= 0:
            xp_loss = 5
            user["xp"] = max(0, user["xp"] - xp_loss)
            user["losses"] = user.get("losses", 0) + 1
            save_data()
            del battles[key]
            bot.send_message(uid, f"😵 Ты получил {damage_taken} урона и проиграл. Потеря опыта: {xp_loss} XP.")
            return

        save_data()
        # продолжаем бой: показываем состояние
        bot.send_message(uid,
                         f"{res}\n\nПротивник нанес в ответ {damage_taken} урона.\n"
                         f"Твои HP: {b['player_hp']}/{b['player_max']}\n"
                         f"Противник HP: {b['enemy']['hp']}\n\nВыбери следующее действие:",
                         reply_markup=battle_action_kb())
        bot.answer_callback_query(call.id, "Ход выполнен.")
        return

    # если не распознано
    bot.answer_callback_query(call.id, "Команда получена.")

# ------------- запуск ---------------
if __name__ == "__main__":
    load_data()
    print("Бот запущен. Пользователей в файле:", len(data.get("users", {})))
    bot.infinity_polling()
