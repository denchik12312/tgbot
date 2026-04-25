
from datetime import datetime, timedelta
from typing import Optional
import pytz

SAMARA_TIMEZONE = pytz.timezone('Europe/Samara')


def utc_to_samara(utc_dt: datetime) -> datetime:
    if utc_dt.tzinfo is None:
        utc_dt = pytz.UTC.localize(utc_dt)
    
    return utc_dt.astimezone(SAMARA_TIMEZONE)


def samara_to_utc(samara_dt: datetime) -> datetime:
    if samara_dt.tzinfo is None:
        samara_dt = SAMARA_TIMEZONE.localize(samara_dt)
    
    return samara_dt.astimezone(pytz.UTC)


def format_datetime_samara(dt: datetime, format_str: str = "%d.%m.%Y %H:%M") -> str:
    samara_dt = utc_to_samara(dt)
    return samara_dt.strftime(format_str)


def get_current_samara_time() -> datetime:
    return datetime.now(SAMARA_TIMEZONE)


def parse_datetime_samara(datetime_str: str) -> Optional[datetime]:
    from bot.utils.datetime_utils import parse_datetime
    
    dt = parse_datetime(datetime_str)
    if dt:
        samara_dt = SAMARA_TIMEZONE.localize(dt)
        return samara_dt.astimezone(pytz.UTC)
    return None