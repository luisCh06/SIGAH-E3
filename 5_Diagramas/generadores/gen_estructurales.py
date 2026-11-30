# Diagramas estructurales de SIGAH: ER, estructura de datos, clases, navegación, componentes
import os, html
from dgcommon import *

DDL = os.path.join(BASE, "..", "db", "01_sigah_ddl.sql")
T = parse_ddl(DDL)
jobs = []
GF = 'fontname="Arial"'

# ============================ 1. ER ============================
def verbo(col):
    return col.replace("id_", "").replace("_", " ")

def er():
    g = ('digraph ER{graphviz_pad=0; rankdir=LR; nodesep=0.3; ranksep=0.8; splines=true; bgcolor="white";'
         f'node[shape=plain,{GF},fontsize=11];edge[{GF},fontsize=11,color="#1F2937",fontcolor="#374151",dir=both];')
    for t, d in T.items():
        keys = [c for c in d["cols"] if "PK" in c[2]] 
        rows = f'<TR><TD BGCOLOR="{P}"><FONT COLOR="white"><B>{t}</B></FONT></TD></TR>'
        rows += "".join(f'<TR><TD ALIGN="LEFT"><B>PK</B>&nbsp;{c[0]}</TD></TR>' for c in keys)
        uqs = [c[0] for c in d["cols"] if c[0] in d["uq"] and "PK" not in c[2]]
        rows += "".join(f'<TR><TD ALIGN="LEFT"><I>UQ</I>&nbsp;{u}</TD></TR>' for u in uqs[:3])
        g += f'{t}[label=<<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" CELLPADDING="3" COLOR="{P}" BGCOLOR="#F0FDFA">{rows}</TABLE>>];'
    for t, d in T.items():
        for col, ref, rc in d["fks"]:
            if ref == "usuario": continue
            c = next(x for x in d["cols"] if x[0] == col)
            nullable = "NULL" in c[2]; unico = col in d["uq"]
            tail = "teeodot" if nullable else "teetee"            # lado padre: 0..1 o 1
            head = "teeodot" if unico else "crowodot"             # lado hijo: 0..1 o 0..N
            g += f'{ref}->{t}[arrowtail={tail},arrowhead={head},label="{verbo(col)}"'
            if ref == "usuario" or (ref == "rol" and t == "notificacion"): g += ',color="#9CA3AF",fontcolor="#6B7280"'
            g += '];'
    g += "}"
    return dot_svg(g, "er")

# ================= 2. Estructura de datos (modelo físico) =================
def tipo_corto(tp):
    if tp.startswith("ENUM"): return "ENUM(" + tp[5:-1].replace("'", "").replace(",", "|") + ")"
    return tp

def tabla_html(t, d, stub=False):
    fks = {c: (r, rc) for c, r, rc in d["fks"]}
    if stub:
        pk = d["pk"]
        return (f'<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" CELLPADDING="3" COLOR="#9CA3AF" BGCOLOR="#F3F4F6">'
                f'<TR><TD COLSPAN="3" BGCOLOR="#9CA3AF"><FONT COLOR="white"><B>{t}</B></FONT></TD></TR>'
                f'<TR><TD PORT="t_{pk}" ALIGN="LEFT"><B>PK</B></TD><TD ALIGN="LEFT">{pk}</TD><TD PORT="y_{pk}" ALIGN="LEFT"><FONT COLOR="#6B7280">{next(c[1] for c in d["cols"] if c[0]==pk)}</FONT></TD></TR></TABLE>')
    rows = f'<TR><TD COLSPAN="3" BGCOLOR="{P}"><FONT COLOR="white"><B>{t}</B></FONT></TD></TR>'
    for n, tp, fl in d["cols"]:
        tag = []
        if "PK" in fl: tag.append("PK")
        if n in fks: tag.append("FK")
        if n in d["uq"] and "PK" not in fl: tag.append("UQ")
        tg = ",".join(tag) or "&nbsp;"
        nn = "" if "NULL" in fl or "PK" in fl else " NN"
        col = "#B45309" if "FK" in tag else TX
        rows += (f'<TR><TD PORT="t_{n}" ALIGN="LEFT"><FONT COLOR="{col}"><B>{tg}</B></FONT></TD><TD ALIGN="LEFT">{n}</TD>'
                 f'<TD PORT="y_{n}" ALIGN="LEFT"><FONT COLOR="#6B7280">{tipo_corto(tp)}{nn}</FONT></TD></TR>')
    return f'<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" CELLPADDING="3" COLOR="{P}" BGCOLOR="#FFFFFF">{rows}</TABLE>'

def modelo(tablas, nombre, titulo, stubs=()):
    g = (f'digraph M{{rankdir=LR; nodesep=0.3; ranksep=1.0; splines=true; bgcolor="white"; labelloc=t; label="{titulo}"; fontsize=15; fontname="Arial"; fontcolor="{P}";'
         f'node[shape=plain,{GF},fontsize=10];edge[color="#1F2937",arrowhead=crow,arrowtail=tee,dir=both,{GF},fontsize=8];')
    show = list(tablas) + [s for s in stubs if s not in tablas]
    for t in show:
        g += f'{t}[label=<{tabla_html(t, T[t], stub=t in stubs and t not in tablas)}>];'
    for t in tablas:
        for col, ref, rc in T[t]["fks"]:
            if ref in show:
                nullable = "NULL" in next(c for c in T[t]["cols"] if c[0] == col)[2]
                g += f'{ref}:y_{rc}:e->{t}:t_{col}:w[arrowtail={"teeodot" if nullable else "teetee"}];'
    return dot_svg(g + "}", nombre)

# ============================ 3. Clases ============================
CLS = {  # nombre: (abstracta, atributos, métodos)
 "Usuario": (True, ["-idUsuario: int", "-username: String", "-claveHash: String", "-activo: boolean"], ["+iniciarSesion()", "+cerrarSesion()", "+puedeAcceder(modulo): boolean"]),
 "Recepcionista": (False, [], ["+registrarPaciente()", "+verificarExpediente()", "+crearExpediente()", "+generarTurno()"]),
 "Enfermero": (False, [], ["+registrarSignosVitales()", "+generarOrden()", "+enviarOrden()"]),
 "Medico": (False, [], ["+generarOrden()", "+registrarDiagnostico()", "+definirDestino()", "+registrarEmergencia()", "+registrarEstabilizacion()"]),
 "Laboratorista": (False, [], ["+registrarMuestra()", "+cargarResultados()"]),
 "Farmaceutico": (False, [], ["+validarReceta()", "+dispensarReceta()"]),
 "PersonalHospitalizacion": (False, [], ["+asignarCama()", "+registrarTratamiento()", "+darAlta()"]),
 "PersonalCitas": (False, [], ["+agendarCita()"]),
 "PersonalAmbulancia": (False, [], ["+registrarEmergencia()"]),
 "PersonalMorgue": (False, [], ["+recepcionarCadaver()", "+emitirCertificado()", "+entregarCuerpo()"]),
 "Rol": (False, ["-idRol: int", "-nombre: String", "-descripcion: String"], ["+tienePermiso(modulo): boolean"]),
 "Paciente": (False, ["-idPaciente: int", "-cedula: String", "-nombre: String", "-apellido: String", "-fechaNacimiento: Date", "-sexo: char", "-telefono: String"], ["+registrar()", "+calcularEdad(): int"]),
 "ExpedienteClinico": (False, ["-numExpediente: String", "-grupoSanguineo: String", "-alergias: String", "-antecedentes: String"], ["+generarNumero(): String"]),
 "Turno": (False, ["-numeroTurno: int", "-prioridad: Prioridad", "-estado: EstadoTurno", "-fechaTurno: Date"], ["+siguienteNumero(): int", "+cambiarEstado()"]),
 "Brazalete": (False, ["-codigo: String", "-emitidoEn: DateTime"], ["+generarCodigo(): String"]),
 "SignosVitales": (False, ["-presionSistolica: int", "-presionDiastolica: int", "-frecuenciaCardiaca: int", "-temperatura: decimal", "-saturacionO2: int", "-pesoKg: decimal"], ["+validarRangos(): boolean"]),
 "Consulta": (False, ["-motivo: String", "-destino: Destino", "-fechaConsulta: DateTime"], ["+definirDestino()"]),
 "Diagnostico": (False, ["-codigoCie10: String", "-descripcion: String", "-observaciones: String"], []),
 "OrdenExamen": (False, ["-tipoExamen: String", "-prioridad: Prioridad", "-estado: EstadoOrden", "-generadaEn: DateTime", "-enviadaEn: DateTime"], ["+enviar()"]),
 "Muestra": (False, ["-tipoMuestra: String", "-estado: EstadoMuestra", "-tomadaEn: DateTime"], ["+cambiarEstado()"]),
 "ResultadoLab": (False, ["-parametro: String", "-valor: String", "-unidad: String", "-rangoReferencia: String"], []),
 "Notificacion": (False, ["-mensaje: String", "-leida: boolean", "-creadaEn: DateTime"], ["+marcarLeida()"]),
 "Receta": (False, ["-medicamento: String", "-dosis: String", "-cantidad: int", "-estado: EstadoReceta"], ["+validar()", "+dispensar()"]),
 "Cama": (False, ["-codigo: String", "-sala: String", "-estado: EstadoCama"], ["+ocupar()", "+liberar()"]),
 "Hospitalizacion": (False, ["-fechaIngreso: DateTime", "-fechaAlta: DateTime", "-tratamiento: String", "-estado: EstadoHosp"], ["+registrarTratamiento()", "+darAlta()"]),
 "CitaControl": (False, ["-fechaHora: DateTime", "-motivo: String", "-estado: EstadoCita"], ["+validarCruce(): boolean"]),
 "AtencionEmergencia": (False, ["-condicion: String", "-maniobras: String", "-resultado: ResultadoEmerg", "-llegadaEn: DateTime"], ["+registrarResultado()"]),
 "RegistroMorgue": (False, ["-recibidoEn: DateTime", "-causaMuerte: String", "-numCertificado: String", "-funeraria: String", "-entregadoEn: DateTime"], ["+emitirCertificado()", "+entregarCuerpo()"]),
 "Bitacora": (False, ["-accion: String", "-tabla: String", "-registroId: int", "-detalle: String", "-ip: String", "-fecha: DateTime"], ["+registrar()"]),
}
ROLES = ["Recepcionista", "Enfermero", "Medico", "Laboratorista", "Farmaceutico", "PersonalHospitalizacion", "PersonalCitas", "PersonalAmbulancia", "PersonalMorgue"]
# (origen, destino, mult_origen, mult_destino, etiqueta)
REL = [("Usuario", "Rol", "*", "1", "pertenece a"),
 ("Recepcionista", "Paciente", "1", "*", "registra"), ("Paciente", "ExpedienteClinico", "1", "0..1", "tiene"), ("Paciente", "Turno", "1", "*", "solicita"),
 ("Turno", "Brazalete", "1", "1", "identifica"), ("Enfermero", "SignosVitales", "1", "*", "registra"), ("Turno", "SignosVitales", "1", "*", "tiene"),
 ("Turno", "Consulta", "1", "0..1", "origina"), ("Medico", "Consulta", "1", "*", "atiende"), ("Consulta", "Diagnostico", "1", "*", "incluye"),
 ("Consulta", "Receta", "1", "*", "emite"), ("Farmaceutico", "Receta", "1", "*", "valida"),
 ("Turno", "OrdenExamen", "1", "*", "genera"), ("OrdenExamen", "Muestra", "1", "0..1", "genera"), ("Laboratorista", "Muestra", "1", "*", "toma"),
 ("Muestra", "ResultadoLab", "1", "*", "produce"),
 ("Consulta", "Hospitalizacion", "1", "*", "deriva"), ("Cama", "Hospitalizacion", "1", "*", "aloja"), ("PersonalHospitalizacion", "Hospitalizacion", "1", "*", "gestiona"),
 ("Consulta", "CitaControl", "1", "*", "programa"), ("PersonalCitas", "CitaControl", "1", "*", "agenda"), ("Medico", "CitaControl", "1", "*", "atiende"),
 ("Paciente", "AtencionEmergencia", "1", "*", "ingresa por"), ("PersonalAmbulancia", "AtencionEmergencia", "1", "*", "registra"),
 ("Paciente", "RegistroMorgue", "1", "*", "genera"), ("AtencionEmergencia", "RegistroMorgue", "0..1", "*", "origina"), ("Consulta", "RegistroMorgue", "0..1", "*", "origina"),
 ("PersonalMorgue", "RegistroMorgue", "1", "*", "gestiona"),
 ("Notificacion", "Rol", "*", "0..1", "dirigida a"), ("Notificacion", "Turno", "*", "0..1", "sobre"), ("Bitacora", "Usuario", "*", "0..1", "audita a")]

def clase_html(n, completa=True):
    ab, at, me = CLS[n]
    nombre = f"<I>{n}</I>" if ab else n
    ster = '<FONT POINT-SIZE="9">«abstract»</FONT><BR/>' if ab else ""
    if not completa:
        return f'<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" CELLPADDING="4" COLOR="{P}" BGCOLOR="{PL}"><TR><TD>{ster}<B>{nombre}</B></TD></TR></TABLE>'
    h = f'<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" CELLPADDING="3" COLOR="{P}" BGCOLOR="#FFFFFF"><TR><TD BGCOLOR="{PL}">{ster}<B>{nombre}</B></TD></TR><HR/>'
    h += '<TR><TD ALIGN="LEFT">' + ("".join(f"{a}<BR ALIGN=\"LEFT\"/>" for a in at) if at else " ") + '</TD></TR><HR/>'
    h += '<TR><TD ALIGN="LEFT">' + ("".join(f"{m}<BR ALIGN=\"LEFT\"/>" for m in me) if me else " ") + '</TD></TR></TABLE>'
    return h

def clases(nombre, titulo, nodos, completa=True, rankdir="TB", stubs=(), size=None):
    g = (f'digraph C{{rankdir={rankdir}; nodesep=0.45; ranksep=0.7; splines=true; bgcolor="white"; labelloc=t; label="{titulo}"; fontsize=15; fontname="Arial"; fontcolor="{P}";'
         f'node[shape=plain,{GF},fontsize=10];edge[color="#1F2937",{GF},fontsize=9];')
    if size: g += f'size="{size}";'
    show = list(nodos) + list(stubs)
    for n in show:
        g += f'{n}[label=<{clase_html(n, completa and n not in stubs)}>];'
    for r in ROLES:
        if r in show and "Usuario" in show: g += f'{r}->Usuario[arrowhead=empty];'
    for a, b, ma, mb, lb in REL:
        if a in show and b in show:
            g += f'{a}->{b}[arrowhead=none,taillabel="{ma}",headlabel="{mb}",label="{lb}",labeldistance=1.6];'
    return dot_svg(g + "}", nombre)

# ============================ 4. Navegación ============================
def navegacion():
    mod = {1: "Registrar paciente", 2: "Verificar expediente", 3: "Crear expediente", 4: "Turno y brazalete", 5: "Signos vitales", 6: "Orden de exámenes", 7: "Enviar a laboratorio",
           8: "Procesar muestra", 9: "Cargar resultados", 10: "Notificaciones", 11: "Diagnóstico", 12: "Destino del paciente", 13: "Farmacia", 14: "Hospitalización", 15: "Citas de control",
           16: "Emergencia", 17: "Estabilización", 18: "Morgue"}
    grupos = [("Recepcionista", [1, 2, 3, 4], "#DBEAFE"), ("Enfermero(a)", [5], "#FCE7F3"), ("Enfermero(a) / Médico", [6, 7], "#FDE68A"), ("Laboratorio", [8, 9], "#E9D5FF"),
              ("Médico", [11, 12, 17], "#BBF7D0"), ("Médico / Ambulancia", [16], "#FED7AA"), ("Farmacéutico", [13], "#FECACA"), ("Hospitalización", [14], "#BAE6FD"),
              ("Citas", [15], "#FEF08A"), ("Morgue", [18], "#D1D5DB")]
    g = (f'digraph N{{rankdir=TB; compound=true; nodesep=0.25; ranksep=0.6; splines=true; bgcolor="white"; labelloc=t; label="Diagrama de navegación de SIGAH"; fontsize=16; fontname="Arial"; fontcolor="{P}";'
         f'node[shape=box,style="rounded,filled",{GF},fontsize=10,margin="0.12,0.06"];edge[{GF},fontsize=9,color="#1F2937"];')
    g += f'login[label="Inicio de sesión\\n(login.php)",fillcolor="{P}",fontcolor="white"];'
    g += f'index[label="Panel principal\\n(index.php)",fillcolor="{PL}",color="{P}",penwidth=2];'
    g += 'salir[label="Cerrar sesión\\n(logout.php)",fillcolor="#E5E7EB"];'
    g += 'login->login[label="credenciales inválidas"]; login->index[label="credenciales válidas"]; index->salir; salir->login;'
    g += 'admin[label="Administrador (ADMIN)\\nacceso a todos los módulos",fillcolor="#F3F4F6",style="rounded,filled,dashed"]; index->admin[style=dashed,label="rol ADMIN"];'
    g += 'usuarios[label="Usuarios\\n(usuarios.php)",fillcolor="#F3F4F6"]; bitacora[label="Bitácora\\n(bitacora.php)",fillcolor="#F3F4F6"]; admin->usuarios; admin->bitacora;'
    g += 'reportes[label="Reportes\\nXLSX · TXT · PDF\\n(reportes.php)",fillcolor="#F3F4F6"]; index->reportes[label="todos los roles"]; reportes->export[label="descargar"]; export[label="Archivo exportado\\n(export.php)",fillcolor="#E5E7EB"];'
    g += 'noti[label="RF-10 Notificaciones\\n(todos los roles)",fillcolor="#E5E7EB"]; index->noti[label="todos los roles"];'
    for i, (nom, ms, col) in enumerate(grupos):
        g += f'subgraph cluster_{i}{{label="{nom}"; fontsize=11; fontname="Arial"; style="rounded,filled"; fillcolor="{col}55"; color="{col}";'
        for m in ms: g += f'rf{m}[label="RF-{m:02d} {mod[m]}\\n(rf{m:02d}.php)",fillcolor="white",color="{P}"];'
        g += '}'
    first = {i: grupos[i][1][0] for i in range(len(grupos))}
    for i, (nom, ms, col) in enumerate(grupos):
        g += f'index->rf{ms[0]}[lhead=cluster_{i},label="{nom.split(" /")[0]}",fontsize=8,color="#6B7280"];'
    flujo = [(1, 2, ""), (2, 3, "sin expediente"), (2, 4, "con expediente"), (3, 4, ""), (4, 5, "turno emitido"), (5, 6, "redirige"), (6, 7, ""), (7, 8, "notifica a laboratorio"), (8, 9, ""),
             (9, 11, "notifica al médico"), (11, 12, ""), (12, 13, "receta"), (12, 14, "hospitalización"), (12, 15, "cita de control"), (12, 18, "fallecimiento"),
             (16, 17, ""), (17, 5, "estabilizado (URGENTE)"), (17, 18, "no estabilizado"), (14, 13, "alta")]
    for a, b, l in flujo:
        g += f'rf{a}->rf{b}[style=dashed,color="{P}",fontcolor="{P}"' + (f',label="{l}"' if l else "") + '];'
    return dot_svg(g + "}", "NAV_SIGAH")

# ============================ 5. Componentes ============================
def componentes():
    W, H = 1240, 800
    def comp(x, y, w, h, title, sub="", fill="#fff"):
        s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" fill="{fill}" stroke="{P}" stroke-width="1.8"/>'
        s += f'<rect x="{x-9}" y="{y+10}" width="18" height="8" fill="{fill}" stroke="{P}" stroke-width="1.4"/><rect x="{x-9}" y="{y+22}" width="18" height="8" fill="{fill}" stroke="{P}" stroke-width="1.4"/>'
        s += f'<text x="{x+w/2}" y="{y+22}" font-size="12" font-weight="700" text-anchor="middle" fill="{TX}">{E_(title)}</text>'
        for i, l in enumerate(sub.split("\n")):
            if l: s += f'<text x="{x+w/2}" y="{y+40+i*14}" font-size="10.5" text-anchor="middle" fill="{MU}">{E_(l)}</text>'
        return s
    def zone(x, y, w, h, label, fill="none", stroke=MU, dash=True):
        return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{fill}" stroke="{stroke}" stroke-width="1.8" {"stroke-dasharray=\"9 6\"" if dash else ""}/><text x="{x+14}" y="{y+22}" font-size="13" font-weight="700" fill="{stroke}">{E_(label)}</text>'
    def arrow(x1, y1, x2, y2, label="", dash=True, lx=None, ly=None):
        s = f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{TX}" stroke-width="1.6" {"stroke-dasharray=\"7 5\"" if dash else ""} marker-end="url(#ar)"/>'
        if label:
            mx = lx if lx is not None else (x1 + x2) / 2; my = ly if ly is not None else (y1 + y2) / 2 - 6
            s += f'<rect x="{mx-len(label)*3.2-3}" y="{my-11}" width="{len(label)*6.4+6}" height="15" fill="#fff"/><text x="{mx}" y="{my}" font-size="10.5" text-anchor="middle" fill="{TX}">{E_(label)}</text>'
        return s
    def ball(x, y, label):  # interfaz provista (piruleta)
        return f'<circle cx="{x}" cy="{y}" r="7" fill="#fff" stroke="{TX}" stroke-width="1.6"/><text x="{x}" y="{y-12}" font-size="10.5" text-anchor="middle" fill="{TX}">{E_(label)}</text>'
    b = f'<defs><marker id="ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto"><path d="M0,0 L10,5 L0,10" fill="none" stroke="{TX}" stroke-width="1.5"/></marker></defs>'
    b += f'<text x="{W/2}" y="30" font-size="17" font-weight="700" text-anchor="middle" fill="{P}">Diagrama de componentes de SIGAH</text>'
    # cliente
    b += zone(20, 60, 200, 700, "Cliente")
    b += comp(45, 110, 150, 110, "Navegador web", "HTML5 · CSS3\nJavaScript mínimo\n(PC y tableta)")
    b += comp(45, 270, 150, 80, "Impresora", "Brazalete y reportes\n(vía navegador)")
    # servidor de aplicaciones
    b += zone(280, 60, 640, 700, "Servidor de aplicaciones (Apache 2.4 + PHP 8.3)")
    b += zone(300, 90, 600, 275, "Capa de presentación (app/public)", "#F0FDFA", P)
    pres = [("Recepción", "RF-01 … RF-04"), ("Triaje y laboratorio", "RF-05 … RF-10"), ("Consulta y destino", "RF-11 · RF-12"),
            ("Farmacia y citas", "hospitalización\nRF-13 … RF-15"), ("Emergencia", "y morgue\nRF-16 … RF-18"), ("Administración", "usuarios · bitácora"),
            ("Autenticación", "login · logout · index"), ("Reportes", "reportes · export")]
    for i, (t, s) in enumerate(pres):
        cx = 322 + (i % 4) * 145; cy = 125 + (i // 4) * 100
        b += comp(cx, cy, 134, 76, t.split("\n")[0], (t.split("\n")[1] + "\n" if "\n" in t else "") + s)
    b += comp(330, 318, 250, 34, "Plantillas: header · footer · style.css", "")
    b += zone(300, 390, 600, 270, "Capa de lógica de negocio y servicios (app/lib)", "#F0FDFA", P)
    core = [("Sesión y RBAC", "puede() · requiere_modulo()"), ("Protección CSRF", "csrf() · csrf_check()"), ("Auditoría", "audit() → bitácora"),
            ("Notificaciones", "notificar() · RF-10"), ("Acceso a datos", "PDO · db() q/rows/row/val"), ("Exportadores", "XLSX · TXT · PDF (FPDF)")]
    for i, (t, s) in enumerate(core):
        cx = 330 + (i % 3) * 190; cy = 425 + (i // 3) * 100
        b += comp(cx, cy, 160, 76, t, s)
    b += comp(330, 610, 250, 38, "Configuración: config/config.php", "")
    b += comp(620, 610, 250, 38, "FPDF (lib/fpdf)", "")
    # base de datos
    b += zone(980, 60, 240, 700, "Servidor de base de datos")
    b += comp(1005, 130, 190, 130, "MariaDB / MySQL", "BD «sigah»\n19 tablas + bitácora\nInnoDB · utf8mb4")
    b += comp(1005, 340, 190, 100, "Respaldo automático", "mysqldump diario (cron)\nretención de 30 días")
    b += comp(1005, 500, 190, 100, "Usuario de BD sigah_app", "Privilegios mínimos\n(DML sobre «sigah»)")
    # relaciones
    b += ball(222, 165, "HTTP/HTTPS") + arrow(195, 165, 215, 165, dash=False)
    b += arrow(229, 165, 300, 165, "", dash=False)
    b += arrow(195, 310, 300, 310, "impresión", True, 245, 304)
    b += arrow(600, 365, 600, 390, "usa", True, 625, 382)
    b += arrow(580, 629, 620, 629, "", True)
    b += f'<path d="M900 560 H940 V195 H1005" fill="none" stroke="{TX}" stroke-width="1.6" stroke-dasharray="7 5" marker-end="url(#ar)"/>'
    b += f'<circle cx="940" cy="380" r="7" fill="#fff" stroke="{TX}" stroke-width="1.6"/><text x="948" y="358" font-size="10.5" fill="{TX}">SQL · PDO</text><text x="948" y="405" font-size="10" fill="{MU}">TCP 3306</text>'
    b += arrow(1100, 340, 1100, 260, "mysqldump", True, 1140, 305)
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" {FONT}><rect width="{W}" height="{H}" fill="#fff"/>{b}</svg>'

if __name__ == "__main__":
    svg_er = er(); jobs.append(("ER_SIGAH", svg_er))
    mods = [("DATOS_1_Seguridad_Auditoria", "Estructura de datos 1 — Seguridad y auditoría", ["rol", "usuario", "bitacora"], []),
            ("DATOS_2_Recepcion", "Estructura de datos 2 — Recepción: paciente, expediente, turno y brazalete", ["paciente", "expediente_clinico", "turno", "brazalete"], ["usuario"]),
            ("DATOS_3_Triaje_Consulta", "Estructura de datos 3 — Triaje, consulta y farmacia", ["signos_vitales", "consulta", "diagnostico", "receta"], ["turno", "usuario"]),
            ("DATOS_4_Laboratorio", "Estructura de datos 4 — Laboratorio y notificaciones", ["orden_examen", "muestra", "resultado_lab", "notificacion"], ["turno", "usuario", "rol"]),
            ("DATOS_5_Hospitalizacion_Citas", "Estructura de datos 5 — Hospitalización y citas de control", ["cama", "hospitalizacion", "cita_control"], ["consulta", "usuario"]),
            ("DATOS_6_Emergencia_Morgue", "Estructura de datos 6 — Emergencia y morgue", ["atencion_emergencia", "registro_morgue"], ["paciente", "consulta", "usuario"])]
    for nm, tt, ts, st in mods: jobs.append((nm, modelo(ts, nm, tt, st)))
    jobs.append(("DATOS_0_Completo", modelo(list(T), "DATOS_0_Completo", "Estructura de datos completa — BD sigah")))
    jobs.append(("CLS_1_Usuarios_Seguridad", clases("CLS_1_Usuarios_Seguridad", "Diagrama de clases — Usuarios, roles y seguridad", ["Usuario"] + ROLES + ["Rol", "Notificacion", "Bitacora"], completa=True, rankdir="LR")))
    jobs.append(("CLS_2_Atencion_Clinica", clases("CLS_2_Atencion_Clinica", "Diagrama de clases — Recepción, triaje, consulta y farmacia",
                ["Recepcionista", "Enfermero", "Medico", "Farmaceutico", "Paciente", "ExpedienteClinico", "Turno", "Brazalete", "SignosVitales", "Consulta", "Diagnostico", "Receta"])))
    jobs.append(("CLS_3_Laboratorio_Destinos", clases("CLS_3_Laboratorio_Destinos", "Diagrama de clases — Laboratorio, hospitalización, citas, emergencia y morgue",
                ["Laboratorista", "PersonalHospitalizacion", "PersonalCitas", "PersonalAmbulancia", "PersonalMorgue", "OrdenExamen", "Muestra", "ResultadoLab", "Cama", "Hospitalizacion", "CitaControl", "AtencionEmergencia", "RegistroMorgue"],
                stubs=["Turno", "Consulta", "Paciente"])))
    jobs.append(("CLS_0_General", clases("CLS_0_General", "Diagrama de clases general de SIGAH (29 clases)", list(CLS), completa=False, rankdir="LR")))
    jobs.append(("CLS_0_Completo_con_miembros", clases("CLS_0_Completo_con_miembros", "Diagrama de clases completo con atributos y métodos", list(CLS), completa=True, rankdir="LR")))
    jobs.append(("NAV_SIGAH", navegacion()))
    jobs.append(("COMP_SIGAH", componentes()))
    export_all(jobs); print(len(jobs), "diagramas estructurales")
