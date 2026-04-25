
from sqlalchemy.ext.asyncio import AsyncSession

from bot.models.design import Design
from bot.repositories.design import DesignRepository


class DesignService:

    def __init__(self, session: AsyncSession) -> None:
        self.repository = DesignRepository(session)

    async def get_active_designs(
        self, limit: int = 100, offset: int = 0
    ) -> list[Design]:
        return await self.repository.get_active_designs(limit=limit, offset=offset)

    async def count_active_designs(self) -> int:
        return await self.repository.count_active_designs()

    async def add_designs(self, file_ids: list[str]) -> list[Design]:
        return await self.repository.create_many(file_ids)

    async def activate_design(self, design_id: int) -> Design | None:
        design = await self.repository.get_by_id(design_id)
        if design:
            return await self.repository.update(design, is_active=True)
        return None
    
    async def deactivate_design(self, design_id: int) -> Design | None:
        design = await self.repository.get_by_id(design_id)
        if design:
            return await self.repository.update(design, is_active=False)
        return None

    async def delete_design(self, design_id: int) -> bool:
        design = await self.repository.get_by_id(design_id)
        if design:
            await self.repository.delete(design)
            return True
        return False
