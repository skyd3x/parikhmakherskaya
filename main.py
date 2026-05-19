#!/usr/bin/env python

import asyncio

from datetime import *



from telegram import (
    ReplyKeyboardMarkup, 
    ReplyKeyboardRemove, 
    Update
)
from telegram.ext import (
    Application,
    CommandHandler,
    ConversationHandler,
    MessageHandler,
    filters,
    ContextTypes
)

from private_data_parikmaherskaya import IDs, TOKEN



# Состояния разговора
HAIR_LENGTH, DATE, MASTER, TIME, CONFIRMATION = range(5)

HAIR_LENGTHS = ['Длинные', 'Средние', 'Короткие']
MASTERS = ['Настя', 'Амуланга', 'Владислав', 'Иван']
current_day = datetime.today().day
current_hour = datetime.today().hour
current_month = datetime.today().month
current_year = datetime.today().year
months = {1:31, 2.1:28, 2.2:29, 3: 31, 4:30, 5:31, 6: 30, 7:31, 8: 31, 9: 30, 10: 31, 11: 30, 12:31}
if datetime.today().month == 2:
    if current_year %4 == 0:
        max_day = months[2.2]
    else:
        max_day = months[2.1]
else:
    max_day = months[current_month]


DATE_SLOTS = [f'{current_day}', f'{1 if max_day < current_day+1 else current_day+1}', 
              f'{2 if max_day < current_day+2 else current_day+2}', 
              f'{3 if max_day < current_day+3 else current_day+3}', 
              f'{4 if max_day < current_day+1 else current_day+5}']

TIME_SLOTS = [f'{current_hour+1 if current_hour+1 in range(9,22) else 9}:00', 
              f'{current_hour+2 if current_hour+2 in range(9,22) else 10}:00', 
              f'{current_hour+3 if current_hour+3 in range(9,22) else 11}:00', 
              f'{current_hour+4 if current_hour+4 in range(9,22) else 12}:00', 
              f'{current_hour+5 if current_hour+5 in range(9,22) else 13}:00']
global_data = []
user_data = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:

    user = update.message.from_user
    

    keyboard = [HAIR_LENGTHS]
    reply_markup = ReplyKeyboardMarkup(keyboard, one_time_keyboard=True)
    
    await update.message.reply_text(
        'Добро пожаловать в парикмахерскую "Стиль"! 🎉\n'
        'Пожалуйста, выберите длину ваших волос:',
        reply_markup=reply_markup
    )
    
    return HAIR_LENGTH

async def hair_length(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:

    user = update.message.from_user
    hair_length = update.message.text
    
    # Сохраняем выбор пользователя
    user_id = user.id
    user_data[user_id] = {'hair_length': hair_length}
    
    

    keyboard = [DATE_SLOTS]
    reply_markup = ReplyKeyboardMarkup(keyboard, one_time_keyboard=True)
    
    await update.message.reply_text(
        f'Отлично! Вы выбрали: {hair_length} волосы\n'
        'Теперь выберите дату',
        reply_markup=reply_markup
    )
    
    return DATE

async def date(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    user = update.message.from_user
    date = update.message.text

    user_id = user.id
    user_data[user_id]['date'] = date


    keyboard = [MASTERS]
    reply_markup = ReplyKeyboardMarkup(keyboard, one_time_keyboard=True)

    await update.message.reply_text(
        f'Дата: {date}\n'
        'Теперь выберите мастера:',
        reply_markup=reply_markup
    )

    return MASTER

async def master(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
 
    user = update.message.from_user
    master = update.message.text
    

    user_id = user.id
    user_data[user_id]['master'] = master
    
    
 
    keyboard = [TIME_SLOTS]
    reply_markup = ReplyKeyboardMarkup(keyboard, one_time_keyboard=True)
    
    await update.message.reply_text(
        f'Прекрасный выбор! Мастер: {master}\n'
        'Теперь выберите удобное время:',
        reply_markup=reply_markup
    )
    
    return TIME



async def time_slot(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:

    user = update.message.from_user
    time_slot = update.message.text
    

    user_id = user.id
    user_data[user_id]['time'] = time_slot
    
    

    data = user_data[user_id]
    confirmation_text = (
        '📋 Ваша запись:\n\n'
        f'📏 Длина волос: {data["hair_length"]}\n'
        f'👩‍💼 Мастер: {data["master"]}\n'
        f'👩‍💼 Дата: {data["date"]}\n'
        f'⏰ Время: {data["time"]}\n\n'
        'Всё верно?'
    )
    

    keyboard = [['Да', 'Нет']]
    reply_markup = ReplyKeyboardMarkup(keyboard, one_time_keyboard=True)
    
    await update.message.reply_text(
        confirmation_text,
        reply_markup=reply_markup
    )
    
    return CONFIRMATION


async def confirmation(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    user = update.message.from_user
    confirmation = update.message.text
    
    if confirmation.lower() == 'да':
        data = user_data.get(user.id, {})
        if data not in global_data:
            await update.message.reply_text(
                '✅ Запись подтверждена! Ждём вас в салоне!\n\n'
                f'📅 Ваши данные:\n'
                f'• Длина волос: {data["hair_length"]}\n'
                f'• Дата: {data["date"]}\n'
                f'• Мастер: {data["master"]} \n'
                f'• Время: {data["time"]}\n\n'
                'Спасибо за запись! 💇‍♀️',
                reply_markup=ReplyKeyboardRemove()
        
            )
            if user.id in user_data:
                del user_data[user.id]
                global_data.append(data)
                text = (
                f"🔔 К вам записались!\n\n"
                f"🆔 ID: @{user.username}\n"
                f"💬 Дата: {data['date']}\n"
                f"💬 Время: {data['time']}\n"
                f"💬 Длина: {data['hair_length']}\n"

            )
                await context.bot.send_message(chat_id=int(IDs[data['master']]), text=text) 
        else:
            await update.message.reply_text(
                'Извините, к данному мастеру на такое время и дату уже есть запись, \n'
                'попробуйте выбрать другое время, дату или мастера',
                reply_markup=ReplyKeyboardRemove()
                )   
    else:
        await update.message.reply_text(
            'Запись отменена. Если хотите начать заново, напишите /start',
            reply_markup=ReplyKeyboardRemove()
            )
    return ConversationHandler.END

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:

    user = update.message.from_user
    
    if user.id in user_data:
        del user_data[user.id]
    
    await update.message.reply_text(
        'Запись отменена. До свидания! 👋',
        reply_markup=ReplyKeyboardRemove()
    )
    
    return ConversationHandler.END

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        'Для записи к парикмахеру используйте команду /start\n'
        'Для отмены текущей записи используйте /cancel'
    )

def main():

    application = Application.builder().token(f"{TOKEN}").build()

    
    conv_handler = ConversationHandler(
        entry_points=[CommandHandler('start', start)],
        states={
            HAIR_LENGTH: [MessageHandler(filters.TEXT & ~filters.COMMAND, hair_length)],
            MASTER: [MessageHandler(filters.TEXT & ~filters.COMMAND, master)],
            DATE: [MessageHandler(filters.TEXT & ~filters.COMMAND, date)],
            TIME: [MessageHandler(filters.TEXT & ~filters.COMMAND, time_slot)],
            CONFIRMATION: [MessageHandler(filters.TEXT & ~filters.COMMAND, confirmation)],
        },
        fallbacks=[CommandHandler('cancel', cancel)],
    )

    application.add_handler(conv_handler)
    application.add_handler(CommandHandler('help', help_command))

    
    application.run_polling()

if __name__ == '__main__':
    main()