import re
from uuid import UUID

def extract_file_id(url: str) -> UUID | None:
    match = re.search(r'/([0-9a-fA-F-]{36})_', url)
    if match:
        try:
            return UUID(match.group(1))
        except ValueError:
            return None
    return None
