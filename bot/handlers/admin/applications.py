
from aiogram import Bot, F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, InputMediaPhoto, Message
from sqlalchemy.ext.asyncio import AsyncSession
import math

from bot.config import settings
from bot.keyboards.admin import (
    get_application_action_keyboard,
    get_applications_list_keyboard,
    get_appointment_confirmation_keyboard,
    get_cancel_confirm_keyboard,
    get_approve_confirmation_keyboard,
    get_admin_phone_keyboard
)
from bot.services.application import ApplicationService
from bot.services.admin import AdminService
from bot.states.admin import AdminScheduleStates, AdminCancelStates, AdminApproveStates
from bot.utils.datetime_utils import parse_datetime
from bot.utils.timezone import parse_datetime_samara, format_datetime_samara

router = Router()
APPS_PER_PAGE = 10


@router.message(F.text == "📋 Все заявки")
async def show_applications(message: Message, session: AsyncSession, state: FSMContext) -> None:
    app_service = ApplicationService(session)
    
    pending = await app_service.get_pending_applications(limit=100)
    confirmed = await app_service.get_confirmed_applications(limit=100)
    
    all_apps = pending + confirmed
    all_apps.sort(key=lambda x: x.created_at, reverse=True)
    
    if not all_apps:
        await message.answer("📋 Нет заявок.")
        return
    
    app_ids = [app.id for app in all_apps]
    await state.update_data(all_applications=app_ids)
    
    total_pages = math.ceil(len(all_apps) / APPS_PER_PAGE)
    page_apps = all_apps[:APPS_PER_PAGE]
    
    await message.answer(
        f"📋 ВСЕ ЗАЯВКИ (Самара)\n\n"
        f"Всего: {len(all_apps)} | ⏳ {len(pending)} | ✅ {len(confirmed)}\n"
        f"Страница 1/{total_pages}\n\n"
        f"👇 Нажми на заявку для просмотра:",
        reply_markup=get_applications_list_keyboard(page_apps, 1, total_pages)
    )


@router.callback_query(F.data.startswith("apps_page:"))
async def change_apps_page(callback: CallbackQuery, session: AsyncSession, state: FSMContext) -> None:
    page = int(callback.data.split(":")[1])
    
    app_service = ApplicationService(session)
    
    pending = await app_service.get_pending_applications(limit=100)
    confirmed = await app_service.get_confirmed_applications(limit=100)
    
    all_apps = pending + confirmed
    all_apps.sort(key=lambda x: x.created_at, reverse=True)
    
    total_pages = math.ceil(len(all_apps) / APPS_PER_PAGE)
    start_idx = (page - 1) * APPS_PER_PAGE
    end_idx = start_idx + APPS_PER_PAGE
    page_apps = all_apps[start_idx:end_idx]
    
    await callback.message.edit_text(
        f"📋 ВСЕ ЗАЯВКИ (Самара)\n\n"
        f"Всего: {len(all_apps)} | ⏳ {len(pending)} | ✅ {len(confirmed)}\n"
        f"Страница {page}/{total_pages}\n\n"
        f"👇 Нажми на заявку для просмотра:",
        reply_markup=get_applications_list_keyboard(page_apps, page, total_pages)
    )
    await callback.answer()


@router.callback_query(F.data.startswith("view_app:"))
async def view_application(callback: CallbackQuery, session: AsyncSession) -> None:
    app_id = int(callback.data.split(":")[1])
    app_service = ApplicationService(session)
    application = await app_service.get_application_with_photos(app_id)

    if not application:
        await callback.answer("Заявка не найдена", show_alert=True)
        return

    formatted = app_service.format_application_for_admin(application)

    if application.photos:
        await callback.message.delete()
        
        media = [
            InputMediaPhoto(
                media=application.photos[0].file_id,
                caption=formatted if i == 0 else None,
            )
            if i == 0
            else InputMediaPhoto(media=photo.file_id)
            for i, photo in enumerate(application.photos)
        ]
        await callback.message.answer_media_group(media=media)
        await callback.message.answer(
            "📋 ДЕЙСТВИЯ С ЗАЯВКОЙ:",
            reply_markup=get_application_action_keyboard(application.id)
        )
    else:
        await callback.message.edit_text(
            f"{formatted}\n\n📋 ДЕЙСТВИЯ С ЗАЯВКОЙ:",
            reply_markup=get_application_action_keyboard(application.id)
        )

    await callback.answer()


@router.callback_query(F.data == "back_to_applications")
async def back_to_applications(callback: CallbackQuery, session: AsyncSession) -> None:
    app_service = ApplicationService(session)
    
    pending = await app_service.get_pending_applications(limit=100)
    confirmed = await app_service.get_confirmed_applications(limit=100)
    
    all_apps = pending + confirmed
    all_apps.sort(key=lambda x: x.created_at, reverse=True)
    
    total_pages = math.ceil(len(all_apps) / APPS_PER_PAGE)
    page_apps = all_apps[:APPS_PER_PAGE]
    
    await callback.message.delete()
    await callback.message.answer(
        f"📋 ВСЕ ЗАЯВКИ (Самара)\n\n"
        f"Всего: {len(all_apps)} | ⏳ {len(pending)} | ✅ {len(confirmed)}\n"
        f"Страница 1/{total_pages}\n\n"
        f"👇 Нажми на заявку для просмотра:",
        reply_markup=get_applications_list_keyboard(page_apps, 1, total_pages)
    )
    await callback.answer()


@router.callback_query(F.data.startswith("review:"))
async def start_review_application(
    callback: CallbackQuery,
    state: FSMContext
):
    app_id = int(callback.data.split(":")[1])
    
    await state.update_data(application_id=app_id)
    await state.set_state(AdminApproveStates.waiting_for_review)
    
    await callback.message.delete()
    
    await callback.message.answer(
        f"📝 Рассмотрение заявки #{app_id}\n\n"
        "Напишите комментарий с указанием даты, времени и примерной цены.\n\n"
        "Пример:\n"
        "Дата: 25.03.2026\n"
        "Время: 15:30\n"
        "Цена: 2500 руб\n"
        "Комментарий: Ждем вас в салоне"
    )
    await callback.answer()


@router.message(AdminApproveStates.waiting_for_review)
async def process_review_comment(
    message: Message,
    state: FSMContext,
    session: AsyncSession,
    bot: Bot
):
    review_text = message.text.strip()
    
    data = await state.get_data()
    app_id = data.get("application_id")
    
    app_service = ApplicationService(session)
    application = await app_service.repository.get_by_id_with_user(app_id)
    
    if not application:
        await message.answer("❌ Заявка не найдена.")
        await state.clear()
        return
    
    user_telegram_id = application.user.telegram_id
    client_message = (
        f"📝 НОВОЕ ПРЕДЛОЖЕНИЕ ПО ВАШЕЙ ЗАЯВКЕ\n\n"
        f"👤 Имя: {application.name}\n"
        f"📞 Телефон: {application.phone}\n\n"
        f"📌 Комментарий администратора:\n{review_text}\n\n"
        f"Вас устраивает это предложение?"
    )
    
    try:
        await bot.send_message(
            chat_id=user_telegram_id,
            text=client_message,
            reply_markup=get_appointment_confirmation_keyboard(app_id)
        )
        
        await message.answer(
            f"✅ Предложение отправлено клиенту!\n\n"
            f"Заявка #{app_id}\n"
            f"Текст:\n{review_text}"
        )
    except Exception as e:
        await message.answer(f"❌ Ошибка отправки клиенту: {e}")
    
    await state.clear()


@router.callback_query(F.data.startswith("reschedule:"))
async def start_reschedule(callback: CallbackQuery, state: FSMContext) -> None:
    app_id = int(callback.data.split(":")[1])
    await state.update_data(application_id=app_id)
    await state.set_state(AdminScheduleStates.waiting_for_reschedule)
    
    await callback.message.edit_text(
        f"🔄 Перенос записи для заявки #{app_id}\n\n"
        "Напишите новый комментарий с датой и временем:\n\n"
        "Пример:\n"
        "Дата: 26.03.2026\n"
        "Время: 16:00\n"
        "Цена: 2500 руб"
    )
    await callback.answer()


@router.message(AdminScheduleStates.waiting_for_reschedule)
async def process_reschedule(
    message: Message,
    state: FSMContext,
    session: AsyncSession,
    bot: Bot
):
    new_proposal = message.text.strip()
    
    data = await state.get_data()
    app_id = data.get("application_id")
    
    app_service = ApplicationService(session)
    application = await app_service.repository.get_by_id_with_user(app_id)
    
    if not application:
        await message.answer("❌ Заявка не найдена.")
        await state.clear()
        return
    
    user_telegram_id = application.user.telegram_id
    
    client_message = (
        f"🔄 НОВОЕ ПРЕДЛОЖЕНИЕ ПО ВАШЕЙ ЗАЯВКЕ\n\n"
        f"👤 Имя: {application.name}\n"
        f"📞 Телефон: {application.phone}\n\n"
        f"📌 Обновленный комментарий:\n{new_proposal}\n\n"
        f"Вас устраивает это предложение?"
    )
    
    try:
        await bot.send_message(
            chat_id=user_telegram_id,
            text=client_message,
            reply_markup=get_appointment_confirmation_keyboard(app_id)
        )
        
        await message.answer(
            f"✅ Новое предложение отправлено клиенту!\n\n"
            f"Заявка #{app_id}\n"
            f"Текст:\n{new_proposal}"
        )
    except Exception as e:
        await message.answer(f"❌ Ошибка отправки клиенту: {e}")
    
    await state.clear()


@router.callback_query(F.data.startswith("admin_cancel:"))
async def start_cancel_application(
    callback: CallbackQuery,
    state: FSMContext
):
    app_id = int(callback.data.split(":")[1])

    await state.update_data(application_id=app_id)
    await state.set_state(AdminCancelStates.waiting_for_reason)

    await callback.message.delete()

    await callback.message.answer(
        f"❌ Отмена заявки #{app_id}\n\n"
        "Напишите причину отмены:"
    )

    await callback.answer()


@router.message(AdminCancelStates.waiting_for_reason)
async def process_cancel_reason(
    message: Message,
    state: FSMContext
):
    reason = message.text
    data = await state.get_data()
    app_id = data.get("application_id")

    await state.update_data(cancel_reason=reason)
    await state.set_state(AdminCancelStates.confirm_cancel)

    await message.answer(
        f"⚠️ Подтвердите отмену заявки #{app_id}\n\n"
        f"Причина:\n{reason}",
        reply_markup=get_cancel_confirm_keyboard(app_id)
    )


@router.callback_query(F.data.startswith("confirm_cancel:"))
async def confirm_cancel_application(
    callback: CallbackQuery,
    state: FSMContext,
    session: AsyncSession,
    bot: Bot
):
    app_id = int(callback.data.split(":")[1])

    data = await state.get_data()
    reason = data.get("cancel_reason")

    app_service = ApplicationService(session)
    application = await app_service.repository.get_by_id_with_user(app_id)

    if not application:
        await callback.answer("Заявка не найдена", show_alert=True)
        await state.clear()
        return

    user_telegram_id = application.user.telegram_id

    await app_service.cancel_application(app_id)

    if user_telegram_id:
        try:
            await bot.send_message(
                chat_id=user_telegram_id,
                text=f"❌ Ваша запись отменена администратором.\n\nПричина:\n{reason}"
            )
        except Exception:
            pass

    await callback.message.delete()

    await callback.message.answer(
        f"✅ Заявка #{app_id} отменена\n\nПричина:\n{reason}"
    )

    await state.clear()
    await callback.answer()


@router.callback_query(F.data.startswith("abort_cancel:"))
async def abort_cancel(callback: CallbackQuery, state: FSMContext):
    app_id = int(callback.data.split(":")[1])
    await state.clear()

    await callback.message.edit_text(
        f"👍 Отмена заявки #{app_id} прервана."
    )

    await callback.answer()


@router.callback_query(F.data.startswith("admin_phone:"))
async def set_admin_phone(callback: CallbackQuery, session: AsyncSession, state: FSMContext):
    admin_service = AdminService(session)
    phone = callback.data.split(":")[1]
    
    await admin_service.set_admin_phone(callback.from_user.id, phone)
    
    await callback.answer("✅ Номер телефона сохранен", show_alert=True)
    await callback.message.delete()