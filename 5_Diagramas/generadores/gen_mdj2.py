# .mdj (StarUML) para: clases, componentes, ER/estructura de datos, actividad (18) y colaboración (18)
import json, os, re, sys
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "gen_mdj.py"), encoding="utf-8").read()
ns = {"__file__": os.path.join(os.path.dirname(os.path.abspath(__file__)), "gen_mdj.py")}
exec(src[:src.index("def actors_of")], ns)
nid, ref, label, name_compartment, node_view, edge_view, RF = [ns[k] for k in ("nid", "ref", "label", "name_compartment", "node_view", "edge_view", "RF")]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dgcommon import parse_ddl, wrap
import gen_estructurales as GE
from act_data import ACT
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "staruml"); os.makedirs(os.path.join(OUT, "individuales"), exist_ok=True)

def proj(name):
    pid = nid(); mid = nid()
    P = {"_type": "Project", "_id": pid, "name": name, "ownedElements": []}
    M = {"_type": "UMLModel", "_id": mid, "_parent": ref(pid), "name": "Model", "ownedElements": []}; P["ownedElements"].append(M)
    return P, M
def first_default(P):
    done = [False]
    def walk(o):
        if isinstance(o, dict):
            if str(o.get("_type", "")).endswith("Diagram") and not done[0]: o["defaultDiagram"] = True; done[0] = True
            [walk(v) for v in o.values()]
        elif isinstance(o, list): [walk(v) for v in o]
    walk(P)
def save(P, path): first_default(P); json.dump(P, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
VIS = {"-": "private", "+": "public", "#": "protected"}

# ---------------- Clases ----------------
def comp_view(tp, parent, model, left, top, w, h, visible=True):
    d = {"_type": tp, "_id": nid(), "_parent": ref(parent), "model": ref(model), "font": "Arial;13;0", "left": left, "top": top, "width": w, "height": h}
    if not visible: d["visible"] = False
    return d
def class_model(parent, nm):
    ab, at, me = GE.CLS[nm]; cid = nid()
    C = {"_type": "UMLClass", "_id": cid, "_parent": ref(parent), "name": nm, "attributes": [], "operations": []}
    if ab: C["isAbstract"] = True
    for a in at:
        m = re.match(r"([-+#])(\w+): (.+)", a); C["attributes"].append({"_type": "UMLAttribute", "_id": nid(), "_parent": ref(cid), "name": m.group(2), "visibility": VIS[m.group(1)], "type": m.group(3)})
    for o in me:
        m = re.match(r"([-+#])(\w+)\((.*)\)(?:: (.+))?", o); op = {"_type": "UMLOperation", "_id": nid(), "_parent": ref(cid), "name": m.group(2), "visibility": VIS[m.group(1)]}
        if m.group(4): op["parameters"] = [{"_type": "UMLParameter", "_id": nid(), "_parent": ref(op["_id"]), "type": m.group(4), "direction": "return"}]
        C["operations"].append(op)
    return C
def class_view(diag, C, left, top):
    nm = C["name"]; w = 210; na, no = len(C["attributes"]), len(C["operations"]); h_name = 28 if not C.get("isAbstract") else 40
    ha = 12 + 13 * na; ho = 12 + 13 * no; vid = nid()
    nc = name_compartment(vid, C["_id"], nm, left, top, w, h_name)
    if C.get("isAbstract"): nc["subViews"][0]["visible"] = True; nc["subViews"][0]["text"] = "«abstract»"
    ac = comp_view("UMLAttributeCompartmentView", vid, C["_id"], left, top + h_name, w, ha)
    oc = comp_view("UMLOperationCompartmentView", vid, C["_id"], left, top + h_name + ha, w, ho)
    rc = comp_view("UMLReceptionCompartmentView", vid, C["_id"], left, top + h_name + ha + ho, w, 10, False)
    tc = comp_view("UMLTemplateParameterCompartmentView", vid, C["_id"], left, top, w, 10, False)
    V = {"_type": "UMLClassView", "_id": vid, "_parent": ref(diag), "model": ref(C["_id"]), "subViews": [nc, ac, oc, rc, tc], "font": "Arial;13;0", "containerChangeable": True,
         "left": left, "top": top, "width": w, "height": h_name + ha + ho, "nameCompartment": ref(nc["_id"]), "attributeCompartment": ref(ac["_id"]), "operationCompartment": ref(oc["_id"]),
         "receptionCompartment": ref(rc["_id"]), "templateParameterCompartment": ref(tc["_id"])}
    return V
def box_pts(a, b):
    ax, ay = a["left"] + a["width"] / 2, a["top"] + a["height"] / 2; bx, by = b["left"] + b["width"] / 2, b["top"] + b["height"] / 2
    return f"{int(ax)}:{int(ay)};{int(bx)}:{int(by)}"
def clases_project():
    P, M = proj("SIGAH - Diagramas de clases"); Cm = {n: class_model(M["_id"], n) for n in GE.CLS}; M["ownedElements"] += list(Cm.values())
    rels = {}
    for r in GE.ROLES:  # generalizaciones (el modelo vive en la subclase)
        g = {"_type": "UMLGeneralization", "_id": nid(), "_parent": ref(Cm[r]["_id"]), "source": ref(Cm[r]["_id"]), "target": ref(Cm["Usuario"]["_id"])}
        Cm[r].setdefault("ownedElements", []).append(g); rels[r] = g
    asoc = []
    for a, b, ma, mb, lb in GE.REL:
        aid = nid(); A = {"_type": "UMLAssociation", "_id": aid, "_parent": ref(M["_id"]), "name": lb,
             "end1": {"_type": "UMLAssociationEnd", "_id": nid(), "_parent": ref(aid), "reference": ref(Cm[a]["_id"]), "multiplicity": ma},
             "end2": {"_type": "UMLAssociationEnd", "_id": nid(), "_parent": ref(aid), "reference": ref(Cm[b]["_id"]), "multiplicity": mb}}
        asoc.append((a, b, A)); M["ownedElements"].append(A)
    vistas = [("Clases - Usuarios, roles y seguridad", ["Usuario"] + GE.ROLES + ["Rol", "Notificacion", "Bitacora"]),
              ("Clases - Recepción, triaje, consulta y farmacia", ["Recepcionista", "Enfermero", "Medico", "Farmaceutico", "Paciente", "ExpedienteClinico", "Turno", "Brazalete", "SignosVitales", "Consulta", "Diagnostico", "Receta"]),
              ("Clases - Laboratorio, hospitalización, citas, emergencia y morgue", ["Laboratorista", "PersonalHospitalizacion", "PersonalCitas", "PersonalAmbulancia", "PersonalMorgue", "OrdenExamen", "Muestra", "ResultadoLab", "Cama", "Hospitalizacion", "CitaControl", "AtencionEmergencia", "RegistroMorgue", "Turno", "Consulta", "Paciente"]),
              ("Clases - General (29 clases)", list(GE.CLS))]
    for titulo, nodos in vistas:
        did = nid(); D = {"_type": "UMLClassDiagram", "_id": did, "_parent": ref(M["_id"]), "name": titulo, "defaultDiagram": False, "ownedViews": []}
        V = {}; cols = 5 if len(nodos) > 12 else 4; x = y = 0; rowh = 0
        if titulo.startswith("Clases - Usuarios"):  # jerarquía de usuarios: Usuario arriba, roles debajo
            pos = {"Usuario": (520, 40)}
            for i, r in enumerate(GE.ROLES): pos[r] = (20 + (i % 5) * 230, 300 + (i // 5) * 190)
            pos["Rol"] = (1250, 40); pos["Notificacion"] = (1250, 260); pos["Bitacora"] = (1250, 480)
        else:
            pos = {}; cx = cy = 0; rh = 0
            for i, n in enumerate(nodos):
                C = Cm[n]; h = 40 + 24 + 13 * (len(C["attributes"]) + len(C["operations"]))
                if i % cols == 0 and i: cy += rh + 60; rh = 0
                pos[n] = (20 + (i % cols) * 260, 40 + cy); rh = max(rh, h)
        for n in nodos:
            V[n] = class_view(did, Cm[n], *pos[n]); D["ownedViews"].append(V[n])
        for r in GE.ROLES:
            if r in V and "Usuario" in V: D["ownedViews"].append(edge_view("UMLGeneralizationView", did, rels[r]["_id"], V["Usuario"]["_id"], V[r]["_id"], box_pts(V[r], V["Usuario"])))
        for a, b, A in asoc:
            if a in V and b in V: D["ownedViews"].append(edge_view("UMLAssociationView", did, A["_id"], V[b]["_id"], V[a]["_id"], box_pts(V[a], V[b])))
        M["ownedElements"].append(D)
    return P

# ---------------- Componentes ----------------
def componentes_project():
    P, M = proj("SIGAH - Diagrama de componentes"); did = nid()
    D = {"_type": "UMLComponentDiagram", "_id": did, "_parent": ref(M["_id"]), "name": "Componentes de SIGAH", "defaultDiagram": False, "ownedViews": []}
    comps = [("Navegador web (HTML5/CSS3)", 40, 200), ("Recepción RF-01..04", 330, 40), ("Triaje y laboratorio RF-05..10", 560, 40), ("Consulta y destino RF-11..12", 790, 40), ("Farmacia, hospitalización y citas RF-13..15", 330, 130),
             ("Emergencia y morgue RF-16..18", 560, 130), ("Administración (usuarios, bitácora)", 790, 130), ("Autenticación (login/logout/index)", 330, 220), ("Reportes y exportación", 560, 220), ("Plantillas (header, footer, style.css)", 790, 220),
             ("Sesión y RBAC", 330, 370), ("Protección CSRF", 560, 370), ("Auditoría (bitácora)", 790, 370), ("Notificaciones (RF-10)", 330, 460), ("Acceso a datos (PDO)", 560, 460), ("Exportadores XLSX/TXT/PDF", 790, 460),
             ("FPDF", 790, 550), ("Configuración (config.php)", 330, 550), ("MariaDB/MySQL - BD sigah", 1100, 300), ("Respaldo automático (mysqldump + cron)", 1100, 460)]
    Mo = {}; Vw = {}
    for nm, x, y in comps:
        c = {"_type": "UMLComponent", "_id": nid(), "_parent": ref(M["_id"]), "name": nm}; Mo[nm] = c; M["ownedElements"].append(c)
        v = node_view("UMLComponentView", did, c["_id"], nm, x, y, 200, 60); Vw[nm] = v; D["ownedViews"].append(v)
    deps = [("Navegador web (HTML5/CSS3)", "Autenticación (login/logout/index)"), ("Navegador web (HTML5/CSS3)", "Recepción RF-01..04"), ("Recepción RF-01..04", "Sesión y RBAC"), ("Triaje y laboratorio RF-05..10", "Protección CSRF"),
            ("Consulta y destino RF-11..12", "Auditoría (bitácora)"), ("Triaje y laboratorio RF-05..10", "Notificaciones (RF-10)"), ("Reportes y exportación", "Exportadores XLSX/TXT/PDF"), ("Exportadores XLSX/TXT/PDF", "FPDF"),
            ("Sesión y RBAC", "Acceso a datos (PDO)"), ("Auditoría (bitácora)", "Acceso a datos (PDO)"), ("Notificaciones (RF-10)", "Acceso a datos (PDO)"), ("Acceso a datos (PDO)", "Configuración (config.php)"),
            ("Acceso a datos (PDO)", "MariaDB/MySQL - BD sigah"), ("Respaldo automático (mysqldump + cron)", "MariaDB/MySQL - BD sigah")]
    for a, b in deps:
        dp = {"_type": "UMLDependency", "_id": nid(), "_parent": ref(Mo[a]["_id"]), "source": ref(Mo[a]["_id"]), "target": ref(Mo[b]["_id"])}; Mo[a].setdefault("ownedElements", []).append(dp)
        D["ownedViews"].append(edge_view("UMLDependencyView", did, dp["_id"], Vw[b]["_id"], Vw[a]["_id"], box_pts(Vw[a], Vw[b])))
    M["ownedElements"].append(D); return P

# ---------------- ER / estructura de datos ----------------
def er_project():
    T = GE.T; P, M = proj("SIGAH - ER y estructura de datos")
    dm = {"_type": "ERDDataModel", "_id": nid(), "_parent": ref(P["_id"]), "name": "sigah", "ownedElements": []}; P["ownedElements"].append(dm)
    Em = {}; Cm = {}
    for t, d in T.items():
        eid = nid(); fk = {c: (r, rc) for c, r, rc in d["fks"]}
        E = {"_type": "ERDEntity", "_id": eid, "_parent": ref(dm["_id"]), "name": t, "columns": []}
        for n, tp, fl in d["cols"]:
            m = re.match(r"(\w+)(?:\((.*)\))?", tp); col = {"_type": "ERDColumn", "_id": nid(), "_parent": ref(eid), "name": n, "type": m.group(1), "primaryKey": "PK" in fl, "foreignKey": n in fk, "nullable": "NULL" in fl, "unique": n in d["uq"] and "PK" not in fl}
            if m.group(2) and m.group(1) in ("VARCHAR", "DECIMAL", "TINYINT"): col["length"] = m.group(2)
            E["columns"].append(col); Cm[(t, n)] = col
        Em[t] = E; dm["ownedElements"].append(E)
    for t, d in T.items():
        for c, r, rc in d["fks"]: Cm[(t, c)]["referenceTo"] = ref(Cm[(r, rc)]["_id"])
    def diag(nombre, tablas, cols_n=4):
        did = nid(); D = {"_type": "ERDDiagram", "_id": did, "_parent": ref(dm["_id"]), "name": nombre, "defaultDiagram": False, "ownedViews": []}; V = {}
        for i, t in enumerate(tablas):
            E = Em[t]; n = len(E["columns"]); h = 28 + 16 * n; left = 30 + (i % cols_n) * 330; top = 30 + (i // cols_n) * 330
            vid = nid(); nc = name_compartment(vid, E["_id"], t, left, top, 280, 28)
            cc = {"_type": "ERDColumnCompartmentView", "_id": nid(), "_parent": ref(vid), "model": ref(E["_id"]), "font": "Arial;13;0", "left": left, "top": top + 28, "width": 280, "height": 16 * n}
            V[t] = {"_type": "ERDEntityView", "_id": vid, "_parent": ref(did), "model": ref(E["_id"]), "subViews": [nc, cc], "font": "Arial;13;0", "containerChangeable": True, "left": left, "top": top, "width": 280, "height": h,
                    "nameCompartment": ref(nc["_id"]), "columnCompartment": ref(cc["_id"])}
            D["ownedViews"].append(V[t])
        for t in tablas:
            for c, r, rc in T[t]["fks"]:
                if r in V:
                    rid = nid(); uniq = c in T[t]["uq"]
                    R = {"_type": "ERDRelationship", "_id": rid, "_parent": ref(dm["_id"]), "name": c, "identifying": False,
                         "end1": {"_type": "ERDRelationshipEnd", "_id": nid(), "_parent": ref(rid), "reference": ref(Em[r]["_id"]), "cardinality": "1"},
                         "end2": {"_type": "ERDRelationshipEnd", "_id": nid(), "_parent": ref(rid), "reference": ref(Em[t]["_id"]), "cardinality": "0..1" if uniq else "0..*"}}
                    dm["ownedElements"].append(R); D["ownedViews"].append(edge_view("ERDRelationshipView", did, rid, V[t]["_id"], V[r]["_id"], box_pts(V[r], V[t])))
        dm["ownedElements"].append(D)
    diag("ER - Entidad-relación completo (20 tablas)", list(T), 5)
    diag("Datos 1 - Seguridad y auditoría", ["rol", "usuario", "bitacora"])
    diag("Datos 2 - Recepción", ["usuario", "paciente", "expediente_clinico", "turno", "brazalete"])
    diag("Datos 3 - Triaje, consulta y farmacia", ["turno", "usuario", "signos_vitales", "consulta", "diagnostico", "receta"])
    diag("Datos 4 - Laboratorio y notificaciones", ["turno", "usuario", "rol", "orden_examen", "muestra", "resultado_lab", "notificacion"])
    diag("Datos 5 - Hospitalización y citas", ["consulta", "usuario", "cama", "hospitalizacion", "cita_control"])
    diag("Datos 6 - Emergencia y morgue", ["paciente", "consulta", "usuario", "atencion_emergencia", "registro_morgue"])
    return P

# ---------------- Actividad ----------------
def actividad_project(nums, nombre):
    P, M = proj(nombre)
    for n in nums:
        a, uc, _, _ = RF[n]; items = ACT[n]; aid = nid()
        A = {"_type": "UMLActivity", "_id": aid, "_parent": ref(M["_id"]), "name": f"RF-{n:02d} {uc}", "ownedElements": []}; M["ownedElements"].append(A)
        did = nid(); D = {"_type": "UMLActivityDiagram", "_id": did, "_parent": ref(aid), "name": f"Actividad RF-{n:02d} {uc}", "defaultDiagram": False, "ownedViews": []}; A["ownedElements"].append(D)
        lane_x = {"A": 40, "S": 400, "D": 760}; nodes = []
        def mk(tp, vt, name, lane, y, w=230, h=50, doc=None):
            m = {"_type": tp, "_id": nid(), "_parent": ref(aid), "name": name}
            if doc: m["documentation"] = doc
            A["ownedElements"].append(m)
            x = lane_x[lane]; v = node_view(vt, did, m["_id"], name, x, y, w, h); D["ownedViews"].append(v); return m, v
        def flow(s, t, guard=None):
            f = {"_type": "UMLControlFlow", "_id": nid(), "_parent": ref(aid), "source": ref(s[0]["_id"]), "target": ref(t[0]["_id"])}
            if guard: f["guard"] = guard
            A["ownedElements"].append(f); D["ownedViews"].append(edge_view("UMLControlFlowView", did, f["_id"], t[1]["_id"], s[1]["_id"], box_pts(s[1], t[1])))
        lanes = {"A": a, "S": "SIGAH (interfaz web + lógica PHP)", "D": "Base de datos MySQL"}
        y = 40; ini = mk("UMLInitialNode", "UMLInitialNodeView", "", items[0][0], y, 20, 20); y += 70; prev = ini; pend = None
        for it in items:
            lane, text = it[0], it[1]
            if len(it) == 3:
                d, dv = mk("UMLDecisionNode", "UMLDecisionNodeView", "", lane, y, 40, 40, doc=text); lbl = mk("UMLAction", "UMLActionView", f"¿{text.strip('¿?')}?" if False else text, lane, y + 0, 0, 0) if False else None
                flow(prev, (d, dv), pend); 
                # texto de la decisión como nombre
                d["name"] = text; dv["subViews"][1]["text"] = text; dv["width"] = 200; dv["height"] = 60
                side = "ASD"["ASD".index(lane) + (1 if lane != "D" else -1)]
                rj = mk("UMLAction", "UMLActionView", it[2], side, y + 5, 230, 50, doc="Rechazo (excepción)"); ff = mk("UMLFlowFinalNode", "UMLFlowFinalNodeView", "", side, y + 80, 20, 20)
                flow((d, dv), rj, "No"); flow(rj, ff); prev = (d, dv); pend = "Sí"; y += 130
            else:
                m = mk("UMLAction", "UMLActionView", text, lane, y, 230, 50, doc=f"Carril: {lanes[lane]}"); flow(prev, m, pend); prev = m; pend = None; y += 90
        fin = mk("UMLActivityFinalNode", "UMLActivityFinalNodeView", "", items[-1][0], y, 20, 20); flow(prev, fin)
        M["ownedElements"].append(D) if False else None
    return P

# ---------------- Colaboración (comunicación) ----------------
PART = {"U": "Interfaz web (HTML5)", "C": "Lógica de negocio (PHP)", "D": "Base de datos (MySQL)", "N": "Servicio de notificaciones", "B": "Bitácora", "L": "Laboratorio (RF-09)"}
def colab_project(nums, nombre):
    P, M = proj(nombre)
    for n in nums:
        a, uc, _, steps = RF[n]; used = []
        for s in steps:
            for k in s[:2]:
                if k not in used: used.append(k)
        colid = nid(); iid = nid(); did = nid()
        col = {"_type": "UMLCollaboration", "_id": colid, "_parent": ref(M["_id"]), "name": f"RF-{n:02d} {uc}", "ownedElements": []}
        I = {"_type": "UMLInteraction", "_id": iid, "_parent": ref(colid), "name": f"Interaction RF-{n:02d}", "participants": [], "messages": [], "connectors": [], "ownedElements": []}
        D = {"_type": "UMLCommunicationDiagram", "_id": did, "_parent": ref(iid), "name": f"Colaboración RF-{n:02d} {uc}", "defaultDiagram": False, "ownedViews": []}
        I["ownedElements"].append(D); col["ownedElements"].append(I)
        pos = {"A": (40, 200), "U": (340, 200), "C": (640, 200), "D": (940, 200), "N": (640, 20), "B": (640, 380), "L": (340, 20)}
        LL = {}; LV = {}
        for k in [x for x in ["A", "U", "C", "D", "N", "B", "L"] if x in used]:
            L = {"_type": "UMLLifeline", "_id": nid(), "_parent": ref(iid), "name": (a if k == "A" else PART[k])}; I["participants"].append(L); LL[k] = L
            x, y = pos[k]; v = node_view("UMLLifelineView", did, L["_id"], L["name"], x, y, 170, 56); LV[k] = v; D["ownedViews"].append(v)
        conn = {}
        for i, s in enumerate(steps):
            f, t, txt = s[0], s[1], s[2]
            if f == t: continue
            key = tuple(sorted([f, t]))
            if key not in conn:
                cid = nid(); C = {"_type": "UMLConnector", "_id": cid, "_parent": ref(iid), "end1": {"_type": "UMLConnectorEnd", "_id": nid(), "_parent": ref(cid), "reference": ref(LL[key[0]]["_id"])}, "end2": {"_type": "UMLConnectorEnd", "_id": nid(), "_parent": ref(cid), "reference": ref(LL[key[1]]["_id"])}, "messages": []}
                I["connectors"].append(C); conn[key] = C; D["ownedViews"].append(edge_view("UMLConnectorView", did, cid, LV[key[1]]["_id"], LV[key[0]]["_id"], box_pts(LV[key[0]], LV[key[1]])))
            M_ = {"_type": "UMLMessage", "_id": nid(), "_parent": ref(iid), "name": f"{i+1}: {txt}", "source": ref(LL[f]["_id"]), "target": ref(LL[t]["_id"]), "connector": ref(conn[key]["_id"]), "messageSort": "reply" if len(s) > 3 else "synchCall"}
            I["messages"].append(M_); conn[key]["messages"].append(ref(M_["_id"]))
        M["ownedElements"].append(col)
    return P

if __name__ == "__main__":
    save(clases_project(), os.path.join(OUT, "SIGAH_Clases.mdj"))
    save(componentes_project(), os.path.join(OUT, "SIGAH_Componentes.mdj"))
    save(er_project(), os.path.join(OUT, "SIGAH_ER_y_EstructuraDatos.mdj"))
    save(actividad_project(range(1, 19), "SIGAH - Actividad"), os.path.join(OUT, "SIGAH_Actividad_RF01-RF18.mdj"))
    save(colab_project(range(1, 19), "SIGAH - Colaboración"), os.path.join(OUT, "SIGAH_Colaboracion_RF01-RF18.mdj"))
    for n in range(1, 19):
        save(actividad_project([n], f"SIGAH ACT RF-{n:02d}"), os.path.join(OUT, "individuales", f"ACT_RF{n:02d}.mdj"))
        save(colab_project([n], f"SIGAH COL RF-{n:02d}"), os.path.join(OUT, "individuales", f"COL_RF{n:02d}.mdj"))
    print(len(os.listdir(OUT)), len(os.listdir(os.path.join(OUT, "individuales"))))
