import re
from typing import Optional, Tuple


class PhoneValidationError(Exception):
    pass


class PhoneValidator:
    
    @classmethod
    def validate_and_format(cls, phone: str) -> Tuple[bool, Optional[str], Optional[str]]:

        if not phone:
            return False, None, "Номер телефона не может быть пустым"
            
        phone = phone.strip()
        
        digits = cls.extract_digits(phone)
        
        if len(digits) == 11 and digits.startswith(('7', '8')):
            formatted = f"+7({digits[1:4]}){digits[4:7]}-{digits[7:9]}-{digits[9:11]}"
            return True, formatted, None
        elif len(digits) == 10:
            formatted = f"+7({digits[0:3]}){digits[3:6]}-{digits[6:8]}-{digits[8:10]}"
            return True, formatted, None
        elif len(digits) == 11 and digits.startswith('7'):
            formatted = f"+7({digits[1:4]}){digits[4:7]}-{digits[7:9]}-{digits[9:11]}"
            return True, formatted, None
        elif len(digits) == 12 and digits.startswith('7') and phone.startswith('+'):
            formatted = f"+7({digits[1:4]}){digits[4:7]}-{digits[7:9]}-{digits[9:11]}"
            return True, formatted, None
            
        return False, None, (
            "❌ Неверный формат номера.\n\n"
            "Пожалуйста, введите номер в одном из форматов:\n"
            "• 89991234567\n"
            "• +79991234567\n"
            "• 8 (999) 123-45-67\n"
            "• +7 999 123 45 67\n"
            "• 9991234567\n\n"
            "Или просто отправьте контакт через кнопку ниже 👇"
        )
    
    @classmethod
    def extract_digits(cls, phone: str) -> str:
        return re.sub(r'\D', '', phone)
    
    @classmethod
    def normalize_phone(cls, phone: str) -> str:
        digits = cls.extract_digits(phone)
        
        if len(digits) == 10:
            return f"7{digits}"
        elif len(digits) == 11 and digits.startswith('8'):
            return f"7{digits[1:]}"
        elif len(digits) == 11 and digits.startswith('7'):
            return digits
        elif len(digits) == 12 and digits.startswith('7'):
            return digits[1:]
        
        return digits