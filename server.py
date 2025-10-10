import os, subprocess, shlex
from fastapi import FastAPI, Query, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

# Rruga bazë e projektit
BASE = os.path.dirname(os.path.abspath(__file__))

# Lidhja me tre skriptet e frameworkëve
SCRIPTS = {
    "autogen": os.path.join(BASE, "autogen_run.py"),
    "langgraph": os.path.join(BASE, "langgraph_run.py"),
    "crewai": os.path.join(BASE, "crewai_run.py"),
}

# Inicializimi i aplikacionit FastAPI
app = FastAPI(title="UniFAQ KS API")

# Lejohet qasja nga çdo origjinë (për testim dhe frontend të vendosur bashkë)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Funksion ndihmës për ekzekutimin e skripteve
def run_script(path, q):
    if not os.path.exists(path):
        return f"[ERROR] Script not found: {path}"
    cmd = f'python "{path}" --q "{q}"'
    p = subprocess.run(shlex.split(cmd), capture_output=True, text=True, cwd=BASE)
    if p.returncode != 0:
        return f"[ERROR] {p.stderr or 'Script failed'}"
    return p.stdout

# Endpoint për pyetje
@app.get("/ask")
def ask(q: str = Query(...), framework: str = Query("autogen")):
    fw = framework.lower()
    path = SCRIPTS.get(fw)
    if not path:
        return {"framework": fw, "output": "[ERROR] Framework i panjohur."}
    out = run_script(path, q)
    return {"framework": fw, "output": out}

# Endpoint për kontroll të statusit
@app.get("/health")
def health():
    return {"ok": True, "endpoints": ["/ask"]}

# Favicon (opsional)
@app.get("/favicon.ico")
def favicon():
    return Response(status_code=204)

# Shërbe frontend-in direkt nga root (index.html në të njëjtin folder me server.py)
app.mount("/", StaticFiles(directory=".", html=True), name="static")
