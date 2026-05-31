from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.types import (
    Message,
    ReplyKeyboardMarkup,
    KeyboardButton
)

from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext

import asyncio

TOKEN = "Чтобы построить мост нужен ТОКЕН. ТОКЕН Я НЕ ДАМ!"

bot = Bot(token=TOKEN)
dp = Dispatcher()

ankety = {}

class SozdanieAnkety(StatesGroup):
    tekst = State()
    foto = State()
    strana = State()
    gorod = State()
    pol = State()
    vozrast = State()

glavnoe_menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="📢 Создать анкету")],
        [KeyboardButton(text="👤 Моя анкета")],
        [KeyboardButton(text="📋 Смотреть анкеты")],
        [KeyboardButton(text="📊 Статистика")]
    ],
    resize_keyboard=True
)

foto_menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="⏭ Без фото")]
    ],
    resize_keyboard=True
)

strana_menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="🇰🇿 Казахстан")]
    ],
    resize_keyboard=True
)

pol_menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="👩 Девушки")],
        [KeyboardButton(text="👨 Парни")],
        [KeyboardButton(text="🌍 Любой")]
    ],
    resize_keyboard=True
)

vozrast_menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="до 16")],
        [KeyboardButton(text="16-18")],
        [KeyboardButton(text="18-23")],
        [KeyboardButton(text="23+")],
        [KeyboardButton(text="Любой")]
    ],
    resize_keyboard=True
)

@dp.message(Command("start"))
async def start(message: Message):
    await message.answer(
        "🎉 Добро пожаловать в BooHarikBot!\n\nВыберите действие:",
        reply_markup=glavnoe_menu
    )

@dp.message(F.text == "📢 Создать анкету")
async def sozdat_anketu(message: Message, state: FSMContext):
    await state.set_state(SozdanieAnkety.tekst)

    await message.answer(
        "Введите текст для анкеты"
    )

@dp.message(F.text == "👤 Моя анкета")
async def moya_anketa(message: Message):

    user_id = message.from_user.id

    if user_id not in ankety:
        await message.answer(
            "У вас пока нет анкеты"
        )
        return

    anketa = ankety[user_id]

    text = (
        f"📄 Ваша анкета\n\n"
        f"{anketa['tekst']}\n\n"
        f"🌍 {anketa['strana']}\n"
        f"🏙 {anketa['gorod']}\n"
        f"{anketa['pol']}\n"
        f"{anketa['vozrast']}"
    )

    await message.answer(text)

@dp.message(F.text == "📊 Статистика")
async def statistika(message: Message):

    await message.answer(
        f"👥 Пользователей: {len(ankety)}\n"
        f"📄 Анкет: {len(ankety)}"
    )

@dp.message(F.text == "📋 Смотреть анкеты")
async def smotret_ankety(message: Message):

    if len(ankety) == 0:
        await message.answer(
            "Анкет пока нет"
        )
        return

    user_id = list(ankety.keys())[0]

    anketa = ankety[user_id]

    await message.answer(
        anketa["tekst"]
    )

@dp.message(SozdanieAnkety.tekst)
async def poluchit_tekst(message: Message, state: FSMContext):

    await state.update_data(
        tekst=message.text
    )

    await state.set_state(
        SozdanieAnkety.foto
    )

    await message.answer(
        "Отправьте фотографию или нажмите Без фото",
        reply_markup=foto_menu
    )

@dp.message(SozdanieAnkety.foto, F.photo)
async def poluchit_foto(message: Message, state: FSMContext):

    foto_id = message.photo[-1].file_id

    await state.update_data(
        foto=foto_id
    )

    await state.set_state(
        SozdanieAnkety.strana
    )

    await message.answer(
        "Выберите страну",
        reply_markup=strana_menu
    )

@dp.message(SozdanieAnkety.foto, F.text == "⏭ Без фото")
async def bez_foto(message: Message, state: FSMContext):

    await state.update_data(
        foto=None
    )

    await state.set_state(
        SozdanieAnkety.strana
    )

    await message.answer(
        "Выберите страну",
        reply_markup=strana_menu
    )

@dp.message(SozdanieAnkety.strana)
async def poluchit_stranu(message: Message, state: FSMContext):

    await state.update_data(
        strana=message.text
    )

    await state.set_state(
        SozdanieAnkety.gorod
    )

    await message.answer(
        "Введите город"
    )

@dp.message(SozdanieAnkety.gorod)
async def poluchit_gorod(message: Message, state: FSMContext):

    await state.update_data(
        gorod=message.text
    )

    await state.set_state(
        SozdanieAnkety.pol
    )

    await message.answer(
        "Укажите пол аудитории",
        reply_markup=pol_menu
    )

@dp.message(SozdanieAnkety.pol)
async def poluchit_pol(message: Message, state: FSMContext):

    await state.update_data(
        pol=message.text
    )

    await state.set_state(
        SozdanieAnkety.vozrast
    )

    await message.answer(
        "Выберите возраст аудитории",
        reply_markup=vozrast_menu
    )

@dp.message(SozdanieAnkety.vozrast)
async def poluchit_vozrast(message: Message, state: FSMContext):

    await state.update_data(
        vozrast=message.text
    )

    dannye = await state.get_data()

    ankety[message.from_user.id] = {
        "tekst": dannye["tekst"],
        "foto": dannye["foto"],
        "strana": dannye["strana"],
        "gorod": dannye["gorod"],
        "pol": dannye["pol"],
        "vozrast": dannye["vozrast"],
        "prosmotry": 0,
        "laiki": 0,
        "status": "Активна"
    }

    text = (
        f"📄 Анкета создана\n\n"
        f"{dannye['tekst']}\n\n"
        f"🌍 {dannye['strana']}\n"
        f"🏙 {dannye['gorod']}\n"
        f"{dannye['pol']}\n"
        f"{dannye['vozrast']}\n\n"
        f"👁 Просмотров: 0\n"
        f"❤️ Лайков: 0"
    )

    if dannye["foto"]:

        await message.answer_photo(
            photo=dannye["foto"],
            caption=text,
            reply_markup=glavnoe_menu
        )

    else:

        await message.answer(
            text,
            reply_markup=glavnoe_menu
        )

    await state.clear()

@dp.message(F.text == "Удалить анкету")
async def udalit_anketu(message: Message):

    user_id = message.from_user.id

    if user_id in ankety:
        del ankety[user_id]

        await message.answer(
            "Анкета удалена"
        )

@dp.message(F.text == "Остановить анкету")
async def ostanovit_anketu(message: Message):

    user_id = message.from_user.id

    if user_id in ankety:
        ankety[user_id]["status"] = "Остановлена"

        await message.answer(
            "Анкета остановлена"
        )

@dp.message(F.text == "Запустить анкету")
async def zapustit_anketu(message: Message):

    user_id = message.from_user.id

    if user_id in ankety:
        ankety[user_id]["status"] = "Активна"

        await message.answer(
            "Анкета снова активна"
        )

@dp.message(F.text == "📋 Смотреть анкеты")
async def smotret_ankety(message: Message):

    user_id = message.from_user.id

    spisok = []

    for id_polzovatelya in ankety:

        if id_polzovatelya != user_id:

            spisok.append(id_polzovatelya)

    if len(spisok) == 0:

        await message.answer(
            "Подходящих анкет пока нет"
        )

        return

    id_ankety = spisok[0]

    anketa = ankety[id_ankety]

    anketa["prosmotry"] += 1

    text = (
        f"{anketa['tekst']}\n\n"
        f"🌍 {anketa['strana']}\n"
        f"🏙 {anketa['gorod']}\n"
        f"{anketa['pol']}\n"
        f"{anketa['vozrast']}"
    )

    if anketa["foto"]:

        await message.answer_photo(
            photo=anketa["foto"],
            caption=text
        )

    else:

        await message.answer(text)

@dp.message(F.text == "👤 Моя анкета")
async def pokazat_moyu_anketu(message: Message):

    user_id = message.from_user.id

    if user_id not in ankety:

        await message.answer(
            "У вас пока нет анкеты"
        )

        return

    anketa = ankety[user_id]

    text = (
        f"📄 Моя анкета\n\n"
        f"{anketa['tekst']}\n\n"
        f"🌍 {anketa['strana']}\n"
        f"🏙 {anketa['gorod']}\n"
        f"{anketa['pol']}\n"
        f"{anketa['vozrast']}\n\n"
        f"👁 Просмотров: {anketa['prosmotry']}\n"
        f"❤️ Лайков: {anketa['laiki']}\n"
        f"📌 Статус: {anketa['status']}"
    )

    if anketa["foto"]:

        await message.answer_photo(
            photo=anketa["foto"],
            caption=text
        )

    else:

        await message.answer(text)

@dp.message()
async def prochie_soobsheniya(message: Message):

    await message.answer(
        "Используйте кнопки меню"
    )

async def main():

    print("BooHarikBot zapushen")

    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
