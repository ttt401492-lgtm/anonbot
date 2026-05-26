import telebot

bot = telebot.TeleBot('8584666091:AAEtUD_E_HH26_CV0RCHPlcyMEkwewBNGlc')

pairs = {}       # активные чаты
waiting = []     # очередь


# ===== КНОПКИ =====
def menu_main():
    markup = telebot.types.InlineKeyboardMarkup()
    markup.add(
        telebot.types.InlineKeyboardButton("🔍 Найти собеседника", callback_data="find"),
        telebot.types.InlineKeyboardButton("🔗 Создать чат", callback_data="create")
    )
    return markup


def menu_search():
    markup = telebot.types.InlineKeyboardMarkup()
    markup.add(
        telebot.types.InlineKeyboardButton("⛔ Остановить поиск", callback_data="cancel_search")
    )
    return markup


def menu_chat():
    markup = telebot.types.InlineKeyboardMarkup()
    markup.add(
        telebot.types.InlineKeyboardButton("⏭ Следующий", callback_data="next"),
        telebot.types.InlineKeyboardButton("❌ Выйти", callback_data="stop")
    )
    return markup


# ===== /START =====
@bot.message_handler(commands=['start'])
def start(message):
    bot.send_message(
        message.chat.id,
        "👋 Анонимный чат",
        reply_markup=menu_main()
    )


# ===== КНОПКИ =====
@bot.callback_query_handler(func=lambda call: True)
def callback(call):
    user = call.message.chat.id
    data = call.data

    # ===== СОЗДАТЬ ССЫЛКУ =====
    if data == "create":
        link = f"https://t.me/testterrrrr_bot?start={user}"

        bot.send_message(
            user,
            f"🔗 Твоя ссылка:\n\n{link}\n\n"
            "📩 По ней люди попадут в чат с тобой",
            reply_markup=menu_main()
        )

    # ===== ПОИСК =====
    elif data == "find":

        # уже в чате
        if user in pairs:
            bot.send_message(user, "⛔ Ты уже в чате")
            return

        # 🔥 уже в поиске
        if user in waiting:
            bot.send_message(user, "⛔ Ты уже в поиске собеседника", reply_markup=menu_search())
            return

        waiting.append(user)
        bot.send_message(user, "⏳ Поиск собеседника...", reply_markup=menu_search())

        if len(waiting) >= 2:
            u1 = waiting.pop(0)
            u2 = waiting.pop(0)

            pairs[u1] = u2
            pairs[u2] = u1

            bot.send_message(u1, "✅ Собеседник найден!", reply_markup=menu_chat())
            bot.send_message(u2, "✅ Собеседник найден!", reply_markup=menu_chat())

    # ===== ОТМЕНА ПОИСКА =====
    elif data == "cancel_search":

        if user in waiting:
            waiting.remove(user)

        bot.send_message(user, "❌ Поиск остановлен", reply_markup=menu_main())

    # ===== СЛЕДУЮЩИЙ =====
    elif data == "next":

        if user in pairs:
            partner = pairs[user]

            del pairs[user]
            del pairs[partner]

            bot.send_message(partner, "❌ Собеседник переключился")

        if user not in waiting:
            waiting.append(user)

        bot.send_message(user, "🔄 Поиск нового собеседника...", reply_markup=menu_search())

        if len(waiting) >= 2:
            u1 = waiting.pop(0)
            u2 = waiting.pop(0)

            pairs[u1] = u2
            pairs[u2] = u1

            bot.send_message(u1, "✅ Новый собеседник!", reply_markup=menu_chat())
            bot.send_message(u2, "✅ Новый собеседник!", reply_markup=menu_chat())

    # ===== СТОП =====
    elif data == "stop":

        if user in pairs:
            partner = pairs[user]

            del pairs[user]
            del pairs[partner]

            bot.send_message(partner, "❌ Собеседник вышел")

        bot.send_message(user, "❌ Чат завершён", reply_markup=menu_main())


# ===== СООБЩЕНИЯ =====
@bot.message_handler(content_types=['text'])
def chat(message):
    user = message.chat.id

    if user in pairs:
        partner = pairs[user]
        bot.send_message(partner, message.text)
    else:
        bot.send_message(user, "Нажми кнопку 👇", reply_markup=menu_main())


bot.polling(non_stop=True)