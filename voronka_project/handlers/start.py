from aiogram import Router, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message
from keyboards.all_kb import main_kb, create_spec_kb
from keyboards.inline_kb import contact_info_kb

start_router = Router()


@start_router.message(CommandStart())
async def cmd_start(message: Message):
    await message.answer("Добрый день! Меня зовут Воронка Бот! Чем могу быть полезен?",
                         reply_markup=main_kb(message.from_user.id))


@start_router.message(Command('Привет'))
async def cmd_start(message: Message):
    await message.answer("Добрый день! Меня зовут Воронка Бот! Чем могу быть полезен?",
                         reply_markup=create_spec_kb())


@start_router.message(F.text == '📖 Контакты для связи')
async def get_inline_btn_link(message:Message):
    await message.answer("Предоставляю контактную информацию администраторов:",reply_markup=contact_info_kb())

@start_router.message(F.text == '📦 Что мы делаем')
async def get_market_solution(message: Message):
    await message.answer("")