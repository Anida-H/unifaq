
import argparse, time
from common import qa_engine
from common.course_utils import extract_course_token, find_course_any
from common.bloom import bloom_report
from common.rubric import rubric_report

def strip_diacritics(s: str) -> str:
    import unicodedata
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")

def reformulate(q: str, attempt: int) -> str:
    low = q.lower()
    if attempt == 1: return strip_diacritics(q)
    if attempt == 2:
        if "umib" not in low and "up" not in low:
            return q + " në UMIB"
    if attempt == 3:
        q2 = q.replace(" AI ", " Artificial Intelligence ").replace(" Prog", " Programming")
        return q2
    return q

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--q", required=True); args = ap.parse_args()
    start = time.time(); low = args.q.lower()

    if any(k in low for k in ["bloom","taxonomy","taksonomi","taksonomia"]):
        c = find_course_any(extract_course_token(args.q)) or find_course_any(args.q)
        if not c: print("Nuk gjeta outcomes për këtë kurs."); print(f"[AutoGen-like] latency: {time.time()-start:.3f}s"); return
        rep = bloom_report(c.get("learning_outcomes",[])); print(f"Bloom për: {c['name']}"); print(f"Histogram: {rep['hist']}")
        print(f"[AutoGen-like] latency: {time.time()-start:.3f}s"); return

    if "rubric" in low or "rubrika" in low:
        c = find_course_any(extract_course_token(args.q)) or find_course_any(args.q)
        if not c: print("Nuk gjeta outcomes për këtë kurs."); print(f"[AutoGen-like] latency: {time.time()-start:.3f}s"); return
        rr = rubric_report(c.get("learning_outcomes",[])); print(f"Rubrikë për: {c['name']}")
        for lvl, crit in rr.items(): print(lvl, ":", crit)
        print(f"[AutoGen-like] latency: {time.time()-start:.3f}s"); return

    res = qa_engine.answer(args.q)
    attempts = 0
    while (not res.get("source")) and attempts < 3:
        attempts += 1
        q2 = reformulate(args.q, attempts)
        res = qa_engine.answer(q2)

    print(res["answer"]); print(f"source: {res.get('source')}"); print(f"[AutoGen-like + self-critique x{attempts}] latency: {time.time()-start:.3f}s")

if __name__ == "__main__":
    main()
