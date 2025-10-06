
import argparse, time
from common.course_utils import extract_course_token, find_course_any
from common.bloom import bloom_report
from common.rubric import rubric_report
from common import qa_engine

def get_outcomes_node(q):
    c = find_course_any(extract_course_token(q)) or find_course_any(q)
    outs = c.get("learning_outcomes",[]) if c else []
    return {"course": c, "outcomes": outs}

def bloom_node(state):
    rep = bloom_report(state["outcomes"])
    return {**state, "bloom": rep}

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--q", required=True); args = ap.parse_args()
    start = time.time(); low = args.q.lower()
    if any(k in low for k in ["bloom","taxonomy","taksonomi","taksonomia"]):
        s = bloom_node(get_outcomes_node(args.q))
        if not s["course"]: print("Nuk gjeta outcomes për këtë kurs."); print(f"[LangGraph-like] latency: {time.time()-start:.3f}s"); return
        print(f"Bloom për: {s['course']['name']}"); print(f"Histogram: {s['bloom']['hist']}")
        print(f"[LangGraph-like] latency: {time.time()-start:.3f}s"); return
    if "rubric" in low or "rubrika" in low:
        s = get_outcomes_node(args.q)
        if not s["course"]: print("Nuk gjeta outcomes për këtë kurs."); print(f"[LangGraph-like] latency: {time.time()-start:.3f}s"); return
        rr = rubric_report(s["outcomes"]); print(f"Rubrikë për: {s['course']['name']}")
        for lvl, crit in rr.items(): print(lvl, ":", crit)
        print(f"[LangGraph-like] latency: {time.time()-start:.3f}s"); return
    r = qa_engine.answer(args.q); print(r["answer"]); print(f"source: {r.get('source')}"); print(f"[LangGraph-like] latency: {time.time()-start:.3f}s")

if __name__ == "__main__":
    main()
