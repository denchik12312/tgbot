
from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import Mapped, mapped_column

from bot.database import Base


class AdminSettings(Base):

    __tablename__ = "admin_settings"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    admin_id: Mapped[str] = mapped_column(nullable=False)
    phone: Mapped[Optional[str]] = mapped_column(nullable=True)


class AdminService:

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def set_admin_phone(self, admin_id: int, phone: str) -> None:
        admin_id_str = str(admin_id)
        result = await self.session.execute(
            select(AdminSettings).where(AdminSettings.admin_id == admin_id_str)
        )
        settings = result.scalar_one_or_none()
        
        if settings:
            settings.phone = phone
        else:
            settings = AdminSettings(admin_id=admin_id_str, phone=phone)
            self.session.add(settings)
        
        await self.session.commit()

    async def get_admin_phone(self) -> Optional[str]:
        result = await self.session.execute(select(AdminSettings))
        settings = result.scalar_one_or_none()
        return settings.phone if settings else None