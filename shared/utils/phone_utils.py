import re

def format_phone_number(value: str, region) -> str:
    """
    Normalizes phone numbers to the format: '+998 XX XXX XX XX'.
    Accepts various input formats like '+998XX XXXXXXX', '+998-XX-XXX-XX-XX', or '+998(XX)XXXXXXX'.
    """

    print("[Format phone number] >> Received phone number: {}".format(value))

    if not isinstance(value, str):
        raise ValueError("Phone number must be a string.")

    # Remove all spaces, parentheses, dashes, and other non-numeric characters (except +)
    value = re.sub(r"[^\d+]", "", value)  # Keep only + and digits

    # Ensure it starts with +998 and has exactly 9 digits after it
    if not value.startswith("+998"):
        raise ValueError("Phone number must start with '+998'.")

    # Extract only the numeric part (remove the '+998' part to check remaining digits)
    number_part = value[4:]

    if not number_part.isdigit() or len(number_part) != 9:
        raise ValueError("Invalid phone number format. Expected: '+998 XX XXX XX XX'")

    # Format correctly: +998 XX XXX XX XX
    formatted_value = f"+998-{number_part[:2]}-{number_part[2:5]}-{number_part[5:7]}-{number_part[7:]}"

    return formatted_value


#
# import phonenumbers
# from phonenumbers.phonenumberutil import NumberParseException
#
# def format_phone_number(value: str, default_region: str = "UZ") -> str:
#     """
#     Parses and formats phone numbers into E.164 (e.g., '+998901234567').
#     Accepts input in any common format (e.g., '+998 90 123 45 67', '(90) 123-4567', etc.)
#     """
#     try:
#         phone = phonenumbers.parse(value, default_region)
#         if not phonenumbers.is_valid_number(phone):
#             raise ValueError("Invalid phone number format.")
#
#         # Return E.164 standardized format: +<country><number>
#         return phonenumbers.format_number(phone, phonenumbers.PhoneNumberFormat.E164)
#     except NumberParseException as e:
#         raise ValueError(f"Phone number parse error: {e}")
