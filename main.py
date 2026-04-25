import asyncio
import logging
from datetime import datetime, timedelta
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
from apscheduler.schedulers.asyncio import AsyncIOScheduler

# --- SOZLAMALAR ---
API_TOKEN = '8733200525:AAG_kblrAXihzQ4OeCbk--NUIpovSF5U6M8'
USER_IDS = [5890527370 , 6255523660] # Kursdoshlar ID raqamlari

bot = Bot(token=API_TOKEN)
dp = Dispatcher()
scheduler = AsyncIOScheduler(timezone="Asia/Tashkent")

# --- JADVAL ---
TIMETABLE = {
    "Dushanba": [{"name": "Akademik yozuv (Amaliy)", "start": "10:00", "end": "11:20", "room": "B116"}],
    "Seshanba": [
        {"name": "Dasturlash 2 (Amaliy)", "start": "08:30", "end": "09:50", "room": "B302"},
        {"name": "Akademik yozuv (Amaliy)", "start": "11:30", "end": "12:50", "room": "B116"},
        {"name": "Ma'rifat darslari (Ma'ruza)", "start": "13:30", "end": "14:50", "room": "B318"}
    ],
    "Chorshanba": [
        {"name": "Xorijiy til 2 (Amaliy)", "start": "08:30", "end": "09:50", "room": "B316/B102"},
        {"name": "Ma'lumotlar tuzilmasi va algoritmlar (Amaliy)", "start": "10:00", "end": "11:20", "room": "B301"}
    ],
    "Payshanba": [{"name": "Ma'lumotlar tuzilmasi va algoritmlar (Ma'ruza)", "start": "11:30", "end": "12:50", "room": "B301"}],
    "Juma": [
        {"name": "Dinshunoslik (Ma'ruza)", "start": "08:30", "end": "09:50", "room": "B301"},
        {"name": "Dinshunoslik (Seminar)", "start": "10:00", "end": "11:20", "room": "B103"},
        {"name": "Hisob (Calculus) 2 (Amaliy)", "start": "11:30", "end": "12:50", "room": "B312"}
    ]
}

# --- TUGMALAR (KEYBOARD) ---
def get_keyboard():
    buttons = [
        [KeyboardButton(text="Dushanba"), KeyboardButton(text="Seshanba")],
        [KeyboardButton(text="Chorshanba"), KeyboardButton(text="Payshanba")],
        [KeyboardButton(text="Juma")]
    ]
    return ReplyKeyboardMarkup(keyboard=buttons, resize_keyboard=True)

# --- FUNKSIYALAR ---
async def send_personal_messages(text):
    for user_id in USER_IDS:
        try:
            await bot.send_message(user_id, text, parse_mode="Markdown", reply_markup=get_keyboard())
        except Exception as e:
            logging.error(f"Xato: {e}")

@dp.message(Command("start"))
async def start_command(message: types.Message):
    await message.answer("Xush kelibsiz! Men sizning AI-Mentor yordamchingizman. Tugmalardan birini tanlang:", reply_markup=get_keyboard())

@dp.message(F.text.in_(TIMETABLE.keys()))
async def show_day_schedule(message: types.Message):
    day = message.text
    msg = f"📅 *{day} kungi dars jadvali:*\n\n"
    for dars in TIMETABLE[day]:
        msg += f"🔹 *{dars['start']} - {dars['end']}*\n   📖 {dars['name']} ({dars['room']})\n"
    await message.answer(msg, parse_mode="Markdown")

async def morning_report():
    days_uz = {"Monday": "Dushanba", "Tuesday": "Seshanba", "Wednesday": "Chorshanba", "Thursday": "Payshanba", "Friday": "Juma"}
    today_uz = days_uz.get(datetime.now().strftime('%A'))
    if today_uz in TIMETABLE:
        msg = f"🌅 *Xayrli tong!*\n\nBugun *{today_uz}*, darslarimiz:\n"
        for dars in TIMETABLE[today_uz]:
            msg += f"🔹 {dars['start']}: {dars['name']}\n"
        await send_personal_messages(msg)

async def nb_warning(class_name):
    text = f"⚠️ *KECHIKAYAPSIZ!* \n\n'{class_name}' boshlanishiga 2 daqiqa qoldi. Tezroq bormasangiz NB tushadi! 🏃‍♂️"
    await send_personal_messages(text)

def setup_daily_warnings():
    scheduler.remove_all_jobs()
    scheduler.add_job(morning_report, 'cron', hour=7, minute=30)
    scheduler.add_job(setup_daily_warnings, 'cron', hour=0, minute=1)
    
    today_uz = {"Monday": "Dushanba", "Tuesday": "Seshanba", "Wednesday": "Chorshanba", "Thursday": "Payshanba", "Friday": "Juma"}.get(datetime.now().strftime('%A'))
    
    if today_uz in TIMETABLE:
        for dars in TIMETABLE[today_uz]:
            start_dt = datetime.strptime(dars['start'], "%H:%M")
            warn_dt = (start_dt - timedelta(minutes=2)).time()
            scheduler.add_job(nb_warning, 'cron', hour=warn_dt.hour, minute=warn_dt.minute, args=[dars['name']])

async def main():
    setup_daily_warnings()
    scheduler.start()
    await dp.start_polling(bot)

if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO)
    asyncio.run(main())