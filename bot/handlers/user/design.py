
from aiogram import F, Router
from aiogram.types import CallbackQuery, Message, InputMediaPhoto
from sqlalchemy.ext.asyncio import AsyncSession

from bot.keyboards.user import get_design_navigation_keyboard
from bot.services.design import DesignService

router = Router()


@router.message(F.text == "🎨 Дизайн")
async def show_design_gallery(message: Message, session: AsyncSession) -> None:
    design_service = DesignService(session)
    designs = await design_service.get_active_designs(limit=100)

    if not designs:
        await message.answer("🎨 Галерея дизайнов пока пуста.")
        return

    design = designs[0]
    total = len(designs)

    await message.answer_photo(
        photo=design.file_id,
        caption=f"🎨 Дизайн {1}/{total}",
        reply_markup=get_design_navigation_keyboard(0, total),
    )


@router.callback_query(F.data.startswith("design_next:"))
async def design_next(callback: CallbackQuery, session: AsyncSession) -> None:
    current = int(callback.data.split(":")[1])
    design_service = DesignService(session)
    designs = await design_service.get_active_designs(limit=100)

    if not designs:
        await callback.answer("Галерея пуста")
        return

    next_index = current + 1
    if next_index >= len(designs):
        await callback.answer("Это последний дизайн")
        return

    design = designs[next_index]
    total = len(designs)

    await callback.message.edit_media(
        media=InputMediaPhoto(
            media=design.file_id,
            caption=f"🎨 Дизайн {next_index + 1}/{total}"
        ),
        reply_markup=get_design_navigation_keyboard(next_index, total),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("design_prev:"))
async def design_prev(callback: CallbackQuery, session: AsyncSession) -> None:
    current = int(callback.data.split(":")[1])
    design_service = DesignService(session)
    designs = await design_service.get_active_designs(limit=100)

    if not designs:
        await callback.answer("Галерея пуста")
        return

    prev_index = current - 1
    if prev_index < 0:
        await callback.answer("Это первый дизайн")
        return

    design = designs[prev_index]
    total = len(designs)

    await callback.message.edit_media(
        media=InputMediaPhoto(
            media=design.file_id,
            caption=f"🎨 Дизайн {prev_index + 1}/{total}"
        ),
        reply_markup=get_design_navigation_keyboard(prev_index, total),
    )
    await callback.answer()


@router.callback_query(F.data == "design_current")
async def design_current(callback: CallbackQuery) -> None:
    await callback.answer()