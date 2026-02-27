from __future__ import annotations

from io import BytesIO

from gtts import gTTS


def text_to_mp3_bytes(text: str, *, lang: str = "en", tld: str = "co.in") -> bytes:
    cleaned = " ".join((text or "").split()).strip()
    if not cleaned:
        raise ValueError("No text provided for voice generation.")

    fp = BytesIO()
    gTTS(text=cleaned, lang=lang, tld=tld, slow=False).write_to_fp(fp)
    return fp.getvalue()
