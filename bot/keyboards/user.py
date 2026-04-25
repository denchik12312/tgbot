
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup, KeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder, ReplyKeyboardBuilder


def get_user_main_keyboard() -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    builder.button(text="🎨 Дизайн")
    builder.button(text="💰 Цены")
    builder.button(text="📝 Записаться")
    builder.adjust(2, 1)
    return builder.as_markup(resize_keyboard=True)


def get_booking_confirmation_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="✅ Подтвердить", callback_data="booking_confirm")
    builder.button(text="❌ Отменить", callback_data="booking_cancel")
    builder.adjust(2)
    return builder.as_markup()


def get_cancel_confirmation_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="✅ Да, отменить", callback_data="cancel_application_yes")
    builder.button(text="❌ Нет", callback_data="cancel_application_no")
    builder.adjust(2)
    return builder.as_markup()


def get_design_navigation_keyboard(
    current: int, total: int
) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()

    if current > 0:
        builder.button(text="⬅️ Назад", callback_data=f"design_prev:{current}")

    builder.button(text=f"{current + 1}/{total}", callback_data="design_current")

    if current < total - 1:
        builder.button(text="➡️ Вперед", callback_data=f"design_next:{current}")

    builder.adjust(3)
    return builder.as_markup()


def get_cancel_application_button() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="🚫 Отменить запись", callback_data="request_cancel_application")
    return builder.as_markup()


def get_contact_request_keyboard() -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    builder.button(
        text="📲 Отправить контакт",
        request_contact=True
    )
    builder.adjust(1)
    return builder.as_markup(
        resize_keyboard=True,
        one_time_keyboard=True,
        input_field_placeholder="Нажмите кнопку или введите номер"
    )