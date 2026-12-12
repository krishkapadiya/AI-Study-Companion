import re

def is_valid_email(email):
    pattern = r'^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$'
    return re.match(pattern, email) is not None

def is_valid_password(password):
    # Rule: First letter Capital, contains '@', ends in number
    pattern = r'^[A-Z].*@.*\d$'
    return re.match(pattern, password) is not None

def is_valid_phone(phone):
    # Rule: Exactly 10 digits (0-9)
    pattern = r'^\d{10}$'
    return re.match(pattern, phone) is not None
