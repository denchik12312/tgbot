
import re
from datetime import datetime
from typing import Optional


def parse_datetime(datetime_str: str) -> Optional[datetime]:
    pattern = r"^(\d{2})\.(\d{2})\.(\d{4}):(\d{2}):(\d{2})$"
    match = re.match(pattern, datetime_str)

    if not match:
        return None

    try:
        day, month, year, hour, minute = map(int, match.groups())
        dt = datetime(year, month, day, hour, minute)
        return dt
    except ValueError:
        return None


def validate_datetime_format(datetime_str: str) -> bool:
    return parse_datetime(datetime_str) is not None


def format_datetime(dt: datetime) -> str:
    return dt.strftime("%d.%m.%Y %H:%M")