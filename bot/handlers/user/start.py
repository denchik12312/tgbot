
from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.types import Message
from sqlalchemy.ext.asyncio import AsyncSession

from bot.config import settings
from bot.keyboards.user import get_user_main_keyboard
from bot.services.user import UserService

router = Router()


@router.message(CommandStart())
async def cmd_start(message: Message, session: AsyncSession) -> None:
    user_service = UserService(session)
    await user_service.get_or_create_user(message.from_user.id)

    is_admin = message.from_user.id in settings.admin_id_list

    if is_admin:
        from bot.keyboards.admin import get_admin_main_keyboard

        greeting = (
            f"👋 Здравствуйте, {message.from_user.first_name}!\n\n"
            "🔧 Админ-панель активирована.\n\n"
            "Выберите действие:"
        )
        await message.answer(greeting, reply_markup=get_admin_main_keyboard())
    else:
        greeting = (
            f"👋 Здравствуйте, {message.from_user.first_name}!\n\n"
            "💅 Добро пожаловать в наш салон маникюра!\n\n"
            "Выберите интересующий раздел:"
        )
        await message.answer(greeting, reply_markup=get_user_main_keyboard())
