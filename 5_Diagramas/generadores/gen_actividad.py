# 18 diagramas de actividad (carriles) y 18 de colaboración (comunicación) de SIGAH
from dgcommon import *
from act_data import ACT
RF = load_rf()
LH = 16
def lines_svg(x, y, lines, size=12, anchor="middle", fill=TX, weight="400", ul=False):
    return "".join(f'<text x="{x}" y="{y+i*LH}" font-size="{size}" text-anchor="{anchor}" fill="{fill}" font-weight="{weight}"{" text-decoration=\"underline\"" if ul else ""}>{E_(l)}</text>' for i, l in enumerate(lines))
DEFS = f'<defs><marker id="ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{TX}"/></marker></defs>'

def actividad(n):
    a, uc, _, _ = RF[n]; items = ACT[n]
    LW = 300; X0 = 20; lane_i = {"A": 0, "S": 1, "D": 2}; cx = lambda l: X0 + lane_i[l] * LW + LW / 2
    W = X0 * 2 + 3 * LW; top = 90
    names = {"A": "\n".join(wrap(a, 34)), "S": "SIGAH (interfaz web + lógica PHP)", "D": "Base de datos MySQL"}
    nodes = []; y = top + 44
    for it in items:
        lane, text = it[0], it[1]; dec = len(it) == 3
        ln = wrap(text, 21 if dec else 27); h = (len(ln) * LH + 40) if dec else (len(ln) * LH + 16)
        nd = dict(lane=lane, lines=ln, dec=dec, h=h, w=250 if dec else 240, x=cx(lane))
        if dec:
            side = 1 if lane_i[lane] < 2 else -1
            rl = wrap(it[2], 23); rh = len(rl) * LH + 16
            nd["rej"] = dict(lines=rl, h=rh, w=210, x=cx("ASD"[lane_i[lane] + side]), side=side)
        rowh = max(h, nd.get("rej", {}).get("h", 0))
        nd["y"] = y + rowh / 2; nd["rowb"] = y + rowh; y += rowh + 40; nodes.append(nd)
    H = int(y + 60)
    b = f'<text x="{W/2}" y="28" font-size="16" font-weight="700" text-anchor="middle" fill="{P}">Diagrama de actividad — RF-{n:02d} {E_(uc)}</text>'
    for l in "ASD":
        i = lane_i[l]; x = X0 + i * LW
        b += f'<rect x="{x}" y="46" width="{LW}" height="{H-56}" fill="{"#F9FAFB" if i%2==0 else "#FFFFFF"}" stroke="{MU}" stroke-width="1.2"/>'
        b += f'<rect x="{x}" y="46" width="{LW}" height="40" fill="{PL}" stroke="{P}" stroke-width="1.5"/>'
        nm = names[l].split("\n"); b += lines_svg(x + LW/2, 66 if len(nm) == 1 else 60, nm, 12.5, weight="700")
    # inicio
    f = nodes[0]; sy = top + 18
    b += f'<circle cx="{f["x"]}" cy="{sy}" r="8" fill="{TX}"/><line x1="{f["x"]}" y1="{sy+8}" x2="{f["x"]}" y2="{f["y"]-f["h"]/2}" stroke="{TX}" stroke-width="1.6" marker-end="url(#ar)"/>'
    for i, nd in enumerate(nodes):
        x, yc, h, w = nd["x"], nd["y"], nd["h"], nd["w"]
        if nd["dec"]:
            b += f'<polygon points="{x},{yc-h/2} {x+w/2},{yc} {x},{yc+h/2} {x-w/2},{yc}" fill="#FEF9C3" stroke="#A16207" stroke-width="1.8"/>'
            b += lines_svg(x, yc - (len(nd["lines"]) - 1) * LH / 2 + 4, nd["lines"], 11.5)
            r = nd["rej"]; s = r["side"]; rx = r["x"]; x1 = x + s * w / 2; x2 = rx - s * r["w"] / 2
            b += f'<line x1="{x1}" y1="{yc}" x2="{x2}" y2="{yc}" stroke="{TX}" stroke-width="1.6" marker-end="url(#ar)"/><text x="{(x1+x2)/2}" y="{yc-6}" font-size="11" text-anchor="middle" fill="#B91C1C" font-weight="700">No</text>'
            b += f'<rect x="{rx-r["w"]/2}" y="{yc-r["h"]/2}" width="{r["w"]}" height="{r["h"]}" rx="12" fill="#FEE2E2" stroke="#B91C1C" stroke-width="1.6"/>'
            b += lines_svg(rx, yc - (len(r["lines"]) - 1) * LH / 2 + 4, r["lines"], 11.5)
            fx = rx + s * (r["w"] / 2 + 22)
            b += f'<line x1="{rx+s*r["w"]/2}" y1="{yc}" x2="{fx-s*9}" y2="{yc}" stroke="{TX}" stroke-width="1.6" marker-end="url(#ar)"/><circle cx="{fx}" cy="{yc}" r="9" fill="#fff" stroke="{TX}" stroke-width="1.8"/><path d="M{fx-5} {yc-5} L{fx+5} {yc+5} M{fx+5} {yc-5} L{fx-5} {yc+5}" stroke="{TX}" stroke-width="1.8"/>'
        else:
            b += f'<rect x="{x-w/2}" y="{yc-h/2}" width="{w}" height="{h}" rx="14" fill="{PL}" stroke="{P}" stroke-width="1.8"/>'
            b += lines_svg(x, yc - (len(nd["lines"]) - 1) * LH / 2 + 4, nd["lines"], 12)
        if i + 1 < len(nodes):
            nx = nodes[i + 1]; y1 = yc + h / 2; y2 = nx["y"] - nx["h"] / 2; ym = nd["rowb"] + 20
            if nd["lane"] == nx["lane"]: b += f'<line x1="{x}" y1="{y1}" x2="{x}" y2="{y2}" stroke="{TX}" stroke-width="1.6" marker-end="url(#ar)"/>'
            else: b += f'<path d="M{x} {y1} V{ym} H{nx["x"]} V{y2}" fill="none" stroke="{TX}" stroke-width="1.6" marker-end="url(#ar)"/>'
            if nd["dec"]: b += f'<text x="{x+8}" y="{y1+14}" font-size="11" fill="#15803D" font-weight="700">Sí</text>'
    l = nodes[-1]; fy = l["y"] + l["h"] / 2 + 34
    b += f'<line x1="{l["x"]}" y1="{l["y"]+l["h"]/2}" x2="{l["x"]}" y2="{fy-10}" stroke="{TX}" stroke-width="1.6" marker-end="url(#ar)"/><circle cx="{l["x"]}" cy="{fy}" r="10" fill="#fff" stroke="{TX}" stroke-width="1.8"/><circle cx="{l["x"]}" cy="{fy}" r="6" fill="{TX}"/>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" {FONT}><rect width="{W}" height="{H}" fill="#fff"/>{DEFS}{b}</svg>'

OBJ = {"U": ":Interfaz web (HTML5)", "C": ":Lógica de negocio (PHP)", "D": ":Base de datos (MySQL)", "N": ":Servicio de notificaciones", "B": ":Bitácora", "L": ":Laboratorio (RF-09)"}
def colaboracion(n):
    a, uc, _, steps = RF[n]
    used = []
    for s in steps:
        for k in s[:2]:
            if k not in used: used.append(k)
    XS = {"A": 110, "U": 430, "C": 750, "D": 1070}; BW, BH = 156, 56; W = 1220
    links = {}; selfm = []
    for i, s in enumerate(steps):
        f, t, m = s[0], s[1], s[2]; num = f"{i+1}: {m}"
        if f == t: selfm.append(num + " ↻"); continue
        key = tuple(sorted([f, t])); links.setdefault(key, []).append((f, t, num))
    def block(msgs, n_ch=26):
        out = []
        for m in msgs:
            g = ""
            if m[-2:] in (" →", " ←", " ↑", " ↓", " ↻"): g = m[-1]; m = m[:-2]
            ls = wrap(m, n_ch); ls[-1] += " " + g if g else ""
            out += [(l if j == 0 else "   " + l) for j, l in enumerate(ls)]
        return out
    above = {}; below = {}
    for key in [("A", "U"), ("C", "U"), ("C", "D")]:
        ms = links.get(key, [])
        left, right = XS[key[0] if key[0] in "AU" and key != ("C","U") else key[0]], 0
    # izquierda->derecha: A→U, U→C, C→D (arriba); inversas (abajo)
    order = [("A", "U"), ("U", "C"), ("C", "D")]
    ab = {}; be = {}
    for l, r in order:
        ms = links.get(tuple(sorted([l, r])), [])
        ab[(l, r)] = block([f"{m[2]} →" for m in ms if m[0] == l]); be[(l, r)] = block([f"{m[2]} ←" for m in ms if m[0] == r])
    aboveMax = max([len(v) for v in ab.values()] + [0]) * LH; belowMax = max([len(v) for v in be.values()] + [0]) * LH
    nl = block([("↑ " if m[0] == "C" else "↓ ") + m[2] if False else m[2] + (" ↑" if m[1] == "N" else " ↓") for m in links.get(("C", "N"), [])], 24)
    # (C→N hacia arriba: etiqueta con flecha ↑ si va de C a N, ↓ si regresa)
    nl = block([m[2] + (" ↑" if m[0] == "C" else " ↓") for m in links.get(("C", "N"), [])], 24)
    bl = block([m[2] + (" ↓" if m[0] == "C" else " ↑") for m in links.get(("B", "C"), [])], 24)
    ll = block([m[2] + " →" for m in links.get(("C", "L"), [])], 24)
    gapN = (len(nl) * LH + 30) if ("N" in used) else 0; hasL = "L" in used
    topm = 60
    y0 = topm + (BH / 2) + max(aboveMax + 30, 60) + (gapN + BH + 10 if "N" in used else 0) + (110 if hasL else 0)
    selfH = len(block(selfm, 26)) * LH
    gapB = max(len(bl) * LH, 0) + 40
    yB = y0 + max(belowMax, 0) + 40 + (selfH + 10 if selfm else 0) + gapB + BH / 2
    H = int((yB if "B" in used else y0 + max(belowMax, 0) + 10 + selfH) + BH / 2 + 30)
    b = f'<text x="{W/2}" y="30" font-size="16" font-weight="700" text-anchor="middle" fill="{P}">Diagrama de colaboración — RF-{n:02d} {E_(uc)}</text>'
    def box(x, y, label, w=BW, actor=False):
        ln = wrap(label, 20); h = max(BH, len(ln) * LH + 18)
        s = f'<rect x="{x-w/2}" y="{y-h/2}" width="{w}" height="{h}" fill="{"#FEF3C7" if actor else PL}" stroke="{P}" stroke-width="1.8"/>'
        return s + lines_svg(x, y - (len(ln) - 1) * LH / 2 + 4, ln, 12, weight="600", ul=True)
    def seg(x1, y1, x2, y2): return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{TX}" stroke-width="1.6"/>'
    # enlaces
    for l, r in order:
        if (l in used and r in used) and tuple(sorted([l, r])) in links: b += seg(XS[l] + BW / 2, y0, XS[r] - BW / 2, y0)
    for l, r in order:
        mx = (XS[l] + XS[r]) / 2
        b += lines_svg(mx, y0 - 8 - (len(ab[(l, r)]) - 1) * LH, ab[(l, r)], 11, "middle")
        b += lines_svg(mx, y0 + 18, be[(l, r)], 11, "middle")
    if "N" in used:
        yN = y0 - BH / 2 - max(aboveMax + 30, 60) - gapN - BH / 2
        b += seg(XS["C"], yN + BH / 2, XS["C"], y0 - BH / 2) + box(XS["C"], yN, OBJ["N"]) + lines_svg(XS["C"] + 10, yN + BH / 2 + 22, nl, 11, "start")
    if hasL:
        yL = topm + BH / 2 + 10; xL = XS["U"]
        b += seg(xL, yL + BH / 2, XS["C"] - 20, y0 - BH / 2) + box(xL, yL, OBJ["L"]) + lines_svg((xL + XS["C"]) / 2 + 40, (yL + y0) / 2 - 6, ll, 11, "start")
    if "B" in used:
        b += seg(XS["C"], y0 + BH / 2, XS["C"], yB - BH / 2) + box(XS["C"], yB, OBJ["B"]) + lines_svg(XS["C"] - 10, yB - BH / 2 - gapB + 36, bl, 11, "end")
    if selfm:
        sy = y0 + BH / 2 + max(belowMax, 0) + 30
        b += lines_svg(XS["C"] + 14, sy, block(selfm, 26), 11, "start")
    # objetos
    for k in ["A", "U", "C", "D"]:
        if k in used: b += box(XS[k], y0, (":" + a) if k == "A" else OBJ[k], actor=(k == "A"))
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" {FONT}><rect width="{W}" height="{H}" fill="#fff"/>{b}</svg>'

if __name__ == "__main__":
    jobs = []
    for n in range(1, 19):
        jobs.append((f"ACT_RF{n:02d}", actividad(n))); jobs.append((f"COL_RF{n:02d}", colaboracion(n)))
    export_all(jobs); print(len(jobs))
