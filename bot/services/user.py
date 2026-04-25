
from sqlalchemy.ext.asyncio import AsyncSession

from bot.models.user import User
from bot.repositories.user import UserRepository


class UserService:

    def __init__(self, session: AsyncSession) -> None:
        self.repository = UserRepository(session)

    async def get_or_create_user(self, telegram_id: int) -> User:
        return await self.repository.get_or_create(telegram_id)

    async def get_user_by_telegram_id(self, telegram_id: int) -> User | None:
        return await self.repository.get_by_telegram_id(telegram_id)

    async def count_unique_users(self) -> int:
        return await self.repository.count_unique_users()

    async def get_all_telegram_ids(self) -> list[int]:
        return await self.repository.get_all_telegram_ids()
