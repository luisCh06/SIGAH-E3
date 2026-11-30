-- ============================================================
-- SIGAH - Sentencias DML (INSERT / UPDATE / DELETE / SELECT) por requerimiento
-- Son las mismas sentencias que ejecuta el sistema (con parámetros ?) mostradas con valores de ejemplo.
-- ============================================================
USE sigah;
-- RF-01 Registrar datos del paciente
INSERT INTO paciente (cedula,nombre,apellido,fecha_nacimiento,sexo,telefono,direccion,contacto_emergencia,registrado_por) VALUES ('8-555-666','Pedro','Ríos','1990-02-02','M','6555-0000','Panamá','Luisa Ríos',2);
UPDATE paciente SET telefono='6555-9999' WHERE cedula='8-555-666';
SELECT * FROM paciente WHERE cedula='8-555-666';
-- RF-02 Verificar existencia de expediente
SELECT p.id_paciente, e.num_expediente FROM paciente p LEFT JOIN expediente_clinico e ON e.id_paciente=p.id_paciente WHERE p.cedula='8-555-666';
-- RF-03 Crear expediente
INSERT INTO expediente_clinico (id_paciente,num_expediente,grupo_sanguineo) SELECT id_paciente,'EXP-900001','O+' FROM paciente WHERE cedula='8-555-666';
-- RF-04 Turno y brazalete
INSERT INTO turno (id_paciente,numero_turno,prioridad,fecha_turno) SELECT id_paciente,90,'NORMAL',CURDATE() FROM paciente WHERE cedula='8-555-666';
INSERT INTO brazalete (id_turno,codigo) SELECT id_turno,'BRZ-EJEMPLO-0090' FROM turno WHERE numero_turno=90 AND fecha_turno=CURDATE();
-- RF-05 Signos vitales
INSERT INTO signos_vitales (id_turno,id_enfermero,presion_sistolica,presion_diastolica,frecuencia_cardiaca,temperatura) SELECT id_turno,3,118,76,72,36.7 FROM turno WHERE numero_turno=90 AND fecha_turno=CURDATE();
UPDATE turno SET estado='EN_TRIAJE' WHERE numero_turno=90 AND fecha_turno=CURDATE();
-- RF-06 / RF-07 Orden de exámenes y envío
INSERT INTO orden_examen (id_turno,id_solicitante,tipo_examen) SELECT id_turno,3,'Perfil lipídico' FROM turno WHERE numero_turno=90 AND fecha_turno=CURDATE();
UPDATE orden_examen SET estado='ENVIADA', enviada_en=NOW() WHERE tipo_examen='Perfil lipídico' AND estado='GENERADA';
DELETE FROM orden_examen WHERE estado='GENERADA' AND tipo_examen='Perfil lipídico';
-- RF-08 / RF-09 Muestra y resultados
SELECT o.id_orden, o.tipo_examen, o.estado FROM orden_examen o WHERE o.estado IN ('ENVIADA','EN_PROCESO');
-- RF-10 Notificaciones
INSERT INTO notificacion (id_rol_dest,mensaje) VALUES (4,'Resultados disponibles (ejemplo)');
UPDATE notificacion SET leida=1 WHERE mensaje LIKE '%ejemplo%';
SELECT mensaje, creada_en FROM notificacion WHERE id_rol_dest=4 AND leida=0 ORDER BY id_notificacion DESC;
-- RF-11 / RF-12 Diagnóstico y destino
SELECT c.id_consulta, d.descripcion, c.destino FROM consulta c LEFT JOIN diagnostico d ON d.id_consulta=c.id_consulta;
UPDATE consulta SET destino='ALTA' WHERE destino IS NULL AND id_consulta=0;
-- RF-13 Farmacia
SELECT r.id_receta, r.medicamento, r.estado FROM receta r WHERE r.estado IN ('EMITIDA','VALIDADA');
UPDATE receta SET estado='VALIDADA', validada_en=NOW() WHERE id_receta=0 AND estado='EMITIDA';
-- RF-14 Hospitalización
SELECT codigo, sala FROM cama WHERE estado='DISPONIBLE';
UPDATE cama SET estado='OCUPADA' WHERE codigo='A-01' AND estado='DISPONIBLE';
UPDATE cama SET estado='DISPONIBLE' WHERE codigo='A-01';
-- RF-15 Citas
SELECT fecha_hora, id_medico FROM cita_control WHERE estado='PROGRAMADA' ORDER BY fecha_hora;
-- RF-16 / RF-17 Emergencia
SELECT id_emergencia, condicion, resultado FROM atencion_emergencia WHERE resultado='PENDIENTE';
UPDATE atencion_emergencia SET resultado='ESTABILIZADO', resultado_en=NOW() WHERE id_emergencia=0 AND resultado='PENDIENTE';
-- RF-18 Morgue
SELECT m.id_morgue, m.num_certificado, m.funeraria FROM registro_morgue m ORDER BY m.id_morgue DESC;
-- Limpieza de los datos de ejemplo
DELETE FROM notificacion WHERE mensaje LIKE '%ejemplo%';
DELETE FROM brazalete WHERE codigo='BRZ-EJEMPLO-0090';
DELETE FROM signos_vitales WHERE id_turno IN (SELECT id_turno FROM turno WHERE numero_turno=90 AND fecha_turno=CURDATE());
DELETE FROM orden_examen WHERE id_turno IN (SELECT id_turno FROM turno WHERE numero_turno=90 AND fecha_turno=CURDATE());
DELETE FROM turno WHERE numero_turno=90 AND fecha_turno=CURDATE();
DELETE FROM expediente_clinico WHERE num_expediente='EXP-900001';
DELETE FROM paciente WHERE cedula='8-555-666';
