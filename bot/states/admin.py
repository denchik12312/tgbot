
from aiogram.fsm.state import State, StatesGroup


class AdminScheduleStates(StatesGroup):

    waiting_for_datetime = State()
    waiting_for_client_confirmation = State()
    waiting_for_reschedule = State()


class AdminBroadcastStates(StatesGroup):

    waiting_for_message = State()
    confirming_broadcast = State()


class AdminPriceStates(StatesGroup):
    waiting_for_prices = State()


class AdminDesignStates(StatesGroup):
    waiting_for_photos = State()


class AdminCancelStates(StatesGroup):
    waiting_for_reason = State()
    confirm_cancel = State()


class AdminApproveStates(StatesGroup):
    waiting_for_review = State()

class AdminSettingsStates(StatesGroup):
    waiting_for_phone = State()