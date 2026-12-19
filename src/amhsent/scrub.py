"""Privacy scrubbing, script detection and de-duplication for raw comments.

Nothing here talks to the network. Private *names* cannot be found reliably by
regex, so they are replaced by hand while labeling (write <NAME> in the text).
"""
from __future__ import annotations

import re
import unicodedata

URL_RE = re.compile(r"(https?://\S+|www\.\S+|\b[\w-]+\.(?:com|net|org|et|me|tv|be)/\S*)", re.I)
EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
HANDLE_RE = re.compile(r"(?<![\w])@[\w.]{2,}")
# 10+ digits, optionally separated by spaces, dots, dashes or brackets (phones, IDs).
PHONE_RE = re.compile(r"(?<!\d)\+?(?:\d[\s().-]?){9,14}\d(?!\d)")
WS_RE = re.compile(r"\s+")
PLACEHOLDER_RE = re.compile(r"<(?:URL|EMAIL|USER|PHONE|NAME)>")


def _is_ethiopic(ch: str) -> bool:
    o = ord(ch)
    return (
        0x1200 <= o <= 0x137F  # Ethiopic
        or 0x1380 <= o <= 0x139F  # Ethiopic Supplement
        or 0x2D80 <= o <= 0x2DDF  # Ethiopic Extended
        or 0xAB00 <= o <= 0xAB2F  # Ethiopic Extended-A
    )


def _is_latin_letter(ch: str) -> bool:
    return ch.isalpha() and ch.isascii()


def scrub_text(text: str) -> str:
    """Replace URLs, emails, @handles and phone numbers by placeholders."""
    text = unicodedata.normalize("NFC", text or "")
    text = URL_RE.sub("<URL>", text)
    text = EMAIL_RE.sub("<EMAIL>", text)
    text = HANDLE_RE.sub("<USER>", text)
    text = PHONE_RE.sub("<PHONE>", text)
    return WS_RE.sub(" ", text).strip()


def script_of(text: str) -> str:
    """'ethiopic', 'latin', 'mixed' or 'none' (no letters)."""
    body = PLACEHOLDER_RE.sub("", text)
    e = sum(_is_ethiopic(c) for c in body)
    l = sum(_is_latin_letter(c) for c in body)
    if e + l == 0:
        return "none"
    if l == 0:
        return "ethiopic"
    if e == 0:
        return "latin"
    return "mixed"


def letter_count(text: str) -> int:
    body = PLACEHOLDER_RE.sub("", text)
    return sum(_is_ethiopic(c) or _is_latin_letter(c) for c in body)


def normalize_for_dedup(text: str) -> str:
    body = PLACEHOLDER_RE.sub(" ", text).lower()
    body = "".join(c if (_is_ethiopic(c) or _is_latin_letter(c) or c.isspace()) else " " for c in body)
    return WS_RE.sub(" ", body).strip()


def _shingles(s: str, n: int = 3) -> set[str]:
    s = s.replace(" ", "_")
    return {s[i : i + n] for i in range(max(len(s) - n + 1, 1))}


def jaccard(a: set[str], b: set[str]) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def find_duplicates(rows: list[tuple[str, str]], threshold: float = 0.85) -> set[int]:
    """Return indices to drop. rows = [(video_id, text), ...].

    Exact duplicates (after normalisation) are dropped globally; near-duplicates
    (char-3-gram Jaccard >= threshold) are dropped within the same video.
    The first occurrence is kept.
    """
    drop: set[int] = set()
    seen_exact: dict[str, int] = {}
    norm = [normalize_for_dedup(t) for _, t in rows]
    for i, n in enumerate(norm):
        if n in seen_exact:
            drop.add(i)
        else:
            seen_exact[n] = i
    by_video: dict[str, list[int]] = {}
    for i, (v, _) in enumerate(rows):
        if i not in drop:
            by_video.setdefault(v, []).append(i)
    for idxs in by_video.values():
        sh = {i: _shingles(norm[i]) for i in idxs}
        kept: list[int] = []
        for i in idxs:
            if any(jaccard(sh[i], sh[j]) >= threshold for j in kept):
                drop.add(i)
            else:
                kept.append(i)
    return drop