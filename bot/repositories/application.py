
from datetime import datetime
from typing import Optional

from sqlalchemy import and_, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload, selectinload

from bot.models.application import Application, ApplicationPhoto, ApplicationStatus
from bot.repositories.base import BaseRepository


class ApplicationRepository(BaseRepository[Application]):

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(Application, session)

    async def get_by_id_with_photos(self, id_: int) -> Optional[Application]:
        result = await self.session.execute(
            select(Application)
            .options(joinedload(Application.photos))
            .where(Application.id == id_)
        )
        return result.unique().scalar_one_or_none()

    async def get_by_id_with_user(self, application_id: int) -> Optional[Application]:
        result = await self.session.execute(
            select(Application)
            .options(selectinload(Application.user))
            .where(Application.id == application_id)
        )
        return result.scalar_one_or_none()

    async def get_pending_applications(
        self, limit: int = 10, offset: int = 0
    ) -> list[Application]:
        result = await self.session.execute(
            select(Application)
            .where(Application.status == ApplicationStatus.PENDING)
            .order_by(Application.created_at.desc())
            .limit(limit)
            .offset(offset)
        )
        return list(result.scalars().all())

    async def get_confirmed_applications(
        self, limit: int = 10, offset: int = 0
    ) -> list[Application]:
        result = await self.session.execute(
            select(Application)
            .where(Application.status == ApplicationStatus.CONFIRMED)
            .order_by(Application.appointment_datetime.asc())
            .limit(limit)
            .offset(offset)
        )
        return list(result.scalars().all())

    async def get_user_active_application(self, user_id: int) -> Optional[Application]:
        result = await self.session.execute(
            select(Application)
            .where(
                and_(
                    Application.user_id == user_id,
                    Application.status.in_(
                        [ApplicationStatus.PENDING, ApplicationStatus.CONFIRMED]
                    ),
                )
            )
            .order_by(Application.created_at.desc())
        )
        return result.scalar_one_or_none()

    async def count_all_applications(self) -> int:
        result = await self.session.execute(select(func.count(Application.id)))
        return result.scalar_one()

    async def count_night_applications(self) -> int:
        result = await self.session.execute(
            select(func.count(Application.id)).where(
                func.extract("hour", Application.created_at).between(22, 23)
                | func.extract("hour", Application.created_at).between(0, 5)
            )
        )
        return result.scalar_one()

    async def get_upcoming_reminders(
        self, hours_before: int, current_time: datetime
    ) -> list[Application]:
        from datetime import timedelta

        target_time = current_time + timedelta(hours=hours_before)
        time_window_start = target_time - timedelta(minutes=5)
        time_window_end = target_time + timedelta(minutes=5)

        result = await self.session.execute(
            select(Application)
            .options(joinedload(Application.user))
            .where(
                and_(
                    Application.status == ApplicationStatus.CONFIRMED,
                    Application.appointment_datetime.between(
                        time_window_start, time_window_end
                    ),
                )
            )
        )
        return list(result.unique().scalars().all())


class ApplicationPhotoRepository(BaseRepository[ApplicationPhoto]):

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(ApplicationPhoto, session)

    async def create_many(
        self, application_id: int, file_ids: list[str]
    ) -> list[ApplicationPhoto]:
        photos = [
            ApplicationPhoto(application_id=application_id, file_id=file_id)
            for file_id in file_ids
        ]
        self.session.add_all(photos)
        await self.session.commit()
        for photo in photos:
            await self.session.refresh(photo)
        return photos

    async def get_by_application_id(self, application_id: int) -> list[ApplicationPhoto]:
        result = await self.session.execute(
            select(ApplicationPhoto).where(
                ApplicationPhoto.application_id == application_id
            )
        )
        return list(result.scalars().all())