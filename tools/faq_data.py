
import json, os

BASE = os.path.dirname(os.path.dirname(__file__))
DATA_PATH = os.path.join(BASE, "data", "faculties.json")

def _iter_courses(db):
    for uni, facs in db.items():
        for fac, progs in facs.items():
            for prog, obj in progs.items():
                for sem_key, sem in obj.items():
                    if not sem_key.startswith("semester_"):
                        continue
                    for c in sem.get("courses", []):
                        c = dict(c)
                        c["__path"] = f"/{uni}/{fac}/{prog}/{sem_key}/{c.get('code','') or c.get('name','')}"
                        yield c

with open(DATA_PATH, "r", encoding="utf-8") as f:
    DB = json.load(f)

COURSES = list(_iter_courses(DB))
