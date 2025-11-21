import telebot
from telebot import types
import os

TOKEN = '8339527165:AAHrvJRuntghKvzXssJqLKowpG0o5pBBf-o'
bot = telebot.TeleBot(TOKEN)


def main_menu():
    markup = types.ReplyKeyboardMarkup(resize_keyboard = True)
    btn1 = types.KeyboardButton("Информация")
    btn2 = types.KeyboardButton("Статус")
    btn3 = types.KeyboardButton("Настройки")
    markup.add(btn1, btn2)
    markup.add(btn3)
    return markup


@bot.message_handler(commands=['start'])
def start(message):
    bot.send_message(
        message.chat.id, "привет! я бот с кнопками. \nВыберите действие:",
        reply_markup=main_menu()
    )


@bot.message_handler(func=lambda message: True)
def handle_buttons(message):
    text = message.text

    if text == "Информация":
        bot.send_message(message.chat.id, "это простой пример с кнопками")

    elif text == "Статус":
        bot.send_message(message.chat.id, "бот просто выполняет свою задачу")

    elif text == "Настройки":
        settings_menu(message)


    else:
        bot.send_message(message.chat.id, "не понямаю, выберите кнопку", reply_markup=main_menu())


def settings_menu(message):
    markup = types.ReplyKeyboardMarkup(resize_keyboard = True)
    back = types.KeyboardButton("назад")
    opt1 = types.KeyboardButton("уведомление")
    opt2 = types.KeyboardButton("тема")

    markup.add(opt1, opt2)
    markup.add(back)

    bot.send_message(message.chat.id, "меню настроек:", reply_markup=markup)



@bot.message_handler(func=lambda msg: msg.text in ["назад","уведомление","тема"])
def settings_actions(message):  
    
    if message.text == "назад":
        bot.send_message(message.chat.id, "возврат в главное меню",  reply_markup=main_menu())

    elif message.text == "уведомление":
        bot.send_message(message.chat.id, "уведомление пока недоступны")

    elif message.text == "тема":
        bot.send_message(message.chat.id, "темы пока тоже недоступны")


bot.polling(none_stop=True)