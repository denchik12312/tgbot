
import re
from typing import Optional

import phonenumbers
from phonenumbers import NumberParseException


def normalize_phone(phone: str) -> Optional[str]:
    digits_only = re.sub(r"\D", "", phone)

    if digits_only.startswith("8") and len(digits_only) == 11:
        digits_only = "7" + digits_only[1:]
    elif digits_only.startswith("9") and len(digits_only) == 10:
        digits_only = "7" + digits_only

    if not digits_only.startswith("7") or len(digits_only) != 11:
        return None

    try:
        parsed = phonenumbers.parse(f"+{digits_only}", None)
        if not phonenumbers.is_valid_number(parsed):
            return None

        formatted = f"+7({digits_only[1:4]}){digits_only[4:7]}-{digits_only[7:9]}-{digits_only[9:11]}"
        return formatted
    except NumberParseException:
        return None


def validate_phone(phone: str) -> bool:
    return normalize_phone(phone) is not None
