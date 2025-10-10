
import os, subprocess, shlex
from fastapi import FastAPI, Query, Response 
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

BASE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = {
  "autogen": os.path.join(BASE, "autogen_run.py"),
  "langgraph": os.path.join(BASE, "langgraph_run.py"),
  "crewai": os.path.join(BASE, "crewai_run.py"),
}

app = FastAPI(title="UniFAQ KS API")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

def run_script(path, q):
    if not os.path.exists(path): return f"[ERROR] Script not found: {path}"
    cmd = f'python "{path}" --q "{q}"'
    p = subprocess.run(shlex.split(cmd), capture_output=True, text=True, cwd=BASE)
    if p.returncode != 0: return f"[ERROR] {p.stderr or 'Script failed'}"
    return p.stdout

@app.get("/ask")
def ask(q: str = Query(...), framework: str = Query("autogen")):
    fw = framework.lower()
    path = SCRIPTS.get(fw)
    if not path: return {"framework": fw, "output": "[ERROR] Framework i panjohur."}
    out = run_script(path, q); return {"framework": fw, "output": out}

@app.get("/")
def root(): return {"ok": True, "endpoints": ["/ask"]}

@app.get("/favicon.ico")
def favicon(): return Response(status_code=204)



# Shërbe skedarët statikë direkt nga rrënja e projektit
app.mount("/", StaticFiles(directory=".", html=True), name="static")
