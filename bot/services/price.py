
from typing import List, Optional

from sqlalchemy.ext.asyncio import AsyncSession

from bot.models.price import Price
from bot.repositories.price import PriceRepository


class PriceService:

    def __init__(self, session: AsyncSession) -> None:
        self.repository = PriceRepository(session)

    async def get_active_prices(self) -> List[Price]:
        return await self.repository.get_active_prices()

    async def get_price_by_name(self, name: str) -> Optional[Price]:
        return await self.repository.get_by_name(name)

    async def update_price(self, name: str, value: int) -> Price:
        price = await self.repository.get_by_name(name)
        if price:
            return await self.repository.update(price, value=value)
        else:
            return await self.repository.create(name=name, value=value)

    async def delete_price_by_name(self, name: str) -> bool:
        price = await self.repository.get_by_name(name)
        if price:
            await self.repository.delete(price.id)
            return True
        return False

    async def format_price_list(self) -> str:
        prices = await self.get_active_prices()
        if not prices:
            return "💰 Прайс-лист пуст."

        lines = ["💰 НАШИ ЦЕНЫ:\n"]
        for price in sorted(prices, key=lambda x: x.name):
            lines.append(f"• {price.name}: {price.value} ₽")

        return "\n".join(lines)