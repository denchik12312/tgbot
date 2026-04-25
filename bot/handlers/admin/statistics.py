
from aiogram import F, Router
from aiogram.types import Message
from sqlalchemy.ext.asyncio import AsyncSession

from bot.services.application import ApplicationService
from bot.services.user import UserService

router = Router()


@router.message(F.text == "📊 Статистика")
async def show_statistics(message: Message, session: AsyncSession) -> None:
    user_service = UserService(session)
    app_service = ApplicationService(session)

    total_users = await user_service.count_unique_users()
    total_applications = await app_service.count_all_applications()
    night_applications = await app_service.count_night_applications()

    stats_text = (
        "📊 Статистика:\n\n"
        f"👥 Всего уникальных пользователей: {total_users}\n"
        f"📋 Всего заявок: {total_applications}\n"
        f"🌙 Заявок с 22:00 до 06:00: {night_applications}"
    )

    await message.answer(stats_text)
