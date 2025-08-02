from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, WebAppInfo
from aiogram.utils.keyboard import InlineKeyboardBuilder


def contact_info_kb():
    inline_kb_list = [
        [InlineKeyboardButton(text='Аккаунт в телеграмме', url='https://t.me/damnboidanila')],
        [InlineKeyboardButton(text='Аккаунт в вк', url='https://vk.com/damnboidanila')]
    ]
    return InlineKeyboardMarkup(inline_keyboard=inline_kb_list)