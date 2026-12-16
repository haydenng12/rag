import re


def chunks(text, size=240, overlap=32):
    """Keep original whitespace and never cross a page or table record."""
    if not 0 <= overlap < size:
        raise ValueError("Invalid window")
    words = list(re.finditer(r"\S+", text))
    for start in range(0, len(words), size - overlap):
        end = min(start + size, len(words))
        yield text[words[start].start():words[end - 1].end()]
        if end == len(words):
            break
