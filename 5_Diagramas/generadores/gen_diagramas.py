# Generador de diagramas SIGAH (casos de uso, secuencia, arquitectura) -> SVG editable + PNG + JPG + PDF
import os, html, json
from playwright.sync_api import sync_playwright
OUT = os.path.join(os.path.dirname(__file__), "diagramas"); os.makedirs(OUT, exist_ok=True)
P="#0F766E"; PL="#CCFBF1"; TX="#1F2937"; MU="#6B7280"
E_ = lambda s: html.escape(s, quote=True)
FONT="font-family=\"Inter, Arial, sans-serif\""

# ---------------- Datos de los 18 requerimientos ----------------
RF = {
1:("Recepcionista","Registrar datos del paciente",[("include","Validar datos obligatorios")],
   [("A","U","Ingresa datos del paciente"),("U","C","Envía formulario (POST + token CSRF)"),("C","C","Valida campos y fecha de nacimiento"),("C","D","INSERT paciente"),("D","C","id_paciente",1),("C","B","Registra bitácora"),("C","U","Confirmación",1),("U","A","Paciente registrado",1)]),
2:("Recepcionista / Sistema","Verificar existencia de expediente",[("extend","Crear nuevo expediente clínico")],
   [("A","U","Ingresa cédula"),("U","C","Solicita verificación"),("C","D","SELECT paciente + expediente por cédula"),("D","C","Resultado",1),("C","U","¿Existe expediente?",1),("U","A","Muestra expediente o ofrece crearlo",1)]),
3:("Recepcionista","Crear nuevo expediente clínico",[("include","Generar número de expediente")],
   [("A","U","Completa datos clínicos"),("U","C","Solicita creación"),("C","D","SELECT COUNT (¿ya existe?)"),("D","C","0",1),("C","D","INSERT expediente_clinico (EXP-######)"),("D","C","OK",1),("C","U","Número de expediente",1),("U","A","Expediente creado",1)]),
4:("Sistema (Recepcionista)","Generar turno y brazalete",[("include","Generar código de brazalete")],
   [("A","U","Selecciona paciente y prioridad"),("U","C","Solicita turno"),("C","D","BEGIN · MAX(numero_turno)+1"),("C","D","INSERT turno"),("C","D","INSERT brazalete"),("D","C","COMMIT",1),("C","U","Turno y código",1),("U","A","Imprime brazalete",1)]),
5:("Enfermero(a)","Registrar signos vitales",[("include","Validar rangos clínicos")],
   [("A","U","Selecciona turno e ingresa signos"),("U","C","Envía signos vitales"),("C","C","Valida PA, FC y temperatura"),("C","D","INSERT signos_vitales"),("C","D","UPDATE turno → EN_TRIAJE"),("D","C","OK",1),("C","U","Confirmación",1),("U","A","Redirige a generar orden",1)]),
6:("Enfermero(a) / Médico","Generar orden de exámenes",[("include","Verificar signos vitales previos")],
   [("A","U","Elige examen y prioridad"),("U","C","Solicita orden"),("C","D","SELECT signos_vitales del turno"),("D","C","Registro",1),("C","D","INSERT orden_examen (GENERADA)"),("D","C","id_orden",1),("C","U","Orden generada",1),("U","A","Muestra orden",1)]),
7:("Sistema (Enfermero/Médico)","Enviar orden a laboratorio",[("include","Notificar al laboratorio")],
   [("A","U","Pulsa Enviar"),("U","C","Solicita envío"),("C","D","UPDATE orden → ENVIADA"),("C","N","notificar(LABORATORIO)"),("N","D","INSERT notificacion"),("C","U","Orden enviada",1),("U","A","Confirmación",1)]),
8:("Personal de laboratorio","Registrar procesamiento de muestra",[("include","Actualizar estado de la orden")],
   [("A","U","Registra toma de muestra"),("U","C","Envía tipo de muestra"),("C","D","INSERT muestra"),("C","D","UPDATE orden → EN_PROCESO"),("C","D","UPDATE turno → EN_LABORATORIO"),("C","U","Muestra registrada",1),("U","A","Muestra en proceso",1)]),
9:("Personal de laboratorio","Cargar resultados de laboratorio",[("include","Notificar disponibilidad (RF-10)")],
   [("A","U","Ingresa parámetros y valores"),("U","C","Envía resultados"),("C","D","INSERT resultado_lab"),("A","U","Finaliza resultados"),("U","C","Solicita cierre"),("C","D","UPDATE orden → RESULTADO_CARGADO"),("C","N","notificar(MEDICO)"),("C","U","Médico notificado",1)]),
10:("Sistema","Notificar disponibilidad de resultados",[]),
11:("Médico","Registrar diagnóstico médico",[("include","Consultar resultados de laboratorio")],
   [("A","U","Atiende paciente en consulta"),("U","C","Solicita resultados"),("C","D","SELECT resultado_lab del turno"),("D","C","Resultados",1),("C","U","Muestra resultados",1),("A","U","Escribe diagnóstico (CIE-10)"),("U","C","Envía diagnóstico"),("C","D","INSERT consulta / diagnostico"),("C","U","Diagnóstico registrado",1)]),
12:("Médico","Definir destino del paciente",[("include","Emitir receta médica"),("extend","Notificar al área de destino")],
   [("A","U","Receta y elige destino"),("U","C","Envía destino"),("C","D","INSERT receta"),("C","D","UPDATE consulta.destino · turno FINALIZADO"),("C","N","notificar(área destino)"),("N","D","INSERT notificacion"),("C","U","Destino registrado",1),("U","A","Confirmación",1)]),
13:("Farmacéutico","Validar y dispensar receta",[("include","Validar receta vs. diagnóstico")],
   [("A","U","Abre recetas pendientes"),("U","C","Solicita validación"),("C","D","SELECT diagnóstico asociado"),("D","C","Diagnóstico",1),("C","D","UPDATE receta → VALIDADA"),("A","U","Dispensar"),("U","C","Solicita dispensación"),("C","D","UPDATE receta → DISPENSADA"),("C","U","Dispensada",1)]),
14:("Personal de hospitalización","Asignar cama y registrar tratamiento",[("include","Verificar disponibilidad de cama"),("extend","Dar de alta hospitalaria")],
   [("A","U","Selecciona cama"),("U","C","Solicita asignación"),("C","D","BEGIN · SELECT cama FOR UPDATE"),("C","D","INSERT hospitalizacion · UPDATE cama → OCUPADA"),("D","C","COMMIT",1),("A","U","Registra tratamiento diario"),("U","C","Envía tratamiento"),("C","D","UPDATE hospitalizacion.tratamiento"),("C","U","Confirmación",1)]),
15:("Personal de citas","Agendar cita de control",[("include","Validar cruce de agenda")],
   [("A","U","Elige médico, fecha y hora"),("U","C","Solicita cita"),("C","C","Valida fecha futura y horario"),("C","D","INSERT cita_control"),("D","C","OK / clave duplicada",1),("C","U","Cita agendada o conflicto",1),("U","A","Muestra resultado",1)]),
16:("Médico / Personal de ambulancia","Registrar atención de emergencia",[("include","Registrar paciente no identificado")],
   [("A","U","Registra condición y maniobras"),("U","C","Envía datos"),("C","D","SELECT / INSERT paciente"),("C","D","INSERT atencion_emergencia (PENDIENTE)"),("D","C","id_emergencia",1),("C","U","Emergencia registrada",1),("U","A","Confirmación",1)]),
17:("Médico","Registrar resultado de estabilización",[("extend","Derivar a flujo normal (triaje)"),("extend","Derivar a Morgue")],
   [("A","U","Marca estabilizado / no estabilizado"),("U","C","Envía resultado"),("C","D","UPDATE atencion_emergencia.resultado"),("C","D","ESTABILIZADO: INSERT turno URGENTE"),("C","N","NO ESTABILIZADO: notificar(MORGUE)"),("C","U","Derivación realizada",1)]),
18:("Personal de morgue","Gestionar proceso de morgue",[("include","Emitir certificado de defunción"),("include","Entregar cuerpo a funeraria")],
   [("A","U","Recepciona cadáver"),("U","C","Envía recepción"),("C","D","INSERT registro_morgue"),("A","U","Emite certificado"),("U","C","Envía causa de muerte"),("C","D","UPDATE num_certificado (DEF-AAAA-####)"),("A","U","Entrega a funeraria"),("U","C","Envía funeraria"),("C","D","UPDATE funeraria · entregado_en")]),
}
# RF-10 es del sistema: secuencia propia
RF[10]=("Sistema","Notificar disponibilidad de resultados",[("include","Registrar notificación para el médico")],
   [("L","C","Resultados finalizados (RF-09)"),("C","D","INSERT notificacion (rol MEDICO, turno)"),("A","U","Abre notificaciones"),("U","C","Solicita notificaciones"),("C","D","SELECT notificacion del rol"),("D","C","Lista",1),("C","U","Notificaciones",1),("A","U","Marca como leída"),("U","C","Actualiza"),("C","D","UPDATE leida=1")])
NAMES={"A":"Actor","U":"Interfaz web\n(HTML5)","C":"Lógica de negocio\n(PHP)","D":"Base de datos\n(MySQL)","N":"Servicio de\nnotificaciones","B":"Bitácora","L":"Laboratorio\n(RF-09)"}

def svg_wrap(w,h,body): return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" {FONT}><rect width="{w}" height="{h}" fill="#fff"/>{body}</svg>'
def txt(x,y,s,size=13,anchor="middle",fill=TX,weight="400"):
    out=""; 
    for i,l in enumerate(s.split("\n")): out+=f'<text x="{x}" y="{y+i*(size+2)}" font-size="{size}" text-anchor="{anchor}" fill="{fill}" font-weight="{weight}">{E_(l)}</text>'
    return out
def actor(x,y,label):
    return (f'<g stroke="{TX}" stroke-width="2" fill="none"><circle cx="{x}" cy="{y}" r="11"/><line x1="{x}" y1="{y+11}" x2="{x}" y2="{y+42}"/><line x1="{x-18}" y1="{y+22}" x2="{x+18}" y2="{y+22}"/>'
            f'<line x1="{x}" y1="{y+42}" x2="{x-14}" y2="{y+64}"/><line x1="{x}" y1="{y+42}" x2="{x+14}" y2="{y+64}"/></g>'+txt(x,y+82,label,12,weight="600"))
def ellipse(cx,cy,rx,ry,label):
    return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{PL}" stroke="{P}" stroke-width="2"/>'+txt(cx,cy+4-(7 if "\n" in label else 0),label,12.5)

def wrap(s,n=26):
    words=s.split(); lines=[]; cur=""
    for w in words:
        if len(cur)+len(w)+1>n and cur: lines.append(cur); cur=w
        else: cur=(cur+" "+w).strip()
    lines.append(cur); return "\n".join(lines)

def caso_uso(n):
    a,uc,ex,_=RF[n]; W,H=860,380+max(0,len(ex)-2)*70
    b=f'<rect x="230" y="20" width="600" height="{H-40}" fill="none" stroke="{P}" stroke-width="2.5" rx="8"/>'+txt(530,46,"Sistema SIGAH",14,fill=P,weight="700")
    cy=H//2; b+=actor(100,cy-50,a if len(a)<24 else wrap(a,22))
    mx,my=400,cy; b+=ellipse(mx,my,150,40,wrap(f"RF-{n:02d} {uc}",24))
    b+=f'<line x1="120" y1="{cy-20}" x2="{mx-146}" y2="{my-6}" stroke="{TX}" stroke-width="1.8"/>'
    for i,(t,name) in enumerate(ex):
        ey=cy-((len(ex)-1)*70)//2+i*70; ex_x=690
        b+=ellipse(ex_x,ey,125,34,wrap(name,22))
        if t=="include": b+=f'<line x1="{mx+150}" y1="{my}" x2="{ex_x-125}" y2="{ey}" stroke="{TX}" stroke-width="1.5" stroke-dasharray="7 5" marker-end="url(#ar)"/>'+txt(ex_x-173,ey-10,"«include»",11,fill=MU)
        else: b+=f'<line x1="{ex_x-125}" y1="{ey}" x2="{mx+150}" y2="{my}" stroke="{TX}" stroke-width="1.5" stroke-dasharray="7 5" marker-end="url(#ar)"/>'+txt(ex_x-173,ey-10,"«extend»",11,fill=MU)
    defs='<defs><marker id="ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto"><path d="M0,0 L10,5 L0,10" fill="none" stroke="#1F2937" stroke-width="1.5"/></marker></defs>'
    title=txt(430,H-8,f"Figura: Diagrama de casos de uso — RF-{n:02d} {uc}",12,fill=MU)
    return svg_wrap(W,H+10,defs+b+title)

def secuencia(n):
    a,uc,_,steps=RF[n]; used=[]
    for s in steps:
        for k in s[:2]:
            if k not in used: used.append(k)
    order=[k for k in ["A","L","U","C","N","B","D"] if k in used]
    colw=190; X={k:90+i*colw for i,k in enumerate(order)}; W=90+len(order)*colw; rowh=46; top=130; H=top+len(steps)*rowh+60
    b=f'<defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{TX}"/></marker><marker id="o" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto"><path d="M0,0 L10,5 L0,10" fill="none" stroke="{TX}" stroke-width="1.5"/></marker></defs>'
    b+=txt(W//2,26,f"Diagrama de secuencia — RF-{n:02d} {uc}",15,fill=P,weight="700")
    for k in order:
        nm=NAMES[k] if k!="A" else wrap(a.split(" (")[0],20)
        b+=f'<rect x="{X[k]-70}" y="46" width="140" height="58" rx="6" fill="{PL}" stroke="{P}" stroke-width="1.8"/>'+txt(X[k],{0:80,1:70,2:64}.get(nm.count("\n"),64),nm,12,weight="600")
        b+=f'<line x1="{X[k]}" y1="104" x2="{X[k]}" y2="{H-30}" stroke="{MU}" stroke-width="1.2" stroke-dasharray="6 5"/>'
    for i,s in enumerate(steps):
        y=top+i*rowh; f,t,m=s[0],s[1],s[2]; ret=len(s)>3
        if f==t:
            b+=f'<path d="M{X[f]} {y-10} h38 v22 h-38" fill="none" stroke="{TX}" stroke-width="1.6" marker-end="url(#a)"/>'+txt(X[f]+46,y+2,m,11.5,"start")
        else:
            x1,x2=X[f],X[t]; d=1 if x2>x1 else -1
            b+=f'<line x1="{x1+d*6}" y1="{y}" x2="{x2-d*6}" y2="{y}" stroke="{TX}" stroke-width="1.6" {"stroke-dasharray=&quot;7 5&quot;" if ret else ""} marker-end="url(#{"o" if ret else "a"})"/>'.replace("&quot;",'"')
            tw=len(m)*6.3+30; b+=f'<rect x="{(x1+x2)/2-tw/2}" y="{y-21}" width="{tw}" height="16" fill="#fff" opacity="0.9"/>'+txt((x1+x2)//2,y-8,f"{i+1}: {m}",11.5)
        b+=f'<rect x="{X[f]-5}" y="{y-12}" width="10" height="24" fill="#fff" stroke="{P}" opacity="0"/>'
    return svg_wrap(W,H,b)

def arquitectura():
    W,H=1100,720; b=txt(550,30,"Diagrama de arquitectura y despliegue — SIGAH (3 capas)",17,fill=P,weight="700")
    def box(x,y,w,h,title,lines,fill=PL,stroke=P):
        s=f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{fill}" stroke="{stroke}" stroke-width="2"/>'+txt(x+w/2,y+24,title,14,weight="700")
        for i,l in enumerate(lines): s+=txt(x+w/2,y+48+i*18,l,12,fill=TX)
        return s
    def zone(x,y,w,h,label): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="none" stroke="{MU}" stroke-width="1.6" stroke-dasharray="9 6"/>'+txt(x+12,y+20,label,12.5,"start",MU,"700")
    b+=zone(20,60,250,600,"Red interna del hospital (clientes)")
    b+=box(40,100,210,110,"PC de escritorio",["Recepción · Consultorios","Laboratorio · Farmacia","Navegador web (HTML5)"],"#fff")
    b+=box(40,240,210,110,"Tableta",["Triaje · Hospitalización","Área de choque","Navegador web (HTML5)"],"#fff")
    b+=box(40,380,210,110,"Impresora",["Brazalete de paciente","Reportes (PDF)"],"#fff")
    b+=box(40,520,210,110,"Usuarios / Roles",["Recepcionista · Enfermero(a)","Médico · Laboratorio","Farmacia · Citas · Morgue"],"#fff")
    b+=zone(330,60,470,600,"Servidor de aplicaciones (Apache 2.4 + PHP 8.x)")
    b+=box(360,100,410,120,"CAPA DE PRESENTACIÓN",["HTML5 + CSS3 responsivo (RNF-09)","Formularios por módulo RF-01 … RF-18","Login, menú por rol, reportes"])
    b+=box(360,260,410,150,"CAPA DE LÓGICA DE NEGOCIO",["Validaciones y reglas (PHP) · RBAC · CSRF","Transacciones (turno, cama, emergencia)","Notificaciones entre módulos (RF-10)","Exportación Excel / TXT / PDF (FPDF)"])
    b+=box(360,450,410,90,"SEGURIDAD Y AUDITORÍA",["Sesiones · password_hash (bcrypt)","Bitácora de operaciones (DRT-06)"])
    b+=box(360,570,410,70,"Archivo de configuración",["config/config.php (host, BD, sesión)"],"#fff")
    b+=zone(860,60,220,600,"Servidor de base de datos")
    b+=box(880,150,180,150,"CAPA DE DATOS",["MySQL 8 / MariaDB 10","BD sigah · 19 tablas","InnoDB · utf8mb4"])
    b+=box(880,350,180,110,"Respaldo (RNF-07)",["mysqldump diario (cron)","Retención 30 días"],"#fff")
    b+=f'<path d="M250 155 H360 M250 295 H305 V170 H360 M250 435 H305 V170" fill="none" stroke="{TX}" stroke-width="2"/><line x1="320" y1="170" x2="360" y2="170" stroke="{TX}" stroke-width="2" marker-end="url(#a)"/>'
    b+=txt(290,215,"HTTP/HTTPS",11,fill=MU)
    b+=f'<line x1="770" y1="335" x2="880" y2="225" stroke="{TX}" stroke-width="2" marker-end="url(#a)"/>'+f'<rect x="780" y="318" width="90" height="16" fill="#fff"/>'+txt(825,330,"PDO · TCP 3306",11,fill=MU)
    b+=f'<line x1="970" y1="300" x2="970" y2="350" stroke="{TX}" stroke-width="2" marker-end="url(#a)"/>'
    defs=f'<defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{TX}"/></marker></defs>'
    return svg_wrap(W,H,defs+b)

def er():
    import subprocess
    tablas={"rol":[],"usuario":["rol"],"paciente":["usuario"],"expediente_clinico":["paciente"],"turno":["paciente"],"brazalete":["turno"],"signos_vitales":["turno","usuario"],"consulta":["turno","usuario"],"diagnostico":["consulta"],
     "orden_examen":["turno","usuario"],"muestra":["orden_examen","usuario"],"resultado_lab":["muestra"],"notificacion":["usuario","rol","turno"],"receta":["consulta","usuario"],"cama":[],"hospitalizacion":["consulta","cama","usuario"],
     "cita_control":["consulta","usuario"],"atencion_emergencia":["paciente","usuario"],"registro_morgue":["paciente","atencion_emergencia","consulta","usuario"]}
    g='digraph ER{rankdir=LR;node[shape=box,style="rounded,filled",fillcolor="#CCFBF1",color="#0F766E",fontname="Inter",fontsize=11];edge[color="#1F2937",arrowhead=crow,arrowtail=tee,dir=both,fontname="Inter",fontsize=9];'
    for t,fks in tablas.items():
        g+=f'{t}[label="{t.upper()}"];'
        for f in fks:
            if f=="usuario" and t not in("paciente",): continue   # FK a usuario omitidas del dibujo (igual que en el modelo)
            g+=f'{f}->{t};'
    g+='}'; open(os.path.join(OUT,"er.dot"),"w").write(g)
    subprocess.run(["dot","-Tsvg",os.path.join(OUT,"er.dot"),"-o",os.path.join(OUT,"ER_SIGAH.svg")],check=True)
    return open(os.path.join(OUT,"ER_SIGAH.svg")).read()

jobs=[]
for n in range(1,19):
    jobs.append((f"CU_RF{n:02d}",caso_uso(n))); jobs.append((f"SEC_RF{n:02d}",secuencia(n)))
jobs.append(("ARQ_Despliegue_SIGAH",arquitectura())); jobs.append(("ER_SIGAH",er()))
with sync_playwright() as p:
    br=p.chromium.launch()
    for name,svg in jobs:
        open(os.path.join(OUT,name+".svg"),"w").write(svg)
        pg=br.new_page(device_scale_factor=2); pg.set_content(f'<html><body style="margin:0;background:#fff">{svg}</body></html>')
        el=pg.locator("svg").first; el.screenshot(path=os.path.join(OUT,name+".png"))
        from PIL import Image
        im=Image.open(os.path.join(OUT,name+".png")).convert("RGB"); im.save(os.path.join(OUT,name+".jpg"),quality=92); im.save(os.path.join(OUT,name+".pdf"),"PDF",resolution=150); pg.close()
    br.close()
print(len(jobs),"diagramas")
