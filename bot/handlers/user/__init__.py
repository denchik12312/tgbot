
from aiogram import Router

from bot.handlers.user import appointments, booking, design, prices, start

router = Router()
router.include_router(start.router)
router.include_router(design.router)
router.include_router(prices.router)
router.include_router(booking.router)
router.include_router(appointments.router)

__all__ = ["router"]