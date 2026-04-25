
from aiogram import Bot, F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, InputMediaPhoto, Message
from sqlalchemy.ext.asyncio import AsyncSession

from bot.keyboards.admin import get_broadcast_confirmation_keyboard, get_mode_exit_keyboard
from bot.services.user import UserService
from bot.states.admin import AdminBroadcastStates

router = Router()


@router.message(F.text == "📢 Рассылка")
async def start_broadcast(message: Message, state: FSMContext) -> None:
    await state.clear()
    await state.set_state(AdminBroadcastStates.waiting_for_message)
    await state.update_data(
        broadcast_photos=[],
        broadcast_text=""
    )
    await message.answer(
        "📢 РЕЖИМ РАССЫЛКИ\n\n"
        "1. 📸 Отправляй фото (будут добавляться в рассылку)\n"
        "2. 📝 Отправь текст (станет подписью)\n"
        "3. ✅ Нажми 'Отправить' для рассылки\n"
        "4. ❌ Нажми 'Выйти' для отмены\n\n"
        "Режим рассылки активен:",
        reply_markup=get_mode_exit_keyboard()
    )


@router.message(AdminBroadcastStates.waiting_for_message, F.photo)
async def add_broadcast_photo(message: Message, state: FSMContext) -> None:
    print("📢 РЕЖИМ РАССЫЛКИ: добавляем фото")
    
    data = await state.get_data()
    photos = data.get("broadcast_photos", [])
    
    photos.append(message.photo[-1].file_id)
    await state.update_data(broadcast_photos=photos)
    
    if message.caption:
        await state.update_data(broadcast_text=message.caption)
    
    await message.answer(
        f"✅ Фото {len(photos)} добавлено в рассылку",
        reply_markup=get_broadcast_confirmation_keyboard()
    )


@router.message(AdminBroadcastStates.waiting_for_message, F.media_group_id)
async def add_broadcast_media_group(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    photos = data.get("broadcast_photos", [])
    
    if message.photo:
        file_id = message.photo[-1].file_id
        if file_id not in photos:
            photos.append(file_id)
    
    await state.update_data(broadcast_photos=photos)


@router.message(AdminBroadcastStates.waiting_for_message, F.text)
async def add_broadcast_text(message: Message, state: FSMContext) -> None:
    print("📢 РЕЖИМ РАССЫЛКИ: добавляем текст")
    
    await state.update_data(broadcast_text=message.text)
    
    data = await state.get_data()
    photos = data.get("broadcast_photos", [])
    
    if photos:
        await message.answer(
            f"✅ Текст сохранен. Фото в рассылке: {len(photos)}",
            reply_markup=get_broadcast_confirmation_keyboard()
        )
    else:
        await message.answer(
            f"📝 Текст для рассылки:\n{message.text}\n\nОтправить?",
            reply_markup=get_broadcast_confirmation_keyboard()
        )


@router.callback_query(F.data == "mode_exit")
async def exit_broadcast_mode(callback: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    await callback.message.edit_text("❌ Режим рассылки отключен.")
    await callback.answer()


@router.callback_query(F.data == "broadcast_confirm")
async def send_broadcast(
    callback: CallbackQuery, state: FSMContext, session: AsyncSession, bot: Bot
) -> None:
    print("📢 РЕЖИМ РАССЫЛКИ: отправка")
    
    data = await state.get_data()
    photos = data.get("broadcast_photos", [])
    text = data.get("broadcast_text", "")

    user_service = UserService(session)
    users = await user_service.get_all_telegram_ids()

    if not users:
        await callback.message.edit_text("❌ Нет пользователей")
        await state.clear()
        return

    await callback.message.edit_text(f"📤 Отправка {len(users)} пользователям...")

    success = 0
    fail = 0

    for user_id in users:
        try:
            if photos:
                if len(photos) == 1:
                    await bot.send_photo(
                        chat_id=user_id,
                        photo=photos[0],
                        caption=text
                    )
                else:
                    media = []
                    for i, photo in enumerate(photos):
                        if i == 0 and text:
                            media.append(InputMediaPhoto(media=photo, caption=text))
                        else:
                            media.append(InputMediaPhoto(media=photo))
                    await bot.send_media_group(chat_id=user_id, media=media)
            else:
                await bot.send_message(chat_id=user_id, text=text)
            
            success += 1
        except Exception as e:
            print(f"Ошибка отправки {user_id}: {e}")
            fail += 1
        
        import asyncio
        await asyncio.sleep(0.05)

    await callback.message.answer(
        f"✅ Рассылка завершена!\nУспешно: {success}\nОшибок: {fail}"
    )
    await state.clear()
    await callback.answer()


@router.callback_query(F.data == "broadcast_cancel")
async def cancel_broadcast(callback: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    await callback.message.edit_text("❌ Рассылка отменена")
    await callback.answer()