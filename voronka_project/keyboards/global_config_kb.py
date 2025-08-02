from aiogram import Bot, types, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import ReplyKeyboardBuilder, InlineKeyboardBuilder

router = Router()


# --- States for Application Form ---
class Form(StatesGroup):
    name = State()
    business = State()
    contact_method = State()
    contact_info = State()
    interest = State()


# --- Main Menu ---
@router.message(Command("start", "menu"))
async def show_main_menu(message: types.Message):
    builder = ReplyKeyboardBuilder()
    buttons = [
        "📦 Что мы делаем",
        "💬 Как это работает",
        "💰 Тарифы",
        "❓ Частые вопросы",
        "📝 Оставить заявку"
    ]
    for button in buttons:
        builder.add(KeyboardButton(text=button))
    builder.adjust(2)
    await message.answer(
        "Выберите интересующий раздел:",
        reply_markup=builder.as_markup(resize_keyboard=True)
    )


# --- Section Handlers ---
@router.message(lambda message: message.text == "📦 Что мы делаем")
async def what_we_do(message: types.Message):
    text = """📦 Что мы делаем
(Your full text here...)"""

    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(
        text="Оставить заявку",
        callback_data="leave_request")
    )
    await message.answer(text, reply_markup=builder.as_markup())


@router.message(lambda message: message.text == "💬 Как это работает")
async def how_it_works(message: types.Message):
    text = """💬 Как это работает
(Your full text here...)"""

    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(
        text="Оставить заявку",
        callback_data="leave_request")
    )
    await message.answer(text, reply_markup=builder.as_markup())


# --- Application Form Flow ---
@router.message(lambda message: message.text == "📝 Оставить заявку")
async def start_application(message: types.Message, state: FSMContext):
    await state.set_state(Form.name)
    await message.answer(
        "🤖 Здравствуйте.\nЧтобы предложить вам решение, нужно уточнить несколько вещей.\n\n1. Как вас зовут?",
        reply_markup=types.ReplyKeyboardRemove()
    )


@router.message(Form.name)
async def process_name(message: types.Message, state: FSMContext):
    await state.update_data(name=message.text)
    await state.set_state(Form.business)
    await message.answer(f"Принято, {message.text}.\n\n2. Чем занимается ваш бизнес?\n(Опишите в 1-2 предложениях)")


@router.message(Form.business)
async def process_business(message: types.Message, state: FSMContext):
    await state.update_data(business=message.text)
    await state.set_state(Form.contact_method)

    builder = ReplyKeyboardBuilder()
    for method in ["Telegram", "Телефон", "Email"]:
        builder.add(KeyboardButton(text=method))
    builder.adjust(2)

    await message.answer(
        "3. Как с вами связаться?",
        reply_markup=builder.as_markup(resize_keyboard=True)
    )


@router.message(Form.contact_method)
async def process_contact_method(message: types.Message, state: FSMContext):
    if message.text not in ["Telegram", "Телефон", "Email"]:
        await message.answer("Пожалуйста, выберите вариант из клавиатуры")
        return

    await state.update_data(contact_method=message.text)
    await state.set_state(Form.contact_info)
    await message.answer(
        f"Хорошо, {message.text}.\nТеперь введите ваш контакт:",
        reply_markup=types.ReplyKeyboardRemove()
    )


@router.message(Form.contact_info)
async def process_contact_info(message: types.Message, state: FSMContext):
    await state.update_data(contact_info=message.text)
    await state.set_state(Form.interest)

    builder = ReplyKeyboardBuilder()
    for option in ["Только автопостинг", "Только бот", "Полное решение", "Пока изучаю"]:
        builder.add(KeyboardButton(text=option))
    builder.adjust(2)

    await message.answer(
        "4. Что вас интересует?",
        reply_markup=builder.as_markup(resize_keyboard=True)
    )


@router.message(Form.interest)
async def process_interest(message: types.Message, state: FSMContext, bot: Bot):
    if message.text not in ["Только автопостинг", "Только бот", "Полное решение", "Пока изучаю"]:
        await message.answer("Пожалуйста, выберите вариант из клавиатуры")
        return

    data = await state.update_data(interest=message.text)
    await state.clear()

    # Send to admin (replace ADMIN_ID with actual ID)
    await bot.send_message(
        chat_id=,
        text=f"📝 Новая заявка:\n\n"
             f"Имя: {data['name']}\n"
             f"Бизнес: {data['business']}\n"
             f"Способ связи: {data['contact_method']}\n"
             f"Контакт: {data['contact_info']}\n"
             f"Интерес: {data['interest']}"
    )

    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(
        text="Примеры наших постов",
        url="https://example.com/posts")
    )

    await message.answer(
        "✅ Заявка получена. Мы свяжемся с вами в течение рабочего дня.\n"
        "Если нужно быстрее — напишите @your_contact",
        reply_markup=builder.as_markup()
    )
    await show_main_menu(message)


# --- Callback Handlers ---
@router.callback_query(lambda c: c.data == "leave_request")
async def handle_leave_request(callback: types.CallbackQuery):
    await callback.message.answer(
        "Чтобы оставить заявку, нажмите кнопку '📝 Оставить заявку' в главном меню"
    )
    await callback.answer()