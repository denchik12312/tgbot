
from aiogram.types import InlineKeyboardMarkup, ReplyKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder, ReplyKeyboardBuilder

def get_admin_main_keyboard() -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    builder.button(text="📊 Статистика")
    builder.button(text="📋 Все заявки")
    builder.button(text="💰 Изменить цены")
    builder.button(text="🎨 Управление дизайнами")
    builder.button(text="📢 Рассылка")
    builder.button(text="⚙️ Настройки")
    builder.adjust(2, 2, 2)
    return builder.as_markup(resize_keyboard=True)

def get_design_item_keyboard(design_id: int, is_active: bool) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    
    if is_active:
        builder.button(text="🚫 Деактивировать", callback_data=f"admin_design_deactivate:{design_id}")
    else:
        builder.button(text="✅ Активировать", callback_data=f"admin_design_activate:{design_id}")
    
    builder.button(text="🗑️ Удалить", callback_data=f"admin_design_delete:{design_id}")
    builder.adjust(2)
    
    return builder.as_markup()

def get_design_management_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="➕ Добавить дизайн", callback_data="add_design")
    builder.button(text="📂 Просмотр галереи", callback_data="show_gallery")
    builder.button(text="❌ Выйти из режима", callback_data="mode_exit")
    builder.adjust(1)
    return builder.as_markup()

def get_application_action_keyboard(application_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(
        text="📝 Рассмотреть", callback_data=f"review:{application_id}"
    )
    builder.button(text="❌ Отменить заявку", callback_data=f"admin_cancel:{application_id}")
    builder.button(text="🔙 Назад к списку", callback_data="back_to_applications")
    builder.adjust(1)
    return builder.as_markup()


def get_appointment_confirmation_keyboard(application_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="✅ Все хорошо", callback_data=f"confirm_appointment:{application_id}")
    builder.button(
        text="❌ Не удобно", callback_data=f"decline_appointment:{application_id}"
    )
    builder.adjust(2)
    return builder.as_markup()


def get_applications_list_keyboard(applications: list, page: int = 1, total_pages: int = 1) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    
    for app in applications:
        status_emoji = "⏳" if app.status == "pending" else "✅"
        phone_display = app.phone[:10] + "..." if len(app.phone) > 10 else app.phone
        builder.button(
            text=f"{status_emoji} #{app.id} - {app.name} ({phone_display})",
            callback_data=f"view_app:{app.id}"
        )
    
    builder.adjust(1)
    
    nav_builder = InlineKeyboardBuilder()
    
    if page > 1:
        nav_builder.button(text="◀️ Предыдущая", callback_data=f"apps_page:{page-1}")
    
    nav_builder.button(text=f"📄 {page}/{total_pages}", callback_data="current_page")
    
    if page < total_pages:
        nav_builder.button(text="Следующая ▶️", callback_data=f"apps_page:{page+1}")
    
    nav_builder.adjust(3)
    
    if applications:
        builder.attach(nav_builder)
    
    return builder.as_markup()


def get_broadcast_confirmation_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="✅ Отправить", callback_data="broadcast_confirm")
    builder.button(text="❌ Отменить", callback_data="broadcast_cancel")
    builder.adjust(2)
    return builder.as_markup()


def get_reschedule_keyboard(application_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(
        text="🔄 Предложить другое время", 
        callback_data=f"reschedule:{application_id}"
    )
    return builder.as_markup()


def get_mode_exit_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="❌ Выйти из режима", callback_data="mode_exit")
    return builder.as_markup()

    
def get_cancel_confirm_keyboard(application_id: int):
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="✅ Подтвердить",
                    callback_data=f"confirm_cancel:{application_id}"
                ),
                InlineKeyboardButton(
                    text="❌ Не отменять",
                    callback_data=f"abort_cancel:{application_id}"
                )
            ]
        ]
    )

def get_admin_slider_keyboard(index: int, total: int, is_active: bool, design_id: int):
    builder = InlineKeyboardBuilder()
    if index > 0:
        builder.button(text="⬅️", callback_data=f"admin_design_prev:{index}")
    builder.button(text=f"{index+1}/{total}", callback_data="slider_current")
    if index + 1 < total:
        builder.button(text="➡️", callback_data=f"admin_design_next:{index}")

    if is_active:
        builder.button(text="🚫 Деактивировать", callback_data=f"admin_design_deactivate:{design_id}")
    else:
        builder.button(text="✅ Активировать", callback_data=f"admin_design_activate:{design_id}")
    builder.button(text="🗑️ Удалить", callback_data=f"admin_design_delete:{design_id}")

    builder.button(text="❌ Выйти из режима", callback_data="mode_exit")
    builder.adjust(3, 2, 1)
    return builder.as_markup()


def get_approve_confirmation_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="✅ Подтвердить", callback_data="approve_confirm")
    builder.button(text="❌ Отменить", callback_data="approve_cancel")
    builder.adjust(2)
    return builder.as_markup()


def get_admin_phone_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="📱 Указать номер телефона", callback_data="set_admin_phone")
    return builder.as_markup()