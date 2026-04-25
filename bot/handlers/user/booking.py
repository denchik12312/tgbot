
from aiogram import Bot, F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Contact, InputMediaPhoto, Message, ReplyKeyboardRemove
from sqlalchemy.ext.asyncio import AsyncSession

from bot.config import settings
from bot.keyboards.user import (
    get_booking_confirmation_keyboard,
    get_cancel_application_button,
    get_cancel_confirmation_keyboard,
    get_contact_request_keyboard,
    get_user_main_keyboard
)
from bot.models.application import ApplicationStatus
from bot.services.application import ApplicationService
from bot.services.user import UserService
from bot.states.booking import BookingStates
from bot.utils.phone import normalize_phone
from bot.services.phone_validator import PhoneValidator

router = Router()


@router.message(F.text == "📝 Записаться")
async def start_booking(
    message: Message, state: FSMContext, session: AsyncSession
) -> None:
    user_service = UserService(session)
    app_service = ApplicationService(session)

    user = await user_service.get_or_create_user(message.from_user.id)
    active_app = await app_service.get_user_active_application(user.id)

    if active_app:
        status_text = "ожидает подтверждения" if active_app.status == ApplicationStatus.PENDING else "подтверждена"
        await message.answer(
            f"У вас уже есть активная заявка (статус: {status_text}).\n\n"
            "Вы можете отменить её и создать новую.",
            reply_markup=get_cancel_application_button(),
        )
        return

    await state.set_state(BookingStates.waiting_for_name)
    await message.answer("📝 Как вас зовут?")


@router.message(BookingStates.waiting_for_name)
async def process_name(message: Message, state: FSMContext) -> None:
    
    if not message.text or len(message.text.strip()) < 2:
        await message.answer("Пожалуйста, введите корректное имя.")
        return

    await state.update_data(name=message.text.strip())
    await state.set_state(BookingStates.waiting_for_phone)

    await message.answer(
        "📱 Отправьте ваш номер телефона.\n\n"
        "Можно:\n"
        "• написать номер вручную\n"
        "• отправить контакт кнопкой ниже 👇",
        reply_markup=get_contact_request_keyboard()
    )


@router.message(BookingStates.waiting_for_phone, F.contact)
async def process_contact(message: Message, state: FSMContext) -> None:
    contact: Contact = message.contact

    is_valid, formatted_phone, error = PhoneValidator.validate_and_format(contact.phone_number)

    if not is_valid:
        await message.answer(
            "❌ Не удалось обработать номер телефона. Попробуйте ввести вручную.",
            reply_markup=ReplyKeyboardRemove()
        )
        return

    await state.update_data(phone=formatted_phone)
    await state.set_state(BookingStates.waiting_for_comment)

    await message.answer(
        "💬 Напишите какая услуга вас интересует, удобное время и любые комментарии.\n\n"
        "Вы также можете прикрепить фото желаемого дизайна (можно несколько).\n"
        "Сначала отправьте текст, затем фото.",
        reply_markup=ReplyKeyboardRemove()
    )


@router.message(BookingStates.waiting_for_phone, F.text)
async def process_phone_text(message: Message, state: FSMContext) -> None:
    is_valid, formatted_phone, error = PhoneValidator.validate_and_format(message.text)

    if not is_valid:
        await message.answer(error)
        return

    await state.update_data(phone=formatted_phone)
    await state.set_state(BookingStates.waiting_for_comment)

    await message.answer(
        "💬 Напишите какая услуга вас интересует, удобное время и любые комментарии.\n\n"
        "Вы также можете прикрепить фото желаемого дизайна (можно несколько).\n"
        "Сначала отправьте текст, затем фото.",
        reply_markup=ReplyKeyboardRemove()
    )


@router.message(BookingStates.waiting_for_comment, F.text)
async def process_comment(message: Message, state: FSMContext) -> None:
    await state.update_data(comment=message.text, photo_file_ids=[])
    await state.set_state(BookingStates.waiting_for_photos)
    await message.answer(
        "📸 Теперь можете отправить фото (одно или несколько).\n\n"
        "Когда закончите, нажмите кнопку ниже.",
        reply_markup=get_booking_confirmation_keyboard(),
    )


@router.message(BookingStates.waiting_for_photos, F.photo)
async def process_single_photo(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    photo_file_ids = data.get("photo_file_ids", [])
    photo_file_ids.append(message.photo[-1].file_id)
    await state.update_data(photo_file_ids=photo_file_ids)
    await message.answer(
        f"✅ Фото добавлено (всего: {len(photo_file_ids)})\n\n"
        "Можете отправить ещё или завершить запись."
    )


@router.message(BookingStates.waiting_for_photos, F.media_group_id)
async def process_media_group(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    photo_file_ids = data.get("photo_file_ids", [])

    if message.photo:
        photo_file_ids.append(message.photo[-1].file_id)
        await state.update_data(photo_file_ids=photo_file_ids)


@router.callback_query(F.data == "booking_confirm", BookingStates.waiting_for_photos)
async def confirm_booking(
    callback: CallbackQuery, state: FSMContext, session: AsyncSession, bot: Bot
) -> None:
    data = await state.get_data()
    user_service = UserService(session)
    app_service = ApplicationService(session)

    user = await user_service.get_or_create_user(callback.from_user.id)

    name = data.get("name")
    phone = data.get("phone")
    comment = data.get("comment")
    photo_file_ids = data.get("photo_file_ids", [])

    application = await app_service.create_application(
        user_id=user.id,
        name=name,
        phone=phone,
        comment=comment,
        photo_file_ids=photo_file_ids,
    )

    summary = app_service.format_application_summary(application, len(photo_file_ids))
    await callback.message.edit_text(
        f"{summary}\n\n✅ Заявка отправлена!\n"
        "Ожидайте подтверждения от администратора."
    )

    await callback.message.answer(
        "Вы можете вернуться в главное меню:",
        reply_markup=get_user_main_keyboard()
    )

    admin_message = (
        f"🔔 Новая заявка #{application.id}\n\n"
        f"Имя: {application.name}\n"
        f"Телефон: {application.phone}\n"
    )
    if application.comment:
        admin_message += f"Комментарий: {application.comment}\n"

    from bot.keyboards.admin import get_application_action_keyboard

    for admin_id in settings.admin_id_list:
        try:
            if photo_file_ids:
                media = [
                    InputMediaPhoto(
                        media=photo_file_ids[0],
                        caption=admin_message if i == 0 else None,
                    )
                    if i == 0
                    else InputMediaPhoto(media=file_id)
                    for i, file_id in enumerate(photo_file_ids)
                ]
                await bot.send_media_group(chat_id=admin_id, media=media)
                await bot.send_message(
                    chat_id=admin_id,
                    text="Действия:",
                    reply_markup=get_application_action_keyboard(application.id),
                )
            else:
                await bot.send_message(
                    chat_id=admin_id,
                    text=admin_message,
                    reply_markup=get_application_action_keyboard(application.id),
                )
        except Exception as e:
            print(f"Failed to notify admin {admin_id}: {e}")

    await state.clear()
    await callback.answer()


@router.callback_query(F.data == "booking_cancel")
async def cancel_booking(callback: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    await callback.message.edit_text("❌ Запись отменена.")
    await callback.message.answer(
        "Главное меню:",
        reply_markup=get_user_main_keyboard()
    )
    await callback.answer()


@router.callback_query(F.data == "request_cancel_application")
async def request_cancel_application(callback: CallbackQuery) -> None:
    await callback.message.answer(
        "⚠️ Вы уверены что хотите отменить запись?",
        reply_markup=get_cancel_confirmation_keyboard(),
    )
    await callback.answer()


@router.callback_query(F.data == "cancel_application_yes")
async def cancel_application_yes(
    callback: CallbackQuery, session: AsyncSession, bot: Bot
) -> None:
    user_service = UserService(session)
    app_service = ApplicationService(session)

    user = await user_service.get_or_create_user(callback.from_user.id)
    active_app = await app_service.get_user_active_application(user.id)

    if not active_app:
        await callback.message.answer("У вас нет активных заявок.")
        await callback.answer()
        return

    await app_service.cancel_application(active_app.id)
    await callback.message.answer("✅ Ваша запись отменена.")
    
    await callback.message.answer(
        "Главное меню:",
        reply_markup=get_user_main_keyboard()
    )

    for admin_id in settings.admin_id_list:
        try:
            await bot.send_message(
                chat_id=admin_id,
                text=f"🔔 Клиент отменил запись\n\n"
                f"Заявка #{active_app.id}\n"
                f"Имя: {active_app.name}\n"
                f"Телефон: {active_app.phone}",
            )
        except Exception as e:
            print(f"Failed to notify admin {admin_id}: {e}")

    await callback.answer()


@router.callback_query(F.data == "cancel_application_no")
async def cancel_application_no(callback: CallbackQuery) -> None:
    await callback.message.edit_text("Отмена записи отменена.")
    await callback.answer()