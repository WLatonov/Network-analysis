from __future__ import annotations

import re
import unicodedata
from collections.abc import Iterator, Sequence


def repair_mojibake(value: str) -> str:
    """Repair the common UTF-8-as-cp1252 corruption without changing good text."""

    def badness(text: str) -> int:
        return sum(text.count(marker) for marker in ("Ã", "Â", "â€", "ð", "ƒ"))

    for _ in range(2):
        try:
            candidate = value.encode("cp1252").decode("utf-8")
        except (UnicodeEncodeError, UnicodeDecodeError):
            break
        if badness(candidate) >= badness(value):
            break
        value = candidate
    return value


def normalize_text(value: str) -> str:
    value = repair_mojibake(value).lower().replace("œ", "oe").replace("æ", "ae")
    value = "".join(
        char
        for char in unicodedata.normalize("NFKD", value)
        if not unicodedata.combining(char)
    )
    value = re.sub(r"(?<=\w)-\s+(?=\w)", "", value)
    return re.sub(r"\s+", " ", value).strip()


def word_windows(
    words: Sequence[str], size: int = 100, step: int = 100, minimum_words: int = 30
) -> Iterator[tuple[int, str]]:
    for offset in range(0, len(words), step):
        window = words[offset : offset + size]
        if len(window) >= minimum_words:
            yield offset, " ".join(window)

