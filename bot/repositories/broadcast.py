
from typing import Optional

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from bot.models.broadcast import BroadcastMessage, BroadcastPhoto
from bot.repositories.base import BaseRepository


class BroadcastMessageRepository(BaseRepository[BroadcastMessage]):

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(BroadcastMessage, session)

    async def create_with_photos(
        self,
        admin_id: int,
        text: Optional[str] = None,
        photo_data: Optional[list[tuple[str, str]]] = None,
    ) -> BroadcastMessage:
        message = BroadcastMessage(
            admin_id=admin_id,
            text=text,
            status="pending"
        )
        self.session.add(message)
        await self.session.flush()

        if photo_data:
            for position, (file_id, file_unique_id) in enumerate(photo_data):
                photo = BroadcastPhoto(
                    broadcast_id=message.id,
                    file_id=file_id,
                    file_unique_id=file_unique_id,
                    position=position
                )
                self.session.add(photo)

        await self.session.commit()
        await self.session.refresh(message)
        return message

    async def get_with_photos(self, message_id: int) -> Optional[BroadcastMessage]:
        query = (
            select(BroadcastMessage)
            .options(selectinload(BroadcastMessage.photos))
            .where(BroadcastMessage.id == message_id)
        )
        result = await self.session.execute(query)
        return result.scalar_one_or_none()

    async def get_pending_messages(self) -> list[BroadcastMessage]:
        query = (
            select(BroadcastMessage)
            .options(selectinload(BroadcastMessage.photos))
            .where(BroadcastMessage.status == "pending")
            .order_by(BroadcastMessage.created_at)
        )
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def mark_as_sent(self, message_id: int) -> None:
        await self.session.execute(
            update(BroadcastMessage)
            .where(BroadcastMessage.id == message_id)
            .values(status="sent")
        )
        await self.session.commit()

    async def mark_as_cancelled(self, message_id: int) -> None:
        await self.session.execute(
            update(BroadcastMessage)
            .where(BroadcastMessage.id == message_id)
            .values(status="cancelled")
        )
        await self.session.commit()

    async def delete_message(self, message_id: int) -> None:
        message = await self.get_by_id(message_id)
        if message:
            await self.session.delete(message)
            await self.session.commit()


class BroadcastPhotoRepository(BaseRepository[BroadcastPhoto]):

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(BroadcastPhoto, session)

    async def get_by_broadcast_id(self, broadcast_id: int) -> list[BroadcastPhoto]:
        query = (
            select(BroadcastPhoto)
            .where(BroadcastPhoto.broadcast_id == broadcast_id)
            .order_by(BroadcastPhoto.position)
        )
        result = await self.session.execute(query)
        return list(result.scalars().all())