
from typing import Optional

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from bot.models.price import Price
from bot.repositories.base import BaseRepository


class PriceRepository(BaseRepository[Price]):

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(Price, session)

    async def get_by_name(self, name: str) -> Optional[Price]:
        result = await self.session.execute(
            select(Price).where(func.lower(Price.name) == name.lower())
        )
        return result.scalar_one_or_none()

    async def get_active_prices(self) -> list[Price]:
        result = await self.session.execute(
            select(Price).where(Price.is_active == True).order_by(Price.name)
        )
        return list(result.scalars().all())

    async def create(self, name: str, value: int) -> Price:
        price = Price(name=name, value=value, is_active=True)
        self.session.add(price)
        await self.session.commit()
        await self.session.refresh(price)
        return price

    async def update(self, price: Price, **kwargs) -> Price:
        for key, value in kwargs.items():
            setattr(price, key, value)
        await self.session.commit()
        await self.session.refresh(price)
        return price

    async def delete(self, price_id: int) -> bool:
        price = await self.get_by_id(price_id)
        if price:
            await self.session.delete(price)
            await self.session.commit()
            return True
        return False

    async def update_price_by_name(self, name: str, value: int) -> Optional[Price]:
        price = await self.get_by_name(name)
        if price:
            return await self.update(price, value=value)
        else:
            return await self.create(name=name, value=value)