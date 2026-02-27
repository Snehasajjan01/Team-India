from __future__ import annotations

import os
import re
from typing import Optional
import unicodedata
from urllib.parse import urlparse

try:
    from openai import OpenAI  # type: ignore
except Exception:  # pragma: no cover
    OpenAI = None  # type: ignore

try:
    from langdetect import detect as _ld_detect  # type: ignore
except Exception:  # pragma: no cover
    _ld_detect = None  # type: ignore

try:
    from deep_translator import GoogleTranslator  # type: ignore
except Exception:  # pragma: no cover
    GoogleTranslator = None  # type: ignore


_BULLET_LINE_RE = re.compile(r"^\s*([-*•]|(\d+[\).\]]))\s+")
_URL_RE = re.compile(r"(?i)\b((?:https?://|www\.)[^\s<>\]]+)")
_DATE_RE = re.compile(
    r"(?i)\b(\d{1,2}[-/]\d{1,2}[-/]\d{2,4}|\d{1,2}\s+[A-Za-z]{3,9}\s+\d{4}|[A-Za-z]{3,9}\s+\d{1,2},\s*\d{4})\b"
)

_CID_RE = re.compile(r"\(cid:\s*\d+\)", flags=re.I)


def _normalize_text(text: str) -> str:
    """
    Reduce PDF extraction noise ("scratch text") while keeping Indian scripts.
    """
    t = text or ""
    t = _CID_RE.sub(" ", t)
    # Drop control chars (keep \n for structure).
    t = "".join(ch for ch in t if ch == "\n" or (ord(ch) >= 32 and ord(ch) != 127))
    # Remove common zero-width chars.
    t = t.replace("\u200b", "").replace("\u200c", "").replace("\u200d", "").replace("\ufeff", "")
    # Collapse long punctuation runs.
    t = re.sub(r"[|]{2,}", " ", t)
    t = re.sub(r"[_]{3,}", " ", t)
    t = re.sub(r"[-]{4,}", " ", t)
    # IMPORTANT: keep newlines; collapse only horizontal whitespace.
    t = re.sub(r"[ \t\f\v]+", " ", t)
    # Normalize newlines a bit.
    t = re.sub(r"\n{3,}", "\n\n", t)
    # Trim spaces around newlines.
    t = re.sub(r"[ \t]+\n", "\n", t)
    t = re.sub(r"\n[ \t]+", "\n", t)
    return t.strip()


def _looks_garbled_string(text: str) -> bool:
    s = (text or "").strip()
    if len(s) < 10:
        return False

    # Obvious PDF encoding artifacts.
    if "cid:" in s.lower():
        return True
    if "�" in s:
        return True
    if re.search(r"[~`\\\[\]\{\}\|]{4,}", s):
        return True

    total = len(s)
    letters = sum(ch.isalpha() for ch in s)
    digits = sum(ch.isdigit() for ch in s)
    spaces = sum(ch.isspace() for ch in s)
    punct = sum((not ch.isalnum()) and (not ch.isspace()) for ch in s)

    # If it has almost no letters but lots of punctuation, it's likely garbage.
    if total >= 25 and letters / total < 0.18 and punct / total > 0.22:
        return True

    # Many "private use" or unassigned codepoints can indicate bad extraction.
    weird_cats = 0
    for ch in s[:200]:
        cat = unicodedata.category(ch)
        if cat in {"Co", "Cn"}:
            weird_cats += 1
    if weird_cats >= 3:
        return True

    # Titles should have some letters.
    if letters == 0 and (digits + spaces) < total:
        return True

    return False


def _one_paragraph(text: str) -> str:
    text = (text or "").strip()
    text = re.sub(r"^\s*(summary|summarize|tl;dr)\s*[:\-]\s*", "", text, flags=re.I)
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    lines = [_BULLET_LINE_RE.sub("", ln).strip() for ln in lines if ln.strip()]
    joined = " ".join(lines)
    joined = re.sub(r"\s+", " ", joined).strip()
    return joined


def _word_count(text: str) -> int:
    return len(re.findall(r"\b[\w']+\b", text))


_STOPWORDS = {
    "a",
    "an",
    "and",
    "are",
    "as",
    "at",
    "be",
    "been",
    "by",
    "can",
    "could",
    "did",
    "do",
    "does",
    "for",
    "from",
    "had",
    "has",
    "have",
    "how",
    "if",
    "in",
    "into",
    "is",
    "it",
    "its",
    "may",
    "might",
    "more",
    "most",
    "not",
    "of",
    "on",
    "or",
    "our",
    "should",
    "so",
    "such",
    "than",
    "that",
    "the",
    "their",
    "them",
    "then",
    "there",
    "these",
    "they",
    "this",
    "those",
    "to",
    "too",
    "under",
    "was",
    "we",
    "were",
    "what",
    "when",
    "where",
    "which",
    "who",
    "why",
    "will",
    "with",
    "would",
    "you",
    "your",
}


_SIMPLE_REPLACEMENTS = {
    "beneficiaries": "people",
    "beneficiary": "person",
    "eligible": "allowed",
    "eligibility": "who can apply",
    "utilize": "use",
    "commence": "start",
    "terminate": "end",
    "approximately": "about",
    "assistance": "help",
    "facilitate": "help",
    "implementation": "working",
    "subsidy": "price support",
    "grievance": "complaint",
    "redressal": "help for complaints",
    "application": "form",
    "applicant": "person applying",
}


def _split_sentences(text: str) -> list[str]:
    cleaned = re.sub(r"\s+", " ", (text or "").strip())
    if not cleaned:
        return []
    parts = re.split(r"(?<=[.!?])\s+", cleaned)
    out: list[str] = []
    for s in parts:
        s = s.strip()
        if len(s) < 25:
            continue
        out.append(s)
    return out


def _tokenize(text: str) -> list[str]:
    return [w.lower() for w in re.findall(r"[A-Za-z']+", text or "")]

def _safe_detect_lang(text: str) -> str:
    sample = (text or "").strip()
    if not sample:
        return "en"
    sample = sample[:4000]
    if _ld_detect is None:
        return "en"
    try:
        lang = _ld_detect(sample)
        # Normalize a few common outputs.
        if lang in {"hi", "en", "kn", "te", "ta"}:
            return lang
        return lang or "en"
    except Exception:
        return "en"


def _translate(text: str, *, target_lang: str, source_lang: str = "auto") -> str:
    cleaned = " ".join((text or "").split()).strip()
    if not cleaned:
        return ""
    if target_lang == source_lang:
        return cleaned
    if GoogleTranslator is None:
        return cleaned
    try:
        return GoogleTranslator(source=source_lang, target=target_lang).translate(cleaned) or cleaned
    except Exception:
        return cleaned


def _first_title_line(lines: list[str]) -> str:
    for ln in lines[:40]:
        s = re.sub(r"\s+", " ", ln).strip()
        if len(s) < 6:
            continue
        if _looks_garbled_string(s):
            continue
        # Skip obviously non-title noise.
        if re.search(r"(?i)\b(page|chapter|contents|index|table of contents)\b", s):
            continue
        if re.search(r"(?i)\b(government of|ministry of|department of)\b", s) and len(s) > 80:
            continue
        return s[:140]
    return ""


def _clean_value(text: str, *, max_len: int = 420) -> str:
    t = _normalize_text(text)
    if not t:
        return ""
    # Remove headings/bullets and collapse whitespace.
    lines = [ln.strip() for ln in t.splitlines() if ln.strip()]
    lines = [_BULLET_LINE_RE.sub("", ln).strip() for ln in lines if ln.strip()]
    t = " ".join(lines)
    t = re.sub(r"\s+", " ", t).strip()
    if len(t) > max_len:
        t = t[:max_len].rsplit(" ", 1)[0].strip()
    if _looks_garbled_string(t):
        return ""
    return t


def _extract_url(text: str) -> str:
    m = _URL_RE.search(text or "")
    if not m:
        return ""
    url = m.group(1).rstrip(").,;]")
    if url.lower().startswith("www."):
        url = "https://" + url
    try:
        parsed = urlparse(url)
        if parsed.scheme and parsed.netloc:
            return url
    except Exception:
        pass
    return url


def _extract_date(text: str) -> str:
    m = _DATE_RE.search(text or "")
    return (m.group(1).strip() if m else "")


def _extract_section_by_keywords(lines: list[str], keywords: list[str], *, max_lines: int = 10) -> str:
    if not lines:
        return ""
    # Find first line containing any keyword, then capture following content until a new heading.
    kw_lower = [k.lower() for k in keywords]
    for i, ln in enumerate(lines):
        low = ln.lower()
        if any(k in low for k in kw_lower):
            chunk: list[str] = []
            for j in range(i + 1, min(len(lines), i + 1 + max_lines)):
                nxt = lines[j].strip()
                if not nxt:
                    if chunk:
                        break
                    continue
                nxt_low = nxt.lower()
                # Stop if we hit another likely heading.
                if any(k in nxt_low for k in kw_lower):
                    continue
                if re.match(r"(?i)^(eligibility|benefits|documents|required|how to apply|application process|procedure|important|note)\b", nxt):
                    break
                if re.match(r"^(पात्रता|लाभ|आवश्यक|दस्तावेज|कैसे|आवेदन|प्रक्रिया|महत्वपूर्ण|नोट)\b", nxt):
                    break
                chunk.append(nxt)
            return _clean_value("\n".join(chunk))
    return ""


def _extract_labeled_block(text: str, labels: list[str], stop_labels: list[str], *, max_len: int = 420) -> str:
    """
    Extract inline blocks like:
    Eligibility: ....
    Benefits - ....
    """
    if not text:
        return ""
    joined_labels = "|".join(re.escape(l) for l in labels if l)
    joined_stops = "|".join(re.escape(s) for s in stop_labels if s)
    if not joined_labels:
        return ""
    # Capture text after label until next stop label or end.
    pattern = rf"(?is)\b(?:{joined_labels})\b\s*[:\-–]\s*(.+?)(?=\n\s*(?:{joined_stops})\b\s*[:\-–]|\n\s*\n|$)"
    m = re.search(pattern, text)
    if not m:
        return ""
    return _clean_value(m.group(1), max_len=max_len)


def extract_government_scheme_json(
    full_text: str,
    *,
    output_lang: str = "en",
) -> dict:
    """
    Offline-first structured extraction into a fixed schema.
    output_lang: 'en' | 'hi' | 'kn' | 'te' | 'ta'
    """
    raw = (full_text or "").strip()
    raw = _normalize_text(raw.replace("\r", "\n").replace("\t", " "))
    lines = [ln.strip() for ln in raw.splitlines()]
    lines = [ln for ln in lines if ln]

    source_lang = _safe_detect_lang(raw)

    title = _first_title_line(lines)
    official_link = _extract_url(raw)
    last_updated = ""

    # Prefer explicit "last updated" lines.
    for ln in lines[:200]:
        if re.search(r"(?i)\b(last updated|updated on|last revised)\b", ln) or re.search(r"(अद्यतन|अपडेट|दिनांक|दिनांक:)", ln):
            last_updated = _extract_date(ln) or _extract_date(raw)
            if last_updated:
                break
    if not last_updated:
        last_updated = _extract_date(raw)

    eligibility = _extract_section_by_keywords(
        lines,
        ["eligibility", "who can apply", "eligibile", "criteria", "पात्रता", "योग्यता", "कौन आवेदन", "अर्हता"],
        max_lines=12,
    )
    benefits = _extract_section_by_keywords(
        lines,
        ["benefits", "what you get", "assistance", "support", "लाभ", "सुविधा", "सहायता", "प्रोत्साहन"],
        max_lines=12,
    )
    documents_required = _extract_section_by_keywords(
        lines,
        ["documents", "required documents", "documents required", "documents needed", "आवश्यक दस्तावेज", "दस्तावेज", "जरूरी दस्तावेज"],
        max_lines=12,
    )
    application_process = _extract_section_by_keywords(
        lines,
        ["how to apply", "application process", "procedure", "steps", "apply", "आवेदन प्रक्रिया", "कैसे आवेदन", "कैसे अप्लाई", "प्रक्रिया"],
        max_lines=14,
    )

    # If headings are missing, try inline "Label: value" extraction.
    if not eligibility:
        eligibility = _extract_labeled_block(
            raw,
            labels=["Eligibility", "Who can apply", "Criteria", "पात्रता", "योग्यता", "अर्हता"],
            stop_labels=["Benefits", "Documents", "How to apply", "Application process", "लाभ", "दस्तावेज", "आवेदन प्रक्रिया", "प्रक्रिया"],
            max_len=420,
        )
    if not benefits:
        benefits = _extract_labeled_block(
            raw,
            labels=["Benefits", "Assistance", "Support", "लाभ", "सहायता", "सुविधा", "प्रोत्साहन"],
            stop_labels=["Eligibility", "Documents", "How to apply", "Application process", "पात्रता", "दस्तावेज", "आवेदन प्रक्रिया", "प्रक्रिया"],
            max_len=420,
        )
    if not documents_required:
        documents_required = _extract_labeled_block(
            raw,
            labels=["Documents", "Documents required", "Required documents", "आवश्यक दस्तावेज", "दस्तावेज", "जरूरी दस्तावेज"],
            stop_labels=["Eligibility", "Benefits", "How to apply", "Application process", "पात्रता", "लाभ", "आवेदन प्रक्रिया", "प्रक्रिया"],
            max_len=420,
        )
    if not application_process:
        application_process = _extract_labeled_block(
            raw,
            labels=["How to apply", "Application process", "Procedure", "Steps", "आवेदन प्रक्रिया", "कैसे आवेदन", "कैसे अप्लाई", "प्रक्रिया"],
            stop_labels=["Eligibility", "Benefits", "Documents", "पात्रता", "लाभ", "दस्तावेज"],
            max_len=460,
        )

    # Target group heuristic.
    target_group = ""
    tg_hits = []
    tg_keywords = [
        ("farmers", ["farmer", "farmers", "किसान", "कृषक"]),
        ("students", ["student", "students", "विद्यार्थी", "छात्र", "छात्रा"]),
        ("women", ["women", "woman", "महिला", "स्त्री"]),
        ("senior citizens", ["senior citizen", "elderly", "वरिष्ठ नागरिक", "बुजुर्ग"]),
        ("workers", ["worker", "labour", "labor", "मजदूर", "श्रमिक"]),
        ("families", ["family", "household", "परिवार", "गृहस्थ"]),
        ("small businesses", ["msme", "small business", "enterprise", "व्यवसाय", "उद्यम"]),
        ("persons with disabilities", ["disability", "disabled", "दिव्यांग", "विकलांग"]),
    ]
    sample_low = raw.lower()
    for label, keys in tg_keywords:
        if any(k.lower() in sample_low for k in keys):
            tg_hits.append(label)
    if tg_hits:
        target_group = ", ".join(sorted(set(tg_hits)))
    else:
        target_group = "general public"

    data = {
        "domain": "government_scheme",
        "title": _clean_value(title, max_len=140),
        "target_group": _clean_value(target_group, max_len=120),
        "eligibility": eligibility,
        "benefits": benefits,
        "documents_required": documents_required,
        "application_process": application_process,
        "official_link": official_link,
        "last_updated": _clean_value(last_updated, max_len=40),
    }

    # Translate values if needed (no API key; uses free translate provider).
    output_lang = (output_lang or "en").strip().lower()
    if output_lang in {"en", "hi", "kn", "te", "ta"} and output_lang != source_lang:
        # Translate through English for stability if source is not supported well.
        for k in list(data.keys()):
            if k == "domain":
                continue
            if k in {"official_link"}:
                continue
            val = data.get(k, "")
            if not val:
                continue
            # Translate from detected language to target.
            data[k] = _translate(val, source_lang="auto", target_lang=output_lang)

    return data


def _make_spoken_script_from_json(data: dict, *, lang: str = "en") -> str:
    title = (data.get("title") or "this scheme").strip()
    tg = (data.get("target_group") or "").strip()
    el = (data.get("eligibility") or "").strip()
    ben = (data.get("benefits") or "").strip()
    docs = (data.get("documents_required") or "").strip()
    proc = (data.get("application_process") or "").strip()

    # Keep it short; avoid reading URLs aloud.
    base = (
        f"This is about {title}. "
        + (f"It is mainly for {tg}. " if tg else "")
        + (f"Eligibility: {el}. " if el else "")
        + (f"Benefits: {ben}. " if ben else "")
        + (f"Documents needed: {docs}. " if docs else "")
        + (f"How to apply: {proc}. " if proc else "")
        + "Please check the official website or your local office for the latest details."
    )
    base = _clean_value(base, max_len=900)

    # Ensure voice stays under ~2 minutes:
    # - English: keep roughly <= 260 words
    # - Other languages: keep <= ~1400 characters (heuristic)
    if lang == "en":
        words = base.split()
        if len(words) > 260:
            base = " ".join(words[:260]).rstrip(" ,;:.") + "."
    else:
        if len(base) > 1400:
            base = base[:1400].rsplit(" ", 1)[0].strip().rstrip(" ,;:.") + "."

    return base


def generate_scheme_json_and_script(full_text: str, *, output_lang: str = "en") -> tuple[dict, str, str]:
    """
    Returns: (schema_json, spoken_script, tts_lang)
    """
    output_lang = (output_lang or "en").strip().lower()
    if output_lang not in {"en", "hi", "kn", "te", "ta"}:
        output_lang = "en"
    data = extract_government_scheme_json(full_text, output_lang=output_lang)
    script_en = _make_spoken_script_from_json(data, lang="en")

    # If the extracted fields are not in the requested language (or script is English), translate script too.
    if output_lang != "en":
        script = _translate(script_en, source_lang="en", target_lang=output_lang)
    else:
        script = script_en

    return data, script, output_lang


def format_plain_explanation(data: dict) -> str:
    """
    Plain text output:
    1) About
    2) Who should apply
    plus key details (benefits/docs/process/link/updated)
    """
    title = (data.get("title") or "").strip()
    if not title:
        title = "Government scheme document"

    about_bits = [title]
    if data.get("last_updated"):
        about_bits.append(f"Last updated: {data.get('last_updated')}")
    about = " | ".join(about_bits)

    who_bits: list[str] = []
    tg = (data.get("target_group") or "").strip()
    el = (data.get("eligibility") or "").strip()
    if tg:
        who_bits.append(tg)
    if el:
        who_bits.append(el)
    who = " ".join(who_bits).strip() or "See eligibility details in the document."

    lines: list[str] = []
    lines.append(f"1) About: {about}")
    lines.append(f"2) Who should apply: {who}")

    if data.get("benefits"):
        lines.append(f"Benefits: {data.get('benefits')}")
    if data.get("documents_required"):
        lines.append(f"Documents required: {data.get('documents_required')}")
    if data.get("application_process"):
        lines.append(f"Application process: {data.get('application_process')}")
    if data.get("official_link"):
        lines.append(f"Official link: {data.get('official_link')}")

    return "\n".join(lines).strip()


def make_three_line_summary(data: dict) -> str:
    """
    Exactly 3 lines, short and clean.
    """
    title = (data.get("title") or "").strip() or "This scheme"
    tg = (data.get("target_group") or "").strip() or "people who need it"
    el = (data.get("eligibility") or "").strip()
    ben = (data.get("benefits") or "").strip()
    proc = (data.get("application_process") or "").strip()
    link = (data.get("official_link") or "").strip()

    l1 = f"About: {title}."
    l2 = f"Who should apply: {tg}" + (f" ({el})." if el else ".")
    if ben:
        l2 = (l2.rstrip(".") + f" Benefits: {ben}.")
    l3 = "How to apply: " + (proc if proc else "Follow the steps in the document or ask your local office.") + (f" Official link: {link}." if link else "")

    # Keep each line reasonably short.
    def clamp(line: str, max_chars: int = 180) -> str:
        s = " ".join((line or "").split()).strip()
        if len(s) <= max_chars:
            return s
        return s[:max_chars].rsplit(" ", 1)[0].rstrip(" ,;:.") + "."

    return "\n".join([clamp(l1), clamp(l2), clamp(l3)])

def _offline_extractive_explanation(full_text: str) -> str:
    text = _truncate_for_speed(full_text, max_chars=20000)
    sentences = _split_sentences(text)
    if not sentences:
        return ""

    freqs: dict[str, int] = {}
    for w in _tokenize(text):
        if len(w) <= 2 or w in _STOPWORDS:
            continue
        freqs[w] = freqs.get(w, 0) + 1

    def score_sentence(s: str) -> float:
        words = _tokenize(s)
        if not words:
            return 0.0
        score = 0.0
        for w in words:
            if w in _STOPWORDS or len(w) <= 2:
                continue
            score += freqs.get(w, 0)
        length = max(1, len(words))
        return score / (length ** 0.75)

    ranked = sorted(((score_sentence(s), i, s) for i, s in enumerate(sentences)), reverse=True)

    picked: list[tuple[int, str]] = []
    current_words = 0
    for _, i, s in ranked:
        if current_words >= 140:
            break
        s_wc = _word_count(s)
        if s_wc > 35:
            continue
        if current_words + s_wc > 155:
            continue
        picked.append((i, s))
        current_words += s_wc
        if current_words >= 120:
            break

    picked.sort(key=lambda x: x[0])
    draft = " ".join(s for _, s in picked).strip()
    if not draft:
        draft = sentences[0].strip()

    simplified = draft
    for k, v in _SIMPLE_REPLACEMENTS.items():
        simplified = re.sub(rf"\b{k}\b", v, simplified, flags=re.I)

    # Minor readability cleanup after replacements.
    simplified = re.sub(r"^\s*who can apply\b", "Who can apply", simplified, flags=re.I)
    simplified = re.sub(r"(?<=[.!?])\s*who can apply\b", " Who can apply", simplified, flags=re.I)
    simplified = re.sub(r"\s+", " ", simplified).strip()
    return _ensure_120_150_words(simplified)

def _truncate_for_speed(full_text: str, *, max_chars: int = 16000) -> str:
    text = (full_text or "").strip()
    if len(text) <= max_chars:
        return text
    head = text[:12000].rstrip()
    tail = text[-4000:].lstrip()
    return f"{head}\n\n[...content skipped for length...]\n\n{tail}"


def _ensure_120_150_words(text: str) -> str:
    text = _one_paragraph(text)
    wc = _word_count(text)

    if wc > 150:
        sentences = re.split(r"(?<=[.!?])\s+", text)
        kept: list[str] = []
        for s in sentences:
            candidate = " ".join(kept + [s]).strip()
            if _word_count(candidate) <= 150:
                kept.append(s)
            else:
                break
        text = " ".join(kept).strip() or text
        wc = _word_count(text)

    if wc < 120:
        fillers = [
            "If you want to use this, ask your nearest office, school, or panchayat for the exact steps and dates.",
            "Keep your Aadhaar, mobile number, and bank details ready if the form asks for them.",
            "Check the last date and where to apply, because rules can change from place to place.",
            "If you face any problem, you can raise a complaint at the helpdesk or the local office.",
            "Share this information with family members or neighbors who may benefit.",
            "If you are unsure, take help from a trusted teacher, NGO worker, or panchayat staff.",
        ]
        for f in fillers:
            if _word_count(text) >= 120:
                break
            candidate = (text + " " + f).strip()
            if _word_count(candidate) <= 150:
                text = candidate
            else:
                break

    if _word_count(text) < 120:
        extra = (
            "This explanation is meant to be simple and helpful, so always confirm the official details before applying."
        )
        candidate = (text + " " + extra).strip()
        if _word_count(candidate) <= 150:
            text = candidate

    # Final safety trim if fillers pushed over.
    if _word_count(text) > 150:
        sentences = re.split(r"(?<=[.!?])\s+", text)
        kept: list[str] = []
        for s in sentences:
            candidate = " ".join(kept + [s]).strip()
            if _word_count(candidate) <= 150:
                kept.append(s)
            else:
                break
        text = " ".join(kept).strip() or text

    return text


def generate_simple_explanation(
    full_text: str,
    *,
    api_key: Optional[str] = None,
    model: Optional[str] = None,
    timeout_seconds: float = 18.0,
) -> str:
    # Default: no API key needed (offline extractive explanation).
    # If OPENAI_API_KEY is set, we will use it for better quality.
    api_key = api_key or os.getenv("OPENAI_API_KEY", "").strip()
    if not api_key or OpenAI is None:
        offline = _offline_extractive_explanation(full_text)
        if not offline:
            raise RuntimeError("Could not generate explanation from this PDF text.")
        return offline

    model = (model or os.getenv("OPENAI_MODEL") or "gpt-4o-mini").strip()
    client = OpenAI(api_key=api_key, timeout=timeout_seconds)

    source = _truncate_for_speed(full_text)

    system = (
        "You turn long government and policy documents into a short, friendly spoken explanation "
        "for an Indian rural audience."
    )

    prompt = f"""
Write a single-paragraph spoken-style explanation based on the document below.

Strict rules:
- Use simple English for rural listeners in India.
- 120 to 150 words only.
- One paragraph only. No headings. No bullet points. No numbering.
- Do not use legal or technical jargon. Use short, clear sentences.
- Do not say “summary” or “in summary”.
- Sound like a helpful person explaining on voice.

Document text:
{source}
""".strip()

    try:
        resp = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": prompt},
            ],
            temperature=0.4,
        )
        out = _ensure_120_150_words(resp.choices[0].message.content or "")
    except Exception:
        offline = _offline_extractive_explanation(full_text)
        if not offline:
            raise
        return offline

    wc = _word_count(out)
    if 120 <= wc <= 150:
        return out

    # Fast local trim if too long (avoid another API call).
    if wc > 150:
        out = _ensure_120_150_words(out)
        if 120 <= _word_count(out) <= 150:
            return out

    # If too short (or trimming got too short), ask once to fix length precisely.
    fix_prompt = f"""
Rewrite the text below into ONE paragraph of 120 to 150 words.
Rules: simple English, rural Indian audience, friendly spoken tone, no bullets, no headings, do not say “summary”.

Text:
{out}
""".strip()

    try:
        resp2 = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": fix_prompt},
            ],
            temperature=0.4,
        )
        fixed = _ensure_120_150_words(resp2.choices[0].message.content or "")
        return fixed
    except Exception:
        offline = _offline_extractive_explanation(full_text)
        if not offline:
            raise
        return offline
