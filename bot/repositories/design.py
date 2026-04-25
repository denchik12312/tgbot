
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from bot.models.design import Design
from bot.repositories.base import BaseRepository


class DesignRepository(BaseRepository[Design]):

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(Design, session)

    async def get_active_designs(
        self, limit: int = 100, offset: int = 0
    ) -> list[Design]:
        result = await self.session.execute(
            select(Design)
            .where(Design.is_active == True)
            .order_by(Design.created_at.desc())
            .limit(limit)
            .offset(offset)
        )
        return list(result.scalars().all())

    async def count_active_designs(self) -> int:
        result = await self.session.execute(
            select(Design).where(Design.is_active == True)
        )
        return len(list(result.scalars().all()))

    async def create_many(self, file_ids: list[str]) -> list[Design]:
        designs = [Design(file_id=file_id) for file_id in file_ids]
        self.session.add_all(designs)
        await self.session.commit()
        for design in designs:
            await self.session.refresh(design)
        return designs

    async def delete(self, design: Design) -> None:
        await self.session.delete(design) 
        await self.session.commit()  