
from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery
from sqlalchemy.ext.asyncio import AsyncSession

from bot.keyboards.admin import get_admin_phone_keyboard
from bot.services.admin import AdminService
from bot.states.admin import AdminSettingsStates

router = Router()


@router.message(F.text == "⚙️ Настройки")
async def settings_menu(message: Message, session: AsyncSession) -> None:
    admin_service = AdminService(session)
    phone = await admin_service.get_admin_phone()
    
    text = "⚙️ НАСТРОЙКИ АДМИНИСТРАТОРА\n\n"
    text += f"📱 Ваш телефон: {phone or 'не указан'}\n\n"
    text += "Выберите действие:"
    
    await message.answer(text, reply_markup=get_admin_phone_keyboard())


@router.callback_query(F.data == "set_admin_phone")
async def set_admin_phone_start(callback: CallbackQuery, state: FSMContext) -> None:
    await state.set_state(AdminSettingsStates.waiting_for_phone)
    await callback.message.edit_text(
        "📱 Введите ваш номер телефона в формате +79991234567:"
    )
    await callback.answer()


@router.message(AdminSettingsStates.waiting_for_phone)
async def process_admin_phone(
    message: Message,
    state: FSMContext,
    session: AsyncSession
) -> None:
    from bot.utils.phone import normalize_phone
    
    phone = normalize_phone(message.text)
    if not phone:
        await message.answer("❌ Некорректный номер. Попробуйте снова:")
        return
    
    admin_service = AdminService(session)
    await admin_service.set_admin_phone(message.from_user.id, phone)
    
    await message.answer(f"✅ Номер телефона сохранен: {phone}")
    await state.clear()