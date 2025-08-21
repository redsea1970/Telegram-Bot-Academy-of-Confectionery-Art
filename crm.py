import os
import requests
from telegram import Update, ReplyKeyboardMarkup, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Updater, CommandHandler, MessageHandler, Filters, CallbackContext, CallbackQueryHandler

# Конфигурационные параметры
BITRIX_WEBHOOK_URL = "https://b24-0jmxw2.bitrix24.ru/rest/1/4oyaket87l2qwsmx/"
TELEGRAM_TOKEN = "7590906767:AAFqcyHzSJoOiexe1a8lscl447wTtsKAMt4"
PDF_CATALOG_NAME = "Kataloge_kursov.pdf"  # Имя файла каталога

# Состояния для обработки заявки
(MAIN_MENU, WAITING_FOR_APPLICATION) = range(2)

# Текстовые сообщения
TEXTS = {
    "start": "👩‍🍳 Привет! Это канал Кейко — онлайн школы кондитерского мастерства, где 120 тысяч девушек превратили любовь к десертам в любимое дело.\n\n"
             "Здесь вас ждут:\n"
             "🍰 Пошаговые уроки по приготовлению тортов, зефира, макаронс, декору и многому другому\n"
             "🧁 Советы от экспертов с 10+ лет опыта\n"
             "🎂 Разбор ошибок, лайфхаки\n"
             "💡 И даже видео про то, как зарабатывать на десертах сотни тысяч в месяц\n\n"
             "Мы помогаем не просто научиться — а поверить в себя, создать красоту своими руками и сделать первый шаг к своей кондитерской мечте.\n\n"
             "Выберите интересующий вас раздел:",
    "about": "👨‍🍳 *Преподаватель*\n\n"
             "*Михаил Андреев*\n\n"
             "Михаил Андреев имеет огромный опыт в качестве работы шеф-поваром и брэнд-шефом:\n"
             "• Ресторан «Mulino» (Москва) — итальянская и европейская кухня\n"
             "• Loung cafe «Mercedes me» (Москва) — совместный проект компаний «Mercedes Benz» и «Каро Фильм»\n"
             "• И многих других ресторанах Москвы и зарубежья\n\n"
             "Михаил Андреев состоит в:\n"
             "• Национальной Гильдии Шеф-поваров\n"
             "• Сибирской гильдии шеф-поваров и шеф-кондитеров\n\n"
             "Обладатель премии «Ospitalita italiana» — это знак качества и признания, которым награждают лучшие итальянские рестораны по всему миру.",
    "contacts": "📌 *АНО ДПО 'Академия кондитерского искусства'*\n\n"
                "📍 *Адрес:*\n"
                "630132, Новосибирская обл, г. Новосибирск,\n"
                "ул. Салтыкова-Щедрина, дом 118, оф. 71\n\n"
                "📝 *Реквизиты:*\n"
                "ИНН 5407982134\n"
                "ОГРН 1215400030010\n\n"
                "📞 *Телефон:* +7 (962) 833-07-45\n\n"
                "🌐 *Сайт:* [keyco.ru](https://keyco.ru/)\n\n"
                "🔗 *Соцсети и мессенджеры:*\n"
                "• [Telegram](https://t.me/KeyCo_ru)\n"
                "• [Дзен](https://dzen.ru/keyco_school)\n"
                "• [ВКонтакте](https://vk.com/keyco_school)",
    "promotions": "🎁 *Акции и спецпредложения*\n\n"
                  "🔥 Скидка 20% на все курсы при оплате до конца месяца!\n\n"
                  "🎉 Пробный урок всего за 500 рублей вместо 1500!",
    "application_request": "📝 Для оформления заявки на пробный урок, пожалуйста, отправьте данные в формате:\n\n"
                           "*Имя, Телефон, Комментарий*\n\n"
                           "Например: *Алексей, +79161234567, Хочу узнать про курс по выпечке*",
    "application_success": "✅ Ваша заявка №{id} принята!\n\n"
                           "Наш менеджер свяжется с вами в ближайшее время.",
    "application_error": "❌ Неверный формат данных. Пожалуйста, введите данные в формате:\n\n"
                         "*Имя, Телефон, Комментарий*",
    "catalog_missing": "⚠️ Каталог курсов временно недоступен. Мы уже работаем над устранением проблемы.",
    "catalog_preparing": "⏳ Спасибо, подождите минуточку, готовим каталог к скачиванию..."
}


# Клавиатуры
def get_main_keyboard():
    return ReplyKeyboardMarkup(
        [
            ["О школе и ее создателе"],
            ["Скачать каталог курсов", "Акции"],
            ["Контакты", "Оставить заявку на пробный урок"]
        ],
        resize_keyboard=True
    )


def get_promotion_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("Оставить заявку на пробный урок", callback_data="apply_promo")]
    ])


# Функция создания лида в Bitrix24
def create_bitrix_lead(name: str, phone: str, comment: str = "") -> dict:
    url = f"{BITRIX_WEBHOOK_URL}crm.lead.add.json"
    data = {
        "fields": {
            "TITLE": f"Заявка от {name} (Telegram Bot)",
            "NAME": name,
            "PHONE": [{"VALUE": phone}],
            "COMMENTS": f"Источник: Telegram Bot\nКомментарий: {comment}"
        }
    }
    try:
        response = requests.post(url, json=data, timeout=10)
        return response.json()
    except Exception as e:
        print(f"Ошибка при отправке в CRM: {e}")
        return {"error": str(e)}


# Обработчики команд
def start(update: Update, context: CallbackContext) -> None:
    update.message.reply_text(
        TEXTS["start"],
        reply_markup=get_main_keyboard(),
        parse_mode='Markdown'
    )
    return MAIN_MENU


def about(update: Update, context: CallbackContext) -> None:
    update.message.reply_text(
        TEXTS["about"],
        parse_mode='Markdown'
    )
    if os.path.exists("founder.jpg"):
        update.message.reply_photo(
            photo=open("founder.jpg", 'rb'),
            caption="Михаил Андреев - шеф-преподаватель академии"
        )


def catalog(update: Update, context: CallbackContext) -> None:
    try:
        update.message.reply_text(
            TEXTS["catalog_preparing"],
            parse_mode='Markdown'
        )

        if os.path.exists(PDF_CATALOG_NAME):
            with open(PDF_CATALOG_NAME, 'rb') as catalog_file:
                update.message.reply_document(
                    document=catalog_file,
                    caption="📚 Вот наш каталог кондитерских курсов",
                    timeout=30
                )
        else:
            update.message.reply_text(TEXTS["catalog_missing"])
            print(f"Файл каталога не найден: {os.path.abspath(PDF_CATALOG_NAME)}")
    except Exception as e:
        update.message.reply_text(TEXTS["catalog_missing"])
        print(f"Ошибка при отправке каталога: {e}")


def contacts(update: Update, context: CallbackContext) -> None:
    update.message.reply_text(
        TEXTS["contacts"],
        parse_mode='Markdown',
        disable_web_page_preview=True
    )


def promotions(update: Update, context: CallbackContext) -> None:
    update.message.reply_text(
        TEXTS["promotions"],
        reply_markup=get_promotion_keyboard(),
        parse_mode='Markdown'
    )


def request_application(update: Update, context: CallbackContext) -> int:
    update.message.reply_text(
        TEXTS["application_request"],
        parse_mode='Markdown'
    )
    return WAITING_FOR_APPLICATION


# Обработчик callback для inline кнопки
def button_handler(update: Update, context: CallbackContext) -> None:
    query = update.callback_query
    query.answer()
    if query.data == "apply_promo":
        context.bot.send_message(
            chat_id=query.message.chat_id,
            text=TEXTS["application_request"],
            parse_mode='Markdown'
        )
        return WAITING_FOR_APPLICATION


# Обработчик заявки
def process_application(update: Update, context: CallbackContext) -> int:
    try:
        parts = [part.strip() for part in update.message.text.split(',')]
        if len(parts) < 2:
            raise ValueError

        name, phone = parts[0], parts[1]
        comment = ','.join(parts[2:]) if len(parts) > 2 else ""

        result = create_bitrix_lead(name, phone, comment)

        if result.get('result'):
            update.message.reply_text(
                TEXTS["application_success"].format(id=result['result']),
                parse_mode='Markdown',
                reply_markup=get_main_keyboard()
            )
        else:
            error = result.get('error_description', 'Неизвестная ошибка CRM')
            update.message.reply_text(f"❌ Ошибка: {error}")

        return MAIN_MENU

    except ValueError:
        update.message.reply_text(
            TEXTS["application_error"],
            parse_mode='Markdown'
        )
        return WAITING_FOR_APPLICATION
    except Exception as e:
        update.message.reply_text("⚠️ Произошла непредвиденная ошибка. Пожалуйста, попробуйте позже.")
        print(f"Ошибка обработки заявки: {e}")
        return MAIN_MENU


def unknown_command(update: Update, context: CallbackContext) -> None:
    update.message.reply_text(
        "Пожалуйста, используйте кнопки меню для навигации.",
        reply_markup=get_main_keyboard()
    )


def main():
    if not os.path.exists(PDF_CATALOG_NAME):
        print(f"Внимание: Файл каталога '{PDF_CATALOG_NAME}' не найден в директории: {os.path.abspath('.')}")

    updater = Updater(TELEGRAM_TOKEN)
    dp = updater.dispatcher

    dp.add_handler(CommandHandler('start', start))
    dp.add_handler(MessageHandler(Filters.regex('^О школе и ее создателе$'), about))
    dp.add_handler(MessageHandler(Filters.regex('^Скачать каталог курсов$'), catalog))
    dp.add_handler(MessageHandler(Filters.regex('^Акции$'), promotions))
    dp.add_handler(MessageHandler(Filters.regex('^Контакты$'), contacts))
    dp.add_handler(MessageHandler(Filters.regex('^Оставить заявку на пробный урок$'), request_application))
    dp.add_handler(CallbackQueryHandler(button_handler))
    dp.add_handler(MessageHandler(Filters.text & ~Filters.command, process_application))
    dp.add_handler(MessageHandler(Filters.all, unknown_command))

    print("🤖 Бот запущен и готов к работе...")
    print(f"Текущая рабочая директория: {os.path.abspath('.')}")
    updater.start_polling()
    updater.idle()


if __name__ == '__main__':
    main()