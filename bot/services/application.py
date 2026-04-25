
from datetime import datetime
from typing import Optional, Tuple

from sqlalchemy.ext.asyncio import AsyncSession

from bot.models.application import Application, ApplicationPhoto, ApplicationStatus
from bot.repositories.application import ApplicationPhotoRepository, ApplicationRepository
from bot.utils.timezone import format_datetime_samara


class ApplicationService:

    def __init__(self, session: AsyncSession) -> None:
        self.repository = ApplicationRepository(session)
        self.photo_repository = ApplicationPhotoRepository(session)

    async def create_application(
        self,
        user_id: int,
        name: str,
        phone: str,
        comment: str | None,
        photo_file_ids: list[str],
    ) -> Application:
        application = await self.repository.create(
            user_id=user_id,
            name=name,
            phone=phone,
            comment=comment,
            status=ApplicationStatus.PENDING,
        )

        if photo_file_ids:
            await self.photo_repository.create_many(application.id, photo_file_ids)

        return await self.repository.get_by_id_with_photos(application.id)

    async def get_application_with_photos(
        self, application_id: int
    ) -> Application | None:
        return await self.repository.get_by_id_with_photos(application_id)

    async def get_pending_applications(
        self, limit: int = 10, offset: int = 0
    ) -> list[Application]:
        return await self.repository.get_pending_applications(limit, offset)

    async def get_confirmed_applications(
        self, limit: int = 10, offset: int = 0
    ) -> list[Application]:
        return await self.repository.get_confirmed_applications(limit, offset)

    async def get_user_active_application(self, user_id: int) -> Application | None:
        return await self.repository.get_user_active_application(user_id)

    async def schedule_appointment(
        self, application_id: int, appointment_datetime: datetime
    ) -> Tuple[Optional[Application], Optional[int]]:
        application = await self.repository.get_by_id_with_user(application_id)
        
        if not application:
            return (None, None)
        
        user_telegram_id = application.user.telegram_id
        if appointment_datetime and appointment_datetime.tzinfo is not None:
            appointment_datetime = appointment_datetime.replace(tzinfo=None)
        updated_application = await self.repository.update(
            application,
            appointment_datetime=appointment_datetime
        )
        
        return (updated_application, user_telegram_id)

    async def confirm_appointment(self, application_id: int) -> Application | None:
        application = await self.repository.get_by_id(application_id)
        if application:
            return await self.repository.update(
                application, status=ApplicationStatus.CONFIRMED
            )
        return None

    async def cancel_application(self, application_id: int) -> Application | None:
        application = await self.repository.get_by_id(application_id)
        if application:
            return await self.repository.update(
                application, status=ApplicationStatus.CANCELED
            )
        return None

    async def count_all_applications(self) -> int:
        return await self.repository.count_all_applications()

    async def count_night_applications(self) -> int:
        return await self.repository.count_night_applications()

    async def get_upcoming_reminders(
        self, hours_before: int, current_time: datetime
    ) -> list[Application]:
        return await self.repository.get_upcoming_reminders(hours_before, current_time)

    def format_application_summary(
        self, application: Application, photo_count: int = 0
    ) -> str:
        lines = [
            "📝 Ваша заявка:",
            f"Имя: {application.name}",
            f"Телефон: {application.phone}",
        ]

        if application.comment:
            lines.append(f"Комментарий: {application.comment}")

        if photo_count > 0:
            lines.append(f"Прикреплено фото: {photo_count}")

        return "\n".join(lines)

    def format_application_for_admin(self, application: Application) -> str:
        lines = [
            f"📋 Заявка #{application.id}",
            f"Имя: {application.name}",
            f"Телефон: {application.phone}",
        ]

        if application.comment:
            lines.append(f"Комментарий: {application.comment}")

        lines.append(f"Статус: {self._get_status_emoji(application.status)}")
        
        created_at_samara = format_datetime_samara(application.created_at)
        lines.append(f"Создана: {created_at_samara} (Самара)")

        if application.appointment_datetime:
            appointment_samara = format_datetime_samara(application.appointment_datetime)
            lines.append(f"Запись на: {appointment_samara} (Самара)")

        return "\n".join(lines)

    @staticmethod
    def _get_status_emoji(status: str) -> str:
        if status == ApplicationStatus.PENDING:
            return "⏳ Ожидает"
        elif status == ApplicationStatus.CONFIRMED:
            return "✅ Подтверждена"
        elif status == ApplicationStatus.CANCELED:
            return "❌ Отменена"
        return status