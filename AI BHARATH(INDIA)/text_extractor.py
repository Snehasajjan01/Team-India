from __future__ import annotations

from io import BytesIO

from PyPDF2 import PdfReader

try:
    from pdfminer.high_level import extract_text as _pdfminer_extract_text  # type: ignore
except Exception:  # pragma: no cover
    _pdfminer_extract_text = None  # type: ignore


def extract_text_from_pdf_bytes(pdf_bytes: bytes) -> str:
    def looks_garbled(t: str) -> bool:
        if not t:
            return True
        sample = t[:4000]
        if "cid:" in sample.lower():
            return True
        bad = sample.count("�")
        if bad >= 3:
            return True
        if any(ch in sample for ch in ["~", "`", "\\", "{", "}", "|"]) and sum(ch.isalpha() for ch in sample) < 30:
            return True
        # If very few spaces for a long sample, it's often extraction junk.
        if len(sample) > 800 and sample.count(" ") < 20:
            return True
        return False

    parts: list[str] = []
    try:
        reader = PdfReader(BytesIO(pdf_bytes))
        for page in reader.pages:
            page_text = page.extract_text() or ""
            if page_text.strip():
                parts.append(page_text)
        text = "\n\n".join(parts).strip()
    except Exception:
        text = ""

    # Fallback: pdfminer can handle some Indian-language PDFs better.
    if looks_garbled(text) and _pdfminer_extract_text is not None:
        try:
            alt = _pdfminer_extract_text(BytesIO(pdf_bytes)) or ""
            alt = alt.strip()
            if alt and not looks_garbled(alt):
                return alt
            if alt and len(alt) > len(text):
                return alt
        except Exception:
            pass

    return text
