import asyncio
import os

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import (
    Message,
    CallbackQuery,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
)
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage


# ==================================================
# 1. TOKEN
# ==================================================

TOKEN = os.getenv("BOT_TOKEN")


# ==================================================
# 2. BOT
# ==================================================

bot = Bot(token=TOKEN)
dp = Dispatcher(storage=MemoryStorage())


# ==================================================
# 3. HOLATLAR
# ==================================================

class CreateProject(StatesGroup):
    waiting_for_image = State()
    waiting_for_prompt = State()


# ==================================================
# 4. ASOSIY MENYU
# ==================================================

def main_menu():

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="🎨 Logo",
                    callback_data="logo"
                )
            ],
            [
                InlineKeyboardButton(
                    text="🖼️ Fon",
                    callback_data="background"
                )
            ],
            [
                InlineKeyboardButton(
                    text="📁 Proyektlar",
                    callback_data="projects"
                )
            ]
        ]
    )

    return keyboard


# ==================================================
# 5. ORQAGA TUGMASI
# ==================================================

def back_menu():

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="🔙 Orqaga",
                    callback_data="back"
                )
            ]
        ]
    )

    return keyboard


# ==================================================
# 6. START
# ==================================================

@dp.message(CommandStart())
async def start(message: Message, state: FSMContext):

    await state.clear()

    await message.answer(
        "👋 Salom!\n\n"
        "🎨 Creative AI botiga xush kelibsiz!\n\n"
        "Bu bot orqali logo va fon yaratish "
        "hamda rasmlarni AI yordamida tahrirlash "
        "imkoniyatiga ega bo‘lasiz.\n\n"
        "👇 Kerakli bo‘limni tanlang:",
        reply_markup=main_menu()
    )


# ==================================================
# 7. LOGO
# ==================================================

@dp.callback_query(F.data == "logo")
async def logo(callback: CallbackQuery, state: FSMContext):

    await state.set_state(CreateProject.waiting_for_image)

    await callback.message.edit_text(
        "🎨 LOGO YARATISH\n\n"
        "1️⃣ Avval logo uchun namuna rasmini yuboring.\n\n"
        "Agar rasm bo‘lmasa, /skip yozishingiz mumkin.\n\n"
        "📸 Rasm yuboring:"
    )

    await callback.answer()


# ==================================================
# 8. FON
# ==================================================

@dp.callback_query(F.data == "background")
async def background(callback: CallbackQuery, state: FSMContext):

    await state.set_state(CreateProject.waiting_for_image)

    await callback.message.edit_text(
        "🖼️ FON YARATISH\n\n"
        "Avval o‘zgartirmoqchi bo‘lgan rasmingizni "
        "yuboring.\n\n"
        "Agar rasm bo‘lmasa, /skip yozishingiz mumkin.\n\n"
        "📸 Rasm yuboring:"
    )

    await callback.answer()


# ==================================================
# 9. RASM QABUL QILISH
# ==================================================

@dp.message(CreateProject.waiting_for_image, F.photo)
async def receive_image(
    message: Message,
    state: FSMContext
):

    photo = message.photo[-1]

    await state.update_data(
        image_file_id=photo.file_id
    )

    await state.set_state(
        CreateProject.waiting_for_prompt
    )

    await message.answer(
        "✅ Rasm qabul qilindi!\n\n"
        "Endi rasmga nima qilish kerakligini yozing.\n\n"
        "Masalan:\n"
        "👉 Orqa fonini olib tashla.\n"
        "👉 Zamonaviy reklama foni qo‘y.\n"
        "👉 Professional logo uslubiga o‘zgartir.\n"
        "👉 Ranglarini ko‘k va oq qil.\n\n"
        "📝 Topshiriqni yozing:"
    )


# ==================================================
# 10. RASMSIZ DAVOM ETISH
# ==================================================

@dp.message(
    CreateProject.waiting_for_image,
    F.text == "/skip"
)
async def skip_image(
    message: Message,
    state: FSMContext
):

    await state.update_data(
        image_file_id=None
    )

    await state.set_state(
        CreateProject.waiting_for_prompt
    )

    await message.answer(
        "✅ Mayli, rasm yuborilmadi.\n\n"
        "Endi qanday rasm yaratish kerakligini "
        "batafsil yozing.\n\n"
        "Masalan:\n"
        "🎮 Gaming kanal uchun logo\n"
        "💼 Biznes kompaniya uchun logo\n"
        "🌌 YouTube uchun zamonaviy fon\n\n"
        "📝 Topshiriqni yozing:"
    )


# ==================================================
# 11. PROMPT QABUL QILISH
# ==================================================

@dp.message(
    CreateProject.waiting_for_prompt,
    F.text
)
async def receive_prompt(
    message: Message,
    state: FSMContext
):

    data = await state.get_data()

    image_file_id = data.get(
        "image_file_id"
    )

    prompt = message.text

    await message.answer(
        "⏳ Topshiriq qabul qilindi!\n\n"
        f"📝 Sizning topshirig‘ingiz:\n"
        f"{prompt}\n\n"
        "🤖 AI rasm tayyorlash qismiga "
        "yuborilmoqda..."
    )

    # ==================================================
    # BU YERDA AI API ULANADI
    # ==================================================

    if image_file_id:

        await message.answer(
            "📸 Siz rasm ham yuborgansiz.\n\n"
            "Hozir AI API ulanishini qo‘shish "
            "kerak. Shundan keyin bot rasmni "
            "avtomatik tahrir qilib qaytaradi."
        )

    else:

        await message.answer(
            "🎨 Siz yangi rasm yaratishni "
            "so‘radingiz.\n\n"
            "Hozir AI API ulanishini qo‘shish "
            "kerak. Shundan keyin bot tayyor "
            "rasmni shu yerga yuboradi."
        )

    await state.clear()

    await message.answer(
        "👇 Asosiy menyu:",
        reply_markup=main_menu()
    )


# ==================================================
# 12. PROYEKTLAR
# ==================================================

@dp.callback_query(F.data == "projects")
async def projects(callback: CallbackQuery):

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="➕ Yangi proyekt",
                    callback_data="logo"
                )
            ],
            [
                InlineKeyboardButton(
                    text="🔙 Orqaga",
                    callback_data="back"
                )
            ]
        ]
    )

    await callback.message.edit_text(
        "📁 PROYEKTLAR\n\n"
        "Bu yerda keyinchalik yaratgan "
        "rasmlaringiz saqlanadi.",
        reply_markup=keyboard
    )

    await callback.answer()


# ==================================================
# 13. ORQAGA
# ==================================================

@dp.callback_query(F.data == "back")
async def back(
    callback: CallbackQuery,
    state: FSMContext
):

    await state.clear()

    await callback.message.edit_text(
        "👋 Creative AI\n\n"
        "Nima qilmoqchisiz?",
        reply_markup=main_menu()
    )

    await callback.answer()


# ==================================================
# 14. BOTNI ISHGA TUSHIRISH
# ==================================================

async def main():

    print("----------------------------------")
    print("🤖 CREATIVE AI BOT")
    print("----------------------------------")
    print("Bot ishlayapti...")
    print("Telegramdan /start yuboring.")
    print("----------------------------------")

    await dp.start_polling(bot)


# ==================================================
# 15. START
# ==================================================

if __name__ == "__main__":

    asyncio.run(main())
