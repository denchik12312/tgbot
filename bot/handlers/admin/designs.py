
from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery, InputMediaPhoto
from sqlalchemy.ext.asyncio import AsyncSession

from bot.keyboards.admin import (
    get_admin_main_keyboard,
    get_design_management_keyboard,
    get_mode_exit_keyboard,
    get_admin_slider_keyboard
)
from bot.services.design import DesignService
from bot.states.admin import AdminDesignStates

router = Router()

@router.message(F.text == "🎨 Управление дизайнами")
async def manage_designs(message: Message):
    await message.answer(
        "🎨 Управление дизайнами\nВыберите действие:",
        reply_markup=get_design_management_keyboard()
    )

@router.callback_query(F.data == "add_design")
async def add_design_prompt(callback: CallbackQuery, state: FSMContext):
    await state.set_state(AdminDesignStates.waiting_for_photos)
    await callback.message.answer(
        "📸 Отправьте фото для добавления в галерею.",
        reply_markup=get_mode_exit_keyboard()
    )
    await callback.answer()

@router.callback_query(F.data == "show_gallery")
async def show_design_gallery(callback: CallbackQuery, session: AsyncSession):
    design_service = DesignService(session)
    designs = await design_service.get_active_designs(limit=100)
    if not designs:
        await callback.message.answer("🎨 Галерея пуста")
        await callback.answer()
        return
    design = designs[0]
    total = len(designs)
    await callback.message.answer_photo(
        photo=design.file_id,
        caption=f"ID: {design.id}\n🎨 Дизайн 1/{total}\nСтатус: {'✅' if design.is_active else '🚫'}",
        reply_markup=get_admin_slider_keyboard(0, total, design.is_active, design.id)
    )
    await callback.answer()


@router.callback_query(F.data.startswith("admin_design_next:"))
async def design_next(callback: CallbackQuery, session: AsyncSession):
    current = int(callback.data.split(":")[1])
    design_service = DesignService(session)
    designs = await design_service.get_active_designs(limit=100)
    if current + 1 >= len(designs):
        await callback.answer("Это последний дизайн")
        return
    design = designs[current + 1]
    total = len(designs)
    await callback.message.edit_media(
        media=InputMediaPhoto(
            media=design.file_id,
            caption=f"ID: {design.id}\n🎨 Дизайн {current+2}/{total}\nСтатус: {'✅' if design.is_active else '🚫'}"
        ),
        reply_markup=get_admin_slider_keyboard(current + 1, total, design.is_active, design.id)
    )
    await callback.answer()

@router.callback_query(F.data.startswith("admin_design_prev:"))
async def design_prev(callback: CallbackQuery, session: AsyncSession):
    current = int(callback.data.split(":")[1])
    if current - 1 < 0:
        await callback.answer("Это первый дизайн")
        return
    design_service = DesignService(session)
    designs = await design_service.get_active_designs(limit=100)
    design = designs[current - 1]
    total = len(designs)
    await callback.message.edit_media(
        media=InputMediaPhoto(
            media=design.file_id,
            caption=f"ID: {design.id}\n🎨 Дизайн {current}/{total}\nСтатус: {'✅' if design.is_active else '🚫'}"
        ),
        reply_markup=get_admin_slider_keyboard(current - 1, total, design.is_active, design.id)
    )
    await callback.answer()

@router.callback_query(F.data == "mode_exit")
async def exit_mode(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    if callback.message:
        await callback.message.edit_reply_markup(reply_markup=None)
        await callback.message.answer(
            "✅ Режим дизайна отключен. Главное меню:",
            reply_markup=get_admin_main_keyboard()
        )
    await callback.answer()

@router.message(AdminDesignStates.waiting_for_photos, F.photo)
async def add_design_photo(message: Message, session: AsyncSession, state: FSMContext):
    file_id = message.photo[-1].file_id
    design_service = DesignService(session)
    data = await state.get_data()
    photos = data.get("design_photos", [])
    photos.append(file_id)
    await state.update_data(design_photos=photos)

    await design_service.add_designs([file_id])
    count = await design_service.count_active_designs()

    await message.answer(
        f"✅ Фото добавлено.\n"
        f"Всего добавлено в этой сессии: {len(photos)}\n"
        f"Всего в галерее: {count}",
        reply_markup=get_mode_exit_keyboard()
    )

@router.message(AdminDesignStates.waiting_for_photos, F.media_group_id)
async def add_design_media_group(message: Message, session: AsyncSession, state: FSMContext):
    file_ids = [photo.file_id for photo in message.photo]
    design_service = DesignService(session)
    await design_service.add_designs(file_ids)

    data = await state.get_data()
    photos = data.get("design_photos", [])
    photos.extend(file_ids)
    await state.update_data(design_photos=photos)

    count = await design_service.count_active_designs()
    await message.answer(
        f"✅ Альбом добавлен. Фото в сессии: {len(photos)}\n"
        f"Всего в галерее: {count}",
        reply_markup=get_mode_exit_keyboard()
    )

@router.message(AdminDesignStates.waiting_for_photos, F.text == "/cancel")
async def exit_design_mode(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("✅ Режим дизайна отключен.")

@router.message(AdminDesignStates.waiting_for_photos)
async def block_other_actions(message: Message):
    await message.answer(
        "⚠️ Вы в режиме добавления дизайнов.\nМожно отправлять только фото.",
        reply_markup=get_mode_exit_keyboard()
    )

@router.callback_query(F.data.startswith("admin_design_delete:"))
async def delete_design(callback: CallbackQuery, session: AsyncSession):
    design_id = int(callback.data.split(":")[1])
    design_service = DesignService(session)
    success = await design_service.delete_design(design_id)

    if success and callback.message:
        await callback.message.edit_caption(
            caption=f"ID: {design_id}\n🗑️ Удалено",
            reply_markup=None
        )
        await callback.answer("✅ Дизайн удалён")
    else:
        await callback.answer("❌ Ошибка", show_alert=True)

@router.callback_query(F.data.startswith("admin_design_activate:"))
async def activate_design(callback: CallbackQuery, session: AsyncSession):
    design_id = int(callback.data.split(":")[1])
    design_service = DesignService(session)
    design = await design_service.activate_design(design_id)

    if design and callback.message:
        await callback.message.edit_caption(
            caption=f"ID: {design.id}\n🎨 Дизайн активен ✅",
            reply_markup=get_admin_slider_keyboard(0, 0, True, design.id)
        )
        await callback.answer("✅ Дизайн активирован")
    else:
        await callback.answer("❌ Ошибка", show_alert=True)

@router.callback_query(F.data.startswith("admin_design_deactivate:"))
async def deactivate_design(callback: CallbackQuery, session: AsyncSession):
    design_id = int(callback.data.split(":")[1])
    design_service = DesignService(session)
    design = await design_service.deactivate_design(design_id)

    if design and callback.message:
        await callback.message.edit_caption(
            caption=f"ID: {design.id}\n🎨 Дизайн неактивен 🚫",
            reply_markup=get_admin_slider_keyboard(0, 0, False, design.id)
        )
        await callback.answer("✅ Дизайн деактивирован")
    else:
        await callback.answer("❌ Ошибка", show_alert=True)