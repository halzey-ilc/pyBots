# import telebot


# TOKEN = '8339527165:AAHrvJRuntghKvzXssJqLKowpG0o5pBBf-o'
# bot = telebot.TeleBot(TOKEN)


# @bot.message_handler(commands=['start'])
# def start_message(message):
#     bot.send_message(message.chat.id, "Привет я твой бот помощник!")


# @bot.message_handler(commands=['help'])
# def help_message(message):
#     bot.send_message(message.chat.id,   "Доступные команды:\n"
#                                         "/start - начать общение с ботом\n"
#                                         "/help - получить помощь"
#                                         "/info - информация о боте"
#                                         "/contact - контакты разработчика"
#                                         )

# @bot.message_handler(commands=['info'])
# def info_message(message):
#     bot.send_message(message.chat.id, "Этот бот создан для помощи пользователям в различных задачах.")







# @bot.message_handler(content_types = ['text'])
# def reply_to_text(message):
#     text = message.text.lower()

#     if "привет" in text:
#         bot.send_message(message.chat.id, f"Привет, {message.from_user.first_name}")
#     elif "как дела" in text:
#         bot.send_message(message.chat.id, " У меня все хорошо! А у тебя?")
#     elif "пока" in text:
#         bot.send_message(message.chat.id,  "До скорой встречи")
#     else:
#         bot.send_message(message.chat.id, "Я тебя не понял. Напиши /help")





    

# bot.polling(none_stop=True)