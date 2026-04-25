
import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.redis import RedisStorage
from redis.asyncio import Redis

from bot.config import settings
from bot.database import close_db, init_db
from bot.handlers import admin, user
from bot.middlewares import AdminMiddleware, DatabaseMiddleware, ThrottlingMiddleware
from bot.services.scheduler import SchedulerService

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)

logger = logging.getLogger(__name__)


async def on_startup(bot: Bot, scheduler: SchedulerService) -> None:
    logger.info("Initializing database...")
    await init_db()
    logger.info("Database initialized")

    logger.info("Starting scheduler...")
    scheduler.start()
    logger.info("Scheduler started")

    if settings.is_production:
        webhook_url = f"{settings.webhook_url}{settings.webhook_path}"
        await bot.set_webhook(webhook_url, drop_pending_updates=True)
        logger.info(f"Webhook set to {webhook_url}")
    else:
        await bot.delete_webhook(drop_pending_updates=True)
        logger.info("Running in polling mode")


async def on_shutdown(bot: Bot, scheduler: SchedulerService) -> None:
    logger.info("Stopping scheduler...")
    scheduler.stop()

    logger.info("Closing database connection...")
    await close_db()

    logger.info("Bot stopped")


async def main() -> None:
    logger.info("Starting bot...")

    bot = Bot(
        token=settings.bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )

    redis = Redis.from_url(settings.redis_url)
    storage = RedisStorage(redis=redis)

    dp = Dispatcher(storage=storage)

    dp.message.middleware(DatabaseMiddleware())
    dp.callback_query.middleware(DatabaseMiddleware())
    dp.message.middleware(ThrottlingMiddleware(rate_limit=0.5))

    admin.router.message.middleware(AdminMiddleware())
    admin.router.callback_query.middleware(AdminMiddleware())

    dp.include_router(user.router)
    dp.include_router(admin.router)

    scheduler = SchedulerService(bot)

    await on_startup(bot, scheduler)

    try:
        if settings.is_production:
            from aiohttp import web

            app = web.Application()

            async def handle_webhook(request: web.Request) -> web.Response:
                from aiogram.types import Update

                update_data = await request.json()
                update = Update(**update_data)
                await dp.feed_update(bot, update)
                return web.Response()

            app.router.add_post(settings.webhook_path, handle_webhook)

            runner = web.AppRunner(app)
            await runner.setup()
            site = web.TCPSite(runner, "0.0.0.0", 8000)
            await site.start()

            logger.info("Webhook server started on port 8000")
            await asyncio.Event().wait()
        else:
            await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
    finally:
        await on_shutdown(bot, scheduler)
        await bot.session.close()
        await redis.close()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Bot stopped by user")
