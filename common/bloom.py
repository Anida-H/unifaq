
import re
VERB_MAP = {
  "pershkruaj":"Understand","përshkruaj":"Understand","kupto":"Understand","kuptoje":"Understand",
  "zbato":"Apply","apliko":"Apply",
  "analizo":"Analyze","analizoj":"Analyze",
  "vlereso":"Evaluate","vlerëso":"Evaluate",
  "krijo":"Create","krijoje":"Create"
}

def extract_verb(sentence: str) -> str:
    s = re.sub(r"^\s*(te|të)\s+", "", sentence.strip(), flags=re.I)
    m = re.match(r"([A-Za-zÇçËë]+)", s)
    return m.group(1).lower() if m else ""

def verb_to_bloom(verb: str) -> str:
    return VERB_MAP.get(verb, "Understand")

def bloom_report(outcomes):
    rows, hist = [], {"Remember":0,"Understand":0,"Apply":0,"Analyze":0,"Evaluate":0,"Create":0}
    for o in outcomes or []:
        v = extract_verb(o); level = verb_to_bloom(v)
        hist[level] += 1; rows.append({"outcome": o, "verb": v or "-", "level": level})
    return {"rows": rows, "hist": hist}
