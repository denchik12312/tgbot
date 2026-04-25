
import asyncio
import logging
from datetime import datetime, timedelta

from aiogram import Bot
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from sqlalchemy import select

from bot.config import settings
from bot.database import async_session_maker
from bot.services.application import ApplicationService
from bot.utils.timezone import format_datetime_samara, get_current_samara_time, utc_to_samara
from bot.models.application import Application
from bot.repositories.application import ApplicationRepository

logger = logging.getLogger(__name__)


class SchedulerService:

    def __init__(self, bot: Bot) -> None:
        self.bot = bot
        self.scheduler = AsyncIOScheduler()

    def start(self) -> None:
        try:
            self.scheduler.start()
            logger.info("✅ Scheduler started")
            
            asyncio.create_task(self._schedule_all_reminders())
            
        except Exception as e:
            logger.error(f"❌ Failed to start scheduler: {e}")

    def stop(self) -> None:
        try:
            self.scheduler.shutdown()
            logger.info("❌ Scheduler stopped")
        except Exception as e:
            logger.error(f"❌ Failed to stop scheduler: {e}")

    async def _schedule_all_reminders(self) -> None:
        try:
            logger.info("📅 Scheduling all reminders...")
            async with async_session_maker() as session:
                repo = ApplicationRepository(session)
                confirmed_apps = await repo.get_confirmed_applications(limit=1000)
                
                logger.info(f"Found {len(confirmed_apps)} confirmed applications")
                
                for app in confirmed_apps:
                    if app.appointment_datetime:
                        await self.schedule_appointment_reminders(app.id, app.appointment_datetime)
                        
        except Exception as e:
            logger.error(f"Error scheduling all reminders: {e}")

    async def schedule_appointment_reminders(self, application_id: int, appointment_datetime: datetime) -> None:
        try:
            app_time_samara = utc_to_samara(appointment_datetime)
            current_time = get_current_samara_time()
            reminder_24h = app_time_samara - timedelta(hours=24)
            reminder_2h = app_time_samara - timedelta(hours=2)
            
            logger.info(f"📝 Scheduling reminders for app {application_id}:")
            logger.info(f"  Appointment time: {app_time_samara}")
            logger.info(f"  Current time: {current_time}")
            logger.info(f"  24h reminder at: {reminder_24h}")
            logger.info(f"  2h reminder at: {reminder_2h}")
            
            if reminder_24h > current_time:
                delay_seconds = (reminder_24h - current_time).total_seconds()
                asyncio.create_task(self._schedule_with_delay(
                    delay_seconds, 
                    self._send_24h_reminder, 
                    application_id,
                    f"reminder_24h_{application_id}"
                ))
                
                logger.info(f"  ✅ 24h reminder scheduled in {delay_seconds/3600:.2f} hours")
            else:
                logger.info(f"  ⏭️ 24h reminder already passed")
            
            if reminder_2h > current_time:
                delay_seconds = (reminder_2h - current_time).total_seconds()
                asyncio.create_task(self._schedule_with_delay(
                    delay_seconds, 
                    self._send_2h_reminder, 
                    application_id,
                    f"reminder_2h_{application_id}"
                ))
                
                logger.info(f"  ✅ 2h reminder scheduled in {delay_seconds/3600:.2f} hours")
            else:
                logger.info(f"  ⏭️ 2h reminder already passed")
            
        except Exception as e:
            logger.error(f"❌ Error scheduling reminders for app {application_id}: {e}")

    async def _schedule_with_delay(self, delay_seconds: float, callback, application_id: int, job_id: str):
        try:
            logger.info(f"⏰ Job {job_id} will run in {delay_seconds/60:.2f} minutes")
            await asyncio.sleep(delay_seconds)
            logger.info(f"🚀 Executing job {job_id}")
            await callback(application_id)
        except asyncio.CancelledError:
            logger.info(f"❌ Job {job_id} was cancelled")
        except Exception as e:
            logger.error(f"❌ Error in scheduled job {job_id}: {e}")

    async def _get_application_with_details(self, application_id: int):
        async with async_session_maker() as session:
            from sqlalchemy import select
            from sqlalchemy.orm import selectinload
            from bot.models.application import Application
            from bot.models.user import User
            
            query = (
                select(Application)
                .where(Application.id == application_id)
                .options(
                    selectinload(Application.user),
                    selectinload(Application.photos)
                )
            )
            result = await session.execute(query)
            application = result.scalar_one_or_none()
            
            if application:
                if application.user:
                    _ = application.user.telegram_id
                
                if application.photos:
                    _ = list(application.photos)
            
            return application

    async def _send_24h_reminder(self, application_id: int) -> None:
        try:
            logger.info(f"🚀🚀🚀 SENDING 24h REMINDER for app {application_id} 🚀🚀🚀")
            
            application = await self._get_application_with_details(application_id)
            
            if not application:
                logger.error(f"❌ Application {application_id} not found")
                return
                
            if application.status != "confirmed":
                logger.info(f"❌ Application {application_id} not confirmed (status: {application.status})")
                return
            
            app_time_samara = format_datetime_samara(
                application.appointment_datetime,
                "%H:%M %d.%m.%Y"
            )
            
            message = (
                f"🔔 НАПОМИНАНИЕ ЗА 24 ЧАСА\n\n"
                f"🎀 Ваша запись в салон красоты ЗАВТРА\n\n"
                f"🕒 Время: {app_time_samara}\n"
                f"📍 Адрес: {settings.salon_address}\n\n"
                f"Ждем вас с нетерпением! ✨"
            )
            
            await self.bot.send_message(
                chat_id=application.user.telegram_id,
                text=message
            )
            logger.info(f"✅ 24h reminder sent for app {application_id}")
                
        except Exception as e:
            logger.error(f"❌ Error sending 24h reminder for app {application_id}: {e}")

    async def _send_2h_reminder(self, application_id: int) -> None:
        try:
            logger.info(f"🚀🚀🚀 SENDING 2h REMINDER for app {application_id} 🚀🚀🚀")
            
            application = await self._get_application_with_details(application_id)
            
            if not application:
                logger.error(f"❌ Application {application_id} not found")
                return
                
            if application.status != "confirmed":
                logger.info(f"❌ Application {application_id} not confirmed (status: {application.status})")
                return
            
            app_time_samara = format_datetime_samara(
                application.appointment_datetime,
                "%H:%M"
            )
            
            message = (
                f"🔔 НАПОМИНАНИЕ ЗА 2 ЧАСА\n\n"
                f"🎀 Ваша запись в салон красоты СЕГОДНЯ\n\n"
                f"🕒 Через 2 часа, в {app_time_samara}\n"
                f"📍 Адрес: {settings.salon_address}\n\n"
                f"До скорой встречи! 💅"
            )
            
            await self.bot.send_message(
                chat_id=application.user.telegram_id,
                text=message
            )
            logger.info(f"✅ 2h reminder sent for app {application_id}")
                
        except Exception as e:
            logger.error(f"❌ Error sending 2h reminder for app {application_id}: {e}")

    async def cancel_appointment_reminders(self, application_id: int) -> None:
        logger.info(f"❌ Reminders for app {application_id} cancelled (manual cleanup needed)")