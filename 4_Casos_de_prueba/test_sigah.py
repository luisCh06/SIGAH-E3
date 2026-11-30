#!/usr/bin/env python3
"""Pruebas funcionales automatizadas SIGAH (RF-01..RF-18 + seguridad + reportes).
Uso: python3 test_sigah.py [URL_BASE]   (requiere BD sigah con DDL + DML de datos iniciales)"""
import re, sys, json, subprocess, requests
BASE = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8080"
RES = []

def sql(q):
    return subprocess.run(["mysql","-uroot","-N","-B","sigah","-e",q],capture_output=True,text=True).stdout.strip()

class U:
    def __init__(s, user, pw="Sigah2026*"):
        s.s = requests.Session(); r = s.s.post(BASE+"/login.php", data={"username":user,"clave":pw}, allow_redirects=True); s.ok = "Panel principal" in r.text
    def tok(s, page):
        r = s.s.get(BASE+"/"+page); m = re.search(r'name="csrf" content="([a-f0-9]+)"', r.text); return m.group(1) if m else "", r.text
    def post(s, page, data, get=None):
        t,_ = s.tok(page if not get else page+get); data = dict(data, _t=t)
        r = s.s.post(BASE+"/"+page+(get or ""), data=data, allow_redirects=True); return r.text

def check(cid, desc, cond, detalle=""):
    RES.append((cid, desc, "APROBADO" if cond else "FALLIDO", detalle)); print(("OK   " if cond else "FAIL ")+cid+" "+desc+(" -> "+detalle if not cond else ""))

rec, enf, med, lab, far, hos, cit, amb, mor, adm = (U(x) for x in ["recepcion","enfermera","medico","laboratorio","farmacia","hospital","citas","ambulancia","morgue","admin"])
check("CP-00","Inicio de sesión de los 10 roles", all(u.ok for u in [rec,enf,med,lab,far,hos,cit,amb,mor,adm]))
bad = U("recepcion","incorrecta"); check("CP-S1","Login con clave incorrecta es rechazado", not bad.ok)
r = enf.s.get(BASE+"/rf01_paciente.php"); check("CP-S2","RBAC: enfermera no accede a RF-01 (403)", r.status_code==403)
r = requests.get(BASE+"/rf01_paciente.php", allow_redirects=False); check("CP-S3","Sin sesión redirige a login", r.status_code==302)
r = rec.s.post(BASE+"/rf01_paciente.php", data={"accion":"crear","cedula":"X"}); check("CP-S4","POST sin token CSRF es rechazado (400)", r.status_code==400)
r = rec.post("rf01_paciente.php", {"accion":"crear","cedula":"1' OR '1'='1","nombre":"a","apellido":"b","fecha_nacimiento":"1990-01-01","sexo":"M"})
check("CP-S5","Inyección SQL se almacena como texto, sin afectar tablas", int(sql("select count(*) from paciente"))>=3 and sql("select count(*) from paciente where cedula=\"1' OR '1'='1\"")=="1" )
sql("delete from paciente where cedula like '1%OR%'")

# RF-01
C="9-100-200"; sql(f"delete from paciente where cedula='{C}'")
r = rec.post("rf01_paciente.php", {"accion":"crear","cedula":C,"nombre":"Ricardo","apellido":"Test","fecha_nacimiento":"1980-05-05","sexo":"M","telefono":"6111-1111"})
check("CP-01","RF-01 registra paciente (INSERT)", sql(f"select count(*) from paciente where cedula='{C}'")=="1")
r = rec.post("rf01_paciente.php", {"accion":"crear","cedula":C,"nombre":"Dup","apellido":"Dup","fecha_nacimiento":"1980-05-05","sexo":"M"})
check("CP-01b","RF-01 rechaza cédula duplicada", "Ya existe" in r and sql(f"select count(*) from paciente where cedula='{C}'")=="1")
r = rec.post("rf01_paciente.php", {"accion":"crear","cedula":"9-1","nombre":"F","apellido":"F","fecha_nacimiento":"2999-01-01","sexo":"M"})
check("CP-01c","RF-01 rechaza fecha de nacimiento futura", "futura" in r)
pid = sql(f"select id_paciente from paciente where cedula='{C}'")
rec.post("rf01_paciente.php", {"accion":"actualizar","id":pid,"cedula":C,"nombre":"Ricardo","apellido":"Prueba","fecha_nacimiento":"1980-05-05","sexo":"M","telefono":"6222-2222"})
check("CP-01d","RF-01 actualiza datos (UPDATE)", sql(f"select apellido from paciente where id_paciente={pid}")=="Prueba")
# RF-02
r = rec.s.get(BASE+f"/rf02_verificar.php?cedula={C}").text; check("CP-02","RF-02 detecta paciente sin expediente", "no tiene expediente" in r)
r = rec.s.get(BASE+"/rf02_verificar.php?cedula=8-123-456").text; check("CP-02b","RF-02 detecta expediente existente", "ya cuenta con expediente" in r)
r = rec.s.get(BASE+"/rf02_verificar.php?cedula=0-0-0").text; check("CP-02c","RF-02 detecta paciente no registrado", "no está registrado" in r)
# RF-03
rec.post("rf03_expediente.php", {"accion":"crear","id":pid,"grupo":"B+","alergias":"Ninguna","antecedentes":"HTA"})
check("CP-03","RF-03 crea expediente con número correlativo", sql(f"select num_expediente from expediente_clinico where id_paciente={pid}").startswith("EXP-"))
r = rec.post("rf03_expediente.php", {"accion":"crear","id":pid}); check("CP-03b","RF-03 impide segundo expediente", "ya tiene expediente" in r and sql(f"select count(*) from expediente_clinico where id_paciente={pid}")=="1")
# RF-04
r = rec.post("rf04_turno.php", {"id":pid,"prioridad":"NORMAL"}); tid = sql(f"select id_turno from turno where id_paciente={pid} order by 1 desc limit 1")
check("CP-04","RF-04 genera turno y brazalete", tid!="" and sql(f"select count(*) from brazalete where id_turno={tid}")=="1")
r = rec.post("rf04_turno.php", {"id":pid,"prioridad":"NORMAL"}); check("CP-04b","RF-04 impide segundo turno activo el mismo día", "turno activo" in r)
# RF-05
r = enf.post("rf05_signos.php", {"id_turno":tid,"sis":"120","dia":"130","fc":"80","temp":"37"}); check("CP-05b","RF-05 rechaza presión inconsistente (diastólica>=sistólica)", "inconsistente" in r)
r = enf.post("rf05_signos.php", {"id_turno":tid,"sis":"120","dia":"80","fc":"80","temp":"60"}); check("CP-05c","RF-05 rechaza temperatura fuera de rango", "Temperatura fuera" in r)
r = enf.post("rf05_signos.php", {"id_turno":tid,"sis":"120","dia":"80","fc":"78","temp":"38.2","sat":"97"})
check("CP-05","RF-05 registra signos vitales y pasa turno a triaje", sql(f"select estado from turno where id_turno={tid}")=="EN_TRIAJE" and sql(f"select count(*) from signos_vitales where id_turno={tid}")=="1")
# RF-06 / RF-07
r = enf.post("rf06_orden.php", {"accion":"crear","id_turno":tid,"tipo_examen":"Hemograma completo","prioridad":"NORMAL"}); oid = sql(f"select id_orden from orden_examen where id_turno={tid} order by 1 desc limit 1")
check("CP-06","RF-06 genera orden de exámenes", sql(f"select estado from orden_examen where id_orden={oid}")=="GENERADA")
enf.post("rf06_orden.php", {"accion":"crear","id_turno":tid,"tipo_examen":"Glucosa en ayunas","prioridad":"NORMAL"}); oid2 = sql(f"select id_orden from orden_examen where id_turno={tid} order by 1 desc limit 1")
enf.post("rf06_orden.php", {"accion":"eliminar","id":oid2}); check("CP-06b","RF-06 elimina orden no enviada (DELETE)", sql(f"select count(*) from orden_examen where id_orden={oid2}")=="0")
enf.post("rf07_enviar.php", {"id":oid}); check("CP-07","RF-07 envía orden y notifica a laboratorio", sql(f"select estado from orden_examen where id_orden={oid}")=="ENVIADA" and "Nueva orden" in sql("select mensaje from notificacion order by id_notificacion desc limit 1"))
r = enf.post("rf06_orden.php", {"accion":"eliminar","id":oid}); check("CP-07b","No se elimina una orden ya enviada", "Solo se pueden eliminar" in r)
# RF-08 / RF-09
lab.post("rf08_muestra.php", {"accion":"tomar","id_orden":oid,"tipo_muestra":"Sangre venosa"}); mid = sql(f"select id_muestra from muestra where id_orden={oid}")
check("CP-08","RF-08 registra toma de muestra (orden EN_PROCESO)", mid!="" and sql(f"select estado from orden_examen where id_orden={oid}")=="EN_PROCESO")
lab.post("rf08_muestra.php", {"accion":"estado","id":mid,"estado":"PROCESANDO"}); check("CP-08b","RF-08 actualiza estado de muestra", sql(f"select estado from muestra where id_muestra={mid}")=="PROCESANDO")
r = lab.post("rf09_resultados.php", {"accion":"finalizar","m":mid}); check("CP-09b","RF-09 no finaliza sin resultados", "al menos un resultado" in r)
lab.post("rf09_resultados.php", {"accion":"agregar","m":mid,"parametro":"Hemoglobina","valor":"13.9","unidad":"g/dL","rango":"12-16"})
lab.post("rf09_resultados.php", {"accion":"agregar","m":mid,"parametro":"Plaquetas","valor":"250","unidad":"10^3/uL","rango":"150-450"})
lab.post("rf09_resultados.php", {"accion":"corregir","m":mid,"id":sql(f"select id_resultado from resultado_lab where id_muestra={mid} and parametro='Plaquetas'"),"valor":"260"})
check("CP-09c","RF-09 corrige valor (UPDATE)", sql(f"select valor from resultado_lab where id_muestra={mid} and parametro='Plaquetas'")=="260")
lab.post("rf09_resultados.php", {"accion":"quitar","m":mid,"id":sql(f"select id_resultado from resultado_lab where id_muestra={mid} and parametro='Plaquetas'")}); check("CP-09d","RF-09 elimina resultado (DELETE)", sql(f"select count(*) from resultado_lab where id_muestra={mid}")=="1")
lab.post("rf09_resultados.php", {"accion":"finalizar","m":mid}, get=f"?m={mid}")
check("CP-09","RF-09 finaliza resultados: orden cerrada y turno en consulta", sql(f"select estado from orden_examen where id_orden={oid}")=="RESULTADO_CARGADO" and sql(f"select estado from turno where id_turno={tid}")=="EN_CONSULTA")
# RF-10
check("CP-10","RF-10 notifica al médico la disponibilidad de resultados", "Resultados disponibles" in sql("select mensaje from notificacion where id_rol_dest=4 order by id_notificacion desc limit 1"))
r = med.s.get(BASE+"/rf10_notificaciones.php").text; check("CP-10b","RF-10 el médico ve la notificación en pantalla", "Resultados disponibles" in r)
check("CP-10c","RF-10 la enfermera no ve notificaciones de otros roles", "Resultados disponibles" not in enf.s.get(BASE+"/rf10_notificaciones.php").text)
# RF-11 / RF-12
r = med.s.get(BASE+f"/rf11_diagnostico.php?turno={tid}").text; check("CP-11a","RF-11 muestra resultados de laboratorio al médico", "Hemoglobina" in r and "13.9" in r)
r = med.post("rf11_diagnostico.php", {"accion":"guardar","turno":tid,"descripcion":""}); check("CP-11b","RF-11 exige descripción de diagnóstico", "obligatoria" in r)
med.post("rf11_diagnostico.php", {"accion":"guardar","turno":tid,"motivo":"Fiebre","cie10":"R50.9","descripcion":"Fiebre no especificada"}); cid = sql(f"select id_consulta from consulta where id_turno={tid}")
check("CP-11","RF-11 registra diagnóstico", sql(f"select count(*) from diagnostico where id_consulta={cid}")=="1")
med.post("rf12_destino.php", {"accion":"receta","turno":tid,"medicamento":"Paracetamol 500 mg","dosis":"1 c/8h","cantidad":"10"})
r = med.post("rf12_destino.php", {"accion":"receta","turno":tid,"medicamento":"X","dosis":"Y","cantidad":"0"}); check("CP-12b","RF-12 rechaza cantidad 0 en receta", "Complete" in r)
r = med.post("rf12_destino.php", {"accion":"destino","turno":tid,"destino":""}); check("CP-12c","RF-12 exige seleccionar destino", "Seleccione un destino" in r)
med.post("rf12_destino.php", {"accion":"destino","turno":tid,"destino":"HOSPITALIZACION"})
check("CP-12","RF-12 registra destino HOSPITALIZACION y notifica al área", sql(f"select destino from consulta where id_consulta={cid}")=="HOSPITALIZACION" and "cama" in sql("select mensaje from notificacion order by id_notificacion desc limit 2").lower())
# RF-14
cama = sql("select id_cama from cama where estado='DISPONIBLE' limit 1")
hos.post("rf14_hospitalizacion.php", {"accion":"asignar","id_consulta":cid,"id_cama":cama}); hid = sql(f"select id_hospitalizacion from hospitalizacion where id_consulta={cid}")
check("CP-14","RF-14 asigna cama y la marca OCUPADA", hid!="" and sql(f"select estado from cama where id_cama={cama}")=="OCUPADA")
r = hos.post("rf14_hospitalizacion.php", {"accion":"asignar","id_consulta":cid,"id_cama":sql("select id_cama from cama where estado='DISPONIBLE' limit 1")}); check("CP-14b","RF-14 impide doble asignación al mismo paciente", "ya tiene cama" in r)
hos.post("rf14_hospitalizacion.php", {"accion":"tratamiento","id":hid,"texto":"Suero + antipirético"}); check("CP-14c","RF-14 registra tratamiento diario", "Suero" in sql(f"select tratamiento from hospitalizacion where id_hospitalizacion={hid}"))
# RF-13 (receta de paciente hospitalizado)
rid = sql(f"select id_receta from receta where id_consulta={cid}")
r = far.post("rf13_farmacia.php", {"accion":"dispensar","id":rid}); check("CP-13b","RF-13 no dispensa receta sin validar", "Solo se dispensan recetas validadas" in r)
far.post("rf13_farmacia.php", {"accion":"validar","id":rid}); check("CP-13","RF-13 valida receta", sql(f"select estado from receta where id_receta={rid}")=="VALIDADA")
r = far.post("rf13_farmacia.php", {"accion":"dispensar","id":rid}); check("CP-13c","RF-13 no dispensa mientras el paciente sigue hospitalizado", "sigue hospitalizado" in r)
hos.post("rf14_hospitalizacion.php", {"accion":"alta","id":hid}); check("CP-14d","RF-14 alta libera la cama y notifica a Farmacia", sql(f"select estado from cama where id_cama={cama}")=="DISPONIBLE" and "Egreso" in sql("select mensaje from notificacion order by id_notificacion desc limit 1"))
far.post("rf13_farmacia.php", {"accion":"dispensar","id":rid}); check("CP-13d","RF-13 dispensa tras el egreso", sql(f"select estado from receta where id_receta={rid}")=="DISPENSADA")
# RF-15 (nuevo paciente con destino cita)
def flujo(ced, nombre, destino):
    sql(f"delete from paciente where cedula='{ced}'")
    rec.post("rf01_paciente.php", {"accion":"crear","cedula":ced,"nombre":nombre,"apellido":"Flujo","fecha_nacimiento":"1990-01-01","sexo":"F"}); p=sql(f"select id_paciente from paciente where cedula='{ced}'")
    rec.post("rf03_expediente.php", {"accion":"crear","id":p}); rec.post("rf04_turno.php", {"id":p,"prioridad":"NORMAL"}); t=sql(f"select id_turno from turno where id_paciente={p} order by 1 desc limit 1")
    enf.post("rf05_signos.php", {"id_turno":t,"sis":"110","dia":"70","fc":"70","temp":"36.5"}); enf.post("rf06_orden.php", {"accion":"crear","id_turno":t,"tipo_examen":"Glucosa en ayunas"})
    o=sql(f"select max(id_orden) from orden_examen where id_turno={t}"); enf.post("rf07_enviar.php", {"id":o}); lab.post("rf08_muestra.php", {"accion":"tomar","id_orden":o,"tipo_muestra":"Sangre venosa"})
    m=sql(f"select id_muestra from muestra where id_orden={o}"); lab.post("rf09_resultados.php", {"accion":"agregar","m":m,"parametro":"Glucosa","valor":"90","unidad":"mg/dL","rango":"70-100"}); lab.post("rf09_resultados.php", {"accion":"finalizar","m":m}, get=f"?m={m}")
    med.post("rf11_diagnostico.php", {"accion":"guardar","turno":t,"descripcion":"Control"}); med.post("rf12_destino.php", {"accion":"destino","turno":t,"destino":destino}); return p,t,sql(f"select id_consulta from consulta where id_turno={t}")
p2,t2,c2 = flujo("9-200-300","Carla","CITA_CONTROL")
check("CP-12d","RF-12 destino CITA_CONTROL notifica a Citas", "cita de control" in sql("select mensaje from notificacion order by id_notificacion desc limit 1").lower())
medico = sql("select id_usuario from usuario where username='medico'")
r = cit.post("rf15_citas.php", {"accion":"agendar","id_consulta":c2,"id_medico":medico,"fecha":"2020-01-01T09:00","motivo":"x"}); check("CP-15b","RF-15 rechaza fecha pasada", "futura" in r)
r = cit.post("rf15_citas.php", {"accion":"agendar","id_consulta":c2,"id_medico":medico,"fecha":"2030-01-01T20:00","motivo":"x"}); check("CP-15c","RF-15 rechaza fuera de horario (7-17 h)", "Horario" in r)
cit.post("rf15_citas.php", {"accion":"agendar","id_consulta":c2,"id_medico":medico,"fecha":"2030-01-01T09:00","motivo":"Control"}); check("CP-15","RF-15 agenda cita de control", sql(f"select count(*) from cita_control where id_consulta={c2}")=="1")
p3,t3,c3 = flujo("9-300-400","Diego","CITA_CONTROL")
r = cit.post("rf15_citas.php", {"accion":"agendar","id_consulta":c3,"id_medico":medico,"fecha":"2030-01-01T09:00","motivo":"Control"}); check("CP-15d","RF-15 evita cruce de agenda del médico", "ya tiene una cita" in r)
cit.post("rf15_citas.php", {"accion":"reprogramar","id":sql(f"select id_cita from cita_control where id_consulta={c2}"),"fecha":"2030-01-01T10:00"}); check("CP-15e","RF-15 reprograma cita (UPDATE)", "10:00" in sql(f"select fecha_hora from cita_control where id_consulta={c2}"))
cit.post("rf15_citas.php", {"accion":"cancelar","id":sql(f"select id_cita from cita_control where id_consulta={c2}")}); check("CP-15f","RF-15 cancela cita (DELETE)", sql(f"select count(*) from cita_control where id_consulta={c2}")=="0")
# ALTA con receta -> farmacia
p4,t4,c4 = flujo("9-400-500","Elsa","ALTA"); med.post("rf12_destino.php", {"accion":"receta","turno":t4,"medicamento":"Ibuprofeno","dosis":"1 c/8h","cantidad":"6"})
check("CP-12e","RF-12 destino ALTA notifica a Farmacia", "alta" in sql("select mensaje from notificacion where id_rol_dest=6 order by id_notificacion desc limit 1").lower())
# RF-16 / RF-17 / RF-18
amb.post("rf16_emergencia.php", {"accion":"crear","cedula":"","nombre":"","apellido":"","sexo":"M","condicion":"Paro cardiorrespiratorio","maniobras":"RCP"}); e1 = sql("select max(id_emergencia) from atencion_emergencia")
check("CP-16","RF-16 registra emergencia con paciente no identificado", sql(f"select resultado from atencion_emergencia where id_emergencia={e1}")=="PENDIENTE" and sql(f"select cedula from paciente p join atencion_emergencia a on a.id_paciente=p.id_paciente where a.id_emergencia={e1}").startswith("NN-"))
amb.post("rf16_emergencia.php", {"accion":"maniobras","id":e1,"texto":"Desfibrilación"}); check("CP-16b","RF-16 agrega maniobra", "Desfibrilación" in sql(f"select maniobras from atencion_emergencia where id_emergencia={e1}"))
r = amb.post("rf16_emergencia.php", {"accion":"crear","condicion":""}); check("CP-16c","RF-16 exige condición", "condición" in r)
med.post("rf17_estabilizacion.php", {"id":e1,"resultado":"NO_ESTABILIZADO"}); check("CP-17","RF-17 NO estabilizado notifica a Morgue", sql(f"select resultado from atencion_emergencia where id_emergencia={e1}")=="NO_ESTABILIZADO" and "no estabilizado" in sql("select mensaje from notificacion where id_rol_dest=10 order by id_notificacion desc limit 1").lower())
r = med.post("rf17_estabilizacion.php", {"id":e1,"resultado":"ESTABILIZADO"}); check("CP-17b","RF-17 no permite cambiar un resultado ya definido", "ya fue resuelta" in r)
amb.post("rf16_emergencia.php", {"accion":"crear","cedula":"9-500-600","nombre":"Mario","apellido":"Choque","sexo":"M","condicion":"Politraumatismo"}) if sql("select count(*) from paciente where cedula='9-500-600'")=="0" else amb.post("rf16_emergencia.php", {"accion":"crear","cedula":"9-500-600","condicion":"Politraumatismo"})
e2 = sql("select max(id_emergencia) from atencion_emergencia"); med.post("rf17_estabilizacion.php", {"id":e2,"resultado":"ESTABILIZADO"})
check("CP-17c","RF-17 ESTABILIZADO crea expediente y turno URGENTE en triaje", sql("select prioridad from turno t join paciente p on p.id_paciente=t.id_paciente where p.cedula='9-500-600' order by t.id_turno desc limit 1")=="URGENTE")
mor.post("rf18_morgue.php", {"accion":"recepcionar","tipo":"E","ref":e1}); mg = sql(f"select id_morgue from registro_morgue where id_emergencia={e1}"); check("CP-18","RF-18 recepciona cadáver", mg!="")
r = mor.post("rf18_morgue.php", {"accion":"entregar","id":mg,"funeraria":"Funeraria X"}); check("CP-18b","RF-18 no entrega sin certificado", "Emita primero" in r)
mor.post("rf18_morgue.php", {"accion":"certificado","id":mg,"causa":"Paro cardiorrespiratorio"}); check("CP-18c","RF-18 emite certificado de defunción", sql(f"select num_certificado from registro_morgue where id_morgue={mg}").startswith("DEF-"))
mor.post("rf18_morgue.php", {"accion":"entregar","id":mg,"funeraria":"Funeraria X"}); check("CP-18d","RF-18 registra entrega a funeraria", sql(f"select funeraria from registro_morgue where id_morgue={mg}")=="Funeraria X")
# Fallecimiento desde consulta
p5,t5,c5 = flujo("9-600-700","Hugo","FALLECIMIENTO"); mor.post("rf18_morgue.php", {"accion":"recepcionar","tipo":"C","ref":c5}); check("CP-18e","RF-18 recepciona cadáver proveniente de consulta (Fallecimiento)", sql(f"select count(*) from registro_morgue where id_consulta={c5}")=="1")
# Reportes
for k in ["atenciones","laboratorio","farmacia","camas","citas","emergencias","morgue"]:
    r = adm.s.get(BASE+f"/reportes.php?r={k}&d=2020-01-01&h=2030-12-31"); check(f"CP-R-{k}", f"Reporte '{k}' se muestra en pantalla", r.status_code==200 and "<table>" in r.text)
x = adm.s.get(BASE+"/export.php?r=atenciones&d=2020-01-01&h=2030-12-31&f=xlsx"); check("CP-R1","Exporta reporte a Excel (.xlsx válido, firma ZIP)", x.content[:2]==b"PK" and "spreadsheetml" in x.headers.get("Content-Type",""))
x = adm.s.get(BASE+"/export.php?r=atenciones&d=2020-01-01&h=2030-12-31&f=txt"); check("CP-R2","Exporta reporte a TXT", "Turno" in x.text and "\t" in x.text)
x = adm.s.get(BASE+"/export.php?r=atenciones&d=2020-01-01&h=2030-12-31&f=pdf"); check("CP-R3","Exporta reporte a PDF (firma %PDF)", x.content[:4]==b"%PDF")
check("CP-A1","Bitácora registra operaciones (RNF-04)", int(sql("select count(*) from bitacora"))>40)
json.dump(RES, open("resultados_pruebas.json","w"), ensure_ascii=False, indent=1)
ok = sum(1 for r in RES if r[2]=="APROBADO"); print(f"\nTOTAL: {len(RES)} · APROBADAS: {ok} · FALLIDAS: {len(RES)-ok}")
