
from aiogram import Router

from bot.handlers.admin import applications, broadcast, designs, menu, prices, statistics, settings

router = Router()
router.include_router(menu.router)
router.include_router(statistics.router)
router.include_router(prices.router)
router.include_router(designs.router)
router.include_router(applications.router)
router.include_router(broadcast.router)
router.include_router(settings.router)

__all__ = ["router"]