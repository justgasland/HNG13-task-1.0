# analyzer/models.py
import hashlib
from datetime import datetime
from typing import Dict, Any

# In-memory store: {sha256_hash: dict}
_STORAGE = {}

def get_string_by_value(value: str):
    key = hashlib.sha256(value.encode()).hexdigest()
    return _STORAGE.get(key)

def get_all_strings():
    return list(_STORAGE.values())

def create_string(value: str):
    if not isinstance(value, str):
        raise ValueError("Value must be a string")

    key = hashlib.sha256(value.encode()).hexdigest()
    if key in _STORAGE:
        return None  # Duplicate

    lower_val = value.lower()
    is_palindrome = lower_val == lower_val[::-1]
    unique_chars = len(set(value))
    word_count = len(value.split())
    char_freq = {ch: value.count(ch) for ch in set(value)}

    obj = {
        "id": key,
        "value": value,
        "properties": {
            "length": len(value),
            "is_palindrome": is_palindrome,
            "unique_characters": unique_chars,
            "word_count": word_count,
            "sha256_hash": key,
            "character_frequency_map": char_freq,
        },
        "created_at": datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"),
    }

    _STORAGE[key] = obj
    return obj

def delete_string_by_value(value: str):
    key = hashlib.sha256(value.encode()).hexdigest()
    if key in _STORAGE:
        del _STORAGE[key]
        return True
    return False