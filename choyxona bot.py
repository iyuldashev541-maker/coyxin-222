import asyncio
import logging
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from aiogram.filters import Command
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext

BOT_TOKEN = "7933627272:AAEFM5erZHJswGZd_9wJjuOUUoPWZL_rDV0"
ADMIN_ID = 7314641258

logging.basicConfig(level=logging.INFO)

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# ================= FSM =================
class TaomQoshish(StatesGroup):
    nomi = State()
    narxi = State()
    rasmi = State()
    kategoriya = State()  # Milliy, Turk, Ichimlik

# ================= Ma'lumotlar =================
milliy_taomlar = []
turk_taomlar = []
ichimliklar = []
foydalanuvchilar = set()

# ================= Klaviaturalar =================
def admin_kb():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="➕ Milliy taom qo'shish"), KeyboardButton(text="➕ Turk taom qo'shish")],
            [KeyboardButton(text="➕ Ichimlik qo'shish"), KeyboardButton(text="📊 Statistika")]
        ],
        resize_keyboard=True
    )

def user_kb():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🍽 Milliy taomlar"), KeyboardButton(text="🍛 Turk taomlari")],
            [KeyboardButton(text="🥤 Ichimliklar")]
        ],
        resize_keyboard=True
    )

def is_admin(user_id):
    return user_id == ADMIN_ID

# ================= START =================
@dp.message(Command("start"))
async def start_handler(message: Message):
    foydalanuvchilar.add(message.from_user.id)
    if is_admin(message.from_user.id):
        await message.answer("Admin panelga xush kelibsiz", reply_markup=admin_kb())
    else:
        await message.answer("Xush kelibsiz! Menyudan tanlang:", reply_markup=user_kb())

# ================= STAT =================
@dp.message(F.text == "📊 Statistika")
async def stat_handler(message: Message):
    if not is_admin(message.from_user.id):
        return
    await message.answer(
        f"Foydalanuvchilar: {len(foydalanuvchilar)}\n"
        f"Milliy taomlar: {len(milliy_taomlar)}\n"
        f"Turk taomlari: {len(turk_taomlar)}\n"
        f"Ichimliklar: {len(ichimliklar)}"
    )

# ================= TAOM/ICHIMLIK QO‘SHISH =================
@dp.message(F.text.in_({"➕ Milliy taom qo'shish", "➕ Turk taom qo'shish", "➕ Ichimlik qo'shish"}))
async def taom_start(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    mapping = {
        "➕ Milliy taom qo'shish": "milliy",
        "➕ Turk taom qo'shish": "turk",
        "➕ Ichimlik qo'shish": "ichimlik"
    }
    await state.update_data(kategoriya=mapping[message.text])
    await message.answer("Nomi nima?")
    await state.set_state(TaomQoshish.nomi)

@dp.message(TaomQoshish.nomi)
async def taom_nomi(message: Message, state: FSMContext):
    await state.update_data(nomi=message.text)
    await message.answer("Narxini kiriting:")
    await state.set_state(TaomQoshish.narxi)

@dp.message(TaomQoshish.narxi)
async def taom_narxi(message: Message, state: FSMContext):
    await state.update_data(narxi=message.text)
    await message.answer("Rasm yuboring:")
    await state.set_state(TaomQoshish.rasmi)

@dp.message(TaomQoshish.rasmi)
async def taom_rasm(message: Message, state: FSMContext):
    if not message.photo:
        await message.answer("Iltimos rasm yuboring.")
        return

    data = await state.get_data()
    nomi = data["nomi"]
    narxi = data["narxi"]
    kategoriya = data["kategoriya"]
    rasm = message.photo[-1].file_id

    entry = {"nomi": nomi, "narxi": narxi, "rasm": rasm}

    if kategoriya == "milliy":
        milliy_taomlar.append(entry)
    elif kategoriya == "turk":
        turk_taomlar.append(entry)
    elif kategoriya == "ichimlik":
        ichimliklar.append(entry)

    await message.answer(f"{kategoriya.title()} qo'shildi ✅")
    await state.clear()

# ================= FOYDALANUVCHI MENYU =================
async def show_category(message: Message, category: str):
    data_list = {
        "milliy": milliy_taomlar,
        "turk": turk_taomlar,
        "ichimlik": ichimliklar
    }.get(category, [])

    if not data_list:
        await message.answer("Hozircha hech narsa yo'q 😔")
        return

    for i, item in enumerate(data_list, 1):
        await message.answer_photo(
            photo=item["rasm"],
            caption=f"{i}. {item['nomi']}\nNarxi: {item['narxi']} so'm"
        )

@dp.message(F.text == "🍽 Milliy taomlar")
async def show_milliy(message: Message):
    await show_category(message, "milliy")

@dp.message(F.text == "🍛 Turk taomlari")
async def show_turk(message: Message):
    await show_category(message, "turk")

@dp.message(F.text == "🥤 Ichimliklar")
async def show_ichimlik(message: Message):
    await show_category(message, "ichimlik")

# ================= RUN =================
async def main():
    print("Bot ishladi 🚀")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())

