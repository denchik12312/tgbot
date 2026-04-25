
import re
from typing import List, Tuple

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery
from sqlalchemy.ext.asyncio import AsyncSession

from bot.keyboards.admin import get_mode_exit_keyboard
from bot.services.price import PriceService
from bot.states.admin import AdminPriceStates

router = Router()


@router.message(F.text == "💰 Изменить цены")
async def price_management_start(message: Message, state: FSMContext, session: AsyncSession) -> None:
    price_service = PriceService(session)
    prices = await price_service.get_active_prices()
    
    if prices:
        price_list = "📋 ТЕКУЩИЕ ЦЕНЫ:\n\n"
        for price in sorted(prices, key=lambda x: x.name):
            price_list += f"• {price.name}: {price.value} ₽\n"
    else:
        price_list = "📋 Список цен пуст.\n\n"
    
    instructions = (
        f"{price_list}\n"
        "📝 РЕЖИМ УПРАВЛЕНИЯ ЦЕНАМИ\n\n"
        "📌 ДОБАВИТЬ/ОБНОВИТЬ:\n"
        "название - цена\n"
        "Пример: маникюр - 2000\n\n"
        "📌 ДОБАВИТЬ НЕСКОЛЬКО:\n"
        "маникюр - 2000\n"
        "педикюр - 2500\n"
        "покрытие - 1000\n\n"
        "📌 УДАЛИТЬ:\n"
        "название - 0\n"
        "Пример: маникюр - 0\n\n"
        "❌ Для выхода нажмите кнопку ниже или /cancel"
    )
    
    await state.set_state(AdminPriceStates.waiting_for_prices)
    await message.answer(instructions, reply_markup=get_mode_exit_keyboard())


@router.message(AdminPriceStates.waiting_for_prices, F.text)
async def process_prices(message: Message, state: FSMContext, session: AsyncSession) -> None:
    text = message.text.strip()
    
    if text == "/cancel":
        await state.clear()
        await message.answer("❌ Режим управления ценами отключен.")
        return
    
    lines = text.split('\n')
    results = []
    
    price_service = PriceService(session)
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
            
        match = re.match(r"^(.+?)\s*[-:]\s*(\d+)$", line)
        if not match:
            results.append(f"❌ Неверный формат: {line}")
            continue
        
        name = match.group(1).strip()
        value = int(match.group(2))
        
        if value == 0:
            success = await price_service.delete_price_by_name(name)
            if success:
                results.append(f"✅ Удалено: {name}")
            else:
                results.append(f"❌ Не найдено: {name}")
        else:
            if value < 0:
                results.append(f"❌ Цена должна быть положительной: {name}")
                continue
            
            await price_service.update_price(name, value)
            results.append(f"✅ {name}: {value} ₽")
    
    if results:
        result_text = "📊 РЕЗУЛЬТАТЫ:\n\n" + "\n".join(results)
    else:
        result_text = "❌ Нет корректных данных для обработки"
    
    prices = await price_service.get_active_prices()
    if prices:
        price_list = "\n\n📋 АКТУАЛЬНЫЕ ЦЕНЫ:\n"
        for price in sorted(prices, key=lambda x: x.name):
            price_list += f"• {price.name}: {price.value} ₽\n"
    else:
        price_list = "\n\n📋 Список цен пуст."
    
    await message.answer(
        result_text + price_list,
        reply_markup=get_mode_exit_keyboard()
    )


@router.callback_query(F.data == "mode_exit", AdminPriceStates.waiting_for_prices)
async def exit_price_mode(callback: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    await callback.message.edit_text("❌ Режим управления ценами отключен.")
    await callback.answer()


@router.message(AdminPriceStates.waiting_for_prices)
async def block_other_messages(message: Message, state: FSMContext) -> None:
    await message.answer(
        "⚠️ В режиме управления ценами можно отправлять только текст.\n"
        "Отправьте цены в формате 'название - цена' или нажмите кнопку выхода.",
        reply_markup=get_mode_exit_keyboard()
    )