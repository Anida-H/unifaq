# common/rag_fallback.py
import json, os
from textwrap import shorten

DATA_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "faculties.json")

def load_flat_items():
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        db = json.load(f)
    items = []
    # shesho db-në në rreshta tekst + path
    def walk(prefix, obj):
        if isinstance(obj, dict):
            for k,v in obj.items():
                walk(prefix + [k], v)
        elif isinstance(obj, list):
            for c in obj:
                name = c.get("name") or c.get("code") or "course"
                path = "/" + "/".join(prefix + [c.get("code") or name])
                ects = c.get("ects")
                lang = c.get("language")
                los  = c.get("learning_outcomes") or []
                row = f"COURSE: {name} | ECTS: {ects} | Language: {lang} | Outcomes: " + "; ".join(los)
                items.append({"text": row, "source": path})
    walk([], db)
    return items

CONTEXT_CACHE = None
def build_context(max_chars=8000):
    global CONTEXT_CACHE
    if CONTEXT_CACHE: return CONTEXT_CACHE
    items = load_flat_items()
    # kontekst i lehtë (s’po bëjmë embeddings këtu)
    lines = []
    for it in items:
        lines.append(f"{it['text']}  [source: {it['source']}]")
    text = "\n".join(lines)
    CONTEXT_CACHE = shorten(text, width=max_chars, placeholder="\n... (truncated) ...")
    return CONTEXT_CACHE

def llm_answer(q: str):
    # përdor OpenAI python v1
    from openai import OpenAI
    client = OpenAI()
    ctx = build_context()
    prompt = f"""
    You are an academic QA agent. Answer ONLY using the context below.
    If information is not present, say you don't know.
    Include a 'source' line with the path(s) you used.

    # Context
    {ctx}

    # User question
    {q}

    # Output format (strict):
    Answer: <one or few lines, concise>
    Source: <one or more /paths separated with ' | '>
    """
    resp = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role":"user","content":prompt}],
        temperature=0.2,
    )
    return resp.choices[0].message.content.strip()
