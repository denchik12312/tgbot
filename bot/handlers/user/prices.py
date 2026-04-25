
from aiogram import F, Router
from aiogram.types import Message
from sqlalchemy.ext.asyncio import AsyncSession

from bot.services.price import PriceService

router = Router()


@router.message(F.text == "💰 Цены")
async def show_prices(message: Message, session: AsyncSession) -> None:
    price_service = PriceService(session)
    price_list = await price_service.format_price_list()
    await message.answer(price_list)
