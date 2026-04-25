
from aiogram import Bot, F, Router
from aiogram.types import CallbackQuery
from sqlalchemy.ext.asyncio import AsyncSession

from bot.config import settings
from bot.keyboards.admin import get_reschedule_keyboard
from bot.services.application import ApplicationService
from bot.services.admin import AdminService
from bot.utils.timezone import format_datetime_samara

router = Router()


@router.callback_query(F.data.startswith("confirm_appointment:"))
async def confirm_appointment(
    callback: CallbackQuery, session: AsyncSession, bot: Bot
) -> None:
    app_id = int(callback.data.split(":")[1])
    app_service = ApplicationService(session)
    admin_service = AdminService(session)

    application = await app_service.repository.get_by_id_with_user(app_id)

    if not application:
        await callback.answer("Заявка не найдена", show_alert=True)
        return

    admin_phone = await admin_service.get_admin_phone()
    await app_service.confirm_appointment(app_id)
    final_message = (
        f"✅ ВЫ ЗАПИСАНЫ!\n\n"
    )
    
    if admin_phone:
        final_message += f"📞 Телефон администратора: {admin_phone}\n\n"
    else:
        final_message += f"📞 Телефон администратора: не указан\n\n"
    
    final_message += (
        f"📍 Адрес салона: {settings.salon_address}\n"
        f"✨ Ждем вас!"
    )

    await callback.message.edit_text(final_message)

    for admin_id in settings.admin_id_list:
        try:
            await bot.send_message(
                chat_id=admin_id,
                text=f"✅ Клиент подтвердил запись\n\n"
                f"Заявка #{application.id}\n"
                f"Имя: {application.name}\n"
                f"Телефон: {application.phone}"
            )
        except Exception:
            pass

    await callback.answer()


@router.callback_query(F.data.startswith("decline_appointment:"))
async def decline_appointment(
    callback: CallbackQuery, session: AsyncSession, bot: Bot
) -> None:
    app_id = int(callback.data.split(":")[1])
    app_service = ApplicationService(session)

    application = await app_service.get_application_with_photos(app_id)

    if not application:
        await callback.answer("Заявка не найдена", show_alert=True)
        return

    await callback.message.edit_text(
        "❌ Предложение отклонено.\n\n"
        "Администратор свяжется с вами для согласования другого времени."
    )

    for admin_id in settings.admin_id_list:
        try:
            await bot.send_message(
                chat_id=admin_id,
                text=f"❌ Клиент отклонил предложение\n\n"
                f"Заявка #{application.id}\n"
                f"Имя: {application.name}\n"
                f"Телефон: {application.phone}\n\n"
                f"Предложите новое время:",
                reply_markup=get_reschedule_keyboard(application.id)
            )
        except Exception:
            pass

    await callback.answer()