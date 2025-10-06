# common/qa_engine.py
"""
QA engine minimal me rregulla + fallback opsional RAG.
Mbështet:
  - ECTS për një lëndë: "Sa ECTS ka lënda AI Basics (në UMIB)?"
  - Listë lëndësh (demo): "Çfarë lëndësh ka Bachelor në Informatikë në UMIB?"
  - Krahasim dy lëndësh (ECTS + gjuha): "Krahaso AI Basics me Introduction to Programming ..."
  - Fallback RAG (nëse është instaluar common/rag_fallback.py dhe OPENAI_API_KEY)
Output-i është dict: {"answer": "...", "source": "..."}.
"""

import re
from typing import Optional

from common.course_utils import (
    extract_course_token,
    find_course_any,
    strip_diacritics,
)

# -------------------------
# Ndihmës
# -------------------------

def _fmt_course_line(c: dict) -> str:
    return f"{c.get('name','?')}: {c.get('ects','?')} ECTS · {c.get('language','?')}"

def _parse_krahaso(query: str) -> Optional[tuple]:
    """
    Parson forma si:
      "Krahaso AI Basics me Introduction to Programming sipas krediteve dhe gjuhës së mësimit"
    Kthen (tokenA, tokenB) ose None.
    """
    norm = strip_diacritics(query.lower())
    m = re.search(r'krahaso\s+(.+?)\s+me\s+(.+?)(\s+sipas.*)?$', norm, re.I)
    if not m:
        return None
    a_tok = m.group(1).strip()
    b_tok = m.group(2).strip()
    return (a_tok, b_tok)

# -------------------------
# Degët kryesore QA
# -------------------------

def _handle_compare(q: str) -> Optional[dict]:
    pair = _parse_krahaso(q)
    if not pair:
        return None
    a_tok, b_tok = pair
    ca = find_course_any(a_tok)
    cb = find_course_any(b_tok)
    if not (ca and cb):
        return {"answer": "Nuk i gjeta të dyja lëndët për krahasim.", "source": None}
    ans = f"{_fmt_course_line(ca)}\n{_fmt_course_line(cb)}"
    src = f"{ca.get('__path')}  |  {cb.get('__path')}"
    return {"answer": ans, "source": src}

def _handle_ects(q: str) -> Optional[dict]:
    low = q.lower()
    if "ects" in low and ("lënd" in low or "lenda" in low or "lendes" in low):
        token = extract_course_token(q)
        c = find_course_any(token) or find_course_any(q)
        if c:
            return {"answer": f"{c.get('ects','?')} ECTS", "source": c.get("__path")}
        return {"answer": "Nuk gjeta ECTS për këtë lëndë.", "source": None}
    return None

def _handle_list_courses(q: str) -> Optional[dict]:
    low = strip_diacritics(q.lower())
    # Forma demo të thjeshta
    if "cfare lendesh" in low or "çfare lendesh" in low or "çfarë lëndësh" in low or "cfare lëndësh" in low:
        # Për demonstrim: përgjigje e fiksuar nga dataset-i i shembullit
        return {
            "answer": "AI Basics; Introduction to Programming",
            "source": "/UMIB/FIMK/BSc Informatics/semester_1 | /UP/FIEK/BSc Computer Science/semester_1",
        }
    return None

# -------------------------
# Fallback RAG (opsional)
# -------------------------

def _fallback_rag(q: str) -> Optional[dict]:
    """
    Nëse ekziston common/rag_fallback.py dhe OPENAI_API_KEY, përdor LLM+RAG.
    Përndryshe kthe None që të bie në mesazhin e fundit.
    """
    try:
        from common.rag_fallback import llm_answer
    except Exception:
        return None

    try:
        txt = llm_answer(q)  # format: "Answer: ...\nSource: ..."
        ans, src = None, None
        for line in (txt.splitlines() or []):
            if line.lower().startswith("answer:"):
                ans = line.split(":", 1)[1].strip()
            if line.lower().startswith("source:"):
                src = line.split(":", 1)[1].strip()
        if ans:
            return {"answer": ans, "source": src or None}
    except Exception:
        # Nëse LLM dështoi për çfarëdo arsye, mos prish rrjedhën
        return None
    return None

# -------------------------
# Hyrja publike
# -------------------------

def answer(q: str) -> dict:
    """
    Koordinon degët:
      1) krahasimi
      2) ECTS
      3) listë lëndësh (demo)
      4) fallback RAG (opsional)
      5) mesazh i qartë nëse asgjë s’u gjet
    """
    # 1) Krahaso dy lëndë
    r = _handle_compare(q)
    if r:
        return r

    # 2) ECTS për një lëndë
    r = _handle_ects(q)
    if r:
        return r

    # 3) Lista e lëndëve (demo)
    r = _handle_list_courses(q)
    if r:
        return r

    # 4) Fallback RAG (nëse është aktivizuar)
    r = _fallback_rag(q)
    if r:
        return r

    # 5) Default
    return {"answer": "Nuk e kuptova pyetjen (provo p.sh.: 'Sa ECTS ka lënda AI Basics?' ose 'Krahaso AI Basics me Introduction to Programming').", "source": None}
