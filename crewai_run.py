
import argparse, time
from common.course_utils import extract_course_token, find_course_any
from common.bloom import bloom_report
from common.rubric import rubric_report
from common import qa_engine

def agent_planner(q):
    low = q.lower()
    if "rubric" in low or "rubrika" in low: return {"type":"rubric","q":q}
    if any(k in low for k in ["bloom","taxonomy","taksonomi","taksonomia"]): return {"type":"bloom","q":q}
    return {"type":"qa","q":q}

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--q", required=True); args = ap.parse_args()
    start = time.time(); plan = agent_planner(args.q)

    if plan["type"] == "bloom":
        c = find_course_any(extract_course_token(plan["q"])) or find_course_any(plan["q"])
        if not c: print("Nuk gjeta outcomes për këtë kurs."); print(f"[CrewAI-like] latency: {time.time()-start:.3f}s"); return
        rep = bloom_report(c.get("learning_outcomes",[])); print(f"Bloom për: {c['name']}"); print(f"Histogram: {rep['hist']}")
        print(f"[CrewAI-like] latency: {time.time()-start:.3f}s"); return

    if plan["type"] == "rubric":
        c = find_course_any(extract_course_token(plan["q"])) or find_course_any(plan["q"])
        if not c: print("Nuk gjeta outcomes për këtë kurs."); print(f"[CrewAI-like] latency: {time.time()-start:.3f}s"); return
        rr = rubric_report(c.get("learning_outcomes",[])); print(f"Rubrikë për: {c['name']}")
        for lvl, crit in rr.items(): print(lvl, ":", crit)
        print(f"[CrewAI-like] latency: {time.time()-start:.3f}s"); return

    r = qa_engine.answer(plan["q"]); print(r["answer"]); print(f"source: {r.get('source')}"); print(f"[CrewAI-like] latency: {time.time()-start:.3f}s")

if __name__ == "__main__":
    main()
