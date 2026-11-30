# Utilidades comunes: exportar SVG -> PNG/JPG/PDF y parsear el DDL
import os, re, html, subprocess
from playwright.sync_api import sync_playwright
from PIL import Image
BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, "diagramas"); os.makedirs(OUT, exist_ok=True)
P="#0F766E"; PL="#CCFBF1"; TX="#1F2937"; MU="#6B7280"
E_ = lambda s: html.escape(str(s), quote=True)
FONT = 'font-family="Arial, Helvetica, sans-serif"'

def export_all(jobs):
    """jobs: lista de (nombre, svg_str). Escribe svg, png, jpg, pdf en docs/diagramas."""
    with sync_playwright() as p:
        br = p.chromium.launch()
        for name, svg in jobs:
            open(os.path.join(OUT, name + ".svg"), "w", encoding="utf-8").write(svg)
            pg = br.new_page(device_scale_factor=2)
            pg.set_content(f'<html><body style="margin:0;background:#fff">{svg}</body></html>')
            pg.locator("svg").first.screenshot(path=os.path.join(OUT, name + ".png"))
            im = Image.open(os.path.join(OUT, name + ".png")).convert("RGB")
            im.save(os.path.join(OUT, name + ".jpg"), quality=92)
            im.save(os.path.join(OUT, name + ".pdf"), "PDF", resolution=150)
            pg.close()
        br.close()

def dot_svg(dot_src, name):
    f = os.path.join(OUT, name + ".dot"); open(f, "w", encoding="utf-8").write(dot_src)
    r = subprocess.run(["dot", "-Tsvg", f], capture_output=True, text=True)
    if r.returncode: raise RuntimeError(r.stderr)
    svg = r.stdout; svg = svg[svg.index("<svg"):]
    return svg

def parse_ddl(path):
    """Devuelve dict ordenado tabla -> {cols:[(nombre,tipo,flags)], pk, fks:[(col,tabla_ref,col_ref)], uq:set(cols)}"""
    s = open(path, encoding="utf-8").read()
    tablas = {}
    for m in re.finditer(r"CREATE TABLE (\w+) \((.*?)\n\) ENGINE", s, re.S):
        t, body = m.group(1), m.group(2)
        cols, fks, uq, pk = [], [], set(), None
        for ln in body.split("\n"):
            ln = re.sub(r"--.*$", "", ln).strip().rstrip(",")
            if not ln: continue
            if ln.startswith("CONSTRAINT"):
                f = re.search(r"FOREIGN KEY \((\w+)\) REFERENCES (\w+)\((\w+)\)", ln)
                if f: fks.append((f.group(1), f.group(2), f.group(3)))
                continue
            if ln.startswith("UNIQUE KEY"):
                for c in re.search(r"\((.*?)\)", ln).group(1).split(","): uq.add(c.strip())
                continue
            mm = re.match(r"(\w+)\s+([A-Z]+(?:\([^)]*\))?)(.*)", ln)
            if not mm: continue
            n, tp, rest = mm.groups(); fl = []
            if "PRIMARY KEY" in rest: pk = n; fl.append("PK")
            if "UNIQUE" in rest: uq.add(n); fl.append("UQ")
            if "NOT NULL" not in rest and "PRIMARY KEY" not in rest: fl.append("NULL")
            cols.append((n, tp, fl))
        tablas[t] = dict(cols=cols, pk=pk, fks=fks, uq=uq)
    return tablas

def load_rf():
    src = open(os.path.join(BASE, "gen_diagramas.py"), encoding="utf-8").read(); ns = {}
    exec(src[src.index("RF = {"):src.index("NAMES=")], ns); return ns["RF"]

def wrap(s, n):
    words = s.split(); lines = []; cur = ""
    for w in words:
        if len(cur) + len(w) + 1 > n and cur: lines.append(cur); cur = w
        else: cur = (cur + " " + w).strip()
    lines.append(cur); return lines
