
import re, unicodedata
from tools.faq_data import COURSES

def strip_diacritics(s: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")

STOPWORDS = {"rubric","rubrika","vleresim","vlerësim","bloom","taxonomy","taksonomi","taksonomia","per","për"}

def _clean_query(q: str) -> str:
    q = strip_diacritics(q.lower().strip().replace('"', '').replace("?", ""))
    q = re.sub(r"\((umib|up)\)\s*$", "", q)
    q = re.sub(r"\s+n[eë]\s+(umib|up)\s*$", "", q)
    q = re.sub(r"[\(\)\[\]\-_,:;]+", " ", q)
    toks = [t for t in q.split() if t and t not in STOPWORDS]
    return " ".join(toks).strip()

def extract_course_token(q: str) -> str:
    if not q: return ""
    low = q.lower()
    m = re.search(r"l[eë]nda\s+(.+)$", low)
    if m: return m.group(1).strip()
    m2 = re.search(r"\b(p[eë]r|per)\s+(.+)$", low)
    if m2: return m2.group(2).strip()
    q2 = re.sub(r"\((umib|up)\)\s*$", "", low)
    q2 = re.sub(r"\s+n[eë]\s+(umib|up)\s*$", "", q2)
    return q2.strip()

def find_course_any(query: str):
    if not query: return None
    q = _clean_query(query)
    for c in COURSES:
        name = strip_diacritics(c.get("name","").lower())
        code = strip_diacritics(c.get("code","").lower())
        both = (code + " " + name).strip()
        if q == code or q in name or both.startswith(q):
            return c
    return None
