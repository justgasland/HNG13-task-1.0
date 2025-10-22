# analyzer/utils.py
import re
from typing import Dict, Any

def parse_natural_language(query: str) -> Dict[str, Any]:
    query = query.strip().lower()
    filters = {}

    # "all single word palindromic strings"
    if "single word" in query and ("palindrom" in query or "palindrome" in query):
        filters["word_count"] = 1
        filters["is_palindrome"] = True

    # "palindromic strings"
    elif "palindrom" in query or "palindrome" in query:
        filters["is_palindrome"] = True

    # "strings longer than 10 characters"
    match = re.search(r"longer than (\d+) characters?", query)
    if match:
        n = int(match.group(1))
        filters["min_length"] = n + 1

    # "strings containing the letter z" or "containing ... X"
    letter_match = re.search(r"containing.*letter ([a-zA-Z])", query)
    if letter_match:
        filters["contains_character"] = letter_match.group(1)
    elif "containing" in query and " z" in f" {query} ":
        filters["contains_character"] = "z"
    elif "containing the letter z" in query:
        filters["contains_character"] = "z"

    if not filters:
        raise ValueError("Unable to parse natural language query")

    return filters